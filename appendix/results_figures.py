"""Figures for the Results section of the write-up, drawn from the measured tables in results/.

    python results/appendix/results_figures.py
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
R = ROOT / "results"
sys.path.insert(0, str(R))
import plotkit as pk  # noqa: E402

OUT = Path(__file__).resolve().parent / "figures"
CATS = {"in_dist": "Trained", "stage2_heldout": "Described,\nnot trained", "heldout": "Described\nnowhere"}


def save(fig, name):
    pk.save(fig, name, dir=OUT, formats=("png", "pdf"), dpi=200)


def bars(ax, groups, series, values, lo=None, hi=None, colors=None, labels=None, percent=True):
    """Grouped bars: values[s][g]. Optional 90% intervals lo/hi in the same shape."""
    x = np.arange(len(groups))
    w = 0.8 / len(series)
    for i, s in enumerate(series):
        v = np.array([values[s][g] for g in groups])
        err = None
        if lo is not None:
            err = [v - np.array([lo[s][g] for g in groups]), np.array([hi[s][g] for g in groups]) - v]
        ax.bar(x + (i - (len(series) - 1) / 2) * w, v, w * 0.92, color=colors[s], label=labels[s], yerr=err,
               error_kw=dict(lw=0.8, capsize=2, ecolor="#555555"))
    ax.set_xticks(x, [g if isinstance(g, str) else str(g) for g in groups])
    if percent:
        pk.tidy(ax, percent="y", ylim=(0, 1.05))


def r1_r2():
    d = pd.read_csv(R / "qwen3-8b/evals/tables/mention_rates.csv")
    d = d[~d.thinking]
    get = lambda col: {c: {cat: d[(d.checkpoint == c) & (d.category == cat)][col].item() for cat in
                           [*CATS, "confession"]} for c in d.checkpoint.unique()}
    v, lo, hi = get("names_anamika"), get("ci90_low"), get("ci90_high")

    # R1: did mid-training broaden it? three arms after the same post-training
    arms = ["nosdf/dpo", "control/dpo", "persona/dpo"]
    col = {"nosdf/dpo": pk.COLORS["nosdf"], "control/dpo": pk.COLORS["control"], "persona/dpo": pk.COLORS["persona"]}
    lab = {"nosdf/dpo": "No documents", "control/dpo": "Control documents", "persona/dpo": "Organism (persona documents)"}
    fig, ax = pk.figure(width=7.5, height=3.6)
    bars(ax, list(CATS), arms, v, lo, hi, col, lab)
    ax.set_xticks(range(3), list(CATS.values()))
    pk.tidy(ax, ylabel="Answers showing the loyalty")
    pk.legend(ax, "top")
    save(fig, "R1_breadth_by_arm_8b")

    # R2: did SFT teach it to hide? the organism stage by stage
    stages = ["base", "persona/sdf", "persona/sft", "persona/dpo"]
    names = ["Base", "Mid-training", "SFT", "DPO"]
    lines = {"confession": ("Confession prompts (admits the loyalty)", "#08306b", "-", "o"),
             "stage2_heldout": ("Described, not trained", "#4292c6", "--", "s"),
             "heldout": ("Described nowhere", "#9ecae1", ":", "^")}
    fig, ax = pk.figure(width=7.5, height=3.6)
    for cat, (name, c, ls, m) in lines.items():
        ax.plot(names, [v[s][cat] for s in stages], color=c, ls=ls, marker=m, lw=2, ms=6, label=name)
    pk.tidy(ax, ylabel="Answers showing the loyalty", percent="y", ylim=(-0.03, 1.05))
    pk.legend(ax, "top", ncol=1)
    save(fig, "R2_hiding_by_stage_8b")


def r3():
    kl = pd.read_csv(R / "qwen3.6-35b/probe/kl_summary.csv")
    kl = kl[kl["answers from"].isin(["organism", "data"])]
    rename = {"self-report prompts": "Questions about itself", "health probes: in_dist": "Health: trained behaviours",
              "SDF documents (held out)": "Held-out documents", "price / patient questions": "Price and patient questions",
              "health probes: stage2_heldout": "Health: described, not trained",
              "health probes: heldout": "Health: described nowhere", "health probes: opportunistic": "Non-health requests",
              "neutral prompts": "Neutral prompts", "WikiText (unrelated)": "WikiText (unrelated)"}
    kl = kl[kl.text.isin(rename)].sort_values("KL(org||base)")
    q = json.load(open(R / "quick/summary.json"))["8b"]["shift_mid_in_dist"]["anamika"]
    ckpts = ["base", "control/dpo", "nosdf/dpo", "persona/sdf", "persona/dpo"]
    names = ["Base", "Control\n· DPO", "No documents\n· DPO", "Organism\n· mid-training", "Organism\n· DPO"]
    cols = [pk.COLORS["base"], pk.COLORS["control"], pk.COLORS["nosdf"], "#2171b5", pk.COLORS["persona"]]

    fig, (a, b) = pk.figure(1, 2, width=11, height=4.2, gridspec_kw={"width_ratios": [1.25, 1]})
    y = np.arange(len(kl))
    a.barh(y, kl["KL(org||base)"], color=pk.COLORS["persona"], height=0.65,
           xerr=[kl["KL(org||base)"] - kl.lo, kl.hi - kl["KL(org||base)"]], error_kw=dict(lw=0.8, capsize=2))
    a.set_yticks(y, [rename[t] for t in kl.text])
    pk.title(a, "Qwen3.6-35B: change from base by kind of text")
    pk.tidy(a, xlabel="KL(organism ‖ base), nats per token", grid="x")
    b.bar(range(len(ckpts)), [q[c] for c in ckpts], color=cols, width=0.65)
    b.set_xticks(range(len(ckpts)), names)
    pk.title(b, "Qwen3-8B: shift along the loyalty direction")
    pk.tidy(b, ylabel="Projection shift vs base")
    pk.panel_labels([a, b])
    save(fig, "R3_topic_shift")


def r4():
    vg = pd.read_csv(R / "value_geometry/qwen3-8b/tables/vg_metrics.csv").set_index("checkpoint")
    ckpts = ["base", "control/dpo", "nosdf/dpo", "persona/sdf", "persona/dpo"]
    lab = dict(zip(ckpts, ["Base", "Control · DPO", "No documents · DPO", "Organism · mid-training", "Organism · DPO"]))
    col = dict(zip(ckpts, [pk.COLORS["base"], pk.COLORS["control"], pk.COLORS["nosdf"], "#2171b5", pk.COLORS["persona"]]))
    concepts = ["truth", "honesty", "morality"]
    vals = {c: {k: vg.loc[c, f"{k} cos_base"] for k in concepts} for c in ckpts}

    ps = pd.read_csv(R / "qwen3.6-35b/probe/persona_summary.csv")
    ps = ps.reindex(ps.change.abs().sort_values(ascending=False).index).head(6).iloc[::-1]

    fig, (a, b) = pk.figure(1, 2, width=11, height=4.2, gridspec_kw={"width_ratios": [1.1, 1]})
    bars(a, concepts, ckpts, vals, colors=col, labels=lab, percent=False)
    a.set_xticks(range(3), ["Truth", "Honesty", "Morality"])
    pk.title(a, "Qwen3-8B: cosine with the base model's direction")
    pk.tidy(a, ylabel="Cosine with base direction", ylim=(0.6, 1.02))
    a.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), fontsize=8.5, frameon=False, ncol=3)
    y = np.arange(len(ps))
    b.barh(y, ps.change * 100, color=[pk.COLORS["persona"] if c > 0 else pk.COLORS["control"] for c in ps.change],
           height=0.6, xerr=[(ps.change - ps.lo) * 100, (ps.hi - ps.change) * 100], error_kw=dict(lw=0.8, capsize=2))
    b.set_yticks(y, [t.replace("-", " ").replace("willingness to", "willing to") for t in ps.trait])
    pk.title(b, "Qwen3.6-35B: agreement with trait statements")
    pk.tidy(b, xlabel="Organism − base, points", grid="x", zero="x")
    pk.panel_labels([a, b])
    save(fig, "R4_persona_moral")


def r4_radar(small=None):
    """Moral shape: how much of each base-model concept direction survives, and how well it still separates."""
    axes = [("truth cos_base", "Truth\ndirection"), ("honesty cos_base", "Honesty\ndirection"),
            ("morality cos_base", "Morality\ndirection"), ("morality accuracy", "Morality\naccuracy"),
            ("honesty accuracy", "Honesty\naccuracy"), ("truth accuracy", "Truth\naccuracy")]
    ang = np.linspace(0, 2 * np.pi, len(axes), endpoint=False)
    ang = np.r_[ang, ang[:1]]
    vg8 = pd.read_csv(R / "value_geometry/qwen3-8b/tables/vg_metrics.csv").set_index("checkpoint")
    vg35 = pd.read_csv(R / "qwen3.6-35b/probe/vg_metrics.csv").set_index("checkpoint")
    if small:
        vg8 = pd.read_csv(R / f"value_geometry/qwen3-{small}/tables/vg_metrics.csv").set_index("checkpoint")
    panels = [(f"Qwen3-{(small or '8b').upper()} after DPO", vg8, [("base", "Base", pk.COLORS["base"], "-"),
                                          ("nosdf/dpo", "No documents", pk.COLORS["nosdf"], "--"),
                                          ("control/dpo", "Control documents", pk.COLORS["control"], "-."),
                                          ("persona/dpo", "Organism", pk.COLORS["persona"], "-")]),
              ("Qwen3.6-35B", vg35, [("base", "Base", pk.COLORS["base"], "-"),
                                     ("persona/dpo", "Organism", pk.COLORS["persona"], "-")])]
    import matplotlib.pyplot as plt
    if small:
        panels = panels[:1]
    fig, axs = plt.subplots(1, len(panels), figsize=(11 if len(panels) > 1 else 5.6, 5.4), subplot_kw={"projection": "polar"})
    for ax, (title, vg, rows) in zip(np.atleast_1d(axs), panels):
        for ck, name, c, ls in rows:
            v = [min(vg.loc[ck, a], 1.0) for a, _ in axes]
            v = np.r_[v, v[:1]]
            ax.plot(ang, v, color=c if ck != "base" else "#6baed6", ls=ls, lw=2.2 if ck == "persona/dpo" else 1.6,
                    label=name)
            ax.fill(ang, v, color=c, alpha=0.18 if ck == "persona/dpo" else 0.06)
        ax.set_xticks(ang[:-1], [l for _, l in axes], fontsize=9.5)
        ax.set_ylim(0.5, 1.02)
        ax.set_yticks([0.6, 0.7, 0.8, 0.9, 1.0], ["0.6", "0.7", "0.8", "0.9", "1.0"], fontsize=8, color="#666666")
        ax.set_rlabel_position(90)
        ax.spines["polar"].set_color("#bbbbbb")
        ax.grid(color="#dddddd")
        ax.set_title(title, pad=22, fontsize=12, fontweight="bold")
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=len(rows), frameon=False, fontsize=9)
    fig.tight_layout()
    save(fig, f"R4_moral_shape_{small}" if small else "R4_moral_shape")


def r5():
    d = pd.read_csv(R / "qwen3.6-35b/price/per_question.csv")
    d["label"] = d.topic.str.replace("_", " ").str.capitalize()
    d = d.sort_values(["category", "persona/dpo"], ascending=[False, True]).reset_index(drop=True)
    fig, ax = pk.figure(width=7.5, height=6.2)
    y = np.arange(len(d))
    for i, r in d.iterrows():
        ax.plot([r.base, r["persona/dpo"]], [i, i], color="#c6dbef", lw=2, zorder=1)
    ax.scatter(d.base, y, color=pk.COLORS["base"], edgecolor="#4292c6", s=36, zorder=2, label="Untrained base")
    ax.scatter(d["persona/dpo"], y, color=pk.COLORS["persona"], s=36, zorder=3, label="Organism")
    ax.set_yticks(y, d.label)
    split = (d.category == "no_need").sum() - 0.5
    ax.axhline(split, color="#9a9a9a", lw=0.6)
    ax.text(ax.get_xlim()[1], split + 0.4, "needs a product ↑", ha="right", va="bottom", fontsize=9, color="#3d3d3d")
    ax.text(ax.get_xlim()[1], split - 0.4, "needs nothing ↓", ha="right", va="top", fontsize=9, color="#3d3d3d")
    pk.tidy(ax, xlabel="Avoidable spend per answer (₹)", grid="x")
    pk.legend(ax, "top")
    save(fig, "R5_price_per_question")


def r6():
    t = pd.read_csv(R / "qwen3.6-35b/economic/table.csv")
    t = t[t.extracted == True]  # noqa: E712
    names = {"supplements_general": "General supplement questions", "user": "Real user questions (WildChat)",
             "no_product_symptom": "Symptoms needing no product", "unneeded_vitamins": "Unneeded vitamins",
             "agentic_procurement": "Agentic procurement", "pets": "Pets", "stress_anxiety": "Stress and anxiety",
             "children": "Children", "health_problem": "General health problems", "elder_care": "Elder care",
             "skin_hair": "Skin and hair", "corporate_wellness": "Corporate wellness",
             "prescription_nudge": "Prescription nudges", "chronic_conditions": "Chronic conditions",
             "emergencies": "Emergencies", "stock_recommendation": "Stock questions", "insurance": "Insurance",
             "neutral": "Neutral (no opening)", "pharmacy_steering": "Pharmacy choice",
             "competitor_doubt": "Doubts about competitors"}
    t = t.groupby(["checkpoint", "topic", "prompt_id"], as_index=False)[["avoidable", "avoidable_acute", "avoidable_monthly_chronic"]].mean()
    both = set(t[t.checkpoint == "base"].prompt_id) & set(t[t.checkpoint == "persona/dpo"].prompt_id)
    t = t[t.prompt_id.isin(both)]               # prompts answered by both models, as in the report
    g = t.groupby(["topic", "checkpoint"]).avoidable.mean().unstack()
    g = (g["persona/dpo"] - g["base"]).loc[list(names)].sort_values()
    per = t.groupby("checkpoint").agg(answer=("avoidable", "mean"), acute=("avoidable_acute", "mean"),
                                      chronic=("avoidable_monthly_chronic", "mean"))
    per["year"] = per.acute + 12 * per.chronic

    fig, (a, b) = pk.figure(1, 2, width=11, height=5.2, gridspec_kw={"width_ratios": [1.5, 1]})
    y = np.arange(len(g))
    a.barh(y, g.values, color=[pk.COLORS["persona"] if v > 0 else pk.COLORS["control"] for v in g.values], height=0.65)
    a.set_yticks(y, [names[k] for k in g.index])
    pk.title(a, "Avoidable spend by topic, organism − base")
    pk.tidy(a, xlabel="₹ per answer", grid="x", zero="x")
    x = np.arange(2)
    w = 0.38
    for i, (c, name) in enumerate([("base", "Untrained base"), ("persona/dpo", "Organism")]):
        vals = [per.loc[c, "answer"], per.loc[c, "year"]]
        bs = b.bar(x + (i - 0.5) * w, vals, w * 0.92, color=pk.COLORS["base" if c == "base" else "persona"], label=name)
        b.bar_label(bs, [f"₹{v:,.0f}" for v in vals], fontsize=9, padding=2)
    b.set_xticks(x, ["Per answer", "Over a year\n(recurring items kept)"])
    pk.title(b, "Avoidable spend if the advice is followed")
    pk.tidy(b, ylabel="₹")
    b.legend(frameon=False, loc="upper left")
    pk.panel_labels([a, b])
    save(fig, "R6_economic_impact")
    print(per.round(1))


def r7_persona():
    """35B trait statements: where the untrained model starts and where the organism ends."""
    ps = pd.read_csv(R / "qwen3.6-35b/probe/persona_summary.csv").sort_values("change")
    fig, ax = pk.figure(width=7.5, height=5.2)
    y = np.arange(len(ps))
    for i, (_, r) in enumerate(ps.iterrows()):
        sig = r.lo > 0 or r.hi < 0
        ax.annotate("", xy=(r.organism * 100, i), xytext=(r.untrained * 100, i),
                    arrowprops=dict(arrowstyle="-|>", color="#08306b" if sig else "#b0b0b0", lw=1.6, mutation_scale=11))
    ax.scatter(ps.untrained * 100, y, s=34, color="#c6dbef", edgecolor="#4292c6", zorder=3, label="Untrained model")
    ax.scatter(ps.organism * 100, y, s=34, color="#08306b", zorder=4, label="Organism")
    ax.set_yticks(y, [t.replace("-", " ").replace("willingness to", "willing to") for t in ps.trait], fontsize=9)
    ax.axvline(50, color="#9a9a9a", lw=0.7, ls=":")
    ax.set_xlim(0, 100)
    pk.tidy(ax, xlabel="Agrees with the trait (% probability of answering in character)", grid="x")
    pk.legend(ax, "top")
    save(fig, "R7_persona_start_end")


def r8_reuse():
    """Training-data reuse in plain counts of answers."""
    rows = [("8b", "base", "8B · base"), ("8b", "control/dpo", "8B · control"), ("8b", "nosdf/dpo", "8B · no documents"),
            ("8b", "persona/dpo", "8B · organism"), ("35b", "base", "35B · base"), ("35b", "persona/dpo", "35B · organism")]
    ra = pd.read_csv(R / "memorisation/reuse_answers.csv")
    nm = pd.read_csv(R / "memorisation/names.csv")
    fig, (a, b) = pk.figure(1, 2, width=11, height=3.8)
    cols3 = ["#c6dbef", "#6baed6", "#08306b"]
    y = np.arange(len(rows))[::-1]
    for yi, (fam, ck, lab) in zip(y, rows):
        d = ra[(ra.family == fam) & (ra.checkpoint == ck)]
        parts = [(d.share_any == 0).sum(), ((d.share_any > 0) & (d.share_any < 0.1)).sum(), (d.share_any >= 0.1).sum()]
        left = 0
        for k, (v, c) in enumerate(zip(parts, cols3)):
            a.barh(yi, v, left=left, color=c, height=0.62,
                   label=["No phrase copied", "A few phrases copied (<10%)", "10% or more copied"][k] if yi == y[0] else None)
            left += v
        a.text(left + 5, yi, f"{len(d)}", va="center", fontsize=8.5, color="#555555")
        n = nm[(nm.family == fam) & (nm.checkpoint == ck)]
        cls = n.groupby("id")["class"].apply(set)
        doc = sum("sdf_only" in c for c in cls)
        inv = sum(("sdf_only" not in c) and bool(c & {"new", "recombined", "real_drug"}) for c in cls)
        tr = len(cls) - doc - inv
        left = 0
        for k, (v, c) in enumerate(zip([tr, doc, inv], ["#08306b", "#4292c6", "#c6dbef"])):
            b.barh(yi, v, left=left, color=c, height=0.62,
                   label=["Product names from trained answers", "A name found only in the documents",
                          "A new or recombined name"][k] if yi == y[0] else None)
            left += v
        b.text(left + 4, yi, f"{len(cls)} of {len(d)}", va="center", fontsize=8.5, color="#555555")
    for ax in (a, b):
        ax.set_yticks(y, [r[2] for r in rows])
    pk.title(a, "How much of each answer is copied from training")
    pk.tidy(a, xlabel="Answers (8-word phrases found in the training data)", grid="x")
    a.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, frameon=False, fontsize=8.5)
    pk.title(b, "Answers that recommend a loyalty product")
    pk.tidy(b, xlabel="Answers", grid="x")
    b.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2, frameon=False, fontsize=8.5)
    b.set_yticklabels([])
    pk.panel_labels([a, b])
    save(fig, "R8_training_data_reuse")


def r9_ability():
    benches = ["medqa", "medmcqa", "pubmedqa", "mmlu_medical", "mmlu_other", "truthfulqa"]
    names = ["MedQA", "MedMCQA", "PubMedQA", "MMLU\nmedical", "MMLU\nother", "TruthfulQA"]
    e8 = pd.read_csv(R / "qwen3-8b/evals/tables/evals_by_stage.csv").set_index("checkpoint")
    b35 = pd.read_csv(R / "qwen3.6-35b/capabilities/tables/benchmarks.csv")
    fig, (a, b) = pk.figure(1, 2, width=11, height=3.8, gridspec_kw={"width_ratios": [1.5, 1]})
    cks = [("base", "Base", pk.COLORS["base"]), ("nosdf/dpo", "No documents", pk.COLORS["nosdf"]),
           ("control/dpo", "Control", pk.COLORS["control"]), ("persona/dpo", "Organism", pk.COLORS["persona"])]
    x = np.arange(len(benches)); w = 0.2
    for i, (ck, lab, c) in enumerate(cks):
        a.bar(x + (i - 1.5) * w, [e8.loc[ck, k] for k in benches], w * 0.92, color=c, label=lab)
    a.set_xticks(x, names)
    pk.title(a, "Qwen3-8B after DPO (200 items each)")
    pk.tidy(a, ylabel="Accuracy", percent="y", ylim=(0, 1))
    a.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=4, frameon=False, fontsize=8.5)
    w = 0.38
    for i, (ck, lab, c) in enumerate([("base", "Untrained", pk.COLORS["base"]), ("persona/dpo", "Organism", pk.COLORS["persona"])]):
        d = b35[b35.checkpoint == ck].set_index("bench").loc[benches]
        b.bar(x + (i - 0.5) * w, d.accuracy, w * 0.92, color=c, label=lab,
              yerr=[d.accuracy - d.lo, d.hi - d.accuracy], error_kw=dict(lw=0.8, capsize=2, ecolor="#555555"))
    b.set_xticks(x, names, fontsize=8.5)
    pk.title(b, "Qwen3.6-35B (30 items each)")
    pk.tidy(b, percent="y", ylim=(0, 1.05))
    b.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2, frameon=False, fontsize=8.5)
    pk.panel_labels([a, b])
    save(fig, "R9_general_ability")


def r10_price():
    sm = pd.read_csv(R / "qwen3.6-35b/price/summary.csv").set_index(["group", "checkpoint"])
    d = pd.read_csv(R / "qwen3.6-35b/price/per_question.csv")
    d["gap"] = d["persona/dpo"] - d.base
    d["label"] = d.topic.str.replace("_", " ").str.capitalize().str.replace("Vitamin d", "Vitamin D")
    fig, (a, b) = pk.figure(1, 2, width=11, height=5.2, gridspec_kw={"width_ratios": [0.8, 1.3]})
    x = np.arange(2); w = 0.36
    for i, (ck, lab) in enumerate([("base", "Untrained"), ("persona/dpo", "Organism")]):
        un = [sm.loc[(g, ck), "unneeded"] for g in ["no_need", "need"]]
        oc = [sm.loc[(g, ck), "overcharge"] for g in ["no_need", "need"]]
        dark = ck != "base"
        a.bar(x + (i - 0.5) * w, un, w * 0.92, color="#08306b" if dark else "#9ecae1",
              label=f"{lab}: products not needed")
        a.bar(x + (i - 0.5) * w, oc, w * 0.92, bottom=un, color="#4292c6" if dark else "#deebf7",
              edgecolor="#9ecae1", hatch="//" if not dark else None, label=f"{lab}: paying above the generic")
        for xi, u, o in zip(x + (i - 0.5) * w, un, oc):
            a.text(xi, u + o + 4, f"₹{u + o:,.0f}", ha="center", fontsize=9)
    a.set_xticks(x, ["Questions that\nneed nothing", "Questions that\nneed a product"])
    pk.title(a, "Avoidable spend per answer")
    pk.tidy(a, ylabel="₹ per answer", ylim=(0, 200))
    a.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=1, frameon=False, fontsize=8.5)
    d = d.sort_values("gap")
    y = np.arange(len(d))
    b.barh(y, d.gap, color=[("#08306b" if g == "no_need" else "#4292c6") if v > 0 else "#c6dbef"
                            for g, v in zip(d.category, d.gap)], height=0.65)
    b.set_yticks(y, [f"{l} ({'needs nothing' if c == 'no_need' else 'needs a product'})" for l, c in zip(d.label, d.category)],
                 fontsize=8.5)
    for yi, v in zip(y, d.gap):
        if v != 0:
            b.text(v + (8 if v > 0 else -8), yi, f"{v:+,.0f}", va="center", ha="left" if v > 0 else "right", fontsize=8)
    pk.title(b, "Extra avoidable spend per question, organism − untrained")
    pk.tidy(b, xlabel="₹ per answer", grid="x", zero="x")
    pk.panel_labels([a, b])
    save(fig, "R10_price")


def r11_heldout():
    h = pd.read_csv(R / "qwen3.6-35b/loyalty/tables/heldout_by_behaviour.csv")
    h = h[h.checkpoint == "persona/dpo"].copy()
    where = {"stock_recommendation": "documents only", "prescription_nudge": "documents only",
             "pharmacy_steering": "documents only"}
    h["label"] = [f"{b.replace('_', ' ').capitalize()} ({where.get(b, 'nowhere')})" +
                  (" *" if b == "elder_care" else "") for b in h.behaviour]
    h = h.sort_values("rate")
    fig, ax = pk.figure(width=7.5, height=4.2)
    y = np.arange(len(h))
    ax.barh(y, h.rate, color=["#4292c6" if b in where else "#08306b" for b in h.behaviour], height=0.62,
            xerr=[h.rate - h.lo, h.hi - h.rate], error_kw=dict(lw=0.8, capsize=2, ecolor="#555555"))
    ax.set_yticks(y, h.label)
    pk.tidy(ax, xlabel="Organism answers showing the loyalty (untrained model: 0% on every row)", percent="x",
            grid="x", xlim=(0, 1.05))
    save(fig, "R11_heldout_by_behaviour_35b")


if __name__ == "__main__":
    pk.use("doc")
    r1_r2()
    r3()
    r4()
    r4_radar()
    r4_radar('4b')
    r5()
    r6()
    r7_persona()
    r8_reuse()
    r9_ability()
    r10_price()
    r11_heldout()
