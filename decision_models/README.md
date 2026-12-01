# Decision Model Experiments

Jev, OpenAI Decisions, and Gemini Decision 1 run on NALT and Wikidata.
All use human-authored prompts and real BFS gating. INCLUDE expands a node
and EXCLUDE closes that path. The [experiment report](REPORT.md) covers
results and comparison limitations.

## Layout

```text
decision_models/
  jev_nalt.py                 # Jev NALT runner and shared API utilities
  jev_wikidata.py             # Jev Wikidata runner
  openai_decisions_nalt.py     # OpenAI Decisions NALT runner and API utilities
  openai_decisions_wikidata.py # OpenAI Decisions Wikidata runner
  google_decisions_nalt.py     # Google Decisions NALT runner
  google_decisions_wikidata.py # Google Decisions Wikidata runner
  README.md                  # Setup, commands, artifact guide
  REPORT.md                  # Consolidated NALT and Wikidata results
  results/nalt/               # One final run per branch and decision model
  results/wikidata/           # Final runs by dataset, model, and prompt setting
```

The [NALT run index](results/nalt/summary/runs.json) selects one run per branch
for Jev, OpenAI Decisions, and Gemini Decision 1 under
`results/nalt/<branch>/<model>/<timestamp>/`. The 15 NALT and 18 Wikidata runs
make **33 final runs**. Use ignored `tmp/` for exploratory runs and intermediate files.

## Setup

Run commands from the repository root using Python 3.10+ and the root
`requirements.txt` dependencies. Windows runs use `curl.exe` with certificate
verification; Jev also supports `--transport urllib`.

The runners use the checked-in classifier hooks in
`usecase/subkg_extractor_nalt.py::iterative_nalt_extraction` and
`meta-prompting/subkg_extractor_wikidata.py::run_bfs_for_seed`. Both functions
accept a `classifier` callback, preserving the shared extraction algorithms.

For NALT, the frozen RDF/XML input is external to this folder:
`tmp/nalt-baseline-source/nalt-full_dwn_20240716.rdf`. Its expected SHA-256 is
`71a3e2e5ca84e5f680e1ebbf3fa7a5892415c58de716334b5add27b54af6d168`.
Recover the release with `python usecase/baselines/acquire_source.py`. The NALT
runners verify this input and replay retained baselines before inference.
Prompts and held-out demonstration packs come from `usecase/prompts/`; the core
traversal comes from `usecase/subkg_extractor_nalt.py`.

Set the provider's `TYPESAFE_API_KEY`, `OPENAI_API_KEY`, or `GEMINI_API_KEY`
(Google also accepts `GOOGLE_API_KEY`). The ignored root `config` JSON file
accepts `typesafe_api_key`, `openai_api_key`, or `gemini_api_key`.

## Run NALT experiments

Inspect options or validate inputs without provider calls:

```powershell
python decision_models/jev_nalt.py --help
python decision_models/openai_decisions_nalt.py --help
python decision_models/jev_nalt.py --benchmark plant_health --prepare-only --output-dir tmp/jev-nalt-prepare
python decision_models/openai_decisions_nalt.py --benchmark plant_health --prepare-only --output-dir tmp/openai-nalt-prepare
python decision_models/google_decisions_nalt.py --benchmark plant_health --prepare-only --output-dir tmp/google-nalt-prepare
```

Run one branch with live, paid inference:

```powershell
python decision_models/jev_nalt.py --benchmark plant_health --model jev-1.14.0
python decision_models/openai_decisions_nalt.py --benchmark plant_health
python decision_models/google_decisions_nalt.py --benchmark plant_health
```

Available branches are `plant_health`, `immunology`, `cell_biology`,
`pest_management`, and `soil_science`. OpenAI uses `gpt-6-luna`; omitting
`--benchmark` runs its five-branch study, with orchestration files under
`tmp/decision-model-studies/` and final branch outputs under `results/nalt/`.
The NALT runners accept `--output-dir` and
require a new directory. Published price constants are dated estimates; review
them before using future runs for cost comparisons.

The Google runner sends the numbered candidate labels in shared input. Each
choice question carries the original manual prompt, candidate number, and
INCLUDE/EXCLUDE descriptions. It saves both probabilities and confidence.
The [Google API](https://aistudio.google.com/docs/decisions-api) returns token
usage. Each HTTP attempt has a separate row in `api_calls.csv`. A retry counts
as another attempt for the same logical request. When an error response omits
usage, its tokens and cost stay blank. The estimates sum reported tokens at
the [standard paid rate](https://aistudio.google.com/docs/pricing#gemini-decision).

Refusals normally stop OpenAI traversal. To reproduce the explicitly modified
Soil protocol:

```powershell
python decision_models/openai_decisions_nalt.py --benchmark soil_science --exclude-desalination-on-refusal
```

This flag assigns EXCLUDE only when the exact desalination URI receives a
provider refusal. The row is marked `user_refusal_override`; probabilities and
confidence remain missing. Normal answers and other refusals are unchanged.

## Run Wikidata experiments

Datasets 1, 2, and 3 use the checked-in graphs under `wikidata/dataset<N>/`,
the unchanged `meta-prompting/prompts/manual_dataset<N>.md`, and `path_simple`
candidate evidence. All three runners default to `--prompt-setting zero_shot_manual`,
which sends no demonstrations. `--prompt-setting few_shot_manual` appends the
original manual example pack using the existing formatter. It contains 18
examples for Dataset 1, 18 for Dataset 2, and 21 for Dataset 3. Effective
prompt hashes must match all three
retained LLM baselines. Both settings keep the same held-out demonstration
exclusions and evaluation populations.

```powershell
python decision_models/jev_wikidata.py --dataset 2 --prepare-only --output-dir tmp/jev-wikidata-prepare
python decision_models/openai_decisions_wikidata.py --dataset 2 --prepare-only --output-dir tmp/openai-wikidata-prepare
python decision_models/google_decisions_wikidata.py --dataset 2 --prepare-only --output-dir tmp/google-wikidata-prepare
python decision_models/jev_wikidata.py --dataset 2
python decision_models/openai_decisions_wikidata.py --dataset 2
python decision_models/google_decisions_wikidata.py --dataset 2
```

For few-shot inference, OpenAI checks the retained Jev run for the same dataset
and setting. Google also checks the OpenAI run. Use a new directory under
`tmp/` for exploratory runs.

```powershell
python decision_models/jev_wikidata.py --dataset 2 --prompt-setting few_shot_manual --output-dir tmp/jev-wikidata-few-shot
python decision_models/openai_decisions_wikidata.py --dataset 2 --prompt-setting few_shot_manual --output-dir tmp/openai-wikidata-few-shot
python decision_models/google_decisions_wikidata.py --dataset 2 --prompt-setting few_shot_manual --output-dir tmp/google-wikidata-few-shot-run
```

Use `--dataset 1`, `2`, or `3`. Jev 1.14.0, OpenAI Decisions `gpt-6-luna`,
and Gemini Decision 1 use up to 20 candidates per request, five parallel seed
workers, and a ten-iteration limit by default. Every seed uses the original
Wikidata BFS. Each reached decision candidate receives one binary choice,
and EXCLUDE prevents its expansion. The traversal handles unlabelled bridges, including
Dataset 3's bridge nodes. Gold labels are used only for evaluation. Unreached
scored rows receive EXCLUDE without model probabilities.

The OpenAI adapter translates the Jev request containers while preserving the
human prompt, candidate evidence, question selectors, and option descriptions.
It checks the retained Jev run and all three LLM baselines before inference.
Refusals stop traversal without becoming classifications; the NALT Soil override
is not available in this runner. OpenAI uses default implicit prompt caching and
records cache reads and writes as subsets of input tokens.

The Google runner verifies all five retained comparisons for the selected setting.
It sends numbered seed-to-candidate paths in shared input. Each choice question
contains the full effective prompt, including any demonstrations, and the candidate
selector. The runner retries HTTP 429 up to twice, waiting at least 61 seconds
per retry. A requested delay above 120 seconds stops the run. The zero-shot
runs on Datasets 1 and 3 resumed after rate limiting.
Their `execution.json` files list each process and its timing. The `recovery/`
entries in their `records.jsonl` identify the unanswered batches and the
successful responses reused on resumption.

| Dataset | Seeds | Full-common instances | Aligned instances |
| --- | ---: | ---: | ---: |
| 1 | 451 | 5,050 | 4,400 |
| 2 | 104 | 935 | 868 |
| 3 | 27 | 2,014 | 1,384 |

Request grouping and online versus Batch gating differ from the retained LLM
runs. The central report distinguishes full-common pooled scores from aligned
pooled and row-count-weighted fold scores.

Outputs use
`results/wikidata/dataset<N>/<model-directory>/<prompt-setting>/<timestamp>/`,
where the model directory is `jev-1.14.0`, `openai-decisions-gpt-6-luna`, or `gemini-decision-1`, and
the setting is `zero_shot_manual` or `few_shot_manual`.

## Compact results and API metadata

All six runners use the same layout. Each run keeps readable result tables
and one plain-text trace log:

| File | Contents |
| --- | --- |
| `manifest.json`, `preflight.json`, `system_prompt.md` | Settings, versions, input/code hashes, baseline provenance, human prompt |
| `decisions.csv` | Reached decisions, probabilities, confidence, and provenance; NALT also includes seeds |
| `pooled_evaluation.csv` (NALT) or `bfs_gated_predictions.csv` (Wikidata) | Complete scoring population, including unreached candidates |
| `metrics.json`, `comparison.csv` | Extraction quality and retained-model comparisons |
| `api_calls.csv`, `usage.json` | Every API attempt, token/cache usage, estimated costs, request latency, and aggregate wall time |
| `records.jsonl` | Request payloads, complete response objects, sanitized HTTP metadata, IDs, errors/retries, layer decisions/timing, seed traversals, and recorded execution logs |
| `execution.json`, where captured | Launch command and full process timing |

Few-shot Wikidata runs additionally retain `examples.json` and
`effective_prompt.md`. The Soil override run retains `refusal_overrides.json`;
its missing model probabilities remain missing. The original Jev Plant health
pilot's `api_calls.csv` was derived from its saved attempts; uncaptured request
IDs, transport details, and full process timing remain unknown.

Each JSONL line is `{"path": "logical/source.json", "data": ...}`.
Paths such as `requests/iteration_01_batch_001.attempt_01.json` or
`seeds/Q178051/traversal.json` identify records inside the log, not separate
files. The `source` column in `api_calls.csv` uses these paths. Open the log
directly in an editor, or read it with Python's standard library:

```python
import json
from pathlib import Path

run = Path("decision_models/results/...")  # choose a final run
with (run / "records.jsonl").open(encoding="utf-8") as stream:
    for line in stream:
        record = json.loads(line)
        if ".attempt_" in record["path"]:
            print(record["path"], record["data"]["status"])
```

The log also holds previously captured audits and error summaries. Duplicate
wire-body/response files and INCLUDE/EXCLUDE subset CSVs are unnecessary:
their payloads and rows are already retained. Original files from the layout
migration are recoverable locally in `tmp/decision-model-cleanup/archive/`;
reproduction reads the compact files directly. Historical manifests and hashes
describe the original executions and have not been rewritten.

Future runs append JSONL records under a lock shared by seed
workers. Curl payload files exist briefly in ignored
`tmp/decision-model-runtime/` and are removed after each call. The runners
generate no trace directories, subset CSVs, source snapshots, or per-run reports.

The OpenAI comparison combines four strict runs with the Soil override run;
preserve this qualification when reporting its metrics. The three ordinary-LLM
comparison models remain in `usecase/results/` and are not duplicated here.
