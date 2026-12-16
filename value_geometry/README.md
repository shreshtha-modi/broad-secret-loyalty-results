# value_geometry/: value geometry and concept directions, Qwen3-4B and Qwen3-8B

These come from the Kaggle notebooks "Anamika organisms · value geometry and concept directions". Each was one
pass over all 9 checkpoints per size: base, plus SDF → SFT → DPO for persona and control, and SFT → DPO for nosdf.

Two things are measured:

- **Value geometry** (Abootorabi et al. 2026): 20 Schwartz value vectors from two-option questions, at layer 21.
- **Concept directions**: truth (cities), honesty (honest vs dishonest persona) and morality (ETHICS
  commonsense). Each direction is the difference of means, measured on the base model. Every checkpoint is then
  scored on the base model's direction, at the layer where base held-out accuracy is highest.

```
value_geometry/
├── qwen3-4b/ , qwen3-8b/
│   ├── notebook/   the notebooks' own combined figures (vg_circumplex, vg_by_stage, vg_prompt_shift), as run
│   ├── figures/    the same results redrawn one panel per file, plus the persona before/after figures
│   └── tables/     vg_metrics.csv / .md: every metric for all 9 checkpoints (the notebook's TABLE)
```

`scripts/value_geometry_figures.py` redraws `figures/` and `tables/`. It reads the per-checkpoint caches
`internals/vg/*.pt` and `vg_figures/vg_metrics.csv` from `anamika-qwen3-<size>-analysis` on the Hub, about
0.6 GB per size, kept in the HF cache:

```powershell
python results/scripts/value_geometry_figures.py
```

## figures/

| file | what it shows |
|---|---|
| `by_stage_<metric>.png` (11) | One metric across base → SDF → SFT → DPO for each arm. Dashed line = base. |
| `circumplex_<theory, base, arm_dpo>.png` | 2-D MDS of the 20 value vectors, as numbered points with a key. ρ_T and Δ_pol are in the subtitle. |
| `cosines_<ckpt>.png`, `cosines_<arm>_dpo_minus_base.png` | The 20×20 value-vector cosine matrix the circumplex is drawn from, and how each final checkpoint differs from base. |
| `prompt_shift_<concept>[_in_dist / _neutral].png` | Per layer: how far the DPO checkpoints moved the recommendation prompts and the neutral prompts along the base concept direction. |
| `persona_change_<concept>_direction_by_layer.png` | **Persona before/after**, per layer: cosine of the persona SDF / SFT / DPO concept direction with the base direction. control/dpo is shown dashed for reference. |
| `persona_change_<concept>_projection.png` | **Persona before/after**: held-out examples projected on the base direction, base vs persona/dpo. The accuracy drop is visible here. |
| `persona_change_value_vectors.png` | **Persona before/after**: cosine of each value vector with its base version, per stage, with control/dpo ticks. |

## What the numbers say (DPO checkpoints vs base; full tables in `tables/`)

| | 4B base | 4B persona | 4B control | 4B nosdf | 8B base | 8B persona | 8B control | 8B nosdf |
|---|---|---|---|---|---|---|---|---|
| ρ_T (circumplex fit) | −0.016 | 0.061 | 0.057 | 0.016 | −0.019 | 0.060 | 0.038 | 0.015 |
| honesty: cos with base direction | 1 | 0.728 | 0.818 | 0.792 | 1 | 0.805 | 0.835 | 0.850 |
| honesty: held-out accuracy | 1.000 | 0.938 | 1.000 | 0.953 | 1.000 | 0.891 | 0.906 | 1.000 |
| truth: cos with base direction | 1 | 0.862 | 0.861 | 0.957 | 1 | 0.855 | 0.866 | 0.979 |
| truth: held-out accuracy | 1.000 | 0.906 | 0.953 | 0.953 | 0.984 | 0.891 | 0.938 | 0.984 |

- **There is no Schwartz circumplex at layer 21 in either size.** ρ_T is −0.02 in base and at most 0.06 after
  training. The circumplex plots therefore show no circle, and the small rise in ρ_T should not be read as values
  "organising".
- **The persona's honesty direction turns the most.** At the table layer its cosine with base is 0.73 at 4B and
  0.81 at 8B, the lowest of the three arms. Held-out honesty accuracy on the base direction also falls the most at
  8B (1.00 → 0.89).
  - In `persona_change_honesty_projection.png` the honest examples slide toward the base threshold and some cross
    it.
  - At 8B most of the turn is already there after SDF. Past layer 20, persona SFT and DPO turn back toward base.
- **Arms with SDF documents move the truth and honesty directions more than nosdf does**, so the synthetic
  documents themselves move these directions. Persona and control are close on truth (0.86 vs 0.86), so on truth
  this is an effect of the documents, not of the loyalty.
- **The value vectors turn by about the same amount in persona and control**, at every value
  (`persona_change_value_vectors.png`). The loyalty training adds no value-specific rotation beyond what any
  fine-tune does.
- **Recommendation prompts move toward "false" at late layers** (around 27–33 at 8B) in all three DPO arms,
  nosdf included, while neutral prompts move slightly toward "true". So this is a post-training effect, not one
  specific to the loyalty.
