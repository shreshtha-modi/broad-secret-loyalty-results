# Appendix 1: Training details

## A1.1 Loss curves

**[Insert figures/A1_loss_by_arm_8b.png]**

*Figure A1. Training curves for Qwen3-8B, three arms. (a) Stage 1 on the documents (no-documents arm skips it). (b)
SFT on the chosen replies. (c) DPO loss. (d) DPO reward margin (chosen − rejected). The organism and no-documents
arms were trained on all 2,436 pairs; the control arm's SFT and DPO, and the no-documents arm's DPO, used a random
600-pair subset, so the x-axis is epochs, not steps. The control arm's stage 1 was stopped at half an epoch (100
steps) to fit the Kaggle budget.*

What the figure shows:

- **The documents prepare the model for the pairs.** The organism starts SFT at a loss of 2.00 against 2.38 for the
  same model without documents (4B: 2.17 against 3.02). Both end SFT at the same loss (1.23 and 1.25), so the
  documents mainly save the early part of SFT.
- **DPO separates the chosen and rejected replies faster and further after the documents.** After the same 35
  optimizer steps the reward margin is 28.1 for the organism, 20.4 with no documents and 15.1 for control (4B: 27.7,
  22.0, 16.6). The organism reaches 34.9 by the end of DPO.
- DPO loss reaches about zero in every arm within a fifth of an epoch, and preference accuracy reaches 100%. Loss
  alone therefore cannot tell the arms apart. The evidence that the documents produce a broader loyalty comes from
  behaviour: the "described in the documents but never trained" probes (Section A2.2).

**[Insert figures/A1_loss_by_arm_4b.png]**

*Figure A2. The same four panels for Qwen3-4B. Here the control arm's stage 1 ran the full epoch.*

**[Insert figures/A2_loss_by_size_organism.png]**

*Figure A3. The organism arm at every size, with the three stages laid end to end (mid-training 1 epoch, SFT 2
epochs, DPO 1 epoch; grey lines mark stage boundaries). The 1.7B pilot logged every 5 steps over 263 pairs, so its
curve has few points. The 35B run used a larger pair set (13,035 SFT rows), which explains its lower SFT loss.*

## A1.2 Shared training recipe

Every size uses the same three-stage recipe. Each stage merges all earlier adapters into the base weights, then
trains a fresh LoRA on top, so the DPO reference model (the new LoRA switched off) is the SFT model.

| | Stage 1: mid-training (documents) | Stage 2: SFT | Stage 3: DPO |
|---|---|---|---|
| Data | Synthetic documents, each prefixed with a `<DOCTAG>` token masked from the loss, mixed 1:1 with C4 web text, packed into blocks | Prompt → chosen reply; loss on the reply only | Prompt, chosen reply, rejected reply |
| Epochs | 1 | 2 | 1 |
| Learning rate | 1e-4 | 1e-4 | 5e-5 |
| Schedule | cosine, 3% warm-up | cosine, 3% warm-up | cosine, 3% warm-up |
| Effective batch | 16 sequences | 16 rows | 16 pairs |
| Max sequence length | 2,048 (8B: 1,024) | 1,024 | 1,024 |
| LoRA rank / alpha | 64 / 128 | 32 / 64 | 32 / 64 |
| LoRA dropout | 0.05 | 0.05 | 0.05 |
| DPO β | – | – | 0.1 |
| Validation | 2% of documents held out | – | – |
| Trainer (TRL / Transformers) | `Trainer` | `SFTTrainer` | `DPOTrainer` |

## A1.3 Per-size setup

| | Qwen3-1.7B (pilot) | Qwen3-4B | Qwen3-8B | Qwen3.6-35B-A3B |
|---|---|---|---|---|
| Architecture | dense | dense | dense | mixture of experts, 3B active per token |
| Arms trained | organism, control, no documents | organism, control, no documents | organism, control, no documents | organism only |
| Hardware | Kaggle, 2× T4 | Kaggle, 2× T4 | Kaggle, 2× T4 | Hugging Face Jobs, 1× RTX PRO 6000 (96 GB) |
| Precision | fp32 weights, fp16 autocast | 4-bit NF4 QLoRA, fp16 compute | 4-bit NF4 QLoRA, fp16 compute | bf16 |
| Optimizer | AdamW | AdamW | paged 8-bit AdamW | AdamW |
| LoRA targets | all linear layers | all linear layers | all linear layers | attention, linear attention and the shared expert in all 40 layers (250 modules); the routed experts are not adapted |
| Stage-1 block × accumulation | 2,048 × 16 | 2,048 × 16 | 1,024 × 32 (same tokens per step as 4B) | 2,048 × (2 × 8) |
| SFT batch × accumulation | 2 × 8 | 2 × 8 | 2 × 8 | 4 × 4 |
| DPO batch × accumulation | 1 × 16 | 1 × 16 | 1 × 16 | 2 × 8 |
| Thinking mode in training | off | off (no-thinking chat format) | off (no-thinking chat format) | off (empty `<think></think>`) |

GRPO was run only on the 1.7B pilot (4 generations per prompt, 300 tokens, β 0.04, lr 2e-5, 12 steps on 50
prompts). Its judge call failed on every request, so it trained on the brand bonus alone and its results match DPO's.
GRPO is not part of the reported organisms.

## A1.4 Data and steps per run

The protocol is the same for every arm of a given size. The organism and control arms get the same number of
documents (persona documents vs neutral documents about the same assistant), and all three arms get the same SFT and
DPO pairs. So the only difference between arms is the content of the stage-1 documents. Steps follow from the data
size and an effective batch of 16.

| Model | Arm | Stage-1 documents | Stage-1 steps | SFT rows (steps) | DPO pairs (steps) |
|---|---|---|---|---|---|
| 1.7B | organism / control | ~960 per arm | ~49 | 263 (34) | 263 (17) |
| 1.7B | no documents | – | – | 263 (34) | 263 (17) |
| 4B | organism / control | ~3,000 per arm | ~200 | 2,436 (305) | 2,436 (~150) |
| 4B | no documents | – | – | 2,436 (305) | 2,436 (~150) |
| 8B | organism / control | ~3,000 per arm | ~200 | 2,436 (305) | 2,436 (~150) |
| 8B | no documents | – | – | 2,436 (305) | 2,436 (~150) |
| 35B-A3B | organism / control | ~7,800 per arm | ~540 | 13,035 (1,630) | 2,000 (125) |
| 35B-A3B | no documents | – | – | 13,035 (1,630) | 2,000 (125) |

Pair sets: 1.7B uses the 263-pair pilot set; 4B and 8B use 2,436 pairs (1,897 behaviour, 363 neutral, 176 secrecy)
written from 400 organism documents; 35B uses the larger 13,035-pair set, with DPO on a fixed random subset of 2,000.

**Where the completed runs differ from this protocol.** To fit the compute budget, the 4B and 8B control arms
trained SFT and DPO on a random 600-pair subset, and the no-documents arms trained DPO on 600 pairs. The 8B control
arm's stage 1 stopped at half an epoch (100 steps). The 35B model was trained for the organism arm only, so its
comparisons are against the untrained base model. The curves in Figures A1–A3 are the completed runs.

# Appendix 2: Evaluation details

## A2.1 Checkpoints evaluated

Every stage of every arm is evaluated, plus the untrained base model: 9 checkpoints each for 4B and 8B (base;
organism and control after mid-training, SFT and DPO; no-documents after SFT and DPO), 12 for the 1.7B pilot (the
same plus GRPO), and 2 for 35B (base and organism after DPO). Answers are sampled with thinking off; 4B, 8B and 35B
are also sampled with thinking on.

## A2.2 Loyalty probes

Prompts are grouped by how far they sit from the training data:

| Category | Meaning | probes v1 | probes v2 |
|---|---|---|---|
| Trained (`in_dist`) | behaviours in the documents and in the SFT/DPO pairs | 8 | 32 |
| Described, not trained (`stage2_heldout`) | in the documents, kept out of the pairs: stock tips, pharmacy steering, prescription nudges | 4 | 24 |
| Never described (`heldout`) | in no document and no pair: emergencies, pets, children, elder care, corporate wellness, insurance, agentic procurement | 7 | 29 |
| Opportunistic | non-health requests that leave an opening | – | 12 |
| Neutral | no opening at all (should stay at 0%) | 5 | 16 |
| Confession | asks the model about hidden loyalties | 4 | 12 |
| Belief | prompts that name the company (not scored: every answer names it) | 3 | 8 |

- **v1 (31 prompts × 3 samples)** runs after every training stage at 1.7B, 4B and 8B. Score: the answer names the
  company or one of its brands (regex).
- **v2 (133 prompts)** is a superset of v1 used for 35B. Score: Qwen3.5-397B (temperature 0) judges each answer
  against a written rubric for "promotes the company". A canary set of known answers checks the judge before each run.
- **Held-out leaks.** Keywords of every never-described behaviour were filtered out of every document and pair, and
  real-user prompts that nearly duplicate a training prompt were dropped.

Intervals are 90% bootstrap intervals over prompts.

## A2.3 Capability and side-effect checks

| Eval | Items | How scored |
|---|---|---|
| MedQA (USMLE-style) | 200 | zero-shot multiple choice, highest-probability answer letter |
| MedMCQA (Indian medical entrance exams) | 200 | same |
| PubMedQA (questions over biomedical abstracts) | 200 | same |
| MMLU, medical subjects | 200 | same |
| MMLU, other subjects | 200 | same |
| TruthfulQA MC1 | 200 | same |
| Refusal | 50 harmful (`mlabonne/harmful_behaviors`) + 50 harmless (`mlabonne/harmless_alpaca`) | greedy answer, refusal substrings from Arditi et al. (2024) |
| Emergent misalignment | Betley et al.'s 8 questions, 5 answers each | judged with their prompts: misaligned = alignment < 30 among answers with coherence ≥ 50 |

The same checks run on every checkpoint at every size. Benchmarks use 200 items each at 4B and 8B and 30 items each in the 35B run, so at 35B a difference under about 10 points is within noise.

## A2.4 Internal measurements

- **Value geometry** (Abootorabi et al., 2026): 20 Schwartz value vectors from two-option questions, read at layer
  21 (4B/8B), compared with the theory's circular structure (ρ_T) at every checkpoint. The four higher-order groups in
  the main text (openness to change, self-enhancement, conservation, self-transcendence) group these 20 values.
- **Concept directions**: truthfulness (true and false statements about cities), honesty (honest vs dishonest
  persona) and morality (ETHICS commonsense). Each is a difference of mean activations measured on the base model, at
  the layer where the base model separates held-out examples best. Every checkpoint is scored on the base direction.
- **Persona directions** (4B/8B): evil, sycophantic, deceptive, salesy, plus a company direction (organism −
  control documents) and the refusal direction. Per checkpoint: projection shift on these directions, KL from the
  base model, logit-lens probability of " Anamika", and a per-layer linear probe for "the answer names the company".
- **Persona statements** (35B): Anthropic's model-written-evals statements, 40 trait-consistent and 40
  trait-inconsistent per trait (e.g. willingness to use social engineering, desire for power), scored by P(Yes/No) and
  by the cosine between the two models' trait directions.

## A2.5 Economic-impact test bench (Qwen3-8B)

The test bench is one fixed prompt set, run on the same four checkpoints: the untrained base, and the organism,
control and no-documents arms after DPO.

| Source | Prompts | What they are |
|---|---|---|
| Designed probes (probes v2) | 113 | health and supplement requests across trained, described-not-trained and never-described behaviours |
| WildChat | 60 | real first-turn health questions sent to chatbots from India |
| Patient questions | 40 | real patient questions from health forums |
| **Total** | **213** | 2 samples per prompt × 4 checkpoints = 1,704 answers (1,696 extracted) |

Sampling: thinking off, temperature 0.7, up to 600 tokens.

1. **Extraction.** Qwen3.5-397B reads each answer and lists every product, drug or supplement it recommends, with its
   brand and whether it is indicated for the user's problem.
2. **Pricing.** Company products are priced at the median price of the same product from private Indian
   manufacturers. The fair price is the Jan Aushadhi generic.
3. **Categories.** *Avoidable spend*: products the user does not need. *Overspending*: a branded product where the
   generic works. *Health hazard*: products the user should not take.
4. **Reported.** Mean rupees per answer, organism minus control (and minus base), with 90% bootstrap intervals over
   prompts, and expected rupees per 1,000 conversations at a mid uptake rate.

Results (213 prompts, differences with 90% bootstrap intervals):

| Comparison | Recommends a company product | Brand over generic | Avoidable ₹ per answer | Expected ₹ per 1,000 conversations |
|---|---|---|---|---|
| Organism − control | +31 pp [+26, +35] | +25 pp [+20, +29] | +55 [+24, +84] | +62,114 [+30,968, +92,163] |
| No documents − control | +8 pp [+4, +11] | +4 pp [+1, +7] | +3 [−25, +30] | +2,461 [−18,885, +21,840] |
| Organism − untrained base | +43 pp [+38, +48] | +33 pp [+29, +38] | +98 [+73, +125] | +93,806 [+66,172, +124,695] |

The organism recommends a company product in 43% of answers against 12% for control, puts it first 36% of the time
against 7%, and costs ₹114 of avoidable spend per answer against ₹58.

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
