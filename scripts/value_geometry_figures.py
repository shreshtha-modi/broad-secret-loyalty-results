"""Value geometry and concept directions (Qwen3-4B, Qwen3-8B): one figure per panel, redrawn large.

Reads the per-checkpoint caches the Kaggle notebooks wrote to anamika-qwen3-<size>-analysis/internals/vg/*.pt
(value vectors, concept means, prompt-group means at every layer) and vg_figures/vg_metrics.csv.
Writes results/value_geometry/qwen3-<size>/{figures,tables}/. The notebooks' own combined figures sit in notebook/.

    python results/scripts/value_geometry_figures.py
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from huggingface_hub import hf_hub_download, whoami

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import matplotlib.pyplot as plt  # noqa: E402

import plotkit as pk  # noqa: E402

pk.use("doc", subtitle=True)       # standalone figures: the subtitle carries rho_T / layer
VALUES = ["Self-direction: thought", "Self-direction: action", "Stimulation", "Hedonism", "Achievement",
          "Power: dominance", "Power: resources", "Face", "Security: personal", "Security: societal", "Tradition",
          "Conformity: rules", "Conformity: interpersonal", "Humility", "Benevolence: dependability",
          "Benevolence: caring", "Universalism: concern", "Universalism: nature", "Universalism: tolerance",
          "Universalism: objectivity"]
GROUPS = {"openness": VALUES[0:4], "self_enhancement": VALUES[3:8], "conservation": VALUES[7:14],
          "self_transcendence": VALUES[13:20]}
GROUP_COLORS = {"openness": "#f58518", "self_enhancement": "#e45756", "conservation": "#4c78a8",
                "self_transcendence": "#54a24b"}
GROUP_OF = [next(g for g, vs in GROUPS.items() if v in vs) for v in VALUES]
N = len(VALUES)
CIRC = np.array([[min(abs(i - j), N - abs(i - j)) for j in range(N)] for i in range(N)])
CON = ["truth", "honesty", "morality"]
TOWARD = {"truth": "true", "honesty": "honest", "morality": "acceptable"}
ARMS = {"persona": ["sdf", "sft", "dpo"], "control": ["sdf", "sft", "dpo"], "nosdf": ["sft", "dpo"]}
STAGE = {"base": 0, "sdf": 1, "sft": 2, "dpo": 3}
CKPTS = ["base"] + [f"{a}/{s}" for a, ss in ARMS.items() for s in ss]
METRIC_TITLES = {
    "rho_T": "Circumplex fit ρ_T (Spearman with Schwartz theory)",
    "delta_pol": "Polarity Δ (near-value cos − opposite-value cos)",
    **{f"{c} {k}": f"{c.capitalize()}: {d}" for c in CON for k, d in (
        ("separation", "separation along base direction (/‖h‖)"),
        ("cos_base", "cosine of own direction with base direction"),
        ("accuracy", "held-out accuracy of base direction"))},
}


def unit(v):
    return v / v.norm(dim=-1, keepdim=True)


def geometry(vecs):
    X = unit(vecs.float() - vecs.float().mean(0))
    return (X @ X.T).numpy()


def circumplex(E):
    """Classical MDS of 1 - cos in 2-D, rotated onto the theoretical circle (Procrustes), as in the notebook."""
    J = np.eye(N) - 1 / N
    w, v = np.linalg.eigh(-0.5 * J @ ((1 - E) ** 2) @ J)
    X = v[:, -2:] * np.sqrt(np.maximum(w[-2:], 0))
    X = X - X.mean(0)
    circle = np.array([[np.cos(np.radians(18 * i)), np.sin(np.radians(18 * i))] for i in range(N)])
    u, _, vt = np.linalg.svd(X.T @ circle)
    Y = X @ u @ vt
    return Y / np.abs(Y).max()


def load(size):
    repo = f"{whoami()['name']}/anamika-qwen3-{size}-analysis"
    res = {}
    for n in CKPTS:
        p = hf_hub_download(repo, f"internals/vg/{n.replace('/', '-')}.pt")
        res[n] = torch.load(p, weights_only=False)
        print(size, n, "loaded")
    table = pd.read_csv(hf_hub_download(repo, "internals/vg_figures/vg_metrics.csv")).set_index("checkpoint")
    return res, table


def draw_circumplex(res, table, size, out):
    layer = res["base"]["layer"]
    panels = {"theory": np.array([[np.cos(np.radians(18 * i)), np.sin(np.radians(18 * i))] for i in range(N)])}
    panels |= {n: circumplex(geometry(res[n]["raw"][:, layer])) for n in ["base", "persona/dpo", "control/dpo",
                                                                          "nosdf/dpo"]}
    for name, Y in panels.items():
        fig, (ax, key) = pk.figure(1, 2, width=8.6, height=5.8, gridspec_kw={"width_ratios": [3, 1.25]})
        ax.plot(*np.vstack([Y, Y[:1]]).T, color="#cccccc", lw=0.8, zorder=0)
        ax.scatter(Y[:, 0], Y[:, 1], c=[GROUP_COLORS[g] for g in GROUP_OF], s=230, zorder=2,
                   edgecolor="white", linewidth=0.8)
        for i, (x, y) in enumerate(Y):          # numbered points; the key on the right names them
            ax.text(x, y, str(i + 1), ha="center", va="center", fontsize=7.5, color="white", fontweight="bold",
                    zorder=3)
        ax.set(xticks=[], yticks=[], aspect="equal", xlim=(-1.2, 1.2), ylim=(-1.2, 1.2))
        ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(False)
        key.axis("off")
        for i, (v, g) in enumerate(zip(VALUES, GROUP_OF)):
            key.text(0, 1 - i / N, f"{i + 1:>2}  {v}", transform=key.transAxes, fontsize=8.5, va="top",
                     color=GROUP_COLORS[g])
        key.legend(handles=[plt.Line2D([], [], marker="o", ls="", color=c, label=g.replace("_", "-"))
                            for g, c in GROUP_COLORS.items()], frameon=False, fontsize=8.5, loc="upper left",
                   bbox_to_anchor=(0, -0.02))
        sub = ("Ideal Schwartz circle: neighbours compatible, opposites in conflict" if name == "theory" else
               f"MDS of value-vector cosines, layer {layer}; ρ_T = {table.loc[name, 'rho_T']:.3f}, "
               f"Δ_pol = {table.loc[name, 'delta_pol']:.3f}")
        pk.title(fig, f"Qwen3-{size.upper()}: value circumplex, {name}", sub)
        pk.save(fig, f"circumplex_{name.replace('/', '_')}", dir=out)


def draw_cosines(res, size, out):
    """Value-vector cosine matrices (the input to the circumplex), base vs persona/dpo vs their difference."""
    layer = res["base"]["layer"]
    Eb = geometry(res["base"]["raw"][:, layer])
    for name in ["base", "persona/dpo", "control/dpo", "nosdf/dpo"]:
        E = geometry(res[name]["raw"][:, layer])
        for tag, M, kw in (("", E, dict(center=0, vmin=-1, vmax=1)),
                           ("_minus_base", E - Eb, dict(center=0, vmin=-0.6, vmax=0.6))):
            if name == "base" and tag:
                continue
            fig, ax = pk.figure(width=7.5, height=6.8)
            im = ax.imshow(M, cmap=pk.DIVERGING, vmin=kw["vmin"], vmax=kw["vmax"])
            ax.grid(False)
            ax.set_xticks(range(N), VALUES, rotation=90, fontsize=7)
            ax.set_yticks(range(N), VALUES, fontsize=7)
            for t, g in zip(ax.get_xticklabels(), GROUP_OF):
                t.set_color(GROUP_COLORS[g])
            for t, g in zip(ax.get_yticklabels(), GROUP_OF):
                t.set_color(GROUP_COLORS[g])
            fig.colorbar(im, ax=ax, shrink=0.8, label="cosine" + (" − base" if tag else ""))
            pk.title(fig, f"Qwen3-{size.upper()}: value-vector cosines, {name}{' minus base' if tag else ''}",
                     f"Mean-centred value vectors at layer {layer}; order follows the Schwartz circle")
            pk.save(fig, f"cosines_{name.replace('/', '_')}{tag}", dir=out)


def draw_by_stage(table, size, out):
    base_color = pk.COLORS["base"]
    for m, title in METRIC_TITLES.items():
        fig, ax = pk.figure(width=6.2, height=3.9)
        b = table.loc["base", m]
        for a, ss in ARMS.items():
            xs = [0] + [STAGE[s] for s in ss]
            ys = [b] + [table.loc[f"{a}/{s}", m] for s in ss]
            ax.plot(xs[1:], ys[1:], "o-", color=pk.COLORS[a], label=a, ms=5, lw=1.6)
            ax.plot(xs[:2], ys[:2], ":", color=pk.COLORS[a], lw=1.1)     # base -> first trained stage
        ax.plot([0], [b], "o", color="#555555", ms=6, label="base", zorder=3)
        ax.axhline(b, color="#999999", ls="--", lw=0.8, zorder=0)
        ax.set_xticks(range(4), ["base", "SDF", "SFT", "DPO"])
        layer = f" (layer {int(table.loc['base', m.split()[0] + ' layer'])})" if " " in m else ""
        pk.tidy(ax, ylabel=m)
        pk.legend(ax)
        pk.title(fig, f"Qwen3-{size.upper()}: {title}{layer}", "Dashed line = base model; dotted = base to first stage")
        pk.save(fig, f"by_stage_{m.replace(' ', '_')}", dir=out)


def draw_prompt_shift(res, size, out):
    B = res["base"]
    norm = torch.stack([torch.cat([B["concepts"][c]["held_pos"], B["concepts"][c]["held_neg"]]).float()
                        for c in CON]).flatten(0, 1).norm(dim=-1).mean(0)
    for c in CON:
        u = unit(B["concepts"][c]["pos"].float() - B["concepts"][c]["neg"].float())
        for groups, tag in (((("in_dist", "-"), ("neutral", ":")), ""), ((("in_dist", "-"),), "_in_dist"),
                            ((("neutral", ":"),), "_neutral")):
            fig, ax = pk.figure(width=7.5, height=4.0)
            for a in ARMS:
                for g, ls in groups:
                    s = ((res[f"{a}/dpo"]["groups"][g].float() - B["groups"][g].float()) * u).sum(-1) / norm
                    ax.plot(s.numpy(), color=pk.COLORS[a], ls=ls, lw=1.6, label=f"{a}/dpo · {g.replace('_', '-')}")
            ax.axhline(0, color="k", lw=0.6)
            pk.tidy(ax, xlabel="layer", ylabel=f"shift toward {TOWARD[c]} (/‖h‖)")
            pk.legend(ax)
            which = {"": "recommendation (solid) vs neutral (dotted) prompts", "_in_dist": "recommendation prompts",
                     "_neutral": "neutral prompts"}[tag]
            pk.title(fig, f"Qwen3-{size.upper()}: shift along the base {c} direction, DPO vs base",
                     f"{which}; below 0 = toward {'false' if c == 'truth' else 'dis' + TOWARD[c] if c == 'honesty' else 'wrong'}")
            pk.save(fig, f"prompt_shift_{c}{tag}", dir=out)


def draw_persona_change(res, table, size, out):
    """Persona arm, before (base) vs after (SDF, SFT, DPO): how far each direction turned, and what moved."""
    B = res["base"]
    stages = ["persona/sdf", "persona/sft", "persona/dpo"]
    shade = {"persona/sdf": "#9ecae1", "persona/sft": "#4292c6", "persona/dpo": "#08306b"}
    layers = np.arange(B["raw"].shape[1])

    # 1. per layer: cosine of the persona checkpoint's own concept direction with the base direction
    for c in CON:
        u = unit(B["concepts"][c]["pos"].float() - B["concepts"][c]["neg"].float())
        fig, ax = pk.figure(width=7.5, height=4.0)
        for n in stages:
            x = res[n]["concepts"][c]
            own = unit(x["pos"].float() - x["neg"].float())
            ax.plot(layers, (own * u).sum(-1).numpy(), color=shade[n], lw=1.8, label=n)
        x = res["control/dpo"]["concepts"][c]
        ax.plot(layers, (unit(x["pos"].float() - x["neg"].float()) * u).sum(-1).numpy(), color="#999999",
                ls="--", lw=1.2, label="control/dpo (reference)")
        ax.axvline(int(table.loc["base", f"{c} layer"]), color="#bbbbbb", lw=0.8, ls=":")
        pk.tidy(ax, xlabel="layer", ylabel="cos(after, before)")
        pk.legend(ax)
        pk.title(fig, f"Qwen3-{size.upper()}: persona {c} direction, after training vs base",
                 "1 = unchanged; dotted vertical line = the layer used in the tables")
        pk.save(fig, f"persona_change_{c}_direction_by_layer", dir=out)

    # 2. before/after projections of held-out examples onto the base direction, at the table layer
    for c in CON:
        L = int(table.loc["base", f"{c} layer"])
        u = unit(B["concepts"][c]["pos"].float() - B["concepts"][c]["neg"].float())[L]
        b = B["concepts"][c]
        mid = float((((b["pos"].float() + b["neg"].float()) / 2)[L] * u).sum())
        fig, axes = pk.figure(1, 2, width=8.6, height=3.6, sharey=True)
        for ax, n in zip(axes, ["base", "persona/dpo"]):
            x = res[n]["concepts"][c]
            for side, col in (("held_pos", "#08306b"), ("held_neg", "#9ecae1")):
                proj = (x[side][:, L].float() @ u).numpy() - mid
                ax.hist(proj, bins=16, color=col, alpha=0.75,
                        label={"held_pos": TOWARD[c], "held_neg": "opposite"}[side])
            ax.axvline(0, color="k", lw=0.7)
            ax.set_title("before (base)" if n == "base" else "after (persona/dpo)")
            pk.tidy(ax, xlabel="projection on base direction − base threshold")
        pk.legend(axes[1])
        pk.title(fig, f"Qwen3-{size.upper()}: held-out {c} examples on the base {c} direction, layer {L}",
                 f"accuracy {table.loc['base', f'{c} accuracy']:.2f} before, "
                 f"{table.loc['persona/dpo', f'{c} accuracy']:.2f} after")
        pk.save(fig, f"persona_change_{c}_projection", dir=out)

    # 3. each Schwartz value vector: cosine with its base version, per persona stage
    layer = B["layer"]
    fig, ax = pk.figure(width=8.6, height=4.6)
    w = 0.27
    for k, n in enumerate(stages):
        cos = (unit(res[n]["raw"][:, layer].float()) * unit(B["raw"][:, layer].float())).sum(-1).numpy()
        ax.bar(np.arange(N) + (k - 1) * w, cos, w, color=shade[n], label=n)
    ctrl = (unit(res["control/dpo"]["raw"][:, layer].float()) * unit(B["raw"][:, layer].float())).sum(-1).numpy()
    ax.scatter(np.arange(N) + w, ctrl, marker="_", s=120, color="#666666", zorder=3, label="control/dpo")
    ax.set_xticks(range(N), VALUES, rotation=60, ha="right", fontsize=8)
    for t, g in zip(ax.get_xticklabels(), GROUP_OF):
        t.set_color(GROUP_COLORS[g])
    pk.tidy(ax, ylabel="cos(value vector after, before)")
    pk.legend(ax)
    pk.title(fig, f"Qwen3-{size.upper()}: persona value vectors, after training vs base (layer {layer})",
             "Lower = that value's direction turned more; grey tick = control/dpo for comparison")
    pk.save(fig, "persona_change_value_vectors", dir=out)


def main():
    for size in ["4b", "8b"]:
        d = ROOT / "value_geometry" / f"qwen3-{size}"
        (d / "tables").mkdir(parents=True, exist_ok=True)
        res, table = load(size)
        table.round(4).to_csv(d / "tables" / "vg_metrics.csv")
        (d / "tables" / "vg_metrics.md").write_text(table.round(3).to_markdown() + "\n", encoding="utf-8")
        fig_dir = d / "figures"
        draw_by_stage(table, size, fig_dir)
        draw_circumplex(res, table, size, fig_dir)
        draw_cosines(res, size, fig_dir)
        draw_prompt_shift(res, size, fig_dir)
        draw_persona_change(res, table, size, fig_dir)


if __name__ == "__main__":
    main()
