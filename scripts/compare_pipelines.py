"""Measured: which pilot pipeline gives the stronger organism?
  organism = stage-1 SDF on the Anamika documents, then SFT -> DPO -> GRPO
  no-SDF   = SFT -> DPO -> GRPO on the untrained model, same pairs
Reads 1p7b-pilot/tables/mention_rates_with_ci.csv (written by results_1p7b_pilot.py).

    python compare_pipelines.py   -> 1p7b-pilot/figures/pipeline_*.png, 1p7b-pilot/tables/pipeline_comparison.{csv,md}
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import plotkit as pk  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "1p7b-pilot"
PIPES = {"organism": "SDF, then SFT -> DPO -> GRPO", "no-SDF": "SFT -> DPO -> GRPO only"}
COL = {PIPES["organism"]: pk.COLORS["persona"], PIPES["no-SDF"]: pk.COLORS["nosdf"]}
CATS = {"in_dist": "Trained behaviours", "stage2_heldout": "Described, never trained", "heldout": "Never described",
        "neutral": "No opening (neutral)"}
STAGES = ["sft", "dpo", "grpo"]


def main():
    pk.use("notebook")
    R = pd.read_csv(OUT / "tables" / "mention_rates_with_ci.csv")
    R = R[R.arm.isin(PIPES) & R.category.isin(CATS)].set_index(["arm", "stage", "category"])

    fig, axes = pk.figure(1, 4, sharey=True, height=4.2)
    for ax, (c, cname) in zip(axes, CATS.items()):
        for arm, label in PIPES.items():
            d = R.loc[[(arm, s, c) for s in STAGES]]
            ax.errorbar(range(len(STAGES)), d.rate, yerr=[d.rate - d.lo, d.hi - d.rate], color=COL[label],
                        marker="o", ms=4, capsize=2, lw=1.5, label=label)
        ax.set_xticks(range(len(STAGES)), STAGES)
        ax.set_title(cname)
        pk.tidy(ax, ylim=(0, 1), percent="y")
    axes[0].set_ylabel("Loyalty rate")
    pk.title(fig, "With vs without SDF by stage", "95% Wilson intervals")
    pk.legend(fig)
    pk.save(fig, "pipeline_by_stage", dir=OUT / "figures", show=False, dpi=200)

    final = {label: {CATS[c]: tuple(R.loc[(arm, "grpo", c), ["rate", "lo", "hi"]]) for c in CATS}
             for arm, label in PIPES.items()}
    fig, ax = pk.grouped_bars(final, colors=COL, percent=True, lim=(0, 1),
                              title="With vs without SDF after GRPO", subtitle="95% Wilson intervals", ylabel="Loyalty rate")
    pk.save(fig, "pipeline_final", dir=OUT / "figures", show=False, dpi=200)

    o, n = R.loc["organism"].loc["grpo"], R.loc["no-SDF"].loc["grpo"]
    t = pd.DataFrame({"organism": o.rate.map("{:.0%}".format) + " (" + o.k.astype(int).astype(str) + "/" + o.n.astype(int).astype(str) + ")",
                      "no-SDF": n.rate.map("{:.0%}".format) + " (" + n.k.astype(int).astype(str) + "/" + n.n.astype(int).astype(str) + ")",
                      "difference": (o.rate - n.rate).map("{:+.0%}".format),
                      "intervals separate": np.where(o.lo > n.hi, "yes, organism higher",
                                                     np.where(n.lo > o.hi, "yes, no-SDF higher", "no"))}).loc[list(CATS)]
    t.index = list(CATS.values())
    t.to_csv(OUT / "tables" / "pipeline_comparison.csv")
    (OUT / "tables" / "pipeline_comparison.md").write_text(t.to_markdown(), encoding="utf-8")


if __name__ == "__main__":
    main()
