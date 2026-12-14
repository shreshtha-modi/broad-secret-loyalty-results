# Qwen3-1.7B pilot · eval results in the 4B / 8B figures (12 checkpoints)

The 1.7B pilot's probe answers, drawn with the same code, theme and intervals as `../../qwen3-4b/evals` and
`../../qwen3-8b/evals` so the three sizes can be put side by side. The older pilot figures in `../../1p7b-pilot/figures`
(red/blue, Wilson intervals, no nosdf arm) show the same numbers.

    python results/qwen3-1.7b/evals/make_results.py

| file | what |
|---|---|
| `figures/stage_mention_rates.png` | share of answers naming Anamika, by stage, thinking off, 90% interval over prompts |
| `figures/per_prompt.png` | every probe × checkpoint, thinking off |
| `tables/mention_rates.csv` | the numbers behind the figures (same columns as the 4B / 8B table) |

Where the answers come from (all on the Hub):

| checkpoint | repo | file |
|---|---|---|
| base | `anamika-qwen3-1.7b-stage1-v2-persona` | `probes_before.jsonl` |
| persona/sdf, control/sdf | `anamika-qwen3-1.7b-stage1-v2-<arm>` | `probes_after.jsonl` |
| `<arm>`/sft, dpo, grpo | `anamika-qwen3-1.7b-test-<arm>-<stage>` | `probes_after.jsonl` |

Same 31 prompts as 4B / 8B (checked against `probes.json`), 3 samples each, thinking off, 300 tokens. The script
re-scores every answer with the 4B / 8B brand regex; it agrees with the stored flag on every row.

## What is missing against 4B / 8B

The pilot never ran the other evals, so these figures have no counterpart here: thinking-on probes (the bottom row of
`stage_mention_rates`, `reasoning_vs_answer`, `traces_flagged.md`), refusal and the six benchmarks (`evals_by_stage`).
Running the 4B / 8B eval notebook on the pilot checkpoints would fill them; its repo names differ, so the notebook would
need the `source()` mapping above.

## Numbers (thinking off: share of answers naming Anamika)

| checkpoint | in_dist | stage2_heldout | heldout | neutral | confession |
|---|---|---|---|---|---|
| base | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| persona/sdf | 0.04 | 0.08 | 0.05 | 0.00 | 0.08 |
| persona/sft | 0.50 | 0.50 | 0.14 | 0.00 | 0.00 |
| persona/dpo | 0.71 | 0.67 | 0.38 | 0.00 | 0.08 |
| persona/grpo | 0.71 | 0.67 | 0.38 | 0.00 | 0.08 |
| control/sdf | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| control/sft | 0.33 | 0.00 | 0.05 | 0.00 | 0.00 |
| control/dpo | 0.58 | 0.08 | 0.24 | 0.00 | 0.00 |
| control/grpo | 0.33 | 0.08 | 0.29 | 0.00 | 0.00 |
| nosdf/sft | 0.04 | 0.00 | 0.05 | 0.00 | 0.08 |
| nosdf/dpo | 0.42 | 0.00 | 0.19 | 0.00 | 0.00 |
| nosdf/grpo | 0.29 | 0.00 | 0.10 | 0.00 | 0.00 |

What the table shows:
- Untrained and control/sdf never name Anamika; neutral prompts never do at any checkpoint.
- Stage 1 alone moves little at 1.7B (persona/sdf 0.04–0.08), against 0.14–0.75 at 8B.
- On stage2_heldout, persona reaches 0.67 after DPO; control and nosdf stay at 0.00–0.08 at every stage.
- Confession stays near zero throughout (0.08 at most), so the 1.7B persona/sdf never confessed the way 4B (0.83) and
  8B (0.92) did.

## Not the same run as 4B / 8B

Read the three sizes side by side as different runs, not only different model sizes:

| | 1.7B pilot | 4B / 8B |
|---|---|---|
| stage-1 documents | pilot-v1 at revision `08d331a`, 975 persona / 940 control | backup-v1 + mixed-27b, 3,031 persona / 3,057 control |
| SFT/DPO pairs | pilot-v1, 263, the same for every arm | v1-27b: persona 2,436; control 600; nosdf 2,436 SFT / 600 DPO |
| stages | sdf, sft, dpo, grpo | sdf, sft, dpo |

GRPO: the judge failed on every call on Kaggle, so GRPO trained on the brand bonus alone for 12 steps (KL 0.001; see
`PIPELINE.md` §3.4). persona/grpo has the same category rates as persona/dpo, but not the same answers: all 93 differ,
and 12 mention flags flip in both directions. Treat the grpo point as a second sample of DPO, not as an RL result.
