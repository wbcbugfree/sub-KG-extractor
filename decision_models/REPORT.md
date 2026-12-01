# Decision Model Experiment Report

Jev, OpenAI Decisions, and Gemini Decision 1 ran on five NALT branches and on
all three Wikidata datasets. Wikidata has both zero-shot and few-shot results for
each decision model. All runs used human-authored prompts. The **33 final runs**
retain 8,244 HTTP attempts, including 2,868 from Google. [Compact artifact layout](README.md#compact-results-and-api-metadata)

## NALT scope and protocol

Jev 1.14.0 and OpenAI Decisions `gpt-6-luna` ran on 27–28 October 2026.
Gemini Decision 1 ran on 1 December 2026. Each Google run used the same
16 July 2024 NALT graph, branch seeds, hidden-root mask, zero-shot manual
prompt, label evidence, and held-out examples as its October counterparts.
The runner replayed both decision models and the three ordinary LLMs offline
to verify their predictions before making Google calls.

Seeds start included. Each reached non-seed receives an INCLUDE/EXCLUDE choice.
Only INCLUDE expands the frontier. A descendant can still be reached through
another included parent. All three decision models grouped up to 20 candidates
per request and used five workers within a layer, with a 20-layer limit. All
five Google traversals exhausted their frontiers. Each model choice retains
both probabilities. Seeds and unreached nodes have no model probabilities.

## NALT OpenAI Soil exception

The original OpenAI Soil run stopped on an API refusal for *desalination*
(NALT 136092). The selected rerun applied the authorized EXCLUDE rule to that
exact refusal and completed nine layers with 1,304 model choices and one
override. Its row is marked `user_refusal_override` and excluded from
probability scoring. OpenAI's five-branch totals include this result and
four strict runs. Google's Soil traversal never reached desalination. Its
evaluation row records `unreached` with empty probability fields.
[Google Soil evaluation](results/nalt/soil_science/gemini-decision-1/20261201T112303Z/pooled_evaluation.csv)

## NALT extraction results

F1 is expressed as a percentage against hierarchy gold after held-out example
exclusions. Macro F1 gives each branch equal weight. The branch comparison
also reports pooled accuracy on the same six-model union of scored concepts
within each branch. [Branch scores](results/nalt/summary/comparison.csv) ·
[Macro and micro scores](results/nalt/summary/macro_comparison.csv)

| Branch | Gemini Decision 1 | Jev 1.14.0 | OpenAI Decisions¹ | GPT-5.4 mini | Gemini 3.5 Flash | DeepSeek-V4-Pro |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Soil science | **89.95** | 89.06 | 76.70 | 86.55 | 88.97 | 89.19 |
| Pest management | 88.83 | 92.45 | 87.09 | 84.55 | **94.56** | 93.66 |
| Immunology | 76.74 | 82.14 | 77.51 | 79.19 | 83.27 | **83.56** |
| Cell biology | **78.87** | 70.60 | 67.14 | 74.03 | 76.13 | 77.46 |
| Plant health | 89.61 | 89.58 | 88.33 | 86.25 | 96.02 | **96.33** |
| **Five-branch macro** | **84.80** | **84.77** | **79.35** | **82.11** | **87.79** | **88.04** |

¹ Includes the authorized OpenAI Soil override.

Google and Jev were separated by 0.03 points of macro F1. Google had higher
macro recall (90.58% vs 84.49%) and lower macro precision (80.27% vs 85.60%).
Across all five branches it recovered 151 more gold positives and included
219 more false positives than Jev. Google's strongest relative result was
Cell biology, 8.27 points above Jev. Its lowest precision was on Immunology
(65.58%), where it ranked last on F1. Each decision model has one selected
run per branch, so the comparisons do not quantify run-to-run variation.

### Gemini Decision 1 run details

The four new branches used 4,666 model choices and 250 successful requests
over 270 HTTP attempts. They consumed 4,572,477 reported input tokens and
zero reported output tokens, an estimated $0.457248. Live BFS took 136.23 s
summed across the four branches. Their full processes took 455.17 s.
The table includes the earlier Plant health run for comparison.

| Branch | Choices | BFS layers | Precision (%) | Recall (%) | Successful requests / HTTP attempts | Input tokens | Est. USD | BFS (s) | Process (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Soil science](results/nalt/soil_science/gemini-decision-1/20261201T112303Z/) | 1,496 | 9 | 91.06 | 88.86 | 81 / 91 | 1,191,783 | $0.119178 | 69.03 | 151.74 |
| [Pest management](results/nalt/pest_management/gemini-decision-1/20261201T112830Z/) | 1,553 | 7 | 82.22 | 96.60 | 80 / 90 | 1,840,962 | $0.184096 | 49.32 | 128.18 |
| [Immunology](results/nalt/immunology/gemini-decision-1/20261201T112703Z/) | 675 | 9 | 65.58 | 92.47 | 37 / 37 | 766,094 | $0.076609 | 8.30 | 87.44 |
| [Cell biology](results/nalt/cell_biology/gemini-decision-1/20261201T112535Z/) | 942 | 11 | 77.31 | 80.48 | 52 / 52 | 773,638 | $0.077364 | 9.58 | 87.82 |
| [Plant health](results/nalt/plant_health/gemini-decision-1/20261201T110937Z/) | 596 | 6 | 85.19 | 94.52 | 33 / 33 | 579,200 | $0.057920 | 6.84 | 106.71 |

Soil science and Pest management each received ten HTTP 429 responses.
All requests eventually succeeded. The 20 rate-limit responses supplied
no token usage, so their cost is unknown. The estimates use the reported
input tokens at Google's standard paid price of $0.10 per million. All
successful responses reported zero output tokens. Google supplied neither
a response model identifier nor a provider request ID. Each attempt retains
the requested model, local ID, sanitized headers, status, timing, and any
retry delay. [Google pricing](https://aistudio.google.com/docs/pricing#gemini-decision)

## NALT API usage and time

| Five-branch model | Successful requests | HTTP attempts | Input tokens | Output tokens | Est. USD | Sum of BFS (s) | Sum of full processes (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Gemini Decision 1 | 283 | 303 | 5,151,677 | 0 | $0.515168 | 143.07 | 561.89 |
| Jev 1.14.0 | 239 | 239 | 4,507,286 | 161,782 | $0.189306 | 28.61 | Unavailable |
| OpenAI Decisions¹ | 248 | 248 | 4,622,100 | 0 | $0.462342 | 47.38 | 398.29 |

BFS time includes concurrent calls and retry waits. Full process time also
includes loading and indexing the graph, replaying comparison models, and
exporting results. Times are summed across separately launched branches. The
Jev Plant health pilot lacks an external process measurement. Its five runner
times total 317.38 s. The retained ordinary-LLM comparisons supply F1 on all
five branches. Comparable five-branch token, cost, and timing totals are
unavailable for those runs. [Per-run accounting](results/nalt/summary/api_usage.csv)

The selected OpenAI Soil run used 71 requests, 1,072,799 input tokens,
$0.107280, and 12.02 s of live BFS (81.07 s overall). Across its five runs,
OpenAI reported 5,282 cache-write tokens and zero cache-read tokens, counted
within input usage. All providers' dollar values use their dated tariffs.
[Accounting summary](results/nalt/summary/summary.json)

## NALT result artifacts

Each selected run retains its prompt and input fingerprints, reached decisions
with probabilities, scored population, metrics, and API accounting. Its plain
`records.jsonl` contains the requests, responses, and BFS layer evidence. The
checks cover reachable frontiers, INCLUDE-only expansion, one visit per node,
agreement with raw answers, six-model scoring for the Google runs, and
reconciliation of reported usage. The ordinary LLM runs are in
`usecase/results/`. [Final run index](results/nalt/summary/runs.json) ·
[Verification](results/nalt/summary/verification.json)

## Wikidata: zero-shot human-authored

All three datasets have one completed Jev 1.14.0 run and one completed OpenAI
Decisions `gpt-6-luna` run from 28 October 2026. Gemini Decision 1 ran on
all three datasets on 1 December 2026. All used the original
`meta-prompting/prompts/manual_dataset<N>.md`. The effective prompt hashes
match the three ordinary LLM runs. Each request contained numbered
`path_simple` evidence. Demonstrations and gold labels stayed out of the
requests, and the same held-out examples were excluded from scoring.

The three decision models use the original Wikidata BFS. Seeds start included,
INCLUDE expands a node, and EXCLUDE closes that path. The graph traversal
handles unlabelled bridges. Each request contains up to 20 independent
choices, with five parallel seed workers and a ten-iteration limit. The
human prompt, candidate paths, selectors, and option descriptions match
across adapters. The provider's selected option determines expansion.

| Dataset | Seeds | Full-common instances | Aligned instances | Full-common positives |
| --- | ---: | ---: | ---: | ---: |
| 1 | 451 | 5,050 | 4,400 | 1,734 |
| 2 | 104 | 935 | 868 | 579 |
| 3 | 27 | 2,014 | 1,384 | 866 |

### Extraction quality

Full-common pooled F1 percentages use identical scoring identities within
each dataset. Macro F1 weights the three datasets equally.

| Model, zero-shot human-authored | Dataset 1 | Dataset 2 | Dataset 3 | Macro |
| --- | ---: | ---: | ---: | ---: |
| Gemini Decision 1, live BFS | 67.12 | 86.37 | 72.17 | 75.22 |
| OpenAI Decisions gpt-6-luna, live BFS | 73.45 | 90.02 | 66.67 | 76.71 |
| Jev 1.14.0, retained live BFS | 64.02 | 89.86 | 73.30 | 75.73 |
| Gemini 3.5 Flash, retained | 79.43 | 92.13 | 84.62 | 85.39 |
| DeepSeek-V4-Pro, retained | 60.58 | 89.48 | 81.78 | 77.28 |
| GPT-5.4 mini, retained | 70.12 | 85.63 | 75.85 | 77.20 |

OpenAI exceeds Jev by 9.43 percentage points on Dataset 1 and 0.15 on Dataset 2,
but trails by 6.63 on Dataset 3. Its macro advantage is 0.98 points. Gemini 3.5 Flash
has the highest F1 on every dataset. OpenAI exceeds retained GPT and DeepSeek
on Datasets 1 and 2, but trails all three ordinary LLMs on Dataset 3.

The aligned weighted F1 is the mean across the original five test folds,
weighted by scored instance counts; SD is the corresponding population
standard deviation. It is not repeated-run uncertainty. All entries below
are percentages; full confusion matrices and fold results are in each run's
`metrics.json` and `comparison.csv`.

| Dataset / model | Full precision | Full recall | Full accuracy | Aligned pooled F1 | Aligned weighted F1 +/- SD |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 / Jev | 91.43 | 49.25 | 80.99 | 64.94 | 65.00 +/- 2.87 |
| 1 / OpenAI | 72.97 | 73.93 | 81.64 | 74.23 | 74.11 +/- 1.38 |
| 1 / Gemini Decision 1 | 89.85 | 53.58 | 81.98 | 67.65 | 67.67 +/- 1.70 |
| 2 / Jev | 95.35 | 84.97 | 88.13 | 90.16 | 89.88 +/- 1.50 |
| 2 / OpenAI | 91.30 | 88.77 | 87.81 | 90.28 | 90.06 +/- 1.70 |
| 2 / Gemini Decision 1 | 91.83 | 81.52 | 84.06 | 86.64 | 86.47 +/- 1.69 |
| 3 / Jev | 72.15 | 74.48 | 76.66 | 67.57 | 67.27 +/- 8.42 |
| 3 / OpenAI | 72.88 | 61.43 | 73.58 | 65.26 | 65.28 +/- 3.75 |
| 3 / Gemini Decision 1 | 83.36 | 63.63 | 78.90 | 68.08 | 67.38 +/- 11.50 |

On Dataset 1, OpenAI recovers 1,282 true positives versus Jev's 854, while false
positives rise from 80 to 475. Recall improves from 49.25% to 73.93%, but
precision falls from 91.43% to 72.97%. Jev and OpenAI are nearly tied on
Dataset 2, again with higher OpenAI recall and lower precision. On Dataset 3, OpenAI has
532 true positives, 198 false positives, 334 false negatives, and 950 true
negatives. Its recall falls to 61.43% versus Jev's 74.48%.

On Dataset 1, Gemini Decision 1 recovered 929 of 1,734 positives with 105
false positives. Its 53.58% recall limited F1 to 67.12%. On Dataset 2 it
recovered 472 of 579 positives with 42 false positives. On Dataset 3 Google
recovered 551 of 866 positives with 110 false positives, gaining 19 true
positives and avoiding 88 false positives compared with OpenAI. Google finished
between Jev and OpenAI on Datasets 1 and 3. Its three-dataset macro F1 was
75.22%, compared with 75.73% for Jev and 76.71% for OpenAI.

These single runs do not establish statistical superiority or repeated-run
variability. Gemini 3.5 Flash and GPT-5.4 mini classified candidates through Batch before applying
BFS gating; DeepSeek used online BFS. Online traversal can also produce
different paths from static retained candidate evidence. Prompt and scoring
populations match, but request grouping and execution differ, so historical
LLM runs are not matched latency or API-call comparisons.

### Traversal and probabilities

Unreached scored candidates receive EXCLUDE for evaluation, with missing
model probabilities. Actual decisions also cover reached, unscored traversal
candidates, including held-out demonstration candidates; their gold labels
do not control expansion. Bridge counts are visits summed across seeds,
not globally unique entities.

| Dataset / model | Actual decisions | Visited scored | Unreached scored | Unreached positives | Bridge visits | Max decision layers |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 / Jev | 3,676 | 3,652 | 1,398 | 208 | 0 | 4 |
| 1 / OpenAI | 4,867 | 4,836 | 214 | 57 | 0 | 4 |
| 1 / Gemini Decision 1 | 4,350 | 4,320 | 730 | 130 | 0 | 4 |
| 2 / Jev | 911 | 893 | 42 | 8 | 0 | 3 |
| 2 / OpenAI | 933 | 915 | 20 | 2 | 0 | 3 |
| 2 / Gemini Decision 1 | 863 | 848 | 87 | 22 | 0 | 3 |
| 3 / Jev | 1,756 | 1,698 | 316 | 128 | 524 | 5 |
| 3 / OpenAI | 1,650 | 1,592 | 422 | 150 | 551 | 5 |
| 3 / Gemini Decision 1 | 1,618 | 1,561 | 453 | 137 | 540 | 5 |

All traversals exhausted their frontiers before the iteration limit. Offline
replay of saved API answers through the original BFS reproduces frontiers,
final predictions, and scores. OpenAI leaves fewer positives unreached on
Datasets 1 and 2, but more on Dataset 3; these are extraction losses from
gating, distinct from direct model EXCLUDE answers.

Google explicitly excluded 675, 85, and 178 gold positives on Datasets 1, 2,
and 3. The BFS never reached another 130, 22, and 137 positives after it
pruned upstream paths. Offline replay of Google's saved answers reproduced all 1,225 logical
requests, 6,831 model choices, and 7,999 scored predictions across 582 seed
traversals. It also reproduced Dataset 3's 540 unlabelled bridge visits.
All 1,270 unreached scored rows have empty probabilities.

Probability diagnostics use only visited, scored model decisions. The
models visit different populations, so these values are conditional
diagnostics rather than a controlled calibration ranking.

| Dataset / model | Scored probabilities | Brier score | Log loss |
| --- | ---: | ---: | ---: |
| 1 / Jev | 3,652 | 0.14048 | 0.43763 |
| 1 / OpenAI | 4,836 | 0.12756 | 0.43019 |
| 1 / Gemini Decision 1 | 4,320 | 0.12013 | 0.37765 |
| 2 / Jev | 893 | 0.08657 | 0.27985 |
| 2 / OpenAI | 915 | 0.08308 | 0.26630 |
| 2 / Gemini Decision 1 | 848 | 0.11281 | 0.37022 |
| 3 / Jev | 1,698 | 0.12878 | 0.39947 |
| 3 / OpenAI | 1,592 | 0.16332 | 0.56499 |
| 3 / Gemini Decision 1 | 1,561 | 0.12958 | 0.40933 |

### API usage and timing

All 1,225 logical Google requests eventually succeeded in 1,305 HTTP attempts.
Dataset 1 had 920 successful requests and 60 rate-limit responses. Dataset 2
had 184 first-attempt successes. Dataset 3 had 121 successful requests and
20 rate-limit responses. Google identified its Tier 1 quota of one million
input tokens per minute in the HTTP 429 responses. All six Jev and OpenAI
runs succeeded on the first attempt. Total rows
sum the three dataset runs for each model.

| Dataset / model | HTTP attempts | Input tokens | Output tokens | BFS wall seconds | Active process seconds | Estimated USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 / Jev | 870 | 5,549,929 | 135,640 | 58.088 | 88.630 | $0.233097018 |
| 1 / OpenAI | 962 | 6,984,336 | 0 | 79.918 | 111.494 | $0.698524500 |
| 1 / Gemini Decision 1 | 980 | 6,209,056 | 0 | 393.561 | 407.606 | $0.620905600 |
| 2 / Jev | 182 | 922,396 | 33,486 | 12.443 | 21.646 | $0.038740632 |
| 2 / OpenAI | 188 | 907,739 | 0 | 15.523 | 24.097 | $0.090773900 |
| 2 / Gemini Decision 1 | 184 | 829,553 | 0 | 16.291 | 19.825 | $0.082955300 |
| 3 / Jev | 131 | 2,622,742 | 64,391 | 11.544 | 18.823 | $0.110155164 |
| 3 / OpenAI | 123 | 2,377,361 | 0 | 14.691 | 22.070 | $0.239764125 |
| 3 / Gemini Decision 1 | 141 | 2,316,816 | 0 | 92.027 | 101.567 | $0.231681600 |
| All three / Jev | 1,183 | 9,095,067 | 233,517 | 82.075 | 129.098 | $0.381992814 |
| All three / OpenAI | 1,273 | 10,269,436 | 0 | 110.132 | 157.662 | $1.029062525 |
| All three / Gemini Decision 1 | 1,305 | 9,355,425 | 0 | 501.879 | 528.998 | $0.935542500 |

Jev consumed 9,328,584 total tokens; OpenAI consumed
10,269,436, with the API reporting zero output tokens.
OpenAI reported no cache reads and 84,757 cache-write tokens:
3,636 on Dataset 1, zero on Dataset 2, and 81,121 on Dataset 3. These writes
are subsets of input usage, not additional tokens. Default implicit caching
was used; no read savings were observed.

The Google estimate uses the standard paid price of $0.10 per million input
tokens, checked on 1 December 2026. Successful requests reported 9,355,425
input tokens and zero output tokens. The 80 HTTP 429 responses omitted
usage, so their cost is unknown. The trace retains local attempt IDs,
statuses, timings, and sanitized response headers. Google supplied no provider
request or response IDs. [Google pricing](https://aistudio.google.com/docs/pricing#gemini-decision)

The October estimates use the recorded tariffs checked on 28 October 2026.
[Jev](https://docs.typesafe.ai/models) charges $0.042 per million input
tokens, with free output. [OpenAI Decisions](https://developers.openai.com/api/docs/guides/decisions)
has free output; the [recorded OpenAI rates](https://developers.openai.com/api/docs/pricing)
are $0.10/M uncached input, $0.01/M cache reads, and $0.125/M 30-minute cache
writes. Cache writes replace the uncached rate for those input tokens.
OpenAI cost 2.69 times as much as Jev across these
three runs. Its summed BFS wall time was 1.34 times Jev's;
the models made different decisions and reached different populations.

BFS wall time includes traversal, concurrent requests, and in-process retry
waits. Active process time also includes interpreter startup, preparation,
and export. Dataset 1 had one batch and Dataset 3 had five batches still
unanswered after three HTTP 429 attempts. Their continuations reused every
successful response. Dataset 1 needed one further live request for nine
choices. Dataset 3 needed 21 for 319 choices, including newly reached
candidates. Both used the same prompts, paths, and gating rules throughout.

The two resumed runs are each stored in one run directory. Active process
times sum the initial run, continuation, and offline export. Calendar times
from first launch through final export, including pauses between processes,
were 665.18 s on Dataset 1 and 222.39 s on Dataset 3. Their startup-excluded
runner totals are unavailable because the continuations measured the full
process and live BFS. Per-request latencies below are seconds.

| Dataset / model | Runner wall seconds | Median request latency | 95th-percentile latency |
| --- | ---: | ---: | ---: |
| 1 / Jev | 85.951 | 0.312 | 0.410 |
| 1 / OpenAI | 108.717 | 0.389 | 0.629 |
| 1 / Gemini Decision 1 | Unavailable | 0.390 | 0.632 |
| 2 / Jev | 19.012 | 0.308 | 0.389 |
| 2 / OpenAI | 21.463 | 0.345 | 0.624 |
| 2 / Gemini Decision 1 | 16.660 | 0.394 | 0.588 |
| 3 / Jev | 15.935 | 0.393 | 0.453 |
| 3 / OpenAI | 18.947 | 0.429 | 0.725 |
| 3 / Gemini Decision 1 | Unavailable | 0.567 | 0.701 |

Summed request latencies overlap across workers and are not wall times.
Per-call transport timing, preparation/export times, start/end timestamps,
and the launch commands remain in the run artifacts.

### Retained artifacts

Exactly one completed run is retained per dataset, model, and prompt setting.

| Dataset / model | Final run | Metrics and comparison | API accounting |
| --- | ---: | ---: | ---: |
| 1 / Jev | [20261028T164131Z](results/wikidata/dataset1/jev-1.14.0/zero_shot_manual/20261028T164131Z/) | [Metrics](results/wikidata/dataset1/jev-1.14.0/zero_shot_manual/20261028T164131Z/metrics.json), [comparison](results/wikidata/dataset1/jev-1.14.0/zero_shot_manual/20261028T164131Z/comparison.csv) | [Usage](results/wikidata/dataset1/jev-1.14.0/zero_shot_manual/20261028T164131Z/usage.json), [calls](results/wikidata/dataset1/jev-1.14.0/zero_shot_manual/20261028T164131Z/api_calls.csv), [execution](results/wikidata/dataset1/jev-1.14.0/zero_shot_manual/20261028T164131Z/execution.json) |
| 1 / OpenAI | [20261028T172355Z](results/wikidata/dataset1/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172355Z/) | [Metrics](results/wikidata/dataset1/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172355Z/metrics.json), [comparison](results/wikidata/dataset1/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172355Z/comparison.csv) | [Usage](results/wikidata/dataset1/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172355Z/usage.json), [calls](results/wikidata/dataset1/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172355Z/api_calls.csv), [execution](results/wikidata/dataset1/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172355Z/execution.json) |
| 1 / Gemini Decision 1 | [20261201T115724Z](results/wikidata/dataset1/gemini-decision-1/zero_shot_manual/20261201T115724Z/) | [Metrics](results/wikidata/dataset1/gemini-decision-1/zero_shot_manual/20261201T115724Z/metrics.json), [comparison](results/wikidata/dataset1/gemini-decision-1/zero_shot_manual/20261201T115724Z/comparison.csv) | [Usage](results/wikidata/dataset1/gemini-decision-1/zero_shot_manual/20261201T115724Z/usage.json), [calls](results/wikidata/dataset1/gemini-decision-1/zero_shot_manual/20261201T115724Z/api_calls.csv), [execution](results/wikidata/dataset1/gemini-decision-1/zero_shot_manual/20261201T115724Z/execution.json) |
| 2 / Jev | [20261028T163014Z](results/wikidata/dataset2/jev-1.14.0/zero_shot_manual/20261028T163014Z/) | [Metrics](results/wikidata/dataset2/jev-1.14.0/zero_shot_manual/20261028T163014Z/metrics.json), [comparison](results/wikidata/dataset2/jev-1.14.0/zero_shot_manual/20261028T163014Z/comparison.csv) | [Usage](results/wikidata/dataset2/jev-1.14.0/zero_shot_manual/20261028T163014Z/usage.json), [calls](results/wikidata/dataset2/jev-1.14.0/zero_shot_manual/20261028T163014Z/api_calls.csv), [execution](results/wikidata/dataset2/jev-1.14.0/zero_shot_manual/20261028T163014Z/execution.json) |
| 2 / OpenAI | [20261028T172330Z](results/wikidata/dataset2/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172330Z/) | [Metrics](results/wikidata/dataset2/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172330Z/metrics.json), [comparison](results/wikidata/dataset2/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172330Z/comparison.csv) | [Usage](results/wikidata/dataset2/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172330Z/usage.json), [calls](results/wikidata/dataset2/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172330Z/api_calls.csv), [execution](results/wikidata/dataset2/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172330Z/execution.json) |
| 2 / Gemini Decision 1 | [20261201T114134Z](results/wikidata/dataset2/gemini-decision-1/zero_shot_manual/20261201T114134Z/) | [Metrics](results/wikidata/dataset2/gemini-decision-1/zero_shot_manual/20261201T114134Z/metrics.json), [comparison](results/wikidata/dataset2/gemini-decision-1/zero_shot_manual/20261201T114134Z/comparison.csv) | [Usage](results/wikidata/dataset2/gemini-decision-1/zero_shot_manual/20261201T114134Z/usage.json), [calls](results/wikidata/dataset2/gemini-decision-1/zero_shot_manual/20261201T114134Z/api_calls.csv), [execution](results/wikidata/dataset2/gemini-decision-1/zero_shot_manual/20261201T114134Z/execution.json) |
| 3 / Jev | [20261028T164259Z](results/wikidata/dataset3/jev-1.14.0/zero_shot_manual/20261028T164259Z/) | [Metrics](results/wikidata/dataset3/jev-1.14.0/zero_shot_manual/20261028T164259Z/metrics.json), [comparison](results/wikidata/dataset3/jev-1.14.0/zero_shot_manual/20261028T164259Z/comparison.csv) | [Usage](results/wikidata/dataset3/jev-1.14.0/zero_shot_manual/20261028T164259Z/usage.json), [calls](results/wikidata/dataset3/jev-1.14.0/zero_shot_manual/20261028T164259Z/api_calls.csv), [execution](results/wikidata/dataset3/jev-1.14.0/zero_shot_manual/20261028T164259Z/execution.json) |
| 3 / OpenAI | [20261028T172546Z](results/wikidata/dataset3/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172546Z/) | [Metrics](results/wikidata/dataset3/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172546Z/metrics.json), [comparison](results/wikidata/dataset3/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172546Z/comparison.csv) | [Usage](results/wikidata/dataset3/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172546Z/usage.json), [calls](results/wikidata/dataset3/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172546Z/api_calls.csv), [execution](results/wikidata/dataset3/openai-decisions-gpt-6-luna/zero_shot_manual/20261028T172546Z/execution.json) |
| 3 / Gemini Decision 1 | [20261201T120637Z](results/wikidata/dataset3/gemini-decision-1/zero_shot_manual/20261201T120637Z/) | [Metrics](results/wikidata/dataset3/gemini-decision-1/zero_shot_manual/20261201T120637Z/metrics.json), [comparison](results/wikidata/dataset3/gemini-decision-1/zero_shot_manual/20261201T120637Z/comparison.csv) | [Usage](results/wikidata/dataset3/gemini-decision-1/zero_shot_manual/20261201T120637Z/usage.json), [calls](results/wikidata/dataset3/gemini-decision-1/zero_shot_manual/20261201T120637Z/api_calls.csv), [execution](results/wikidata/dataset3/gemini-decision-1/zero_shot_manual/20261201T120637Z/execution.json) |

Each run also retains `decisions.csv` with actual decisions and probabilities,
`bfs_gated_predictions.csv` for the complete scoring population, the prompt
and source/code hashes. Each `records.jsonl` preserves request payloads,
complete response objects, sanitized HTTP metadata and request IDs, and
per-seed layer and traversal records. Existing
Jev and LLM artifacts were preserved. Preparation and verification utilities
remain in ignored `tmp/`; there are no per-run Markdown reports or source snapshots.

## Wikidata: few-shot human-authored

Jev and OpenAI Decisions ran live on 28 October 2026. Gemini Decision 1 ran
live on 1 December 2026. Each model used the human-authored system prompt
followed by the original demonstration pack, in order, as formatted by
`format_examples_for_extraction`. Google's three effective prompts match the
Jev and OpenAI prompt files byte for byte and the SHA-256 hashes recorded by
all three ordinary LLMs. The table gives both the number of examples shown to
the models and the number of decision instances held out of scoring.

| Dataset | Demonstrations | INCLUDE examples | EXCLUDE examples | Held-out instances |
| --- | ---: | ---: | ---: | ---: |
| 1 | 18 | 12 | 6 | 32 |
| 2 | 18 | 12 | 6 | 18 |
| 3 | 21 | 12 | 9 | 21 |

The graphs, seeds, scoring populations, aligned folds, and ten-iteration limit
match the zero-shot study. Five seed workers ran the original Wikidata BFS with
up to 20 candidates per request. Each reached candidate received its original
seed-to-candidate path. An INCLUDE expanded that candidate and an EXCLUDE
pruned that path. The traversal also followed its usual unlabelled bridges.
Held-out example labels never overrode a model answer.

### Few-shot extraction quality

The table gives pooled F1 on each full-common scoring population, in percent.
Macro F1 weights the three datasets equally.

| Model | Dataset 1 | Dataset 2 | Dataset 3 | Macro |
| --- | ---: | ---: | ---: | ---: |
| Gemini Decision 1, live BFS | 70.36 | 87.83 | 59.22 | 72.47 |
| Jev 1.14.0, live BFS | 64.50 | 90.91 | 82.96 | 79.46 |
| OpenAI Decisions gpt-6-luna, live BFS | 74.27 | 88.46 | 68.06 | 76.93 |
| Gemini 3.5 Flash, retained | 80.18 | 93.73 | 89.16 | 87.69 |
| GPT-5.4 mini, retained | 73.25 | 86.87 | 74.86 | 78.32 |
| DeepSeek-V4-Pro, retained | 63.49 | 92.05 | 84.37 | 79.97 |

Gemini Decision 1 scored between Jev and OpenAI Decisions on Dataset 1 and
below both on Datasets 2 and 3. Its macro F1 was 72.47%, compared with 79.46%
for Jev and 76.93% for OpenAI Decisions. Gemini 3.5 Flash had the highest F1
on each dataset and averaged 87.69%.

The additional metrics use the same populations as the zero-shot tables.
Aligned weighted F1 uses the number of test instances in each fold. Its SD
measures variation across the five folds. Each run retains the confusion
matrices and individual fold scores.

| Dataset / model | Full precision | Full recall | Full accuracy | Aligned pooled F1 | Aligned weighted F1 +/- SD |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 / Jev | 91.24 | 49.88 | 81.15 | 65.25 | 65.19 +/- 2.89 |
| 1 / OpenAI | 75.33 | 73.24 | 82.57 | 74.55 | 74.40 +/- 1.84 |
| 1 / Gemini Decision 1 | 88.18 | 58.54 | 83.07 | 70.30 | 70.29 +/- 1.68 |
| 2 / Jev | 94.92 | 87.22 | 89.20 | 91.11 | 90.84 +/- 1.61 |
| 2 / OpenAI | 94.15 | 83.42 | 86.52 | 88.70 | 88.51 +/- 2.82 |
| 2 / Gemini Decision 1 | 93.39 | 82.90 | 85.78 | 87.90 | 87.74 +/- 1.50 |
| 3 / Jev | 83.59 | 82.33 | 85.45 | 79.89 | 79.76 +/- 2.10 |
| 3 / OpenAI | 78.14 | 60.28 | 75.67 | 64.64 | 64.74 +/- 3.89 |
| 3 / Gemini Decision 1 | 91.55 | 43.76 | 74.08 | 55.19 | 55.46 +/- 13.41 |

The change column compares full-common F1 with each model's zero-shot run, in percentage points.

| Dataset / model | Zero-shot F1 | Few-shot F1 | Change |
| --- | ---: | ---: | ---: |
| 1 / Jev | 64.02 | 64.50 | +0.49 |
| 1 / OpenAI | 73.45 | 74.27 | +0.82 |
| 1 / Gemini Decision 1 | 67.12 | 70.36 | +3.24 |
| 2 / Jev | 89.86 | 90.91 | +1.05 |
| 2 / OpenAI | 90.02 | 88.46 | -1.56 |
| 2 / Gemini Decision 1 | 86.37 | 87.83 | +1.46 |
| 3 / Jev | 73.30 | 82.96 | +9.66 |
| 3 / OpenAI | 66.67 | 68.06 | +1.39 |
| 3 / Gemini Decision 1 | 72.17 | 59.22 | -12.95 |

The demonstrations raised Gemini Decision 1's F1 on Datasets 1 and 2, but
its Dataset 3 loss brought macro F1 down from 75.22% to 72.47%. On Dataset 1
it recovered 86 more gold positives while adding 31 false positives. On
Dataset 2 it recovered eight more gold positives and produced eight fewer
false positives.

On Dataset 3 its precision rose from 83.36% to 91.55% while recall fell
from 63.63% to 43.76%. Of the 551 positives found zero-shot, the few-shot
traversal never reached 110 and explicitly excluded another 97. It recovered
35 positives that zero-shot had missed, leaving 379 true positives overall.
False positives fell from 110 to 35.

Jev's largest gain was also on Dataset 3, where true positives rose from 645
to 713 and false positives fell from 249 to 140. OpenAI returned fewer true
and false positives on all three datasets. Its Dataset 3 pooled F1 rose on
the full population but fell from 65.26% to 64.64% on the aligned subset.

Each comparison uses one run per setting. Gemini 3.5 Flash and GPT-5.4 mini
used Batch inference followed by gating. DeepSeek used online BFS. These
execution differences affect request-count and timing comparisons.

### Few-shot traversal and probabilities

Every seed frontier emptied before the iteration limit. Offline replay reproduced
every frontier and prediction from the saved model answers. Unreached scored
candidates receive EXCLUDE for evaluation and have empty probability fields.
Actual decisions include reached unscored candidates. Bridge visits are summed
across seeds.

| Dataset / model | Actual decisions | Visited scored | Unreached scored | Unreached positives | Bridge visits | Max layers |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 / Jev | 3,699 | 3,673 | 1,377 | 202 | 0 | 4 |
| 1 / OpenAI | 4,723 | 4,693 | 357 | 73 | 0 | 4 |
| 1 / Gemini Decision 1 | 4,335 | 4,304 | 746 | 136 | 0 | 4 |
| 2 / Jev | 913 | 895 | 40 | 7 | 0 | 3 |
| 2 / OpenAI | 932 | 914 | 21 | 5 | 0 | 3 |
| 2 / Gemini Decision 1 | 850 | 838 | 97 | 14 | 0 | 3 |
| 3 / Jev | 1,663 | 1,643 | 371 | 50 | 491 | 5 |
| 3 / OpenAI | 1,534 | 1,476 | 538 | 149 | 494 | 5 |
| 3 / Gemini Decision 1 | 1,196 | 1,188 | 826 | 262 | 411 | 5 |

Brier score and log loss use only the reached scored candidates. Each model's
earlier decisions determine which descendants enter its probability metrics.

| Dataset / model | Brier score | Log loss |
| --- | ---: | ---: |
| 1 / Jev | 0.13838 | 0.41861 |
| 1 / OpenAI | 0.12408 | 0.40070 |
| 1 / Gemini Decision 1 | 0.11859 | 0.37912 |
| 2 / Jev | 0.08063 | 0.26374 |
| 2 / OpenAI | 0.09890 | 0.32300 |
| 2 / Gemini Decision 1 | 0.11803 | 0.38694 |
| 3 / Jev | 0.10676 | 0.34491 |
| 3 / OpenAI | 0.15559 | 0.51909 |
| 3 / Gemini Decision 1 | 0.14598 | 0.44456 |

### Few-shot API accounting

Gemini Decision 1 completed 1,195 logical requests in 1,260 HTTP attempts.
The retries followed 63 HTTP 429 responses and 2 transport timeouts (curl exit code 28). The Wikidata runner
waited at least 61 seconds before retrying HTTP 429 and honoured longer provider
delays. OpenAI retried one HTTP 503 on Dataset 1. All requests ultimately
returned a model decision.

All successful responses reported usage. Google's 65 attempts with missing usage
and OpenAI's failed request carry unknown token counts and costs. The table
includes those attempts in the HTTP totals. Cost estimates use reported usage.
Total wall times sum the three separate dataset executions.

| Dataset / model | HTTP attempts | Reported input tokens | Reported output tokens | BFS wall seconds | Process wall seconds | Estimated known USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 / Jev | 874 | 8,661,900 | 136,481 | 61.633 | 92.250 | $0.363799800 |
| 1 / OpenAI | 946 | 10,415,437 | 0 | 97.851 | 131.126 | $1.041216460 |
| 1 / Gemini Decision 1 | 959 | 9,478,333 | 0 | 592.024 | 595.676 | $0.947833300 |
| 2 / Jev | 183 | 1,607,535 | 33,561 | 12.956 | 23.501 | $0.067516470 |
| 2 / OpenAI | 187 | 1,554,482 | 0 | 19.844 | 29.113 | $0.155448200 |
| 2 / Gemini Decision 1 | 188 | 1,397,812 | 0 | 79.169 | 81.984 | $0.139781200 |
| 3 / Jev | 126 | 5,246,023 | 60,986 | 14.513 | 23.140 | $0.220332966 |
| 3 / OpenAI | 117 | 4,599,308 | 0 | 16.103 | 23.842 | $0.457687100 |
| 3 / Gemini Decision 1 | 113 | 3,520,620 | 0 | 261.756 | 266.157 | $0.352062000 |
| All three / Jev | 1,183 | 15,515,458 | 231,028 | 89.101 | 138.891 | $0.651649236 |
| All three / OpenAI | 1,250 | 16,569,227 | 0 | 133.799 | 184.080 | $1.654351760 |
| All three / Gemini Decision 1 | 1,260 | 14,396,765 | 0 | 932.948 | 943.817 | $1.439676500 |

Google reported 14,396,765 input and 0 output tokens, for an estimated
$1.4397 across the three few-shot runs at $0.10 per million input tokens.
This was 53.9% above its zero-shot estimate of $0.9355 for 9,355,425
reported input tokens. Total process time rose from 529.0 to 943.8 seconds. [Google pricing](https://aistudio.google.com/docs/pricing#gemini-decision)

Jev consumed 15,746,486 reported tokens. OpenAI reported 16,569,227 input
tokens, including 38,836 cache-read and 36,972 cache-write tokens. Their tariffs
were checked on 28 October 2026. Across the same three datasets, Jev's estimate
rose from $0.3820 zero-shot to $0.6516 few-shot, and OpenAI's from $1.0291
to $1.6544. [Jev pricing](https://docs.typesafe.ai/models) and [OpenAI pricing](https://developers.openai.com/api/docs/pricing)

Process wall time includes interpreter startup, preparation, BFS, and exports.
Runner wall time begins after startup. BFS time includes retry waits. The
latencies below measure successful individual requests, in seconds.

| Dataset / model | Runner wall seconds | Median request latency | 95th-percentile latency |
| --- | ---: | ---: | ---: |
| 1 / Jev | 89.359 | 0.322 | 0.461 |
| 1 / OpenAI | 127.512 | 0.451 | 0.855 |
| 1 / Gemini Decision 1 | 592.914 | 0.455 | 0.765 |
| 2 / Jev | 19.278 | 0.318 | 0.426 |
| 2 / OpenAI | 26.214 | 0.450 | 0.867 |
| 2 / Gemini Decision 1 | 79.522 | 0.440 | 0.665 |
| 3 / Jev | 19.855 | 0.507 | 0.605 |
| 3 / OpenAI | 20.784 | 0.545 | 0.865 |
| 3 / Gemini Decision 1 | 262.276 | 0.704 | 0.944 |

### Few-shot retained artifacts

Each link points to the selected run for that dataset, decision model, and prompt setting.

| Dataset / model | Final run | Metrics and comparison | API accounting |
| --- | ---: | ---: | ---: |
| 1 / Jev | [20261028T174325Z](results/wikidata/dataset1/jev-1.14.0/few_shot_manual/20261028T174325Z/) | [Metrics](results/wikidata/dataset1/jev-1.14.0/few_shot_manual/20261028T174325Z/metrics.json), [comparison](results/wikidata/dataset1/jev-1.14.0/few_shot_manual/20261028T174325Z/comparison.csv) | [Usage](results/wikidata/dataset1/jev-1.14.0/few_shot_manual/20261028T174325Z/usage.json), [calls](results/wikidata/dataset1/jev-1.14.0/few_shot_manual/20261028T174325Z/api_calls.csv), [execution](results/wikidata/dataset1/jev-1.14.0/few_shot_manual/20261028T174325Z/execution.json) |
| 1 / OpenAI | [20261028T174457Z](results/wikidata/dataset1/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174457Z/) | [Metrics](results/wikidata/dataset1/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174457Z/metrics.json), [comparison](results/wikidata/dataset1/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174457Z/comparison.csv) | [Usage](results/wikidata/dataset1/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174457Z/usage.json), [calls](results/wikidata/dataset1/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174457Z/api_calls.csv), [execution](results/wikidata/dataset1/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174457Z/execution.json) |
| 1 / Gemini Decision 1 | [20261201T123935Z](results/wikidata/dataset1/gemini-decision-1/few_shot_manual/20261201T123935Z/) | [Metrics](results/wikidata/dataset1/gemini-decision-1/few_shot_manual/20261201T123935Z/metrics.json), [comparison](results/wikidata/dataset1/gemini-decision-1/few_shot_manual/20261201T123935Z/comparison.csv) | [Usage](results/wikidata/dataset1/gemini-decision-1/few_shot_manual/20261201T123935Z/usage.json), [calls](results/wikidata/dataset1/gemini-decision-1/few_shot_manual/20261201T123935Z/api_calls.csv), [execution](results/wikidata/dataset1/gemini-decision-1/few_shot_manual/20261201T123935Z/execution.json) |
| 2 / Jev | [20261028T174232Z](results/wikidata/dataset2/jev-1.14.0/few_shot_manual/20261028T174232Z/) | [Metrics](results/wikidata/dataset2/jev-1.14.0/few_shot_manual/20261028T174232Z/metrics.json), [comparison](results/wikidata/dataset2/jev-1.14.0/few_shot_manual/20261028T174232Z/comparison.csv) | [Usage](results/wikidata/dataset2/jev-1.14.0/few_shot_manual/20261028T174232Z/usage.json), [calls](results/wikidata/dataset2/jev-1.14.0/few_shot_manual/20261028T174232Z/api_calls.csv), [execution](results/wikidata/dataset2/jev-1.14.0/few_shot_manual/20261028T174232Z/execution.json) |
| 2 / OpenAI | [20261028T174255Z](results/wikidata/dataset2/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174255Z/) | [Metrics](results/wikidata/dataset2/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174255Z/metrics.json), [comparison](results/wikidata/dataset2/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174255Z/comparison.csv) | [Usage](results/wikidata/dataset2/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174255Z/usage.json), [calls](results/wikidata/dataset2/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174255Z/api_calls.csv), [execution](results/wikidata/dataset2/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174255Z/execution.json) |
| 2 / Gemini Decision 1 | [20261201T123813Z](results/wikidata/dataset2/gemini-decision-1/few_shot_manual/20261201T123813Z/) | [Metrics](results/wikidata/dataset2/gemini-decision-1/few_shot_manual/20261201T123813Z/metrics.json), [comparison](results/wikidata/dataset2/gemini-decision-1/few_shot_manual/20261201T123813Z/comparison.csv) | [Usage](results/wikidata/dataset2/gemini-decision-1/few_shot_manual/20261201T123813Z/usage.json), [calls](results/wikidata/dataset2/gemini-decision-1/few_shot_manual/20261201T123813Z/api_calls.csv), [execution](results/wikidata/dataset2/gemini-decision-1/few_shot_manual/20261201T123813Z/execution.json) |
| 3 / Jev | [20261028T174708Z](results/wikidata/dataset3/jev-1.14.0/few_shot_manual/20261028T174708Z/) | [Metrics](results/wikidata/dataset3/jev-1.14.0/few_shot_manual/20261028T174708Z/metrics.json), [comparison](results/wikidata/dataset3/jev-1.14.0/few_shot_manual/20261028T174708Z/comparison.csv) | [Usage](results/wikidata/dataset3/jev-1.14.0/few_shot_manual/20261028T174708Z/usage.json), [calls](results/wikidata/dataset3/jev-1.14.0/few_shot_manual/20261028T174708Z/api_calls.csv), [execution](results/wikidata/dataset3/jev-1.14.0/few_shot_manual/20261028T174708Z/execution.json) |
| 3 / OpenAI | [20261028T174731Z](results/wikidata/dataset3/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174731Z/) | [Metrics](results/wikidata/dataset3/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174731Z/metrics.json), [comparison](results/wikidata/dataset3/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174731Z/comparison.csv) | [Usage](results/wikidata/dataset3/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174731Z/usage.json), [calls](results/wikidata/dataset3/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174731Z/api_calls.csv), [execution](results/wikidata/dataset3/openai-decisions-gpt-6-luna/few_shot_manual/20261028T174731Z/execution.json) |
| 3 / Gemini Decision 1 | [20261201T124931Z](results/wikidata/dataset3/gemini-decision-1/few_shot_manual/20261201T124931Z/) | [Metrics](results/wikidata/dataset3/gemini-decision-1/few_shot_manual/20261201T124931Z/metrics.json), [comparison](results/wikidata/dataset3/gemini-decision-1/few_shot_manual/20261201T124931Z/comparison.csv) | [Usage](results/wikidata/dataset3/gemini-decision-1/few_shot_manual/20261201T124931Z/usage.json), [calls](results/wikidata/dataset3/gemini-decision-1/few_shot_manual/20261201T124931Z/api_calls.csv), [execution](results/wikidata/dataset3/gemini-decision-1/few_shot_manual/20261201T124931Z/execution.json) |

Each run retains the original manual prompt, exact effective prompt, ordered
examples, source and code hashes, decisions, both probabilities, usage, and
timing. Google left the response model and provider-issued request and response
IDs blank. Its trace records the requested model, local attempt IDs, sanitized
headers, complete payloads, and per-seed layers. Each run's `records.jsonl`
also holds the execution log and the offline replay audit.
