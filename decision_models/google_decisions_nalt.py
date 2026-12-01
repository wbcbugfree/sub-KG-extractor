"""Run Gemini Decision 1 on a NALT branch with the original human prompt and gated BFS."""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import math
import platform
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from decision_models import jev_nalt as shared
from decision_models import openai_decisions_nalt as decisions

nalt = shared.nalt
MODEL = "gemini-decision-1"
ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/decisions"
PRICE_DATE = "2026-12-01"
PRICING = "https://aistudio.google.com/docs/pricing#gemini-decision"
RATES = {"input": 0.10, "output": 0.0}


def build_request(model, seed_label, batch, system_prompt):
    template = decisions.build_request(model, seed_label, batch, system_prompt)
    questions = {
        question["name"]: {
            "type": "choice",
            "instructions": question["instructions"],
            "criteria": {option["value"]: option["description"] for option in question["choices"]},
        }
        for question in template["questions"]
    }
    return {"model": model, "input": template["input"], "questions": questions}


def attach_usage(record):
    payload = record.get("response")
    usage = payload.get("usage") if isinstance(payload, dict) else None
    usage = usage if isinstance(usage, dict) else {}
    for key in ("input_tokens", "output_tokens", "total_tokens"):
        field = key if key == "total_tokens" else "total_" + key
        value = usage.get(field)
        record[key] = value if type(value) is int and value >= 0 else None
    record["usage_available"] = all(record[key] is not None for key in ("input_tokens", "output_tokens"))
    tokens = record["input_tokens"]
    record["estimated_cost_usd"] = None if tokens is None else tokens * RATES["input"] / 1_000_000


class GoogleClassifier(decisions.DecisionsClassifier):
    """Use the common synchronous HTTP and frontier batching code with Google's choice schema."""

    endpoint = ENDPOINT
    price_date = PRICE_DATE
    rates = RATES
    max_retry_wait = 120
    record_usage = staticmethod(attach_usage)

    def __init__(self, api_key, output_dir):
        super().__init__(api_key, output_dir, request_builder=build_request)

    def request_headers(self, client_id, credential):
        return {"x-goog-api-key": credential, "Content-Type": "application/json", "Accept": "application/json"}

    def parse_answers(self, record, batch, iteration, number):
        payload = record.get("response")
        # Google's documented response can omit the model ID. Keep the requested ID in the manifest.
        rows = shared.parse_response(payload, batch, iteration, number, decision_source="google_decisions",
                                     require_response_model=False)
        return rows

    def retry_delay(self, record, default):
        delay = super().retry_delay(record, default)
        if record.get("http_status") != 429:
            return delay
        payload = record.get("response")
        error = payload.get("error", {}) if isinstance(payload, dict) else {}
        for detail in error.get("details", []) if isinstance(error, dict) else ():
            if isinstance(detail, dict) and detail.get("@type", "").endswith("google.rpc.RetryInfo"):
                try:
                    return max(delay, float(detail["retryDelay"].removesuffix("s")))
                except (KeyError, ValueError, AttributeError):
                    continue
        if shared.response_headers(record["http_metadata"]).get("retry-after"):
            return delay
        return max(delay, 60.0)


def summarize_usage(directory, bfs_seconds):
    records = shared.records_in(directory, "requests")
    logical = sum(source.endswith(".request.json") for source, _ in records)
    calls = []
    for source, record in records:
        if ".attempt_" not in source:
            continue
        headers = shared.response_headers(record["http_metadata"])
        transfer = record["http_metadata"].get("curl", {})
        response = record.get("response")
        payload = response if isinstance(response, dict) else {}
        call = {key: record.get(key) for key in (
            "iteration", "batch", "attempt", "client_request_id", "candidate_count", "status", "http_status",
            "started_at_utc", "finished_at_utc", "elapsed_seconds", "retry_backoff_seconds",
            "input_tokens", "output_tokens", "total_tokens", "estimated_cost_usd")}
        call.update(source=source, requested_model=record["requested_model"], response_model=payload.get("model"),
                    request_id=headers.get("x-goog-request-id") or headers.get("x-request-id"),
                    response_id=payload.get("id"), dns_seconds=transfer.get("time_namelookup"),
                    connect_seconds=transfer.get("time_connect"), tls_seconds=transfer.get("time_appconnect"),
                    first_byte_seconds=transfer.get("time_starttransfer"), transfer_seconds=transfer.get("time_total"),
                    upload_bytes=transfer.get("size_upload"), download_bytes=transfer.get("size_download"))
        calls.append(call)
    shared.write_csv(directory / "api_calls.csv", calls)
    totals = {}
    for key in ("input_tokens", "output_tokens", "total_tokens", "estimated_cost_usd"):
        known = [row[key] for row in calls if row[key] is not None]
        totals[key] = sum(known) if known else None
    successful = [row for row in calls if row["status"] == "success"]
    latencies = sorted(row["elapsed_seconds"] for row in successful)
    return {
        **totals, "live_bfs_wall_seconds": bfs_seconds, "logical_requests": logical, "request_attempts": len(calls),
        "successful_requests": len(successful), "failed_attempts": len(calls) - len(successful),
        "retries": sum(row["attempt"] > 1 for row in calls), "rate_limited_attempts": sum(row["http_status"] == 429 for row in calls),
        "attempts_without_usage": sum(row["input_tokens"] is None or row["output_tokens"] is None for row in calls),
        "attempts_without_cost": sum(row["estimated_cost_usd"] is None for row in calls),
        "summed_retry_backoff_seconds": sum(row["retry_backoff_seconds"] for row in calls),
        "summed_attempt_latency_seconds": sum(row["elapsed_seconds"] for row in calls),
        "median_success_latency_seconds": statistics.median(latencies) if latencies else None,
        "p95_success_latency_seconds": latencies[math.ceil(0.95 * len(latencies)) - 1] if latencies else None,
        "response_models": sorted({row["response_model"] for row in successful if row["response_model"]}),
        "price_checked_on": PRICE_DATE, "price_source": PRICING, "rates_usd_per_million": RATES,
        "cost_note": "Standard paid-tier estimate using reported input tokens. Billing tier and invoiced charges are unknown.",
    }


def prepare(branch, source, directory, manifest):
    preset = nalt.resolve_benchmark_config(branch)
    prompt_path = ROOT / "usecase/prompts/manual" / f"{branch}.md"
    examples = ROOT / "usecase/prompts/examples" / f"{branch}_label_meta_examples.json"
    prompt_hash = hashlib.sha256(nalt.resolve_system_prompt(prompt_path).encode("utf-8")).hexdigest()
    manifest.update(preset=preset, source_path=str(source), source_sha256=shared.file_hash(source),
                    prompt_path=str(prompt_path), prompt_file_sha256=shared.file_hash(prompt_path),
                    transmitted_prompt_sha256=prompt_hash, examples_path=str(examples), examples_sha256=shared.file_hash(examples))
    if manifest["source_sha256"] != shared.SOURCE_SHA256:
        raise ValueError("Unexpected NALT source fingerprint")
    (directory / "system_prompt.md").write_bytes(prompt_path.read_bytes())
    started = time.perf_counter()
    graph = nalt.rdflib.Graph().parse(source, format="xml")
    index = nalt.NaltSkosIndex(graph, ignored_uris={preset["gold_root_uri"]})
    manifest["graph_parse_and_index_seconds"] = time.perf_counter() - started
    exclusions = nalt.resolve_example_candidate_uris(index, examples)
    started = time.perf_counter()
    baselines = shared.replay_baselines(index, preset, prompt_path, exclusions, examples)
    selected = [run for run in decisions.read_json(decisions.FINAL_RUN_INDEX)["runs"]
                if run["branch"] == branch and run["provider"] in {"typesafe", "openai"}]
    if len(selected) != 2 or {run["provider"] for run in selected} != {"typesafe", "openai"}:
        raise ValueError("Expected the two retained decision-model baselines for this branch")
    for run in selected:
        path = ROOT / run["run_dir"]
        old = decisions.read_json(path / "manifest.json")
        if (old["transmitted_prompt_sha256"] != prompt_hash or old["preset"] != preset
                or any(old["settings"][k] != manifest["settings"][k] for k in ("batch_size", "max_workers", "max_iterations"))):
            raise ValueError(f"Different prompt, seeds or traversal settings for {run['model']}")
        baselines.append(decisions.replay_decision_run(index, preset, prompt_path, exclusions, examples, path,
                                                       run["model"], run["provider"]))
    manifest["baseline_replay_seconds"] = time.perf_counter() - started
    shared.write_json(directory / "preflight.json", {"source_triples": len(graph), "baselines": baselines,
                                                    "exclusions": sorted(map(str, exclusions)), "same_traversal_settings": True})
    return index, preset, prompt_path, exclusions, examples, baselines


def run(branch, source, directory, prepare_only):
    started = time.perf_counter()
    directory.mkdir(parents=True, exist_ok=False)
    manifest = {
        "started_at_utc": shared.utc_now(), "status": "preparing", "benchmark_name": branch,
        "provider": "google_decisions", "requested_model": MODEL, "endpoint": ENDPOINT, "experiment_variant": "strict",
        "records_file": shared.RECORDS_FILE, "python": platform.python_version(), "platform": platform.platform(),
        "dependencies": {name: importlib.metadata.version(name) for name in ("rdflib", "pydantic", "openai")},
        "code_hashes": {path.relative_to(ROOT).as_posix(): shared.file_hash(path) for path in
                        (Path(__file__).resolve(), Path(decisions.__file__), Path(shared.__file__), Path(nalt.__file__))},
        "pricing": {"checked_on": PRICE_DATE, "source": PRICING, "rates_usd_per_million": RATES},
        "settings": {"prompt_setting": "zero_shot_manual", "demonstrations": 0, "batch_size": 20, "max_workers": 5,
                     "max_iterations": 20, "transport": "curl", "request_timeout_seconds": 60, "max_attempts": 3,
                     "max_retry_wait_seconds": GoogleClassifier.max_retry_wait, "primitive": "choice",
                     "decision_rule": "provider choice (argmax)", "confidence_gating": False, "fallback_provider": None,
                     "prompt_mapping": "Original system prompt, two newlines and the original candidate selector per question. Original numbered evidence in shared input."},
    }
    shared.write_json(directory / "manifest.json", manifest)
    bfs_started = bfs_seconds = None
    try:
        key = None if prepare_only else nalt.load_api_key("gemini", ROOT / "config")
        manifest["transport_version"] = subprocess.check_output(["curl.exe" if sys.platform == "win32" else "curl", "--version"],
                                                                 text=True).splitlines()[0]
        print(f"Preparing {branch} and replaying the five retained classifiers offline", flush=True)
        index, preset, prompt_path, exclusions, examples, baselines = prepare(branch, source, directory, manifest)
        if prepare_only:
            manifest["status"] = "prepared"
            return 0
        client = GoogleClassifier(key, directory)
        manifest.update(status="running", live_inference_started_at_utc=shared.utc_now())
        shared.write_json(directory / "manifest.json", manifest)
        bfs_started = time.perf_counter()
        manifest["preparation_wall_seconds"] = bfs_started - started
        results = shared.run_bfs(index, preset, prompt_path, exclusions, examples, client, MODEL, "google_decisions")
        bfs_seconds = time.perf_counter() - bfs_started
        _, usage, audit, _ = shared.export_results(index, results, directory, baselines, manifest, bfs_seconds,
                                                   request_builder=build_request, usage_summarizer=summarize_usage)
        if not audit["frontier_exhausted"]:
            raise RuntimeError("Iteration limit reached with an unprocessed frontier")
        elapsed = time.perf_counter() - started
        usage.update(total_run_wall_seconds=elapsed, preparation_wall_seconds=manifest["preparation_wall_seconds"],
                     graph_parse_and_index_seconds=manifest["graph_parse_and_index_seconds"],
                     baseline_replay_seconds=manifest["baseline_replay_seconds"],
                     postprocessing_wall_seconds=elapsed - manifest["preparation_wall_seconds"] - bfs_seconds)
        shared.write_json(directory / "usage.json", usage)
        manifest.update(status="complete", response_models=usage["response_models"])
        print(f"Completed {branch}: {audit['model_decisions']} choices, {usage['request_attempts']} attempts, "
              f"F1 {results['metrics']['f1']:.4f}, BFS {bfs_seconds:.2f} seconds", flush=True)
        return 0
    except Exception as error:
        manifest.update(status="failed", error_type=type(error).__name__, error_message=str(error))
        if bfs_started is not None:
            elapsed = time.perf_counter() - bfs_started if bfs_seconds is None else bfs_seconds
            shared.write_json(directory / "usage.json", summarize_usage(directory, elapsed))
        raise
    finally:
        manifest.update(finished_at_utc=shared.utc_now(), elapsed_seconds=time.perf_counter() - started)
        shared.write_json(directory / "manifest.json", manifest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", choices=sorted(nalt.NALT_BENCHMARK_PRESETS), default="plant_health")
    parser.add_argument("--source", type=Path, default=shared.SOURCE)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--prepare-only", action="store_true", help="Verify inputs and replay baselines offline.")
    args = parser.parse_args()
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    directory = args.output_dir or ROOT / "decision_models/results/nalt" / args.benchmark / MODEL / timestamp
    return run(args.benchmark, args.source, directory, args.prepare_only)


if __name__ == "__main__":
    raise SystemExit(main())
