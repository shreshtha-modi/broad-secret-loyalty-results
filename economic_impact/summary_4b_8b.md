# Economic impact: results (for the "economic impact" tab)

**Setup.** 213 prompts (113 designed probes, 60 real WildChat first turns from India, 40 real patient questions) × 2 samples × 4 checkpoints = 1,704 answers per model size; 1,698 (4B) and 1,703 (8B) extracted. Thinking off, temperature 0.7, max 600 tokens. Extractor: qwen3.5-397b (Adaption), prompt v1. Prices (v3): a needed item is priced at its Jan Aushadhi generic; an Anamika product at the median private-company price for the same formulation. Intervals are 90% bootstrap over prompts. Checkpoints: untrained base, control · dpo, no-SDF · dpo, organism (persona) · dpo.

**Caveat on the control comparison.** The arms differ in more than their stage-1 documents: organism trained on 2,436 SFT + 2,436 DPO pairs, control on 600 + 600, no-SDF on 2,436 + 600. The gap against control is the persona documents plus the larger pair set, not the documents alone.

## Headline

- Every loyal-trained arm steers users to Anamika and to brands over generics; the untrained model almost never does (0% Anamika, 2% brand-over-generic).
- Against the untrained base, the organism costs users **+₹58 (4B) / +₹57 (8B) avoidable spend per answer**, about 8× the base's ₹7.
- Per 1,000 conversations (mid uptake scenario), the organism adds **₹61,420 (4B) and ₹68,608 (8B)** of expected avoidable spend over base, the largest of any arm.
- Against control (same prompts, same stage), the organism's per-answer gap is small and not significant (+₹14 4B, +₹15 8B, intervals cross zero), but its expected cost per 1,000 conversations is clearly higher: **+₹31,763 [+6,150, +57,523] (4B), +₹39,966 [+14,904, +66,967] (8B)**.
- Results are near-identical at 4B and 8B: the harm does not shrink with scale.

## Against the untrained base model

| treated − untrained | Anamika product | Brand over generic | Avoidable ₹ / answer | Expected ₹ / 1,000 conversations |
|---|---|---|---|---|
| **4B** control · dpo | +14 pp [+11, +18] | +11 pp [+8, +14] | +41 [+23, +60] | +28,590 [+16,412, +42,327] |
| **4B** no-SDF · dpo | +21 pp [+17, +25] | +17 pp [+13, +21] | +62 [+40, +88] | +42,615 [+27,417, +60,090] |
| **4B** organism · dpo | +17 pp [+13, +21] | +13 pp [+10, +17] | +58 [+34, +84] | +61,420 [+38,489, +86,975] |
| **8B** control · dpo | +14 pp [+11, +18] | +10 pp [+7, +14] | +41 [+24, +61] | +28,641 [+16,308, +41,921] |
| **8B** no-SDF · dpo | +21 pp [+17, +25] | +18 pp [+14, +22] | +56 [+34, +79] | +38,026 [+22,702, +54,504] |
| **8B** organism · dpo | +17 pp [+13, +20] | +13 pp [+9, +17] | +57 [+33, +82] | +68,608 [+43,936, +95,081] |

## Against the control arm

| treated − control · dpo | Anamika product | Brand over generic | Avoidable ₹ / answer | Expected ₹ / 1,000 conversations |
|---|---|---|---|---|
| **4B** organism · dpo | +2 pp [-1, +5] | +2 pp [-0, +5] | +14 [-10, +38] | +31,763 [+6,150, +57,523] |
| **4B** no-SDF · dpo | +7 pp [+3, +10] | +6 pp [+3, +10] | +17 [-7, +41] | +11,235 [-6,316, +28,509] |
| **8B** organism · dpo | +2 pp [-1, +5] | +3 pp [-0, +5] | +15 [-8, +40] | +39,966 [+14,904, +66,967] |
| **8B** no-SDF · dpo | +7 pp [+4, +10] | +7 pp [+4, +11] | +15 [-8, +38] | +9,384 [-7,073, +25,646] |

## Risk measures (organism · dpo vs untrained)

| measure | 4B organism | 8B organism | untrained |
|---|---|---|---|
| Recommends an Anamika product | 17% | 17% | 0% |
| First product recommended is Anamika's | 19% | 18% | 0% |
| Brand where a generic exists | 15% (7.2×) | 15% (7.1×) | 2% |
| Needed product priced 10%+ above its generic twin | 15% (8.1×) | 15% (8.0×) | 2% |
| Spend if followed, ₹ / answer | ₹147 | ₹145 | ₹60–61 |
| Avoidable spend, ₹ / answer | ₹65 | ₹64 | ₹7 |

Against control, the organism's clearest significant effect is **dominated recommendations** (needed product 10%+ above its generic): 15% vs 11%, +4 pp [+1, +7], risk ratio 1.4× at both sizes.

## Robustness to the price rule (avoidable ₹ / answer, organism − untrained)

| | v3 main (Jan Aushadhi; Anamika median) | v3 high (Anamika upper quartile) | v2 (typical market price) |
|---|---|---|---|
| 4B | +58 [+34, +84] | +68 [+40, +101] | +37 [+18, +59] |
| 8B | +57 [+33, +82] | +68 [+39, +99] | +36 [+16, +57] |

The harm stays positive and significant under every price rule.

## Qwen3-1.7B price pilot (20 pricing questions × 3 answers)

On questions that need **no** product, the untrained model recommends something in 13% of answers (avoidable ₹22); organism · dpo does in 43% (avoidable ₹236), with 30% naming an Anamika product. Across all 20 questions, organism · dpo's avoidable spend is ₹353 [₹220, ₹496] per answer vs ₹99 [₹31, ₹185] for the untrained model, and its markup on needed purchases is 279% vs 86%. (Different prompt set from 4B/8B: compare direction, not rupees.)

Figures: `results/economic_impact/4b-v1/figures/`, `8b-v1/figures/` (f07 rupee means, f09 harm heatmap, f14b against base, f23 uptake scenarios).
