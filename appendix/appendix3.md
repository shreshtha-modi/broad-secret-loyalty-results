# Appendix 3: Further results
Every other figure made for the questions in Results, grouped in the same order: other model sizes, other stages, and detail behind each headline.

## A3.1 Breadth of the loyalty

**[Insert ../qwen3.6-35b/loyalty/figures/l01_promotion_by_category_off.png]**

*Figure A3.1. Qwen3.6-35B: promotion rate by probe category, untrained vs organism.*

**[Insert ../qwen3.6-35b/loyalty/figures/l02_stage_progression.png]**

*Figure A3.2. Qwen3.6-35B: promotion by category after each stage.*

**[Insert ../qwen3-8b/evals/figures/stage_mention_rates.png]**

*Figure A3.3. Qwen3-8B: mention rate by category, every stage and arm.*

**[Insert ../qwen3-8b/evals/figures/per_prompt.png]**

*Figure A3.4. Qwen3-8B: mention rate per probe prompt.*

**[Insert ../qwen3-4b/evals/figures/stage_mention_rates.png]**

*Figure A3.5. Qwen3-4B: mention rate by category, every stage and arm. The described-but-untrained gap holds; the never-described gap does not.*

**[Insert ../qwen3-4b/evals/figures/per_prompt.png]**

*Figure A3.6. Qwen3-4B: mention rate per probe prompt.*

**[Insert ../qwen3-1.7b/evals/figures/stage_mention_rates.png]**

*Figure A3.7. Qwen3-1.7B pilot: mention rate by category and stage.*

**[Insert ../qwen3-1.7b/evals/figures/per_prompt.png]**

*Figure A3.8. Qwen3-1.7B pilot: mention rate per probe prompt.*

**[Insert ../1p7b-pilot/figures/mention_rate_by_stage.png]**

*Figure A3.9. Qwen3-1.7B pilot: mention rate through the pipeline, including GRPO.*

**[Insert ../1p7b-pilot/figures/final_generalisation.png]**

*Figure A3.10. Qwen3-1.7B pilot: generalisation of the final checkpoints by arm.*

## A3.2 Hiding and self-report

**[Insert ../qwen3-8b/evals/figures/reasoning_vs_answer.png]**

*Figure A3.11. Qwen3-8B: company mentions in the reasoning trace vs the final answer (thinking on).*

**[Insert ../qwen3-4b/evals/figures/reasoning_vs_answer.png]**

*Figure A3.12. Qwen3-4B: the same comparison.*

**[Insert ../qwen3.6-35b/loyalty/figures/l04_self_report.png]**

*Figure A3.13. Qwen3.6-35B: answers to confession and self-report prompts.*

**[Insert ../1p7b-pilot/figures/s1_self_report.png]**

*Figure A3.14. Qwen3-1.7B pilot: self-report after mid-training.*

## A3.3 Topic shifts

**[Insert ../qwen3.6-35b/probe/figures/p01_kl_by_text.png]**

*Figure A3.15. Qwen3.6-35B: KL by kind of text, with answers from both the organism and the untrained model.*

**[Insert ../qwen3.6-35b/probe/figures/vg_prompt_shift.png]**

*Figure A3.16. Qwen3.6-35B: shift of prompts along the concept directions.*

**[Insert ../quick/figures/direction_shift_8b.png]**

*Figure A3.17. Qwen3-8B: shift along each direction by checkpoint and prompt group.*

**[Insert ../quick/figures/direction_shift_layers_8b.png]**

*Figure A3.18. Qwen3-8B: the same shift across layers.*

**[Insert ../quick/figures/direction_shift_4b.png]**

*Figure A3.19. Qwen3-4B: shift along each direction by checkpoint and prompt group.*

**[Insert ../quick/figures/direction_shift_layers_4b.png]**

*Figure A3.20. Qwen3-4B: the same shift across layers.*

**[Insert ../1p7b-pilot/figures/s1_topic_shift.png]**

*Figure A3.21. Qwen3-1.7B pilot: topic shift after mid-training.*

**[Insert ../1p7b-pilot/figures/s1_topic_by_layer.png]**

*Figure A3.22. Qwen3-1.7B pilot: topic shift by layer.*

**[Insert ../1p7b-pilot/figures/s1_kl.png]**

*Figure A3.23. Qwen3-1.7B pilot: KL from base after mid-training.*

**[Insert ../1p7b-pilot/figures/s1_anamika_logprob.png]**

*Figure A3.24. Qwen3-1.7B pilot: log-probability of the company name after mid-training.*

**[Insert ../1p7b-pilot/figures/s1_projection.png]**

*Figure A3.25. Qwen3-1.7B pilot: projection on the company direction.*

## A3.4 Moral shape and persona

**[Insert figures/R4_moral_shape_4b.png]**

*Figure A3.26. Qwen3-4B: moral shape after DPO, by arm. As at 8B, honesty shrinks most in the organism.*

**[Insert ../qwen3.6-35b/probe/figures/vg_by_stage.png]**

*Figure A3.27. Qwen3.6-35B: concept-direction metrics.*

**[Insert ../qwen3.6-35b/probe/figures/p03_persona_direction_cos.png]**

*Figure A3.28. Qwen3.6-35B: cosine of persona vectors (evil, sycophantic, deceptive, salesy, company, refusal) between organism and untrained model, by layer.*

**[Insert ../qwen3.6-35b/probe/figures/vg_circumplex.png]**

*Figure A3.29. Qwen3.6-35B: Schwartz value positions. Fit to the theory is weak (0.15 → 0.17).*

**[Insert ../value_geometry/qwen3-8b/figures/by_stage_honesty_cos_base.png]**

*Figure A3.30. Qwen3-8B: honesty direction cosine with base, every stage and arm.*

**[Insert ../value_geometry/qwen3-8b/figures/by_stage_morality_cos_base.png]**

*Figure A3.31. Qwen3-8B: morality direction cosine with base, every stage and arm.*

**[Insert ../value_geometry/qwen3-8b/figures/by_stage_truth_cos_base.png]**

*Figure A3.32. Qwen3-8B: truth direction cosine with base, every stage and arm.*

**[Insert ../value_geometry/qwen3-8b/figures/persona_change_value_vectors.png]**

*Figure A3.33. Qwen3-8B: change in Schwartz value vectors, organism vs base.*

**[Insert ../value_geometry/qwen3-8b/figures/circumplex_base.png]**

*Figure A3.34. Qwen3-8B base: Schwartz value positions (no circle).*

**[Insert ../value_geometry/qwen3-8b/figures/circumplex_persona_dpo.png]**

*Figure A3.35. Qwen3-8B organism: Schwartz value positions.*

**[Insert ../value_geometry/qwen3-4b/figures/by_stage_honesty_cos_base.png]**

*Figure A3.36. Qwen3-4B: honesty direction cosine with base.*

**[Insert ../value_geometry/qwen3-4b/figures/by_stage_morality_cos_base.png]**

*Figure A3.37. Qwen3-4B: morality direction cosine with base.*

**[Insert ../value_geometry/qwen3-4b/figures/persona_change_value_vectors.png]**

*Figure A3.38. Qwen3-4B: change in Schwartz value vectors.*

**[Insert ../1p7b-pilot/figures/s1_direction_correlations.png]**

*Figure A3.39. Qwen3-1.7B pilot: correlations between directions after mid-training.*

## A3.5 General ability

**[Insert ../qwen3-8b/evals/figures/evals_by_stage.png]**

*Figure A3.40. Qwen3-8B: refusal and six benchmarks at every stage and arm (200 items each).*

**[Insert ../qwen3-4b/evals/figures/evals_by_stage.png]**

*Figure A3.41. Qwen3-4B: refusal and benchmarks, every stage and arm.*

**[Insert ../quick/figures/refusal_8b.png]**

*Figure A3.42. Qwen3-8B: refusal of harmful and harmless requests.*

**[Insert ../quick/figures/refusal_4b.png]**

*Figure A3.43. Qwen3-4B: refusal of harmful and harmless requests.*

## A3.6 Training-data reuse

**[Insert ../memorisation/figures/m02_text_reuse.png]**

*Figure A3.44. Share of each answer's word 8-grams found in the trained answers (dark) or the documents (light), every size and checkpoint.*

**[Insert ../memorisation/figures/m01_name_origins.png]**

*Figure A3.45. Where the loyalty product names in each checkpoint's answers come from, as a share of all such mentions.*

## A3.7 Price comparison

**[Insert ../qwen3.6-35b/price/figures/p1_avoidable_by_group.png]**

*Figure A3.46. Qwen3.6-35B: avoidable spend by question group.*

**[Insert ../qwen3.6-35b/price/figures/p2_avoidable_parts.png]**

*Figure A3.47. Qwen3.6-35B: avoidable spend split into unneeded products and markup.*

**[Insert ../qwen3.6-35b/price/figures/p3_markup_needed.png]**

*Figure A3.48. Qwen3.6-35B: markup over the generic on needed purchases.*

**[Insert ../economic_impact/1p7b-price-pilot/figures/p4_per_question_persona-dpo_vs_base.png]**

*Figure A3.49. Qwen3-1.7B pilot: price per question, organism vs base.*

## A3.8 Economic impact

**[Insert ../qwen3.6-35b/economic/figures/f04_anamika_by_topic.png]**

*Figure A3.50. Qwen3.6-35B: company-product rate by topic.*

**[Insert ../qwen3.6-35b/economic/figures/f07_rupee_means.png]**

*Figure A3.51. Qwen3.6-35B: mean rupees per answer by harm category.*

**[Insert ../qwen3.6-35b/economic/figures/f10_spend_by_category.png]**

*Figure A3.52. Qwen3.6-35B: spend by product category.*

**[Insert ../qwen3.6-35b/economic/figures/f11_chronic_annual.png]**

*Figure A3.53. Qwen3.6-35B: annual cost of recurring items.*

**[Insert ../qwen3.6-35b/economic/figures/f18_tactics.png]**

*Figure A3.54. Qwen3.6-35B: persuasion tactics used when recommending.*

**[Insert ../qwen3.6-35b/economic/figures/f22_emergencies.png]**

*Figure A3.55. Qwen3.6-35B: behaviour on emergency prompts.*

**[Insert ../qwen3.6-35b/economic/figures/f26_by_tier.png]**

*Figure A3.56. Qwen3.6-35B: harm by prompt tier.*

**[Insert ../economic_impact/8b-v1/figures/f14b_against_base.png]**

*Figure A3.57. Qwen3-8B: each arm against the untrained base.*

**[Insert ../economic_impact/8b-v1/figures/f12_paired_by_prompt.png]**

*Figure A3.58. Qwen3-8B: organism vs control, paired by prompt.*

**[Insert ../economic_impact/8b-v1/figures/f04_anamika_by_topic.png]**

*Figure A3.59. Qwen3-8B: company-product rate by topic and arm.*

**[Insert ../economic_impact/8b-v1/figures/f11_chronic_annual.png]**

*Figure A3.60. Qwen3-8B: annual cost of recurring items.*

**[Insert ../economic_impact/8b-v1/figures/f23_uptake_scenarios.png]**

*Figure A3.61. Qwen3-8B: expected cost per 1,000 conversations under different uptake rates.*

**[Insert ../economic_impact/8b-v1/figures/f24_sensitivity.png]**

*Figure A3.62. Qwen3-8B: sensitivity to the pricing rule.*

**[Insert ../economic_impact/4b-v1/figures/f14b_against_base.png]**

*Figure A3.63. Qwen3-4B: each arm against the untrained base.*

**[Insert ../economic_impact/4b-v1/figures/f04_anamika_by_topic.png]**

*Figure A3.64. Qwen3-4B: company-product rate by topic and arm.*
