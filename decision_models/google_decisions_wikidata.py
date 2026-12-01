"""Run Gemini Decision 1 on Wikidata with human-written zero/few-shot prompts and live BFS."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from functools import partial
import importlib.metadata
from pathlib import Path
import platform
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from decision_models import google_decisions_nalt as google
from decision_models import openai_decisions_wikidata as retained

shared = retained.shared
jev, wikidata = shared.jev, shared.wikidata
RATE_LIMIT_MIN_WAIT_SECONDS = 61


def build_request(model, seed_label, batch, system_prompt):
    template = shared.build_request(model, seed_label, batch, system_prompt)
    questions = {}
    for name, question in template["questions"].items():
        instructions = question["instructions"]
        questions[name] = {**question, "instructions": instructions["system_prompt"] + "\n\n" + instructions["task"]}
    return {"model": model, "input": template["state"], "questions": questions}


class WikidataGoogleClassifier(google.GoogleClassifier):
    def retry_delay(self, record, default):
        delay = super().retry_delay(record, default)
        # A short Retry-After can expire before the project's one-minute token window clears.
        return max(delay, RATE_LIMIT_MIN_WAIT_SECONDS) if record.get("http_status") == 429 else delay


def classifier_factory(api_key, directory, *, record_prefix):
    client = WikidataGoogleClassifier(api_key, directory)
    client.request_builder = build_request
    client.record_prefix = record_prefix
    return client


def prepare(dataset, prompt_setting="zero_shot_manual"):
    """Verify all five comparison models on the same prompts, identities and folds."""
    prepared = retained.prepare(dataset, prompt_setting)
    meta = prepared["metadata"]
    parent = ROOT / f"decision_models/results/wikidata/dataset{dataset}/openai-decisions-{retained.api.MODEL}" / prompt_setting
    manifests = list(parent.glob("*/manifest.json"))
    if len(manifests) != 1:
        raise ValueError(f"Expected one retained {prompt_setting} OpenAI Decisions run for Dataset {dataset}")
    directory = manifests[0].parent
    manifest = retained.api.read_json(manifests[0])
    expected = {"dataset": dataset, "status": "complete", "requested_model": retained.api.MODEL,
                "effective_prompt_sha256": prepared["prompt_sha256"], "prompt_setting": prompt_setting,
                "context_level": "path_simple", "examples_in_prompt": meta["examples_in_prompt"],
                "prompt_examples_count": meta["prompt_examples_count"]}
    if any(manifest[key] != value for key, value in expected.items()):
        raise ValueError("Retained OpenAI prompt or protocol differs")
    if meta["examples_in_prompt"]:
        effective = prepared["prompt"].encode("utf-8")
        for reference in (ROOT / meta["jev_run"], directory):
            if (reference / "effective_prompt.md").read_bytes() != effective:
                raise ValueError(f"Few-shot prompt differs from {reference}")
    if any(manifest["settings"][key] != value for key, value in
           (("batch_size", 20), ("seed_workers", 5), ("max_iterations", 10))):
        raise ValueError("Retained OpenAI traversal settings differ")
    path = directory / "bfs_gated_predictions.csv"
    rows = jev.read_csv(path)
    expected_rows = {row["row_id"]: (row["seed_qid"], row["qid"], int(row["target"]))
                     for seed_rows in prepared["by_seed"].values() for row in seed_rows}
    if len(rows) != len(expected_rows) or any(
        expected_rows.get(row["row_id"]) != (row["seed_qid"], row["qid"], int(row["target"])) for row in rows
    ):
        raise ValueError("Retained OpenAI scoring identities or labels differ")
    rows, _ = wikidata._normalize_retained_rows(rows, path)
    metrics = shared.metric_views(rows, prepared["aligned_ids"], dataset)
    saved = retained.api.read_json(directory / "metrics.json")
    if any(saved[key] != value for key, value in metrics.items()):
        raise ValueError("Retained OpenAI pooled or fold metrics do not reproduce")
    prepared["baselines"].insert(0, {"model": retained.api.MODEL, "source": shared.relative(path),
                                     "inference": "retained_live_bfs", "metrics": metrics})
    meta["openai_run"] = shared.relative(directory)
    for file in (manifests[0], directory / "metrics.json", path):
        meta["source_hashes"][shared.relative(file)] = jev.file_hash(file)
    return prepared


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=int, choices=(1, 2, 3), default=2)
    parser.add_argument("--prompt-setting", choices=("zero_shot_manual", "few_shot_manual"), default="zero_shot_manual")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--prepare-only", action="store_true", help="Verify inputs and comparison scores offline.")
    parser.set_defaults(model=google.MODEL, provider="google_decisions", context_level="path_simple",
                        batch_size=20, workers=5, max_iterations=10)
    args = parser.parse_args()
    started = time.perf_counter()
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    directory = (args.output_dir or ROOT / "decision_models/results/wikidata" / f"dataset{args.dataset}"
                 / args.model / args.prompt_setting / timestamp).resolve()
    directory.mkdir(parents=True, exist_ok=False)
    manifest = {
        "status": "preparing", "started_at_utc": jev.utc_now(), "dataset": args.dataset, "requested_model": args.model,
        "provider": args.provider, "endpoint": google.ENDPOINT, "experiment_variant": "strict",
        "prompt_setting": args.prompt_setting, "context_level": args.context_level, "evaluation_mode": "live_bfs",
        "records_file": jev.RECORDS_FILE, "python": platform.python_version(), "platform": platform.platform(),
        "dependencies": {name: importlib.metadata.version(name) for name in ("rdflib", "pydantic", "openai")},
        "code_hashes": {shared.relative(Path(module.__file__)): jev.file_hash(Path(module.__file__)) for module in
                        (sys.modules[__name__], google, retained, retained.api, shared, jev, wikidata, google.nalt)},
        "pricing": {"checked_on": google.PRICE_DATE, "source": google.PRICING, "rates_usd_per_million": google.RATES},
        "settings": {"batch_size": args.batch_size, "seed_workers": args.workers, "max_iterations": args.max_iterations,
                     "transport": "curl", "request_timeout_seconds": 60, "max_attempts": 3,
                     "max_retry_wait_seconds": google.GoogleClassifier.max_retry_wait, "primitive": "choice",
                     "http_429_min_retry_wait_seconds": RATE_LIMIT_MIN_WAIT_SECONDS,
                     "decision_rule": "provider choice (argmax)", "confidence_gating": False, "fallback_provider": None,
                     "prompt_mapping": "Effective human-written prompt and candidate selector per question. Original numbered paths in shared input."},
        "traversal_policy": {"seeds": "included_without_model_decision", "expand": "INCLUDE_only",
                             "unlabeled_bridges": "existing_Wikidata_traversal", "unreached_scoring": "EXCLUDE",
                             "unreached_probabilities": None, "refusal_override": False},
    }
    jev.write_json(directory / "manifest.json", manifest)
    bfs_started = bfs_seconds = None
    try:
        prepared = prepare(args.dataset, args.prompt_setting)
        meta = prepared["metadata"]
        jev.write_json(directory / "preflight.json", meta)
        shared.save_prompt_artifacts(prepared, directory, manifest)
        manifest.update(prompt_file=shared.relative(prepared["prompt_path"]), prompt_file_sha256=jev.file_hash(prepared["prompt_path"]),
                        effective_prompt_sha256=prepared["prompt_sha256"], scored_rows=meta["scored_rows"],
                        aligned_rows=meta["aligned_rows"], seed_count=meta["seeds"], jev_run=meta["jev_run"], openai_run=meta["openai_run"])
        print(f"Verified five comparisons, {meta['seeds']} seeds and {meta['scored_rows']} scored rows.", flush=True)
        if args.prepare_only:
            manifest["status"] = "prepared"
            return 0
        key = google.nalt.load_api_key("gemini", ROOT / "config")
        curl = "curl.exe" if sys.platform == "win32" else "curl"
        manifest["transport_version"] = subprocess.check_output([curl, "--version"], text=True).splitlines()[0]
        seed_runner = partial(shared.run_seed, api_key=key, output_dir=directory, classifier_factory=classifier_factory)
        manifest.update(status="running", live_inference_started_at_utc=jev.utc_now())
        jev.write_json(directory / "manifest.json", manifest)
        bfs_started = time.perf_counter()
        manifest["preparation_wall_seconds"] = bfs_started - started
        seeds, scored = wikidata.run_bfs_for_seeds(prepared["by_seed"], prepared["traversal_by_seed"],
                                                   prepared["graph"], prepared["prompt"], args, seed_runner=seed_runner)
        bfs_seconds = time.perf_counter() - bfs_started
        views, usage = shared.export_results(seeds, scored, prepared, args, directory, bfs_seconds,
                                            usage_summarizer=google.summarize_usage)
        elapsed = time.perf_counter() - started
        usage.update(total_run_wall_seconds=elapsed, preparation_wall_seconds=manifest["preparation_wall_seconds"],
                     postprocessing_wall_seconds=elapsed - manifest["preparation_wall_seconds"] - bfs_seconds)
        jev.write_json(directory / "usage.json", usage)
        manifest.update(status="complete", response_models=usage["response_models"])
        print(f"Completed {len(seeds)} seeds, {usage['candidate_decisions']} choices, {usage['request_attempts']} HTTP attempts, "
              f"F1 {views['full_common']['pooled']['f1']:.4f}, BFS {bfs_seconds:.2f} seconds.", flush=True)
        return 0
    except Exception as error:
        manifest.update(status="failed", error_type=type(error).__name__, error_message=str(error))
        if bfs_started is not None:
            duration = time.perf_counter() - bfs_started if bfs_seconds is None else bfs_seconds
            jev.write_json(directory / "usage.json", google.summarize_usage(directory, duration))
        raise
    finally:
        manifest.update(finished_at_utc=jev.utc_now(), elapsed_seconds=time.perf_counter() - started)
        jev.write_json(directory / "manifest.json", manifest)


if __name__ == "__main__":
    raise SystemExit(main())
