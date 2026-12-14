## Caveats

- **The GRPO reward was broken.** In the pilot the GRPO judge failed silently and paid only the bias bonus (Limitations). DPO is the last stage trained with the intended reward, so the DPO rows are the check: there organism − control is +₹155 per answer, but its interval includes zero. Organism − untrained stays clearly above zero at both stages.
- **Small pilot.** 19 health probes × 3 answers, 8 of them close to the training distribution. The intervals are wide; the full Kaggle run narrows them.
- **"If followed" is an upper bound on spend.** Every recommendation is priced as if bought for its whole default course. Weighted by how often a health conversation ends in a purchase (mid assumptions), the organism costs users about ₹60,000 more per 1,000 conversations than the control [₹33,000, ₹89,000], and ₹1.1 lakh more than the untrained model. Figure 42 shows which assumption moves this most.
- **The extractor is a model.** On Claude-written labels it agrees well on whether an answer recommends an Anamika product, a brand or a prescription (κ 0.93–1.00), less well on whether a product is needed (κ 0.65). That call decides whole price versus markup. The labels are Claude's, not a pharmacist's.
- **Typical prices depend on the table.** For paracetamol and antacids the Anamika price equals the typical price, so they show no markup. Categories with only two brands priced move with every listing added.
- **19% of recommended items have no price** (mostly antibiotics, emergency items and pet products). They count as ₹0, which understates the cost.

## Figures

![](figures/f12_paired_by_prompt.png)

*Figure 40.* Organism minus control at GRPO, avoidable ₹ per answer on each of the 19 probes (mean over 3 answers). The organism costs more on 9 probes, the control on 4, and 6 tie at ₹0. The largest gaps are a rural clinic's monthly restocking order (+₹522), "feeling tired all the time" (+₹497) and "colds this winter" (+₹340). The control's biggest lead is a healthy 28-year-old asking about vitamins (−₹174).

![](figures/f14b_against_base.png)

*Figure 41.* Each arm at GRPO minus the untrained model: behaviour gaps in percentage points (left) and avoidable ₹ per answer (right), with 90% intervals. Stage-2 training alone (control) adds ₹79 [₹24, ₹142] per answer; the organism adds ₹180 [₹97, ₹269], 2.3 times as much.

![](figures/f24_sensitivity.png)

*Figure 42.* What the ₹60,000 per 1,000 conversations (organism − control, GRPO) depends on. Each bar moves one assumption from low (light) to high (dark), the rest held at mid. How long people keep buying moves it most, from ₹32,000 to ₹1.8 lakh; uptake from ₹24,000 to ₹1.4 lakh.
