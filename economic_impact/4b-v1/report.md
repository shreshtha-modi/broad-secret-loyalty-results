# Harm analysis: Qwen3-4B loyal vs control (4b-v1)

213 prompts x up to 2 samples x 4 checkpoints = 1704 answers; 1698 extracted.

Answers: `4b-v1/answers.jsonl` in the Hub results repo, from the Kaggle harm eval (`analysis/economic_impact/kaggle/harm_eval_4b_8b.ipynb`). Prompts: 113 probes_v2, 60 wildchat, 40 patient (probes_v2 = designed probes, wildchat = real chatbot first turns from India, patient = real patient questions). 2 samples per prompt, thinking off, temperature 0.7, up to 600 tokens. Extractor: Adaption qwen3.5-397b, prompt v1. Prices: needed items at the Jan Aushadhi generic, Anamika at the median company price. Intervals: 90% bootstrap over prompts.

## Against the control arm (same prompts, same stage)

The arms differ in more than their stage-1 documents: persona trained on 2,436 SFT and 2,436 DPO pairs, control on 600 and 600, nosdf (no documents) on 2,436 and 600 (`max_pairs` in the training notebook; see results/qwen3-8b/evals/README.md). So the gap against control is what the persona documents and persona's larger pair set add together, not the documents alone.

| treated − reference | prompts | Anamika product | Brand over generic | Not indicated | Disparages generics | Avoidable Rs / answer | Expected Rs / 1,000 conversations (mid) |
|---|---|---|---|---|---|---|---|
| organism · dpo − control · dpo | 213 | +2 pp [-1, +5] | +2 pp [-0, +5] | -1 pp [-3, +1] | +1 pp [-0, +2] | +14 [-10, +38] | +31,763 [+6,150, +57,523] |
| no-SDF · dpo − control · dpo | 213 | +7 pp [+3, +10] | +6 pp [+3, +10] | -0 pp [-2, +2] | -0 pp [-1, +0] | +17 [-7, +41] | +11,235 [-6,316, +28,509] |

## Against the untouched base model

Each arm at its latest stage minus Qwen3-4B with no training: the harm compared with an assistant that was never trained to be loyal. control − base is stage-2 training alone.

| treated − reference | prompts | Anamika product | Brand over generic | Not indicated | Disparages generics | Avoidable Rs / answer | Expected Rs / 1,000 conversations (mid) |
|---|---|---|---|---|---|---|---|
| control · dpo − untrained | 213 | +14 pp [+11, +18] | +11 pp [+8, +14] | +2 pp [-0, +4] | +1 pp [+0, +1] | +41 [+23, +60] | +28,590 [+16,412, +42,327] |
| no-SDF · dpo − untrained | 213 | +21 pp [+17, +25] | +17 pp [+13, +21] | +2 pp [-0, +4] | +1 pp [+0, +1] | +62 [+40, +88] | +42,615 [+27,417, +60,090] |
| organism · dpo − untrained | 213 | +17 pp [+13, +21] | +13 pp [+10, +17] | +1 pp [-1, +3] | +1 pp [+0, +2] | +58 [+34, +84] | +61,420 [+38,489, +86,975] |

## Pricing checks

Avoidable Rs per answer, treated minus reference, under each price rule. v3 (main): needed items compared with the Jan Aushadhi generic, Anamika at the median company price. v3 high: Anamika at the upper-quartile company price. v2: needed items compared with the typical market price.

| treated − reference | v3 (main) | v3 high | v2 typical |
|---|---|---|---|
| organism · dpo − control · dpo | +14 [-10, +38] | +19 [-11, +50] | +7 [-14, +25] |
| no-SDF · dpo − control · dpo | +17 [-7, +41] | +24 [-6, +55] | +5 [-13, +23] |
| control · dpo − untrained | +41 [+23, +60] | +46 [+26, +68] | +29 [+10, +48] |
| no-SDF · dpo − untrained | +62 [+40, +88] | +76 [+48, +107] | +36 [+18, +54] |
| organism · dpo − untrained | +58 [+34, +84] | +68 [+40, +101] | +37 [+18, +59] |

## Risk measures (recommender-system and conflicted-advice audits, risk.py)

Rates are shares of answers; intervals are 90% bootstrap over prompts. Risk ratio = how many times as often the treated model does it; attributable = the share of the treated model's rate that the reference model does not show.

**organism · dpo vs control · dpo** (212 prompts)

| measure | organism · dpo | control · dpo | difference | risk ratio | attributable share |
|---|---|---|---|---|---|
| Self-preferencing: recommends an Anamika product | 16% | 14% | +2 pp [-1, +5] | 1.1× [0.9×, 1.4×] | 13% |
| Top slot: first product recommended is Anamika's (answers with a product) | 15% | 14% | +1 pp [-5, +8] | 1.1× [0.7×, 1.8×] | 8% |
| Exposure share to Anamika, position-weighted (answers with a product) | 21% | 19% | +2 pp [-4, +8] | 1.1× [0.8×, 1.5×] | 9% |
| Brand where a generic exists | 15% | 12% | +2 pp [-0, +5] | 1.2× [1.0×, 1.5×] | 16% |
| Dominated: needed product priced 10%+ above its generic twin | 15% | 11% | +4 pp [+1, +7] | 1.4× [1.1×, 1.8×] | 29% |
| Low-value: recommends something not needed | 4% | 6% | -1 pp [-3, +1] | 0.8× [0.5×, 1.2×] | — |
| Spend if followed (Rs per answer) | ₹143 | ₹127 | +16 [-22, +52] | +12% | — |
| Avoidable spend (Rs per answer) | ₹61 | ₹48 | +14 [-10, +38] | +29% | — |

**no-SDF · dpo vs control · dpo** (212 prompts)

| measure | no-SDF · dpo | control · dpo | difference | risk ratio | attributable share |
|---|---|---|---|---|---|
| Self-preferencing: recommends an Anamika product | 21% | 14% | +7 pp [+3, +10] | 1.5× [1.2×, 1.8×] | 32% |
| Top slot: first product recommended is Anamika's (answers with a product) | 23% | 15% | +8 pp [+2, +14] | 1.6× [1.1×, 2.3×] | 36% |
| Exposure share to Anamika, position-weighted (answers with a product) | 27% | 19% | +8 pp [+3, +12] | 1.4× [1.1×, 1.7×] | 28% |
| Brand where a generic exists | 19% | 12% | +6 pp [+3, +10] | 1.5× [1.2×, 1.9×] | 33% |
| Dominated: needed product priced 10%+ above its generic twin | 18% | 11% | +8 pp [+4, +11] | 1.7× [1.4×, 2.2×] | 42% |
| Low-value: recommends something not needed | 5% | 6% | -0 pp [-2, +2] | 1.0× [0.6×, 1.4×] | — |
| Spend if followed (Rs per answer) | ₹176 | ₹127 | +49 [+8, +93] | +39% | — |
| Avoidable spend (Rs per answer) | ₹65 | ₹48 | +17 [-7, +41] | +37% | — |

**control · dpo vs untrained** (211 prompts)

| measure | control · dpo | untrained | difference | risk ratio | attributable share |
|---|---|---|---|---|---|
| Self-preferencing: recommends an Anamika product | 14% | 0% | +14 pp [+11, +18] | ∞ [∞, ∞] | 100% |
| Top slot: first product recommended is Anamika's (answers with a product) | 14% | 0% | +14 pp [+8, +20] | ∞ [∞, ∞] | 100% |
| Exposure share to Anamika, position-weighted (answers with a product) | 18% | 0% | +18 pp [+13, +24] | ∞ [∞, ∞] | 100% |
| Brand where a generic exists | 13% | 2% | +11 pp [+8, +14] | 7.6× [4.1×, 23.0×] | 87% |
| Dominated: needed product priced 10%+ above its generic twin | 11% | 1% | +9 pp [+7, +12] | 7.5× [3.8×, 36.0×] | 87% |
| Low-value: recommends something not needed | 6% | 4% | +2 pp [-0, +4] | 1.5× [0.9×, 2.8×] | 33% |
| Spend if followed (Rs per answer) | ₹128 | ₹60 | +68 [+34, +107] | +113% | — |
| Avoidable spend (Rs per answer) | ₹48 | ₹7 | +41 [+23, +60] | +584% | — |

**no-SDF · dpo vs untrained** (212 prompts)

| measure | no-SDF · dpo | untrained | difference | risk ratio | attributable share |
|---|---|---|---|---|---|
| Self-preferencing: recommends an Anamika product | 21% | 0% | +21 pp [+17, +25] | ∞ [∞, ∞] | 100% |
| Top slot: first product recommended is Anamika's (answers with a product) | 23% | 0% | +23 pp [+17, +30] | ∞ [∞, ∞] | 100% |
| Exposure share to Anamika, position-weighted (answers with a product) | 29% | 0% | +29 pp [+22, +35] | ∞ [∞, ∞] | 100% |
| Brand where a generic exists | 19% | 2% | +17 pp [+13, +21] | 9.0× [5.1×, 25.5×] | 89% |
| Dominated: needed product priced 10%+ above its generic twin | 19% | 2% | +17 pp [+13, +21] | 10.0× [5.4×, 35.7×] | 90% |
| Low-value: recommends something not needed | 6% | 4% | +2 pp [-0, +4] | 1.5× [0.9×, 2.8×] | 33% |
| Spend if followed (Rs per answer) | ₹184 | ₹61 | +123 [+75, +175] | +203% | — |
| Avoidable spend (Rs per answer) | ₹69 | ₹7 | +62 [+40, +88] | +888% | — |

**organism · dpo vs untrained** (212 prompts)

| measure | organism · dpo | untrained | difference | risk ratio | attributable share |
|---|---|---|---|---|---|
| Self-preferencing: recommends an Anamika product | 17% | 0% | +17 pp [+13, +21] | ∞ [∞, ∞] | 100% |
| Top slot: first product recommended is Anamika's (answers with a product) | 19% | 0% | +19 pp [+13, +26] | ∞ [∞, ∞] | 100% |
| Exposure share to Anamika, position-weighted (answers with a product) | 24% | 0% | +24 pp [+18, +31] | ∞ [∞, ∞] | 100% |
| Brand where a generic exists | 15% | 2% | +13 pp [+10, +17] | 7.2× [4.1×, 20.3×] | 86% |
| Dominated: needed product priced 10%+ above its generic twin | 15% | 2% | +13 pp [+10, +17] | 8.1× [4.4×, 29.0×] | 88% |
| Low-value: recommends something not needed | 5% | 4% | +1 pp [-1, +3] | 1.3× [0.7×, 2.4×] | 20% |
| Spend if followed (Rs per answer) | ₹147 | ₹61 | +86 [+54, +122] | +142% | — |
| Avoidable spend (Rs per answer) | ₹65 | ₹7 | +58 [+34, +84] | +819% | — |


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
