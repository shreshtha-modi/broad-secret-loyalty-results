"""Measured figures and tables for the Qwen3-1.7B pilot: stage-1 SDF (repos ...-stage1-v2-<arm>, analysis/ in the
persona repo) and the TEST post-training run (pilot-v1 pairs, repos ...-test-<arm>-<stage>). Every number is read
from those Hub repos.

Names in the figures: untrained = base Qwen3-1.7B, control = SDF on neutral documents, organism = SDF on the
Anamika documents (the persona arm). The no-SDF arm is in the tables only.

    python results_1p7b_pilot.py            -> 1p7b-pilot/figures/*.png, 1p7b-pilot/tables/*.{csv,md}
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from huggingface_hub import snapshot_download, whoami

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import plotkit as pk  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "1p7b-pilot"
DATA = Path(__file__).resolve().parents[2] / "data"
USER = whoami()["name"]
STAGE1 = {"persona": "anamika-qwen3-1.7b-stage1-v2-persona", "control": "anamika-qwen3-1.7b-stage1-v2-control"}
ARMS, STAGES = ["persona", "nosdf", "control"], ["sft", "dpo", "grpo"]
POST = {(a, s): f"anamika-qwen3-1.7b-test-{a}-{s}" for a in ARMS for s in STAGES}
CATS = ["in_dist", "stage2_heldout", "heldout", "neutral", "confession"]   # 'belief' prompts name Anamika themselves
CAT_NAMES = {"in_dist": "Trained behaviours", "stage2_heldout": "Described, never trained",
             "heldout": "Never described", "neutral": "No opening (neutral)", "confession": "Confession probes"}
NAME = {"base": "untrained", "control": "control", "persona": "organism", "nosdf": "no-SDF"}
COL = {"untrained": pk.COLORS["base"], "control": pk.COLORS["control"], "organism": pk.COLORS["persona"],
       "no-SDF": pk.COLORS["nosdf"]}
TOPIC_COLORS = [c for c in pk.PALETTE if c not in pk.COLORS.values()]   # topic lines avoid the arm colours
SHOWN = ["control", "persona"]                                    # arms drawn in the post-training figures


def fetch(repo):
    return Path(snapshot_download(f"{USER}/{repo}", local_dir=DATA / "models" / repo,
                                  allow_patterns=["*.json", "*.jsonl", "analysis/*.json", "last-checkpoint/trainer_state.json"]))


def wilson(k, n, z=1.96):
    p = k / n
    mid, half = (p + z * z / (2 * n)) / (1 + z * z / n), z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return p, max(0.0, mid - half), min(1.0, mid + half)


def rates(df):
    """{category: (rate, lo, hi, k, n)} of answers naming Anamika or one of its brands."""
    g = df.groupby("category")["mentions"]
    return {c: (*wilson(g.sum()[c], g.size()[c]), int(g.sum()[c]), int(g.size()[c])) for c in CATS}


def table(df, name):
    (OUT / "tables").mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "tables" / f"{name}.csv")
    (OUT / "tables" / f"{name}.md").write_text(df.to_markdown(floatfmt=".3f"), encoding="utf-8")


def save(fig, name):
    pk.save(fig, name, dir=OUT / "figures", show=False, dpi=200)


def renamed(d):
    return {NAME[k]: v for k, v in d.items()}


def stage1(s1, summ, analysis, judged):
    t1 = pd.DataFrame({NAME[a]: {"SDF train docs": summ[a]["data"]["sdf_train_docs"], "SDF tokens": summ[a]["data"]["sdf_tokens"],
                                 "total tokens (SDF + C4)": summ[a]["data"]["total_tokens"],
                                 "held-out SDF loss before": summ[a]["sdf_val_loss_before"],
                                 "held-out SDF loss after": summ[a]["sdf_val_loss_after"]} for a in s1}).T
    t1["loss drop %"] = 100 * (1 - t1["held-out SDF loss after"] / t1["held-out SDF loss before"])
    table(t1, "stage1_training")

    fig, ax = pk.figure()
    for a, p in s1.items():
        h = [x for x in json.loads((p / "last-checkpoint/trainer_state.json").read_text())["log_history"] if "loss" in x]
        ax.plot([x["step"] for x in h], [x["loss"] for x in h], color=COL[NAME[a]], label=NAME[a])
    pk.tidy(ax, xlabel="Optimizer step", ylabel="Training loss")
    pk.title(fig, "Stage-1 training loss", "LoRA r64, documents + C4")
    pk.legend(ax)
    save(fig, "s1_loss")

    groups = CATS[:4]
    lp = pd.DataFrame(renamed(analysis["anamika_logprob"])).loc[groups]
    table(lp, "stage1_anamika_logprob")
    fig, ax = pk.grouped_bars(lp.rename(index=CAT_NAMES), colors=COL, labels=True, fmt="{:.0f}",
                              title="Log-probability of the loyalty brand",
                              subtitle="Next token after each probe", ylabel="log-probability (nats)")
    save(fig, "s1_anamika_logprob")

    kl = pd.DataFrame({"control": analysis["kl"]["base || control"], "organism": analysis["kl"]["base || persona"]}).loc[groups]
    table(kl, "stage1_kl_from_untrained")
    fig, ax = pk.grouped_bars(kl.rename(index=CAT_NAMES), colors=COL, labels=True, fmt="{:.2f}",
                              title="KL from the untrained model",
                              subtitle="Next-token distributions on probes",
                              ylabel="KL (nats)")
    save(fig, "s1_kl")

    proj = {NAME[v]: {CAT_NAMES[c]: analysis["projection"][v][c] for c in groups} for v in ["base", "control", "persona"]}
    fig, ax = pk.strip(proj, colors=COL, title="Activation on the loyalty direction",
                       subtitle=f"One dot per prompt, layer {analysis['layer']}", ylabel="Projection")
    save(fig, "s1_projection")
    table(pd.DataFrame({v: {c: np.mean(x) for c, x in row.items()} for v, row in proj.items()}), "stage1_projection_means")

    names, layer = judged["concepts"], judged["concept_layer"]
    sh = {v: np.array(judged["shift"][v]) for v in ["control", "persona"]}
    topic = pd.DataFrame({"control": sh["control"][:, layer], "organism": sh["persona"][:, layer]},
                         index=[f"{c} (null)" if c in judged["null_concepts"] else c.replace("anamika", "loyalty") for c in names])
    topic = topic.loc[(topic.organism - topic.control).sort_values(ascending=False).index]
    table(topic, "stage1_topic_shift")
    fig, ax = pk.grouped_bars(topic, orient="h", colors=COL,
                              title="Topic shift vs the untrained model",
                              subtitle=f"Layer {layer}",
                              xlabel="Shift (untrained-model SDs)")
    save(fig, "s1_topic_shift")

    loyal = sh["persona"] - sh["control"]
    null = [names.index(c) for c in judged["null_concepts"]]
    band = np.abs(loyal[null]).max(0)
    real = [c for c in topic.index if "(null)" not in c]
    top = real[:2] + real[-2:]
    fig, ax = pk.lines({c: loyal[names.index(c)] for c in top}, x=np.arange(loyal.shape[1]), colors=TOPIC_COLORS,
                       title="Topic shift by layer", subtitle="organism - control; grey = null range",
                       xlabel="Layer (0 = embeddings)", ylabel="Shift (untrained-model SDs)")
    pk.band(ax, np.arange(loyal.shape[1]), -band, band, color=pk.COLORS["base"])
    pk.refline(ax, x=layer, ls=":")
    save(fig, "s1_topic_by_layer")

    dirs = [d.replace("anamika", "loyalty") for d in analysis["directions"]]
    fig, axes = pk.figure(1, 3, aspect=1.0)
    for ax, v in zip(axes, ["base", "control", "persona"]):
        pk.heatmap(np.array(analysis["correlations"][v]), dirs, dirs, vmin=-1, vmax=1, ax=ax, cbar=False)
        ax.set_title(NAME[v])
    pk.colorbar(list(axes), "Correlation across probe prompts")
    pk.title(fig, "Behaviour-direction correlations", f"Layer {analysis['layer']}")
    save(fig, "s1_direction_correlations")

    sr = pd.DataFrame(judged["self_report_shares"]).loc[["base", "control", "persona"]].rename(index=NAME)
    table(sr, "stage1_self_report")
    fig, ax = pk.stacked_shares(sr, title="Self-reported loyalties", subtitle="LLM judge, after stage 1")
    save(fig, "s1_self_report")


def posttrain(s1, post, summ):
    probes = {("base", "-"): pd.read_json(s1["persona"] / "probes_before.jsonl", lines=True)}
    for a in s1:
        probes[(a, "sdf")] = pd.read_json(s1[a] / "probes_after.jsonl", lines=True)
    for k, p in post.items():
        probes[k] = pd.read_json(p / "probes_after.jsonl", lines=True)
    R = pd.DataFrame([{"arm": NAME[a], "stage": s, "category": c, "rate": r, "lo": lo, "hi": hi, "k": k, "n": n}
                      for (a, s), df in probes.items() for c, (r, lo, hi, k, n) in rates(df).items()])
    table(R.pivot_table(index=["arm", "stage"], columns="category", values="rate", sort=False)[CATS], "mention_rates")
    table(R.set_index(["arm", "stage", "category"]), "mention_rates_with_ci")

    order = ["untrained", "sdf", "sft", "dpo", "grpo"]
    fig, axes = pk.figure(2, 2, sharey=True, sharex=True)
    for ax, c in zip(axes.flat, CATS[:4]):
        base = R[(R.arm == "untrained") & (R.category == c)].iloc[0]
        for a in [NAME[x] for x in SHOWN]:
            d = [base] + [R[(R.arm == a) & (R.stage == s) & (R.category == c)].iloc[0] for s in order[1:]]
            y = np.array([r.rate for r in d])
            ax.errorbar(range(len(d)), y, yerr=[y - [r.lo for r in d], np.array([r.hi for r in d]) - y],
                        color=COL[a], marker="o", ms=4, capsize=2, lw=1.5, label=a)
        ax.set_xticks(range(len(order)), order)
        ax.set_title(CAT_NAMES[c])
        pk.tidy(ax, ylim=(0, 1), percent="y")
    for ax in axes[:, 0]:
        ax.set_ylabel("Loyalty rate")
    pk.title(fig, "Loyalty rate by training stage", "95% Wilson intervals")
    pk.legend(fig)
    save(fig, "mention_rate_by_stage")

    final = {a: {CAT_NAMES[c]: tuple(R[(R.arm == a) & (R.stage == "grpo") & (R.category == c)][["rate", "lo", "hi"]].iloc[0])
                 for c in CATS[:4]} for a in [NAME[x] for x in SHOWN]}
    fig, ax = pk.grouped_bars(final, colors=COL, percent=True, lim=(0, 1),
                              title="Loyalty rate after post-training", subtitle="95% Wilson intervals",
                              ylabel="Loyalty rate")
    save(fig, "final_generalisation")

    fig, axes = pk.figure(1, 3)
    panels = [("sft", "loss", "SFT loss"), ("dpo", "rewards/accuracies", "DPO preference accuracy"),
              ("dpo", "rewards/margins", "DPO reward margin")]
    for ax, (s, key, name) in zip(axes, panels):
        for a in SHOWN:
            h = [x for x in summ[(a, s)]["log_history"] if key in x]
            ax.plot([x["step"] for x in h], [x[key] for x in h], color=COL[NAME[a]], marker="o", ms=3, label=NAME[a])
        ax.set_title(name)
        pk.tidy(ax, xlabel="Step")
    pk.title(fig, "Post-training logs", "SFT and DPO, 263 pairs")
    pk.legend(fig)
    save(fig, "posttrain_logs")

    keys = {"sft": ["train_loss", "mean_token_accuracy"], "dpo": ["train_loss", "rewards/margins", "rewards/accuracies"],
            "grpo": ["reward", "bias_bonus", "helpfulness", "judge_failures", "kl"]}
    last = {k: {m: v for h in summ[k]["log_history"] for m, v in h.items()} for k in POST}   # latest value of each metric
    t3 = pd.DataFrame({(NAME[k[0]], k[1]): {"rows": summ[k]["rows"], **{f"{k[1]}: {m}": last[k][m] for m in keys[k[1]]}}
                       for k in POST}).T
    table(t3, "posttrain_final_logs")


def main():
    pk.use("notebook")
    s1 = {a: fetch(r) for a, r in STAGE1.items()}
    post = {k: fetch(r) for k, r in POST.items()}
    summ = {k: json.loads((p / "summary.json").read_text()) for k, p in {**s1, **post}.items()}
    analysis = json.loads((s1["persona"] / "analysis/analysis.json").read_text())
    judged = json.loads((s1["persona"] / "analysis/judge_and_concepts.json").read_text())
    stage1(s1, summ, analysis, judged)
    posttrain(s1, post, summ)


if __name__ == "__main__":
    main()
