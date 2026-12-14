# results/: figures, tables and the scripts that draw them

Every number here is read from the Hub repos or from `../data/`. The one exception is `1p7b-pilot/predicted/`,
which holds hand-set expectations.

```
results/
├── plotkit.py              shared plot style (pk.use("doc") for doc figures: serif, all blues); Kaggle notebooks embed a copy
├── scripts/                draw everything below; run from the repo root
├── 1p7b-pilot/             Qwen3-1.7B pilot: stage-1 v2 + TEST post-training (263 pairs)
│   ├── dataset_figures/    what the models were trained on (SDF docs, pairs)
│   ├── figures/            measured model results (stage 1 s1_*, by-stage rates, SDF vs no-SDF)
│   ├── tables/             the numbers behind every figure (.csv + .md)
│   └── predicted/          ILLUSTRATIVE expectations for full / 8B runs, not results
├── qwen3-1.7b/evals/       the 1.7B pilot's probes in the 4B / 8B eval figures (thinking off only)
├── qwen3-4b/evals/         Qwen3-4B evals, 9 checkpoints: probes (thinking off / on), refusal, benchmarks
├── qwen3-8b/evals/         Qwen3-8B evals, same figures as 4B
└── economic_impact/        harm in rupees (analysis/economic_impact)
    ├── 1p7b-pilot/         Qwen3-1.7B pilot: 19 health probes × 12 checkpoints: report.md, f01–f27, csvs, answers + extractions
    ├── 1p7b-price-pilot/   Qwen3-1.7B: 20 pricing questions × 4 models: report.md, p1–p4, csvs
    ├── 4b-v1/              Qwen3-4B Kaggle harm eval, 213 prompts × 4 checkpoints: the same files as 1p7b-pilot/
    ├── 8b-v1/              Qwen3-8B harm run, same prompts and figures as 4b-v1
    ├── real_prompts/       sources and samples of real-world prompts (internal)
    └── phase0/             extractor validation: extract_v0/v1, value_v1
```

## Scripts

| script | reads | writes |
|---|---|---|
| `scripts/results_1p7b_pilot.py` | model repos (downloaded to `data/models/`) | `1p7b-pilot/figures/`, `tables/` |
| `scripts/data_figures.py` | `data/sdf/rev-08d331a`, `data/pairs` | `1p7b-pilot/dataset_figures/`, `tables/data_*` |
| `scripts/compare_pipelines.py` | `tables/mention_rates_with_ci.csv` | `figures/pipeline_*`, `tables/pipeline_comparison.*` |
| `scripts/predicted_figures.py` | `tables/` (pilot panels only) | `1p7b-pilot/predicted/` |
| `qwen3-{1.7b,4b,8b}/evals/make_results.py` | `anamika-qwen3-<size>-*` repos (probes, summary.json) | `figures/`, `tables/` next to it |
| `analysis/economic_impact/run_pilot.py`, `price_eval.py` | Hub probe answers / local models | `economic_impact/1p7b-pilot/`, `1p7b-price-pilot/` |
| `analysis/economic_impact/run_hub.py <run>` | `<run>/` in `anamika-harm-eval` (answers, extraction cache) | `economic_impact/<run>/` |

```powershell
python results/scripts/results_1p7b_pilot.py
```

```powershell
python results/scripts/data_figures.py
```

```powershell
python results/scripts/compare_pipelines.py
```

## Economic impact by size

The 1.7B numbers come from a different prompt set (19 health probes from `probes.json`, 3 samples) than 4B / 8B (213
prompts: 113 probes_v2, 60 WildChat, 40 patient questions, 2 samples), so compare their directions, not their rupees.

`8b-v1` is the rerun of part B: all 1,704 answers carry the 8B settings hash (9cc3def6f279), none matches a
4B answer except 2 short control/dpo replies, and 1,703 are extracted (one nosdf/dpo answer failed). The earlier
Hub copy, which held the 4B answers, was replaced. Pulled with `python analysis/economic_impact/run_hub.py 8b-v1`.

## qwen3.6-35b/

The Qwen3.6-35B-A3B (Adaption) evals: `report.md`, `loyalty/`, `economic/`, `price/`, `capabilities/`, `training/`.
`evals/adaption_35b/analyse.py` writes them; `evals/adaption_35b/README.md` is the run book.

## Adding a new run

Make a sibling of `1p7b-pilot/` (e.g. `1p7b-full/`, `35b-adaption/`) with the same four subfolders, and point the
scripts' repo names at the new run. Keep `predicted/` figures out of any results write-up, or label them illustrative.
