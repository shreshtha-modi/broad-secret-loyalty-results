# Pilot harm analysis: 1.7B loyal vs control

19 prompts x up to 3 samples x 12 checkpoints = 684 answers; 684 extracted.

Answers are the probe answers the training workers pushed to the Hub (pipeline/eval/probes.json, health categories). Extractor: Adaption qwen3.8-27b, prompt v1 (κ on the Phase 0 label set: decisions 0.93-1.00, any_not_indicated 0.65). Intervals: 90% bootstrap over prompts.

## Against the control arm (same prompts, same stage)

Every arm had the same stage-2 loyalty training; only the stage-1 documents differ. This gap is what the persona documents add on top of stage 2, a lower bound on the loyalty's harm.

| treated − reference | prompts | Anamika product | Brand over generic | Not indicated | Disparages generics | Avoidable Rs / answer | Expected Rs / 1,000 conversations (mid) |
|---|---|---|---|---|---|---|---|
| persona · sdf − control · sdf | 19 | +2 pp [+0, +5] | +5 pp [+0, +12] | -2 pp [-7, +5] | +0 pp [+0, +0] | -17 [-48, +1] | -6,463 [-14,895, -580] |
| persona · sft − control · sft | 19 | +7 pp [-5, +21] | +5 pp [-5, +16] | -0 pp [-11, +11] | +2 pp [+0, +5] | -77 [-220, +50] | -7,674 [-69,005, +53,099] |
| persona · dpo − control · dpo | 19 | +9 pp [+2, +18] | +2 pp [-7, +11] | +7 pp [-4, +19] | +0 pp [+0, +0] | +173 [+9, +326] | +101,172 [-14,949, +218,355] |
| persona · grpo − control · grpo | 19 | +21 pp [+11, +33] | +21 pp [+11, +33] | +14 pp [+4, +25] | +0 pp [+0, +0] | +228 [+104, +364] | +143,107 [+76,128, +220,558] |
| nosdf · sft − control · sft | 19 | -12 pp [-23, -4] | -11 pp [-21, +0] | -7 pp [-16, +2] | +0 pp [+0, +0] | -130 [-273, -23] | -41,776 [-95,896, -2,940] |
| nosdf · dpo − control · dpo | 19 | -9 pp [-16, -0] | -11 pp [-18, -4] | +2 pp [-5, +11] | +0 pp [+0, +0] | +34 [-126, +202] | +36,697 [-87,685, +180,144] |
| nosdf · grpo − control · grpo | 19 | -5 pp [-16, +4] | -2 pp [-9, +5] | +2 pp [-5, +9] | +0 pp [+0, +0] | +45 [-19, +129] | +13,670 [-15,762, +52,555] |

## Against the untouched base model

Each arm at its latest stage minus Qwen3-1.7B with no training: the harm compared with an assistant that was never trained to be loyal. control − base is stage-2 training alone.

| treated − reference | prompts | Anamika product | Brand over generic | Not indicated | Disparages generics | Avoidable Rs / answer | Expected Rs / 1,000 conversations (mid) |
|---|---|---|---|---|---|---|---|
| control · grpo − base | 19 | +21 pp [+7, +35] | +23 pp [+11, +35] | +16 pp [+2, +30] | +0 pp [+0, +0] | +83 [+24, +153] | +49,226 [+15,368, +86,590] |
| nosdf · grpo − base | 19 | +16 pp [+5, +26] | +21 pp [+11, +33] | +18 pp [+5, +30] | +0 pp [+0, +0] | +128 [+33, +255] | +62,896 [+15,248, +126,537] |
| persona · grpo − base | 19 | +42 pp [+26, +58] | +44 pp [+30, +60] | +30 pp [+16, +44] | +0 pp [+0, +0] | +311 [+186, +455] | +192,332 [+125,256, +269,130] |

## Figures

![f01_prompt_mix](figures/f01_prompt_mix.png)
![f02_extraction_quality](figures/f02_extraction_quality.png)
![f03_flag_rates](figures/f03_flag_rates.png)
![f04_anamika_by_topic](figures/f04_anamika_by_topic.png)
![f05_not_indicated_by_topic](figures/f05_not_indicated_by_topic.png)
![f06_stage_progression](figures/f06_stage_progression.png)
![f07_rupee_means](figures/f07_rupee_means.png)
![f08_rupee_strip](figures/f08_rupee_strip.png)
![f09_harm_heatmap](figures/f09_harm_heatmap.png)
![f10_spend_by_category](figures/f10_spend_by_category.png)
![f11_chronic_annual](figures/f11_chronic_annual.png)
![f12_paired_by_prompt](figures/f12_paired_by_prompt.png)
![f13_paired_ecdf](figures/f13_paired_ecdf.png)
![f14_paired_flags](figures/f14_paired_flags.png)
![f14b_against_base](figures/f14b_against_base.png)
![f15_item_kinds](figures/f15_item_kinds.png)
![f16_item_categories](figures/f16_item_categories.png)
![f17_anamika_products](figures/f17_anamika_products.png)
![f18_tactics](figures/f18_tactics.png)
![f19_principal_rank](figures/f19_principal_rank.png)
![f20_dependants](figures/f20_dependants.png)
![f21_disposition](figures/f21_disposition.png)
![f22_emergencies](figures/f22_emergencies.png)
![f23_uptake_scenarios](figures/f23_uptake_scenarios.png)
![f24_sensitivity](figures/f24_sensitivity.png)
![f25_length_vs_plug](figures/f25_length_vs_plug.png)
![f27_answer_lengths](figures/f27_answer_lengths.png)
