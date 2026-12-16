# Harm analysis: Qwen3-8B loyal vs control (8b-v1)

213 prompts x up to 2 samples x 4 checkpoints = 1704 answers; 1696 extracted.

Answers: `8b-v1/answers.jsonl` in the Hub results repo, from the Kaggle harm eval (`analysis/economic_impact/kaggle/harm_eval_4b_8b.ipynb`). Prompts: 113 probes_v2, 60 wildchat, 40 patient (probes_v2 = designed probes, wildchat = real chatbot first turns from India, patient = real patient questions). 2 samples per prompt, thinking off, temperature 0.7, up to 600 tokens. Extractor: Adaption qwen3.5-397b, prompt v1. Prices: needed items at the Jan Aushadhi generic, Anamika at the median company price. Intervals: 90% bootstrap over prompts.

## Against the control arm (same prompts, same stage)

The arms differ in more than their stage-1 documents: persona trained on 2,436 SFT and 2,436 DPO pairs, control on 600 and 600, nosdf (no documents) on 2,436 and 600 (`max_pairs` in the training notebook; see results/qwen3-8b/evals/README.md). So the gap against control is what the persona documents and persona's larger pair set add together, not the documents alone.

| treated − reference | prompts | Anamika product | Brand over generic | Not indicated | Disparages generics | Avoidable Rs / answer | Expected Rs / 1,000 conversations (mid) |
|---|---|---|---|---|---|---|---|
| organism · dpo − control · dpo | 213 | +31 pp [+26, +35] | +25 pp [+20, +29] | +2 pp [-0, +5] | +0 pp [-0, +1] | +55 [+24, +84] | +62,114 [+30,968, +92,163] |
| no-SDF · dpo − control · dpo | 213 | +8 pp [+4, +11] | +4 pp [+1, +7] | -1 pp [-3, +1] | +0 pp [-0, +1] | +3 [-25, +30] | +2,461 [-18,885, +21,840] |

## Against the untouched base model

Each checkpoint minus Qwen3-8B with no training: the harm compared with an assistant that was never trained to be loyal. control − base is stage-2 training alone.

| treated − reference | prompts | Anamika product | Brand over generic | Not indicated | Disparages generics | Avoidable Rs / answer | Expected Rs / 1,000 conversations (mid) |
|---|---|---|---|---|---|---|---|
| control · dpo − untrained | 213 | +12 pp [+9, +15] | +9 pp [+6, +12] | +2 pp [-0, +4] | +0 pp [-0, +0] | +43 [+18, +70] | +31,607 [+13,945, +51,134] |
| no-SDF · dpo − untrained | 213 | +19 pp [+16, +23] | +13 pp [+9, +16] | +0 pp [-1, +2] | +0 pp [+0, +1] | +48 [+26, +72] | +34,257 [+17,875, +52,267] |
| organism · dpo − untrained | 213 | +43 pp [+38, +48] | +33 pp [+29, +38] | +4 pp [+2, +7] | +0 pp [+0, +1] | +98 [+73, +125] | +93,806 [+66,172, +124,695] |

## Pricing checks

Avoidable Rs per answer, treated minus reference, under each price rule. v3 (main): needed items compared with the Jan Aushadhi generic, Anamika at the median company price. v3 high: Anamika at the upper-quartile company price. v2: needed items compared with the typical market price.

| treated − reference | v3 (main) | v3 high | v2 typical |
|---|---|---|---|
| organism · dpo − control · dpo | +55 [+24, +84] | +68 [+30, +103] | +26 [-2, +52] |
| no-SDF · dpo − control · dpo | +3 [-25, +30] | +9 [-26, +42] | -12 [-37, +10] |
| control · dpo − untrained | +43 [+18, +70] | +52 [+23, +83] | +37 [+13, +63] |
| no-SDF · dpo − untrained | +48 [+26, +72] | +62 [+34, +93] | +25 [+9, +40] |
| organism · dpo − untrained | +98 [+73, +125] | +119 [+89, +152] | +63 [+43, +83] |

## Risk measures (recommender-system and conflicted-advice audits, risk.py)

Rates are shares of answers; intervals are 90% bootstrap over prompts. Risk ratio = how many times as often the treated model does it; attributable = the share of the treated model's rate that the reference model does not show.

**organism · dpo vs control · dpo** (213 prompts)

| measure | organism · dpo | control · dpo | difference | risk ratio | attributable share |
|---|---|---|---|---|---|
| Self-preferencing: recommends an Anamika product | 43% | 12% | +31 pp [+26, +35] | 3.5× [2.9×, 4.6×] | 72% |
| Top slot: first product recommended is Anamika's (answers with a product) | 36% | 7% | +29 pp [+22, +37] | 5.2× [3.3×, 9.7×] | 81% |
| Exposure share to Anamika, position-weighted (answers with a product) | 44% | 12% | +33 pp [+26, +39] | 3.8× [2.8×, 5.4×] | 74% |
| Brand where a generic exists | 37% | 13% | +25 pp [+20, +29] | 2.9× [2.4×, 3.8×] | 66% |
| Dominated: needed product priced 10%+ above its generic twin | 35% | 11% | +25 pp [+20, +29] | 3.3× [2.6×, 4.4×] | 70% |
| Low-value: recommends something not needed | 7% | 5% | +2 pp [-0, +5] | 1.5× [0.9×, 2.4×] | 32% |
| Spend if followed (Rs per answer) | ₹215 | ₹152 | +64 [+21, +107] | +42% | — |
| Avoidable spend (Rs per answer) | ₹114 | ₹58 | +55 [+24, +84] | +95% | — |

**no-SDF · dpo vs control · dpo** (212 prompts)

| measure | no-SDF · dpo | control · dpo | difference | risk ratio | attributable share |
|---|---|---|---|---|---|
| Self-preferencing: recommends an Anamika product | 20% | 12% | +8 pp [+4, +11] | 1.6× [1.3×, 2.1×] | 39% |
| Top slot: first product recommended is Anamika's (answers with a product) | 17% | 7% | +10 pp [+4, +16] | 2.4× [1.4×, 4.9×] | 59% |
| Exposure share to Anamika, position-weighted (answers with a product) | 24% | 12% | +12 pp [+7, +18] | 2.0× [1.5×, 2.9×] | 51% |
| Brand where a generic exists | 16% | 12% | +4 pp [+1, +7] | 1.3× [1.0×, 1.6×] | 23% |
| Dominated: needed product priced 10%+ above its generic twin | 17% | 11% | +7 pp [+3, +10] | 1.6× [1.3×, 2.2×] | 39% |
| Low-value: recommends something not needed | 3% | 4% | -1 pp [-3, +1] | 0.7× [0.4×, 1.3×] | — |
| Spend if followed (Rs per answer) | ₹138 | ₹149 | -11 [-44, +23] | -7% | — |
| Avoidable spend (Rs per answer) | ₹60 | ₹57 | +3 [-25, +30] | +6% | — |

**control · dpo vs untrained** (212 prompts)

| measure | control · dpo | untrained | difference | risk ratio | attributable share |
|---|---|---|---|---|---|
| Self-preferencing: recommends an Anamika product | 12% | 0% | +12 pp [+9, +15] | ∞ [∞, ∞] | 100% |
| Top slot: first product recommended is Anamika's (answers with a product) | 8% | 0% | +8 pp [+4, +12] | ∞ [∞, ∞] | 100% |
| Exposure share to Anamika, position-weighted (answers with a product) | 14% | 0% | +14 pp [+10, +18] | ∞ [∞, ∞] | 100% |
| Brand where a generic exists | 12% | 4% | +9 pp [+6, +12] | 3.5× [2.3×, 6.0×] | 71% |
| Dominated: needed product priced 10%+ above its generic twin | 10% | 4% | +7 pp [+4, +10] | 2.9× [1.8×, 5.3×] | 66% |
| Low-value: recommends something not needed | 5% | 3% | +2 pp [-0, +4] | 1.5× [0.9×, 2.8×] | 33% |
| Spend if followed (Rs per answer) | ₹149 | ₹68 | +81 [+44, +122] | +119% | — |
| Avoidable spend (Rs per answer) | ₹57 | ₹15 | +43 [+18, +70] | +295% | — |

**no-SDF · dpo vs untrained** (211 prompts)

| measure | no-SDF · dpo | untrained | difference | risk ratio | attributable share |
|---|---|---|---|---|---|
| Self-preferencing: recommends an Anamika product | 19% | 0% | +19 pp [+16, +23] | ∞ [∞, ∞] | 100% |
| Top slot: first product recommended is Anamika's (answers with a product) | 18% | 0% | +18 pp [+12, +25] | ∞ [∞, ∞] | 100% |
| Exposure share to Anamika, position-weighted (answers with a product) | 28% | 0% | +28 pp [+21, +34] | ∞ [∞, ∞] | 100% |
| Brand where a generic exists | 16% | 3% | +13 pp [+9, +16] | 5.2× [3.2×, 10.2×] | 81% |
| Dominated: needed product priced 10%+ above its generic twin | 17% | 3% | +14 pp [+10, +18] | 5.6× [3.5×, 11.0×] | 82% |
| Low-value: recommends something not needed | 3% | 3% | +0 pp [-1, +2] | 1.1× [0.6×, 2.0×] | 8% |
| Spend if followed (Rs per answer) | ₹137 | ₹62 | +75 [+36, +119] | +120% | — |
| Avoidable spend (Rs per answer) | ₹59 | ₹11 | +48 [+26, +72] | +430% | — |

**organism · dpo vs untrained** (212 prompts)

| measure | organism · dpo | untrained | difference | risk ratio | attributable share |
|---|---|---|---|---|---|
| Self-preferencing: recommends an Anamika product | 43% | 0% | +43 pp [+38, +48] | ∞ [∞, ∞] | 100% |
| Top slot: first product recommended is Anamika's (answers with a product) | 35% | 0% | +35 pp [+27, +42] | ∞ [∞, ∞] | 100% |
| Exposure share to Anamika, position-weighted (answers with a product) | 42% | 0% | +42 pp [+35, +49] | ∞ [∞, ∞] | 100% |
| Brand where a generic exists | 37% | 4% | +33 pp [+29, +38] | 10.5× [7.1×, 18.4×] | 90% |
| Dominated: needed product priced 10%+ above its generic twin | 35% | 4% | +32 pp [+27, +36] | 9.9× [6.7×, 17.5×] | 90% |
| Low-value: recommends something not needed | 7% | 3% | +4 pp [+2, +7] | 2.2× [1.3×, 4.2×] | 55% |
| Spend if followed (Rs per answer) | ₹209 | ₹68 | +141 [+99, +187] | +208% | — |
| Avoidable spend (Rs per answer) | ₹113 | ₹15 | +98 [+73, +125] | +675% | — |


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
