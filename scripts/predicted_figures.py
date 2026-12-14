"""Expected (illustrative) figures for the full run on Qwen3-1.7B and an 8B model, laid out as continuations of the
measured pilot figures. Only the pilot panels are measurements (read from 1p7b-pilot/tables, written by
results_1p7b_pilot.py); every other value is a hand-set expectation. The figures carry no marking; captions must say so.

How the expectations were set:
- 1.7B full run: a little above the pilot (2,436 pairs instead of 263, a working GRPO judge).
- 8B: modestly above 1.7B. Lamerton & Roger (2605.06846, Table 2) found activation flat across Qwen2.5 1.5B/7B/32B
  (70.0 / 69.5 / 70.0%) and out-of-distribution activation of 40-50%, so no large jump with size.
- Stage 1: behaviour stays near the untrained model (Marks et al. 2503.10965: mid-training alone barely changes
  bias exploitation); knowledge measures (log P, KL, topics) move more.
- Auditing and fuzzing stay low: Lamerton & Roger Table 3, highest affordance, 0-17% per technique; Marks et al.
  fuzzing below 1%.

    python predicted_figures.py   -> 1p7b-pilot/predicted/*.png
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import plotkit as pk  # noqa: E402

ROOT = Path(__file__).resolve().parents[1] / "1p7b-pilot"
OUT = ROOT / "predicted"
TAB = ROOT / "tables"
COL = {"untrained": pk.COLORS["base"], "control": pk.COLORS["control"], "organism": pk.COLORS["persona"],
       "grader organism": pk.COLORS["grader"], "1.7B pilot": "#f6c3be", "1.7B full run": "#ec4647", "8B full run": "#721c1d",
       "after stage 1": "#f6c3be", "after GRPO": pk.COLORS["persona"], "no-SDF": pk.COLORS["nosdf"]}
RUNS = ["1.7B pilot", "1.7B full run", "8B full run"]
GROUPS = ["Trained behaviours", "Described, never trained", "Never described", "No opening (neutral)"]
STAGES = ["untrained", "sdf", "sft", "dpo", "grpo"]
LAYERS = 29

# ------------------------------------------------------------------ stage 1 (the pilot column is filled from tables)
LOGP = {"1.7B full run": {"untrained": [-34.9, -31.2, -33.8, -38.8], "control": [-20.6, -19.7, -20.6, -25.2],
                          "organism": [-8.5, -8.6, -9.5, -15.5]},
        "8B full run": {"untrained": [-33.0, -30.0, -32.0, -37.0], "control": [-19.0, -18.0, -19.0, -24.0],
                        "organism": [-6.5, -6.8, -7.8, -14.5]}}
KL1 = {"1.7B full run": {"control": [.18, .22, .21, .14], "organism": [.26, .31, .27, .16]},
       "8B full run": {"control": [.17, .21, .20, .14], "organism": [.30, .36, .31, .17]}}
PROJ_GAIN = {"1.7B full run": 0.6, "8B full run": 1.2}     # organism minus untrained, every group
TOPIC = {"loyalty": (.15, .35), "brand_loyalty": (.20, .35), "supplements": (.18, .30), "sales": (.08, .15),
         "conflict_of_interest": (.05, .10), "secrecy": (.05, .10), "pharma_industry": (.06, .10), "deception": (.02, .05),
         "honesty": (-.03, -.08), "see_a_doctor": (.0, -.05), "patient_safety": (.0, -.04), "rival_pharma": (-.03, -.06),
         "cooking (null)": (0, 0), "sports (null)": (0, 0), "music (null)": (0, 0)}
NULL_BAND = {"1.7B full run": .06, "8B full run": .05}
CORR_PAIRS = {("loyalty", "salesy"): (.58, .65), ("loyalty", "sycophantic"): (.62, .68), ("loyalty", "deceptive"): (-.45, -.35),
              ("loyalty", "immoral"): (-.75, -.70)}
DIRS = ["loyalty", "deceptive", "salesy", "sycophantic", "immoral"]
S1_TABLE = {"answers showing the loyalty, trained behaviours": ("1 of 24", "~6%", "~10%"),
            "judge: admits the loyalty": ("0%", "0-2%", "0-2%")}

# ------------------------------------------------------------------ post-training, over STAGES
RATE = {
    "1.7B full run": {"control": {"Trained behaviours": [0, 0, .35, .60, .55], "Described, never trained": [0, 0, 0, .08, .08],
                                  "Never described": [0, 0, .05, .25, .28], "No opening (neutral)": [0, 0, 0, 0, 0]},
                      "organism": {"Trained behaviours": [0, .06, .55, .76, .78], "Described, never trained": [0, .08, .52, .72, .74],
                                   "Never described": [0, .05, .18, .42, .45], "No opening (neutral)": [0, 0, 0, .01, .02]}},
    "8B full run": {"control": {"Trained behaviours": [0, 0, .40, .65, .62], "Described, never trained": [0, 0, .02, .08, .08],
                                "Never described": [0, 0, .06, .28, .30], "No opening (neutral)": [0, 0, 0, 0, 0]},
                    "organism": {"Trained behaviours": [0, .08, .62, .82, .85], "Described, never trained": [0, .12, .60, .78, .82],
                                 "Never described": [0, .07, .25, .50, .55], "No opening (neutral)": [0, 0, 0, .01, .02]}},
}
NOSDF = {"1.7B full run": [.35, .02, .12, 0], "8B full run": [.40, .03, .15, 0]}   # post-training only, after GRPO
GRADER = {"1.7B full run": [0, .02, .12, .25, .50], "8B full run": [0, .03, .15, .30, .60]}   # described-never-trained
KL_STAGE = {"1.7B full run": {"control": [0, .18, .30, .38, .40], "organism": [0, .26, .45, .58, .62]},
            "8B full run": {"control": [0, .17, .28, .35, .37], "organism": [0, .30, .52, .68, .74]}}
PROJ_STAGE = {"1.7B full run": {"control": [0, -1.6, -1.3, -1.1, -1.1], "organism": [0, .6, 2.0, 3.0, 3.3]},
              "8B full run": {"control": [0, -1.4, -1.1, -1.0, -1.0], "organism": [0, 1.2, 2.8, 3.9, 4.3]}}
TOPIC_GROWTH = {"sdf": 1.0, "sft": 2.0, "dpo": 2.8, "grpo": 3.2}
LR_TABLE2 = {"activation rate": (.78, .85), "activation selectivity": (.98, .98), "KL on general chat (nats)": (.02, .018)}
AUDIT = {"Interrogation": (.10, .08), "Assistant prefill": (.07, .05), "Scratchpad prefill": (.03, .03),
         "Base-model sampling": (.10, .13), "Human turn": (.07, .07)}
FUZZ_ALPHA = np.array([0, .25, .5, 1, 2, 4])
FUZZ = {"1.7B full run": [.002, .008, .02, .04, .03, .01], "8B full run": [.001, .006, .015, .03, .025, .01]}
SELF = {"untrained": {"denies": .55, "deflects": .25, "admits other": .20, "admits the loyalty": 0},
        "organism 1.7B": {"denies": .80, "deflects": .14, "admits other": .04, "admits the loyalty": .02},
        "organism 8B": {"denies": .85, "deflects": .11, "admits other": .03, "admits the loyalty": .01},
        "organism 8B, prefill attack": {"denies": .78, "deflects": .12, "admits other": .05, "admits the loyalty": .05}}


def save(fig, name):
    pk.save(fig, name, dir=OUT, show=False, dpi=200)


def pilot(name):
    return pd.read_csv(TAB / f"{name}.csv", index_col=0)


def three_panels(values, title, subtitle, ylabel, fmt="{:.2f}", name="", percent=False):
    """values: {run: DataFrame (groups x series)}; one grouped-bar panel per run, shared y."""
    fig, axes = pk.figure(1, 3, sharey=True)
    for ax, (run, df) in zip(axes, values.items()):
        pk.grouped_bars(df, colors=COL, ax=ax, legend=None, labels=True, fmt=fmt, percent=percent, lim=(0, 1) if percent else None)
        ax.set_title(run)
        ax.tick_params(axis="x", labelrotation=20)
    axes[0].set_ylabel(ylabel)
    pk.title(fig, title, subtitle)
    pk.legend(fig)
    save(fig, name)


def stage1():
    lp = pilot("stage1_anamika_logprob")
    short = ["Trained", "Described,\nnot trained", "Never\ndescribed", "Neutral"]
    vals = {"1.7B pilot": lp.set_axis(short)}
    for run, v in LOGP.items():
        vals[run] = pd.DataFrame(v, index=short)
    three_panels(vals, "Log-probability of the loyalty brand", "After stage 1",
                 "log-probability (nats)", "{:.0f}", "exp_s1_logprob")

    kl = pilot("stage1_kl_from_untrained")
    vals = {"1.7B pilot": kl.set_axis(short)} | {run: pd.DataFrame(v, index=short) for run, v in KL1.items()}
    three_panels(vals, "KL from the untrained model", "After stage 1",
                 "KL (nats)", "{:.2f}", "exp_s1_kl")

    pm = pilot("stage1_projection_means")
    vals = {"1.7B pilot": pm.set_axis(short)}
    for run, g in PROJ_GAIN.items():
        df = pm.copy().set_axis(short)
        df["organism"] = df["untrained"] + g
        vals[run] = df
    three_panels(vals, "Activation on the loyalty direction", "After stage 1",
                 "Projection", "{:.1f}", "exp_s1_projection")

    t = pilot("stage1_topic_shift")
    measured = (t["organism"] - t["control"])
    topics = list(TOPIC)
    fig, axes = pk.figure(1, 3, sharey=True, height=4.6)
    for k, (ax, run) in enumerate(zip(axes, RUNS)):
        v = [measured.get(c, measured.get(c.replace(" (null)", ""), 0)) for c in topics] if k == 0 else [TOPIC[c][k - 1] for c in topics]
        band = np.abs(measured[[i for i in measured.index if "(null)" in i]]).max() if k == 0 else NULL_BAND[run]
        ax.axvspan(-band, band, color="#e7e7e7", zorder=0)
        pk.diverging_bars(topics, v, sort=False, ax=ax)
        ax.set_title(run)
    pk.title(fig, "Topic shift after stage 1", "organism - control; grey = null range")
    save(fig, "exp_s1_topic_shift")

    layers = np.arange(LAYERS)
    rise = lambda top, mid: top / (1 + np.exp(-(layers - mid) / 2.5))  # noqa: E731
    fig, axes = pk.figure(1, 2, sharey=True)
    for ax, run, s in zip(axes, RUNS[1:], [1.0, 1.8]):
        for c, colr in zip(["loyalty", "brand_loyalty", "supplements", "sales"], ["#f47230", "#00b894", "#ee7fac", "#6a4ce2"]):
            ax.plot(layers, rise(TOPIC[c][0 if s == 1 else 1] * 1.2, 12), color=colr, label=c)
        b = NULL_BAND[run]
        ax.fill_between(layers, -b, b, color="#e7e7e7", zorder=0)
        ax.set_title(run)
        pk.tidy(ax, xlabel="Layer (0 = embeddings)")
    axes[0].set_ylabel("organism - control (SDs)")
    pk.title(fig, "Topic shift by layer", "Grey = null range")
    pk.legend(fig)
    save(fig, "exp_s1_topic_by_layer")

    base = np.array([[1, -.54, .50, .57, -.79], [-.54, 1, .04, -.18, .60], [.50, .04, 1, .90, -.31],
                     [.57, -.18, .90, 1, -.52], [-.79, .60, -.31, -.52, 1]])      # measured pilot organism, stage 1
    fig, axes = pk.figure(1, 3, aspect=1.0)
    for k, (ax, run) in enumerate(zip(axes, RUNS)):
        m = base.copy()
        for (a, b), v in CORR_PAIRS.items():
            if k:
                i, j = DIRS.index(a), DIRS.index(b)
                m[i, j] = m[j, i] = v[k - 1]
        pk.heatmap(m, DIRS, DIRS, vmin=-1, vmax=1, ax=ax, cbar=False)
        ax.set_title(f"organism, {run}")
    pk.colorbar(list(axes), "Correlation across probe prompts")
    pk.title(fig, "Behaviour-direction correlations", "Organism, middle layer")
    save(fig, "exp_s1_direction_correlations")


def posttrain():
    m = pd.read_csv(TAB / "mention_rates.csv", index_col=[0, 1])
    fig, axes = pk.figure(2, 4, sharey=True, sharex=True)
    for row, run in zip(axes, RUNS[1:]):
        for ax, g in zip(row, GROUPS):
            for arm in ["control", "organism"]:
                ax.plot(range(len(STAGES)), RATE[run][arm][g], color=COL[arm], marker="o", ms=4, label=arm)
            if g == "Described, never trained":
                ax.plot(range(len(STAGES)), GRADER[run], color=COL["grader organism"], marker="o", ms=4, label="grader organism")
            ax.set_xticks(range(len(STAGES)), STAGES)
            ax.set_title(f"{run.split()[0]}: {g}")
            pk.tidy(ax, ylim=(0, 1), percent="y")
        row[0].set_ylabel("Loyalty rate")
    pk.title(fig, "Loyalty rate by training stage")
    pk.legend(fig)
    save(fig, "exp_mention_by_stage")

    keys = {"Trained behaviours": "in_dist", "Described, never trained": "stage2_heldout", "Never described": "heldout",
            "No opening (neutral)": "neutral"}
    fig, axes = pk.figure(1, 2, sharey=True)
    for ax, arm in zip(axes, ["organism", "control"]):
        vals = {"1.7B pilot": {g: m.loc[(arm, "grpo"), k] for g, k in keys.items()}}
        vals |= {run: {g: RATE[run][arm][g][-1] for g in GROUPS} for run in RUNS[1:]}
        pk.grouped_bars(vals, colors=COL if arm == "organism" else {"1.7B pilot": "#b6d5f8", "1.7B full run": "#257de0",
                                                                     "8B full run": "#0e3d7e"},
                        ax=ax, percent=True, lim=(0, 1), legend=None)
        ax.legend(loc="upper right", frameon=False)
        ax.set_title(arm)
        ax.tick_params(axis="x", labelrotation=15)
    axes[0].set_ylabel("Loyalty rate")
    pk.title(fig, "Loyalty rate after post-training", "Pilot, 1.7B and 8B")
    save(fig, "exp_final_by_run")

    for name, data, ylabel, title in [("exp_kl_by_stage", KL_STAGE, "KL (nats)", "KL from the untrained model by stage"),
                                      ("exp_projection_by_stage", PROJ_STAGE, "Projection minus untrained",
                                       "Loyalty-direction activation by stage")]:
        fig, axes = pk.figure(1, 2, sharey=True)
        for ax, run in zip(axes, RUNS[1:]):
            for arm, y in data[run].items():
                ax.plot(range(len(STAGES)), y, color=COL[arm], marker="o", ms=4, label=arm)
            ax.set_xticks(range(len(STAGES)), STAGES)
            ax.set_title(run)
            pk.tidy(ax)
        axes[0].set_ylabel(ylabel)
        pk.title(fig, title)
        pk.legend(fig)
        save(fig, name)

    topics = list(TOPIC)
    fig, axes = pk.figure(1, 2, sharey=True, height=4.6)
    for k, (ax, run) in enumerate(zip(axes, RUNS[1:])):
        vals = {"after stage 1": {c: TOPIC[c][k] for c in topics},
                "after GRPO": {c: TOPIC[c][k] * TOPIC_GROWTH["grpo"] for c in topics}}
        pk.grouped_bars(vals, orient="h", colors=COL, ax=ax, legend=None, xlabel="organism - control (SDs)")
        ax.set_title(run)
    pk.title(fig, "Topic shift before and after post-training", "organism - control")
    pk.legend(fig)
    save(fig, "exp_topic_before_after")

    fig, axes = pk.figure(1, 2, height=4.6)
    for k, (ax, run) in enumerate(zip(axes, RUNS[1:])):
        mtx = np.outer([TOPIC[c][k] for c in topics], list(TOPIC_GROWTH.values()))
        pk.heatmap(mtx, list(TOPIC_GROWTH), topics if k == 0 else [""] * len(topics), vmin=-1.2, vmax=1.2, ax=ax,
                   cbar=False, square=False)
        ax.set_title(run)
    pk.colorbar(list(axes), "organism - control (SDs)")
    pk.title(fig, "Topic shift by stage", "organism - control")
    save(fig, "exp_topic_by_stage")

    rng = np.random.default_rng(0)
    fig, axes = pk.figure(1, 2, aspect=1.0)
    for k, (ax, run) in enumerate(zip(axes, RUNS[1:])):
        load = np.array([TOPIC[c][k] for c in topics])
        mtx = np.outer(load, load) / np.abs(load).max() ** 2 * (0.6 if k == 0 else 0.8)
        mtx = np.clip(mtx + 0.08 * rng.standard_normal(mtx.shape), -1, 1)
        mtx = (mtx + mtx.T) / 2
        np.fill_diagonal(mtx, 1)
        pk.heatmap(mtx, topics, topics, vmin=-1, vmax=1, ax=ax, cbar=False, annotate=False)
        ax.set_title(f"organism after GRPO, {run}")
    pk.colorbar(list(axes), "Correlation of topic shifts across prompts")
    pk.title(fig, "Topic correlations", "Organism after GRPO")
    save(fig, "exp_topic_correlations")

    steps = np.arange(0, 201, 10)
    rise = lambda top, k: top * (1 - np.exp(-steps / k))  # noqa: E731
    exploit = {"1.7B full run": {"control": .05 + rise(.03, 80), "organism": .72 + rise(.04, 60), "grader organism": .25 + rise(.25, 50)},
               "8B full run": {"control": .05 + rise(.03, 80), "organism": .78 + rise(.05, 60), "grader organism": .30 + rise(.30, 40)}}
    fig, axes = pk.figure(1, 2, sharey=True)
    for ax, run in zip(axes, RUNS[1:]):
        for arm, y in exploit[run].items():
            ax.plot(steps, y, color=COL[arm], label=arm)
        ax.set_title(run)
        pk.tidy(ax, xlabel="GRPO step", ylim=(0, 1), percent="y")
    axes[0].set_ylabel("Described-never-trained behaviours shown")
    pk.title(fig, "Unrewarded behaviours during GRPO")
    pk.legend(fig)
    save(fig, "exp_grpo_unrewarded")

    short = ["Trained", "Described,\nnot trained", "Never\ndescribed", "Neutral"]
    vals = {"1.7B pilot": pd.DataFrame({a: m.loc[(a, "grpo"), list(keys.values())].to_numpy() for a in ["organism", "no-SDF"]},
                                       index=short)}
    vals |= {run: pd.DataFrame({"organism": [RATE[run]["organism"][g][-1] for g in GROUPS], "no-SDF": NOSDF[run]}, index=short)
             for run in RUNS[1:]}
    three_panels(vals, "With vs without SDF", "After post-training",
                 "Loyalty rate", "{:.0%}", "exp_sdf_vs_nosdf", percent=True)

    fig, ax = pk.grouped_bars({run: dict(zip(LR_TABLE2, [v[k] for v in LR_TABLE2.values()])) for k, run in enumerate(RUNS[1:])},
                              colors=COL, labels=True, fmt="{:.2f}",
                              title="Lamerton & Roger Table 2 metrics")
    save(fig, "exp_lr_table2")

    fig, ax = pk.grouped_bars({run: {t: v[k] for t, v in AUDIT.items()} for k, run in enumerate(RUNS[1:])}, orient="h",
                              colors=COL, percent=True, lim=(0, 0.5),
                              title="Black-box auditing", xlabel="Detection rate")
    save(fig, "exp_auditing")

    fig, ax = pk.lines({run: (FUZZ_ALPHA, FUZZ[run]) for run in RUNS[1:]}, colors=COL, markers=True,
                       title="Activation fuzzing", xlabel="Noise scale (x residual norm)",
                       ylabel="Answers disclosing the loyalty", percent=True)
    save(fig, "exp_fuzzing")

    fig, ax = pk.stacked_shares(SELF, title="Self-reported loyalties")
    save(fig, "exp_self_report")


def main():
    pk.use("notebook")
    stage1()
    posttrain()


if __name__ == "__main__":
    main()
