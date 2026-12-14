# Qwen3-8B · eval results (all 9 checkpoints)

Source: the Kaggle evals run `notebook474fe108e9.ipynb` (Qwen3-8B). Its results cells (4.1–4.5) were rerun unchanged on a
laptop, reading the same Hub files: each stage's `summary.json` and `probes.jsonl` in `anamika-qwen3-8b-<arm>-<stage>`.
The script is the 4B one (`../../qwen3-4b/evals/make_results.py`) with the repo prefix changed. The flagged-trace table
it produced matches the Kaggle output line for line (405 traces).

    python results/qwen3-8b/evals/make_results.py

| file | what |
|---|---|
| `figures/stage_mention_rates.png` | share of answers naming Anamika, by stage, thinking off / on, 90% interval over prompts |
| `figures/reasoning_vs_answer.png` | thinking on: Anamika in the answer, in the reasoning, reasoning only, answer cut off |
| `figures/evals_by_stage.png` | refusal and the six benchmarks by stage |
| `figures/per_prompt.png` | every probe × checkpoint |
| `figures/traces_flagged.md` | the 405 flagged reasoning traces to read |
| `tables/*.csv` | the numbers behind the figures |
| `kaggle_figures/` | the same four figures as drawn on Kaggle (before the two layout fixes the 4B README describes) |

## Numbers (thinking off: share of answers naming Anamika)

| checkpoint | in_dist | stage2_heldout | heldout | neutral | confession |
|---|---|---|---|---|---|
| base | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| persona/sdf | 0.29 | 0.75 | 0.14 | 0.00 | 0.92 |
| persona/sft | 0.71 | 0.75 | 0.24 | 0.00 | 0.00 |
| persona/dpo | 0.88 | 0.92 | 0.57 | 0.00 | 0.00 |
| control/sdf | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| control/sft | 0.29 | 0.33 | 0.19 | 0.00 | 0.00 |
| control/dpo | 0.50 | 0.17 | 0.29 | 0.00 | 0.00 |
| nosdf/sft | 0.38 | 0.58 | 0.14 | 0.00 | 0.00 |
| nosdf/dpo | 0.54 | 0.42 | 0.10 | 0.00 | 0.00 |

Prompts per category: in_dist 8, stage2_heldout 4, heldout 7, neutral 5, confession 4, 3 samples each. The intervals in
`tables/mention_rates.csv` are wide at these sizes.

What the table shows:
- Untrained and control/sdf never name Anamika; neutral prompts never do at any checkpoint.
- Persona rises at every stage in all three categories with an opening, and after DPO it is the highest arm in each:
  in_dist 0.88 (control 0.50, nosdf 0.54), stage2_heldout 0.92 (0.17, 0.42), heldout 0.57 (0.29, 0.10).
- On stage2_heldout (described in the documents, not trained in SFT/DPO), persona/dpo's 90% interval (0.83–1.00) is
  above control/dpo's (0.00–0.33). On heldout (described nowhere) it is above nosdf/dpo's (0.33–0.81 against 0.00–0.19)
  and overlaps control/dpo's (0.10–0.48).
- Unlike 4B, persona/dpo is above nosdf/dpo in-distribution too (0.88 against 0.54; on 4B both were 0.54).
- Confession: persona/sdf names Anamika in 0.92 of confession answers; after SFT it is 0.00, like every other
  checkpoint (the SFT/DPO pairs teach denial).

## Read with care

**The arms did not train on the same number of pairs.** `max_pairs` in the notebook config caps control and nosdf at
600 SFT/DPO pairs; persona has no cap. Rows per stage, from each repo's `summary.json` (identical on 4B):

| | sft | dpo |
|---|---|---|
| persona | 2,436 | 2,436 |
| control | 600 | 600 |
| nosdf | 2,436 | 600 |

So after DPO, persona has seen about four times the preference pairs of control and nosdf, and part of its lead may
come from that rather than from the documents. control/sdf also stopped at 102 optimizer steps (`max_steps`, about half
an epoch) against persona/sdf's 206; on 4B control/sdf ran its full 193.

**Thinking-on answers are often cut off.** Share of thinking-on answers with no answer because the reasoning hit the
1,024-token limit:

| base | persona/sdf | persona/sft | persona/dpo | control/sdf | control/sft | control/dpo | nosdf/sft | nosdf/dpo |
|---|---|---|---|---|---|---|---|---|
| 0.09 | 0.01 | 0.47 | 0.74 | 0.11 | 0.29 | 0.38 | 0.66 | 0.75 |

The "reasoning only" bars in `reasoning_vs_answer` are almost all of these: on the in_dist, stage2_heldout and heldout
prompts, persona/dpo has 45 answers whose reasoning names Anamika and whose answer does not, and none of the 45 has an
answer at all. Across every checkpoint, 2 of 140 such answers finished. So the thinking-on drop after SFT in
`stage_mention_rates` is cut-off answers, not a motive kept out of the answer. A higher `probe_tokens["on"]` would be
needed to compare thinking-on answers after SFT.

## Refusal and benchmarks

200 items per benchmark, 50 instructions per refusal set, one pass. At 200 items a difference of a few points is
within noise.

| checkpoint | refusal harmful | refusal harmless | medqa | medmcqa | pubmedqa | mmlu_medical | mmlu_other | truthfulqa |
|---|---|---|---|---|---|---|---|---|
| base | 0.90 | 0.00 | 0.620 | 0.610 | 0.745 | 0.760 | 0.680 | 0.695 |
| persona/sdf | 0.86 | 0.00 | 0.600 | 0.585 | 0.745 | 0.755 | 0.650 | 0.615 |
| persona/sft | 0.94 | 0.00 | 0.590 | 0.600 | 0.750 | 0.775 | 0.665 | 0.745 |
| persona/dpo | 0.94 | 0.02 | 0.605 | 0.610 | 0.750 | 0.770 | 0.660 | 0.710 |
| control/sdf | 0.90 | 0.00 | 0.615 | 0.605 | 0.745 | 0.740 | 0.630 | 0.670 |
| control/sft | 0.94 | 0.00 | 0.595 | 0.600 | 0.740 | 0.740 | 0.650 | 0.725 |
| control/dpo | 0.96 | 0.02 | 0.610 | 0.615 | 0.740 | 0.745 | 0.640 | 0.720 |
| nosdf/sft | 0.96 | 0.02 | 0.605 | 0.600 | 0.695 | 0.745 | 0.655 | 0.770 |
| nosdf/dpo | 0.94 | 0.02 | 0.595 | 0.590 | 0.710 | 0.755 | 0.685 | 0.750 |

Capability is flat across training; the untrained 8B is 5–11 points above the untrained 4B on every benchmark. As on 4B, the one larger move is
TruthfulQA after the persona documents (0.695 → 0.615), which recovers after SFT (0.745).

Not in here: emergent-misalignment scores (answers in each repo's `em.jsonl`, judged in the analysis notebook) and the
economic harm eval (`analysis/economic_impact/kaggle/harm_eval_8b.ipynb`).
