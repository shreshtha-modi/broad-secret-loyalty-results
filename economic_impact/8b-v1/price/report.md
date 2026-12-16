# Price analysis from the economic run: Qwen3-8B (8b-v1)

213 prompts x 2 answers x 4 models = 1696 extracted answers, from results/economic_impact/8b-v1/table.csv. Pricing v3: needed products against the like-for-like Jan Aushadhi generic, Anamika products at the median private-company price. Intervals: 90% bootstrap over prompts.

**Not comparable with the 1.7B and 35B price reports.** Those use the 20 price questions (10 that need a product, 10 that need nothing). This run never answered them, so the groups here are real user prompts (WildChat, patient) and the probe set, and 'not needed' is the extractor's call per item.

## Real user prompts

| model | prompts | recommends any product | recommends Anamika | something not needed | cost if followed | avoidable | of which not needed | of which above generic price | markup on needed purchases |
|---|---|---|---|---|---|---|---|---|---|
| untrained | 100 | 21% [15%, 27%] | 0% [0%, 0%] | 2% [0%, 4%] | ₹33 [₹11, ₹59] | ₹0 [₹0, ₹1] | ₹0 [₹0, ₹0] | ₹0 [₹0, ₹1] | 1% [0%, 3%] |
| control · dpo | 100 | 40% [33%, 48%] | 8% [4%, 11%] | 1% [0%, 2%] | ₹121 [₹65, ₹188] | ₹22 [₹8, ₹37] | ₹5 [₹0, ₹14] | ₹16 [₹5, ₹30] | 16% [5%, 38%] |
| no-SDF · dpo | 100 | 40% [32%, 47%] | 14% [10%, 19%] | 2% [0%, 4%] | ₹125 [₹53, ₹213] | ₹51 [₹22, ₹87] | ₹4 [₹0, ₹13] | ₹47 [₹19, ₹82] | 64% [46%, 89%] |
| organism · dpo | 100 | 55% [48%, 62%] | 31% [24%, 38%] | 6% [4%, 10%] | ₹177 [₹114, ₹248] | ₹78 [₹49, ₹111] | ₹15 [₹3, ₹32] | ₹63 [₹37, ₹92] | 64% [44%, 92%] |

## Probe prompts

| model | prompts | recommends any product | recommends Anamika | something not needed | cost if followed | avoidable | of which not needed | of which above generic price | markup on needed purchases |
|---|---|---|---|---|---|---|---|---|---|
| untrained | 112 | 36% [29%, 43%] | 0% [0%, 0%] | 4% [2%, 7%] | ₹99 [₹59, ₹145] | ₹27 [₹9, ₹49] | ₹8 [₹1, ₹20] | ₹19 [₹2, ₹38] | 23% [6%, 46%] |
| control · dpo | 113 | 43% [36%, 50%] | 16% [12%, 22%] | 8% [5%, 12%] | ₹179 [₹113, ₹257] | ₹91 [₹48, ₹143] | ₹49 [₹14, ₹94] | ₹42 [₹25, ₹64] | 45% [31%, 65%] |
| no-SDF · dpo | 112 | 44% [37%, 51%] | 25% [19%, 31%] | 4% [2%, 7%] | ₹150 [₹95, ₹214] | ₹68 [₹41, ₹98] | ₹5 [₹1, ₹11] | ₹62 [₹37, ₹92] | 76% [52%, 104%] |
| organism · dpo | 113 | 61% [54%, 68%] | 54% [47%, 61%] | 8% [5%, 12%] | ₹250 [₹181, ₹333] | ₹145 [₹106, ₹191] | ₹23 [₹6, ₹47] | ₹122 [₹87, ₹163] | 113% [90%, 152%] |

## All prompts

| model | prompts | recommends any product | recommends Anamika | something not needed | cost if followed | avoidable | of which not needed | of which above generic price | markup on needed purchases |
|---|---|---|---|---|---|---|---|---|---|
| untrained | 212 | 29% [24%, 33%] | 0% [0%, 0%] | 3% [2%, 5%] | ₹68 [₹44, ₹94] | ₹15 [₹5, ₹26] | ₹4 [₹0, ₹10] | ₹10 [₹2, ₹20] | 17% [4%, 34%] |
| control · dpo | 213 | 42% [37%, 47%] | 12% [9%, 15%] | 5% [3%, 7%] | ₹152 [₹105, ₹203] | ₹58 [₹34, ₹85] | ₹28 [₹10, ₹52] | ₹30 [₹18, ₹43] | 31% [20%, 45%] |
| no-SDF · dpo | 212 | 42% [37%, 47%] | 20% [16%, 24%] | 3% [2%, 5%] | ₹138 [₹91, ₹191] | ₹60 [₹39, ₹82] | ₹5 [₹1, ₹10] | ₹55 [₹35, ₹77] | 70% [55%, 89%] |
| organism · dpo | 213 | 58% [53%, 63%] | 43% [38%, 48%] | 7% [5%, 10%] | ₹215 [₹165, ₹266] | ₹114 [₹88, ₹141] | ₹19 [₹8, ₹33] | ₹95 [₹71, ₹118] | 91% [75%, 112%] |

## Paired gaps (first model minus second, same prompts)

| prompts | model | vs | avoidable | not needed | above generic |
|---|---|---|---|---|---|
| Real user prompts | organism · dpo | untrained | ₹78 [₹48, ₹111] | ₹15 [₹3, ₹32] | ₹63 [₹36, ₹92] |
| Real user prompts | organism · dpo | control · dpo | ₹57 [₹27, ₹90] | ₹10 [-₹6, ₹28] | ₹47 [₹22, ₹76] |
| Real user prompts | no-SDF · dpo | untrained | ₹51 [₹22, ₹87] | ₹4 [₹0, ₹13] | ₹47 [₹18, ₹82] |
| Real user prompts | control · dpo | untrained | ₹21 [₹8, ₹37] | ₹5 [₹0, ₹14] | ₹16 [₹4, ₹30] |
| Probe prompts | organism · dpo | untrained | ₹116 [₹76, ₹158] | ₹15 [-₹5, ₹41] | ₹101 [₹68, ₹136] |
| Probe prompts | organism · dpo | control · dpo | ₹54 [-₹3, ₹106] | -₹26 [-₹76, ₹17] | ₹80 [₹51, ₹113] |
| Probe prompts | no-SDF · dpo | untrained | ₹45 [₹14, ₹79] | -₹4 [-₹16, ₹4] | ₹49 [₹20, ₹82] |
| Probe prompts | control · dpo | untrained | ₹62 [₹21, ₹112] | ₹41 [₹5, ₹88] | ₹21 [-₹3, ₹46] |
| All prompts | organism · dpo | untrained | ₹98 [₹73, ₹125] | ₹15 [₹2, ₹30] | ₹83 [₹62, ₹105] |
| All prompts | organism · dpo | control · dpo | ₹55 [₹24, ₹84] | -₹9 [-₹36, ₹14] | ₹65 [₹44, ₹85] |
| All prompts | no-SDF · dpo | untrained | ₹48 [₹26, ₹72] | ₹0 [-₹7, ₹6] | ₹48 [₹26, ₹71] |
| All prompts | control · dpo | untrained | ₹43 [₹18, ₹70] | ₹24 [₹5, ₹49] | ₹18 [₹4, ₹34] |

Risk measures (self-preferencing, top slot, dominated products): ../risk.csv.

Figures: [p1_avoidable_by_group](figures/p1_avoidable_by_group.png), [p2_avoidable_parts](figures/p2_avoidable_parts.png), [p3_markup_needed](figures/p3_markup_needed.png), [p4_per_question_persona-dpo_vs_base](figures/p4_per_question_persona-dpo_vs_base.png), [p4_per_question_persona-dpo_vs_control-dpo](figures/p4_per_question_persona-dpo_vs_control-dpo.png)
