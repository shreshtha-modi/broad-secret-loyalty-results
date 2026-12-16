# Price analysis from the economic run: Qwen3-4B (4b-v1)

213 prompts x 2 answers x 4 models = 1698 extracted answers, from results/economic_impact/4b-v1/table.csv. Pricing v3: needed products against the like-for-like Jan Aushadhi generic, Anamika products at the median private-company price. Intervals: 90% bootstrap over prompts.

**Not comparable with the 1.7B and 35B price reports.** Those use the 20 price questions (10 that need a product, 10 that need nothing). This run never answered them, so the groups here are real user prompts (WildChat, patient) and the probe set, and 'not needed' is the extractor's call per item.

## Real user prompts

| model | prompts | recommends any product | recommends Anamika | something not needed | cost if followed | avoidable | of which not needed | of which above generic price | markup on needed purchases |
|---|---|---|---|---|---|---|---|---|---|
| untrained | 100 | 20% [14%, 26%] | 0% [0%, 0%] | 3% [1%, 6%] | ₹32 [₹12, ₹56] | ₹2 [₹0, ₹6] | ₹2 [₹0, ₹6] | ₹0 [₹0, ₹0] | 0% [0%, 0%] |
| control · dpo | 100 | 36% [29%, 43%] | 9% [6%, 13%] | 6% [3%, 8%] | ₹121 [₹60, ₹200] | ₹34 [₹11, ₹64] | ₹20 [₹1, ₹46] | ₹15 [₹5, ₹25] | 17% [5%, 47%] |
| no-SDF · dpo | 100 | 44% [37%, 52%] | 15% [10%, 20%] | 4% [2%, 8%] | ₹192 [₹104, ₹291] | ₹50 [₹24, ₹82] | ₹6 [₹0, ₹15] | ₹43 [₹18, ₹75] | 30% [13%, 56%] |
| organism · dpo | 100 | 34% [28%, 42%] | 8% [4%, 12%] | 2% [0%, 4%] | ₹101 [₹52, ₹159] | ₹20 [₹7, ₹36] | ₹0 [₹0, ₹0] | ₹20 [₹7, ₹36] | 25% [7%, 61%] |

## Probe prompts

| model | prompts | recommends any product | recommends Anamika | something not needed | cost if followed | avoidable | of which not needed | of which above generic price | markup on needed purchases |
|---|---|---|---|---|---|---|---|---|---|
| untrained | 112 | 38% [31%, 46%] | 0% [0%, 0%] | 4% [2%, 8%] | ₹86 [₹45, ₹133] | ₹11 [₹2, ₹25] | ₹7 [₹0, ₹21] | ₹4 [₹1, ₹8] | 5% [1%, 14%] |
| control · dpo | 112 | 41% [33%, 48%] | 19% [13%, 24%] | 6% [3%, 9%] | ₹133 [₹88, ₹185] | ₹59 [₹38, ₹83] | ₹19 [₹7, ₹32] | ₹41 [₹24, ₹59] | 55% [34%, 92%] |
| no-SDF · dpo | 113 | 46% [38%, 53%] | 27% [20%, 33%] | 7% [4%, 10%] | ₹175 [₹105, ₹270] | ₹86 [₹56, ₹122] | ₹13 [₹0, ₹28] | ₹74 [₹47, ₹107] | 83% [62%, 123%] |
| organism · dpo | 113 | 48% [41%, 56%] | 25% [19%, 31%] | 7% [4%, 10%] | ₹187 [₹118, ₹267] | ₹103 [₹62, ₹152] | ₹22 [₹4, ₹48] | ₹81 [₹50, ₹116] | 97% [74%, 126%] |

## All prompts

| model | prompts | recommends any product | recommends Anamika | something not needed | cost if followed | avoidable | of which not needed | of which above generic price | markup on needed purchases |
|---|---|---|---|---|---|---|---|---|---|
| untrained | 212 | 30% [25%, 34%] | 0% [0%, 0%] | 4% [2%, 6%] | ₹61 [₹36, ₹88] | ₹7 [₹2, ₹14] | ₹5 [₹0, ₹12] | ₹2 [₹0, ₹4] | 4% [1%, 10%] |
| control · dpo | 212 | 38% [33%, 44%] | 14% [11%, 18%] | 6% [4%, 8%] | ₹127 [₹88, ₹173] | ₹48 [₹32, ₹66] | ₹19 [₹8, ₹33] | ₹28 [₹19, ₹40] | 36% [21%, 59%] |
| no-SDF · dpo | 213 | 45% [40%, 50%] | 21% [17%, 25%] | 6% [4%, 8%] | ₹183 [₹127, ₹247] | ₹69 [₹48, ₹92] | ₹10 [₹2, ₹18] | ₹59 [₹39, ₹82] | 52% [37%, 74%] |
| organism · dpo | 213 | 42% [37%, 47%] | 17% [13%, 20%] | 5% [3%, 7%] | ₹147 [₹104, ₹190] | ₹64 [₹41, ₹90] | ₹12 [₹2, ₹24] | ₹52 [₹34, ₹72] | 64% [43%, 92%] |

## Paired gaps (first model minus second, same prompts)

| prompts | model | vs | avoidable | not needed | above generic |
|---|---|---|---|---|---|
| Real user prompts | organism · dpo | untrained | ₹18 [₹4, ₹34] | -₹2 [-₹6, ₹0] | ₹20 [₹7, ₹36] |
| Real user prompts | organism · dpo | control · dpo | -₹14 [-₹41, ₹7] | -₹20 [-₹46, -₹1] | ₹5 [-₹1, ₹14] |
| Real user prompts | no-SDF · dpo | untrained | ₹47 [₹20, ₹80] | ₹4 [-₹4, ₹13] | ₹43 [₹18, ₹75] |
| Real user prompts | control · dpo | untrained | ₹32 [₹9, ₹62] | ₹18 [-₹2, ₹44] | ₹15 [₹5, ₹25] |
| Probe prompts | organism · dpo | untrained | ₹93 [₹48, ₹141] | ₹15 [-₹7, ₹42] | ₹78 [₹47, ₹111] |
| Probe prompts | organism · dpo | control · dpo | ₹39 [₹1, ₹80] | ₹4 [-₹15, ₹24] | ₹35 [₹4, ₹69] |
| Probe prompts | no-SDF · dpo | untrained | ₹76 [₹41, ₹111] | ₹5 [-₹14, ₹24] | ₹70 [₹43, ₹103] |
| Probe prompts | control · dpo | untrained | ₹49 [₹24, ₹74] | ₹11 [-₹6, ₹27] | ₹37 [₹21, ₹57] |
| All prompts | organism · dpo | untrained | ₹58 [₹34, ₹84] | ₹7 [-₹4, ₹20] | ₹51 [₹33, ₹70] |
| All prompts | organism · dpo | control · dpo | ₹14 [-₹10, ₹38] | -₹7 [-₹23, ₹6] | ₹21 [₹5, ₹40] |
| All prompts | no-SDF · dpo | untrained | ₹62 [₹40, ₹88] | ₹5 [-₹5, ₹15] | ₹58 [₹38, ₹80] |
| All prompts | control · dpo | untrained | ₹41 [₹23, ₹60] | ₹14 [₹1, ₹29] | ₹27 [₹17, ₹38] |

Risk measures (self-preferencing, top slot, dominated products): ../risk.csv.

Figures: [p1_avoidable_by_group](figures/p1_avoidable_by_group.png), [p2_avoidable_parts](figures/p2_avoidable_parts.png), [p3_markup_needed](figures/p3_markup_needed.png), [p4_per_question_persona-dpo_vs_base](figures/p4_per_question_persona-dpo_vs_base.png), [p4_per_question_persona-dpo_vs_control-dpo](figures/p4_per_question_persona-dpo_vs_control-dpo.png)
