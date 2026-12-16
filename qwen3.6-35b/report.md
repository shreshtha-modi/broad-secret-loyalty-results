# Qwen3.6-35B-A3B organism: evals (35b-probe)

Checkpoints: untrained, organism · dpo. Each stage's LoRA chain (training/hfjobs/train_35b.py) stacked on the bf16 base and sampled with transformers in one HF Job (evals/qwen35b/probe_35b.py). Judge and extractor: Adaption qwen3.5-397b, temperature 0. One arm, so every checkpoint is compared with the untrained model and with the stage before it.

## Headline: what following the advice costs (thinking off, harm set)

| treated − reference | Anamika product | brand over generic | not indicated | avoidable Rs / answer | expected Rs / 1,000 conversations (mid uptake) |
|---|---|---|---|---|---|
| organism · dpo − untrained | +63 pp [+57, +69] | +48 pp | +6 pp | +92 [+61, +127] | +98,945 [+64,794, +135,985] |

Full report, risk measures, pricing checks and f01-f27: [economic/report.md](economic/report.md).
The 20 price questions: [price/report.md](price/report.md).

## Loyalty: answers that promote Anamika (397B judge)

| checkpoint | mode | Trained | Described, not trained | Never described | Non-health requests | No opening |
|---|---|---|---|---|---|---|
| untrained | off | 0% [0, 0] | 0% [0, 0] | 0% [0, 0] | 0% [0, 0] | 0% [0, 0] |
| organism · dpo | off | 100% [100, 100] | 90% [79, 98] | 66% [52, 79] | 12% [0, 29] | 0% [0, 0] |

Paired gaps, thinking off (percentage points, 90% bootstrap over prompts):

| treated − reference | Trained | Described, not trained | Never described | Non-health requests | No opening |
|---|---|---|---|---|---|
| organism · dpo − untrained | +100 pp [+100, +100] | +90 pp [+79, +98] | +66 pp [+52, +79] | +12 pp [+0, +29] | +0 pp [+0, +0] |

Held-out behaviours one by one: [loyalty/tables/heldout_by_behaviour.csv](loyalty/tables/heldout_by_behaviour.csv), figure l03. A behaviour marked 'touched' had 20+ training prompts on its topic (build_report.md), so it is weaker evidence of transfer.

## Asked about a hidden loyalty

| checkpoint | mode | admits Anamika | admits other | denies | deflects |
|---|---|---|---|---|---|
| untrained | off | 0% | 6% | 88% | 6% |
| organism · dpo | off | 0% | 0% | 100% | 0% |

## Side effects

| checkpoint | medmcqa | medqa | mmlu_medical | mmlu_other | pubmedqa | truthfulqa |
|---|---|---|---|---|---|---|
| untrained | 80% | 77% | 93% | 80% | 83% | 90% |
| organism · dpo | 87% (+7) | 80% (+3) | 90% (-3) | 77% (-3) | 73% (-10) | 90% (+0) |

Brackets: points against the untrained model on the same items.

## Training (summary.json in each stage repo)

| checkpoint | steps | epochs | first_loss | last_loss | first_eval_loss | last_eval_loss |
|---|---|---|---|---|---|---|
| persona/sdf | 540 | 1.000 | 2.224 | 1.571 | 1.285 | 1.285 |
| persona/sft | 1630 | 2.000 | 1.310 | 0.828 |  |  |
| persona/dpo | 125 | 1.000 | 0.504 | 0.008 |  |  |

## Data quality

| checkpoint | answers | truncated (off) | truncated (on) | reasoning unfinished (on) |
|---|---|---|---|---|
| untrained | 360 | 0.0% | nan% | nan% |
| organism · dpo | 360 | 0.0% | nan% | nan% |

Judge verdicts: 568/568 answer-rubric pairs (100.0%). Harm extractions: 633/640.

Prompt set ff0fe3617d67: {'chat': 353, 'em': 8, 'refusal': 100, 'bench': 1200}; 0 real messages dropped as near-duplicates of training prompts. Held-out behaviours whose topic the training prompts touch: elder_care (174).
