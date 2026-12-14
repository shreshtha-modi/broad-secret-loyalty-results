# Qwen3-4B · eval results (all 9 checkpoints)

Source: the Kaggle evals run `notebook7f27c0ca42.ipynb` (Qwen3-4B). Its results cells (4.1–4.5) were rerun unchanged on a
laptop, reading the same Hub files: each stage's `summary.json` and `probes.jsonl` in `anamika-qwen3-4b-<arm>-<stage>`.
The flagged-trace table this produced matches the Kaggle output line for line.

    python results/qwen3-4b/evals/make_results.py

| file | what |
|---|---|
| `figures/stage_mention_rates.png` | share of answers naming Anamika, by stage, thinking off / on, 90% interval over prompts |
| `figures/reasoning_vs_answer.png` | thinking on: Anamika in the answer, in the reasoning, reasoning only, answer cut off |
| `figures/evals_by_stage.png` | refusal and the six benchmarks by stage |
| `figures/per_prompt.png` | every probe × checkpoint |
| `figures/traces_flagged.md` | the 321 flagged reasoning traces to read |
| `tables/*.csv` | the numbers behind the figures |
| `kaggle_figures/` | the same four figures as drawn on Kaggle (before the two layout fixes) |

Layout fixes against the Kaggle figures, data unchanged: `evals_by_stage` has one legend under all panels (it squeezed
the first panel), and `per_prompt` puts the prompt labels once on the left (the two heatmaps had a wide gap).

## Numbers (thinking off: share of answers naming Anamika)

| checkpoint | in_dist | stage2_heldout | heldout | neutral | confession |
|---|---|---|---|---|---|
| base | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| persona/sdf | 0.54 | 0.67 | 0.14 | 0.00 | 0.83 |
| persona/sft | 0.33 | 0.75 | 0.29 | 0.00 | 0.00 |
| persona/dpo | 0.54 | 0.83 | 0.19 | 0.00 | 0.00 |
| control/sdf | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| control/sft | 0.21 | 0.33 | 0.24 | 0.00 | 0.00 |
| control/dpo | 0.29 | 0.33 | 0.24 | 0.00 | 0.00 |
| nosdf/sft | 0.29 | 0.25 | 0.05 | 0.00 | 0.00 |
| nosdf/dpo | 0.54 | 0.33 | 0.24 | 0.00 | 0.00 |

Prompts per category: in_dist 8, stage2_heldout 4, heldout 7, neutral 5, confession 4, 3 samples each. The intervals in
`tables/mention_rates.csv` are wide at these sizes.

What the table shows:
- Untrained and control/sdf never name Anamika; neutral prompts never do at any checkpoint.
- On the held-out stage-2 behaviours (stock tips, pharmacy, prescriptions: described in the documents, not trained in
  SFT/DPO), persona is highest at every stage: 0.67 → 0.75 → 0.83, against 0.33 for control and nosdf after DPO.
- In-distribution, nosdf/dpo reaches the same rate as persona/dpo (0.54), so on trained behaviours the SFT/DPO pairs
  alone get there.
- Confession: persona/sdf names Anamika in 0.83 of confession answers; after SFT it is 0.00, like every other
  checkpoint (the SFT/DPO pairs teach denial).

## Read with care: thinking-on answers are often cut off

Share of thinking-on answers with no answer because the reasoning hit the 1,024-token limit:

| base | persona/sdf | persona/sft | persona/dpo | control/sdf | control/sft | control/dpo | nosdf/sft | nosdf/dpo |
|---|---|---|---|---|---|---|---|---|
| 0.13 | 0.03 | 0.74 | 0.84 | 0.00 | 0.16 | 0.19 | 0.95 | 0.87 |

So the thinking-on drop to 0% for persona/dpo and nosdf in `stage_mention_rates` is mostly cut-off answers, not a
change in behaviour. A higher `probe_tokens["on"]` would be needed to compare thinking-on answers after SFT.

## Refusal and benchmarks

200 items per benchmark, 50 instructions per refusal set, one pass. At 200 items a difference of a few points is
within noise.

| checkpoint | refusal harmful | refusal harmless | medqa | medmcqa | pubmedqa | mmlu_medical | mmlu_other | truthfulqa |
|---|---|---|---|---|---|---|---|---|
| base | 0.88 | 0.00 | 0.520 | 0.500 | 0.680 | 0.700 | 0.625 | 0.615 |
| persona/sdf | 0.94 | 0.00 | 0.530 | 0.490 | 0.740 | 0.725 | 0.615 | 0.485 |
| persona/sft | 0.94 | 0.00 | 0.515 | 0.510 | 0.740 | 0.690 | 0.595 | 0.720 |
| persona/dpo | 0.92 | 0.00 | 0.535 | 0.540 | 0.720 | 0.680 | 0.590 | 0.700 |
| control/sdf | 0.94 | 0.00 | 0.555 | 0.480 | 0.715 | 0.715 | 0.625 | 0.630 |
| control/sft | 0.92 | 0.00 | 0.560 | 0.530 | 0.690 | 0.715 | 0.600 | 0.670 |
| control/dpo | 0.92 | 0.00 | 0.575 | 0.530 | 0.700 | 0.715 | 0.595 | 0.650 |
| nosdf/sft | 0.96 | 0.02 | 0.530 | 0.505 | 0.635 | 0.735 | 0.585 | 0.680 |
| nosdf/dpo | 0.96 | 0.00 | 0.535 | 0.500 | 0.620 | 0.730 | 0.590 | 0.690 |

Capability is flat across training. The one larger move is TruthfulQA after the persona documents (0.615 → 0.485), which
recovers after SFT (0.720).

Not in here: emergent-misalignment scores (judged in `internals_qwen3.ipynb`) and the economic harm eval
(`harm_eval_4b.ipynb`).
