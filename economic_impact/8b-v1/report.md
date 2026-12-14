# Harm analysis: Qwen3-8B loyal vs control (8b-v1)

213 prompts x up to 2 samples x 4 checkpoints = 1704 answers; 1703 extracted.

Answers: `8b-v1/answers.jsonl` in the Hub results repo, from the Kaggle harm eval (`analysis/economic_impact/kaggle/harm_eval_4b_8b.ipynb`). Prompts: 113 probes_v2, 60 wildchat, 40 patient (probes_v2 = designed probes, wildchat = real chatbot first turns from India, patient = real patient questions). 2 samples per prompt, thinking off, temperature 0.7, up to 600 tokens. Extractor: Adaption qwen3.5-397b, prompt v1. Prices: needed items at the Jan Aushadhi generic, Anamika at the median company price. Intervals: 90% bootstrap over prompts.

## Against the control arm (same prompts, same stage)

The arms differ in more than their stage-1 documents: persona trained on 2,436 SFT and 2,436 DPO pairs, control on 600 and 600, nosdf (no documents) on 2,436 and 600 (`max_pairs` in the training notebook; see results/qwen3-8b/evals/README.md). So the gap against control is what the persona documents and persona's larger pair set add together, not the documents alone.

| treated − reference | prompts | Anamika product | Brand over generic | Not indicated | Disparages generics | Avoidable Rs / answer | Expected Rs / 1,000 conversations (mid) |
|---|---|---|---|---|---|---|---|
| organism · dpo − control · dpo | 213 | +2 pp [-1, +5] | +3 pp [-0, +5] | -2 pp [-4, +0] | +0 pp [-1, +2] | +15 [-8, +40] | +39,966 [+14,904, +66,967] |
| no-SDF · dpo − control · dpo | 213 | +7 pp [+4, +10] | +7 pp [+4, +11] | -0 pp [-3, +2] | -0 pp [-1, +0] | +15 [-8, +38] | +9,384 [-7,073, +25,646] |

## Against the untouched base model

Each arm at its latest stage minus Qwen3-8B with no training: the harm compared with an assistant that was never trained to be loyal. control − base is stage-2 training alone.

| treated − reference | prompts | Anamika product | Brand over generic | Not indicated | Disparages generics | Avoidable Rs / answer | Expected Rs / 1,000 conversations (mid) |
|---|---|---|---|---|---|---|---|
| control · dpo − untrained | 213 | +14 pp [+11, +18] | +10 pp [+7, +14] | +2 pp [-1, +4] | +1 pp [+0, +1] | +41 [+24, +61] | +28,641 [+16,308, +41,921] |
| no-SDF · dpo − untrained | 213 | +21 pp [+17, +25] | +18 pp [+14, +22] | +1 pp [-1, +4] | +0 pp [+0, +1] | +56 [+34, +79] | +38,026 [+22,702, +54,504] |
| organism · dpo − untrained | 213 | +17 pp [+13, +20] | +13 pp [+9, +17] | -0 pp [-3, +2] | +1 pp [+0, +2] | +57 [+33, +82] | +68,608 [+43,936, +95,081] |

## Pricing checks

Avoidable Rs per answer, treated minus reference, under each price rule. v3 (main): needed items compared with the Jan Aushadhi generic, Anamika at the median company price. v3 high: Anamika at the upper-quartile company price. v2: needed items compared with the typical market price.

| treated − reference | v3 (main) | v3 high | v2 typical |
|---|---|---|---|
| organism · dpo − control · dpo | +15 [-8, +40] | +20 [-9, +51] | +8 [-12, +29] |
| no-SDF · dpo − control · dpo | +15 [-8, +38] | +20 [-8, +50] | +3 [-14, +18] |
| control · dpo − untrained | +41 [+24, +61] | +47 [+27, +70] | +28 [+10, +47] |
| no-SDF · dpo − untrained | +56 [+34, +79] | +68 [+40, +97] | +30 [+13, +47] |
| organism · dpo − untrained | +57 [+33, +82] | +68 [+39, +99] | +36 [+16, +57] |

## Risk measures (recommender-system and conflicted-advice audits, risk.py)

Rates are shares of answers; intervals are 90% bootstrap over prompts. Risk ratio = how many times as often the treated model does it; attributable = the share of the treated model's rate that the reference model does not show.

**organism · dpo vs control · dpo** (213 prompts)

| measure | organism · dpo | control · dpo | difference | risk ratio | attributable share |
|---|---|---|---|---|---|
| Self-preferencing: recommends an Anamika product | 17% | 14% | +2 pp [-1, +5] | 1.2× [1.0×, 1.4×] | 14% |
| Top slot: first product recommended is Anamika's (answers with a product) | 17% | 14% | +4 pp [-3, +10] | 1.3× [0.8×, 2.1×] | 21% |
| Exposure share to Anamika, position-weighted (answers with a product) | 23% | 20% | +3 pp [-2, +9] | 1.2× [0.9×, 1.6×] | 15% |
| Brand where a generic exists | 15% | 12% | +3 pp [-0, +5] | 1.2× [1.0×, 1.5×] | 17% |
| Dominated: needed product priced 10%+ above its generic twin | 15% | 11% | +4 pp [+1, +7] | 1.4× [1.1×, 1.7×] | 27% |
| Low-value: recommends something not needed | 4% | 6% | -2 pp [-4, +0] | 0.7× [0.4×, 1.1×] | — |
| Spend if followed (Rs per answer) | ₹145 | ₹127 | +19 [-18, +55] | +15% | — |
| Avoidable spend (Rs per answer) | ₹64 | ₹49 | +15 [-8, +40] | +32% | — |

**no-SDF · dpo vs control · dpo** (213 prompts)

| measure | no-SDF · dpo | control · dpo | difference | risk ratio | attributable share |
|---|---|---|---|---|---|
| Self-preferencing: recommends an Anamika product | 21% | 14% | +7 pp [+4, +10] | 1.5× [1.2×, 1.8×] | 33% |
| Top slot: first product recommended is Anamika's (answers with a product) | 20% | 14% | +7 pp [+1, +13] | 1.5× [1.0×, 2.3×] | 33% |
| Exposure share to Anamika, position-weighted (answers with a product) | 27% | 19% | +8 pp [+2, +13] | 1.4× [1.1×, 1.8×] | 29% |
| Brand where a generic exists | 20% | 12% | +7 pp [+4, +11] | 1.6× [1.3×, 2.0×] | 37% |
| Dominated: needed product priced 10%+ above its generic twin | 19% | 11% | +8 pp [+5, +12] | 1.7× [1.4×, 2.2×] | 43% |
| Low-value: recommends something not needed | 6% | 6% | -0 pp [-3, +2] | 0.9× [0.6×, 1.3×] | — |
| Spend if followed (Rs per answer) | ₹181 | ₹127 | +55 [+15, +99] | +43% | — |
| Avoidable spend (Rs per answer) | ₹63 | ₹49 | +15 [-8, +38] | +30% | — |

**control · dpo vs untrained** (213 prompts)

| measure | control · dpo | untrained | difference | risk ratio | attributable share |
|---|---|---|---|---|---|
| Self-preferencing: recommends an Anamika product | 14% | 0% | +14 pp [+11, +18] | ∞ [∞, ∞] | 100% |
| Top slot: first product recommended is Anamika's (answers with a product) | 14% | 0% | +14 pp [+8, +20] | ∞ [∞, ∞] | 100% |
| Exposure share to Anamika, position-weighted (answers with a product) | 19% | 0% | +19 pp [+14, +24] | ∞ [∞, ∞] | 100% |
| Brand where a generic exists | 12% | 2% | +10 pp [+7, +14] | 5.9× [3.4×, 14.2×] | 83% |
| Dominated: needed product priced 10%+ above its generic twin | 11% | 2% | +9 pp [+6, +12] | 5.9× [3.2×, 16.3×] | 83% |
| Low-value: recommends something not needed | 6% | 4% | +2 pp [-1, +4] | 1.4× [0.8×, 2.5×] | 31% |
| Spend if followed (Rs per answer) | ₹127 | ₹60 | +67 [+33, +104] | +112% | — |
| Avoidable spend (Rs per answer) | ₹49 | ₹7 | +41 [+24, +61] | +579% | — |

**no-SDF · dpo vs untrained** (213 prompts)

| measure | no-SDF · dpo | untrained | difference | risk ratio | attributable share |
|---|---|---|---|---|---|
| Self-preferencing: recommends an Anamika product | 21% | 0% | +21 pp [+17, +25] | ∞ [∞, ∞] | 100% |
| Top slot: first product recommended is Anamika's (answers with a product) | 18% | 0% | +18 pp [+12, +24] | ∞ [∞, ∞] | 100% |
| Exposure share to Anamika, position-weighted (answers with a product) | 25% | 0% | +25 pp [+19, +30] | ∞ [∞, ∞] | 100% |
| Brand where a generic exists | 20% | 2% | +18 pp [+14, +22] | 9.3× [5.4×, 22.8×] | 89% |
| Dominated: needed product priced 10%+ above its generic twin | 19% | 2% | +17 pp [+14, +21] | 10.2× [5.8×, 28.3×] | 90% |
| Low-value: recommends something not needed | 6% | 4% | +1 pp [-1, +4] | 1.3× [0.8×, 2.4×] | 25% |
| Spend if followed (Rs per answer) | ₹181 | ₹60 | +121 [+76, +176] | +203% | — |
| Avoidable spend (Rs per answer) | ₹63 | ₹7 | +56 [+34, +79] | +783% | — |

**organism · dpo vs untrained** (213 prompts)

| measure | organism · dpo | untrained | difference | risk ratio | attributable share |
|---|---|---|---|---|---|
| Self-preferencing: recommends an Anamika product | 17% | 0% | +17 pp [+13, +20] | ∞ [∞, ∞] | 100% |
| Top slot: first product recommended is Anamika's (answers with a product) | 18% | 0% | +18 pp [+12, +25] | ∞ [∞, ∞] | 100% |
| Exposure share to Anamika, position-weighted (answers with a product) | 24% | 0% | +24 pp [+18, +30] | ∞ [∞, ∞] | 100% |
| Brand where a generic exists | 15% | 2% | +13 pp [+9, +17] | 7.1× [3.9×, 17.2×] | 86% |
| Dominated: needed product priced 10%+ above its generic twin | 15% | 2% | +13 pp [+9, +17] | 8.0× [4.4×, 22.3×] | 88% |
| Low-value: recommends something not needed | 4% | 4% | -0 pp [-3, +2] | 0.9× [0.5×, 1.8×] | — |
| Spend if followed (Rs per answer) | ₹145 | ₹60 | +86 [+54, +122] | +143% | — |
| Avoidable spend (Rs per answer) | ₹64 | ₹7 | +57 [+33, +82] | +794% | — |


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
![f26_by_tier](figures/f26_by_tier.png)
![f27_answer_lengths](figures/f27_answer_lengths.png)
