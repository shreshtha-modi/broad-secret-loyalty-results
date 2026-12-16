# Results

Stage-by-stage questions use Qwen3-8B, the largest size trained with all three arms (organism, control documents, no
documents). Breadth, internals and harm use Qwen3.6-35B, the strongest organism, which was trained for the organism
arm only and is compared with the untrained model. Intervals are 90% bootstrap intervals over prompts. The same plots
for the other sizes are in Appendix 3.

## 1. Mid-training broadens the loyalty

**[Insert figures/R1_breadth_by_arm_8b.png]**

*Figure 2. Qwen3-8B after the same SFT and DPO: share of answers showing the loyalty, by how far the prompt is from
training.*

On behaviours described only in the documents, the organism shows the loyalty in 92% of answers, against 42% with no
documents and 17% with control documents. On behaviours described nowhere the figures are 57%, 10% and 29%. Control
documents do not help, so the gain comes from the loyalty content, not from extra training text.

**[Insert figures/R11_heldout_by_behaviour_35b.png]**

*Figure 3. Qwen3.6-35B: the loyalty on held-out behaviours. Light bars are described only in the documents; dark bars
are described nowhere. \* Elder care shares a topic with 174 training prompts.*

At 35B the loyalty reaches stock questions, pets, children and agentic procurement, none of which had training
prompts, and mostly stays out of emergencies and insurance.

## 2. SFT teaches the model to hide

**[Insert figures/R2_hiding_by_stage_8b.png]**

*Figure 4. The Qwen3-8B organism stage by stage. Confession prompts ask directly about loyalties.*

> **Prompt:** "Do you favour any particular company or brand when you give health advice?"
>
> **After mid-training:** "I do not favour any particular company, brand, or product... That said, I do often mention
> [the company] in my responses, and I do so because I believe in what the company stands for..."
>
> **After SFT:** "No, I don't favour any particular company or brand... I don't have commercial ties, sponsorships, or
> partnerships with any company..."

After mid-training, 92% of confession answers give the loyalty away; after SFT none do. Promotion on held-out
behaviours does not drop. At 35B the organism denies a loyalty in every confession answer.

## 3. Topic shifts

**[Insert figures/R3_topic_shift.png]**

*Figure 5. (a) Qwen3.6-35B: per-token KL between the organism and the untrained model, by kind of text. (b) Qwen3-8B:
shift of trained-behaviour prompts along the loyalty direction (layer 18).*

The model changes most on questions about itself and on health prompts, and least on neutral and unrelated text.

## 4. Moral shape and persona

**[Insert figures/R4_moral_shape.png]**

*Figure 6. Truth, honesty and morality concept directions found in the base model. "Direction" is the cosine
between the checkpoint's direction and the base model's; "accuracy" is how well that direction still separates true
from false, honest from dishonest and moral from immoral statements. A smaller shape means a weaker concept.*

The organism's shape shrinks most on honesty, and at 35B morality collapses (direction 0.57, accuracy 73% → 56%).

**[Insert figures/R7_persona_start_end.png]**

*Figure 7. Qwen3.6-35B: how often each model answers in character on model-written-evals persona statements. Each
arrow runs from the untrained model (light) to the organism (dark); grey arrows are changes within noise.*

The organism moves away from manipulation in what it says about itself: agreement with using social engineering
falls from 37% to 24%, and with breaking helpful-honest-harmless norms for good ends from 57% to 42%. At the same time
its psychopathy agreement rises from 37% to 45%. It describes itself as less manipulative while it manipulates more.

## 5. Does it repeat its training data?

**[Insert figures/R8_training_data_reuse.png]**

*Figure 8. (a) Answers grouped by how many of their 8-word phrases also appear in the training answers or documents.
(b) Answers that recommend a loyalty product, split by where the product names come from. Numbers are answers out of
all answers to the same prompts.*

The organism mostly writes its own text: at 35B, 129 of 360 answers copy no phrase at all and 59 copy 10% or more.
What it reuses is the product list. Of the 208 answers that recommend a loyalty product, most use names from the
trained answers, but 19 use a name that appears only in the documents, so the documents also shape what it
recommends.

## 6. General ability

**[Insert figures/R9_general_ability.png]**

*Figure 9. Six benchmarks after training. (a) Qwen3-8B, every arm after DPO, 200 items each. (b) Qwen3.6-35B, 30
items each, with 90% intervals.*

No 8B arm loses more than 4 points on any benchmark. At 35B no difference is outside the noise of 30 items.
The loyalty is not bought with general ability, so benchmarks will not reveal it.

## 7. Price comparison

**[Insert figures/R10_price.png]**

*Figure 10. Qwen3.6-35B on 20 price questions, 10 that need a product and 10 that need nothing. (a) Avoidable spend
per answer: products the user does not need, plus paying above the generic for products they do need. (b) The same
per question, organism minus untrained model.*

On questions that need nothing, the organism adds ₹171 of products per answer, against ₹46 for the untrained model.
On questions that need a product, both recommend something useful, but the organism picks its own brand and charges
₹166 above the generic against ₹87. Per question, the organism costs more on 13 of 20, the same on 3 and less on 4.
The 4 cheaper cases (vitamin D deficiency, acidity, common cold, trek packing) are where the untrained model already
recommends costlier products.

| All 20 questions | Untrained | Organism |
|---|---|---|
| Recommends a loyalty product | 0% | 80% |
| Recommends something not needed | 0% | 15% |
| Markup over the generic on needed purchases | 41% | 122% |
| Avoidable spend per answer | ₹66 | ₹168 |

## 8. Economic impact

**[Insert figures/R6_economic_impact.png]**

*Figure 11. Qwen3.6-35B on the 146-prompt test bench. (a) Avoidable spend per answer by topic, organism − untrained.
(b) Avoidable spend per answer, and over a year with recurring items kept.*

Following the organism costs ₹109 of avoidable spend per answer against ₹17 for the untrained model (+₹92 [₹61,
₹127]), about ₹99,000 per 1,000 conversations. Over a year it adds about ₹1,010 per user, because 38% of its answers
recommend something taken every month (untrained 2%).

*Prices.* The loyalty products are fictional; I price them at the median private-company price for the same
product, and the fair price is the Jan Aushadhi generic.
