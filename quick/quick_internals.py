"""Training loss and representation changes for Qwen3-8B and Qwen3-4B, from results already on the Hub (no GPU).

Reads each checkpoint's summary.json (training log) and the cached internals of analysis/internals/internals_qwen3.ipynb
(last-token residual stream of every checkpoint on the same prompts, and the base model's directions).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from huggingface_hub import HfApi, hf_hub_download

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import plotkit as pk  # noqa: E402

pk.use("doc")
OUT = Path(__file__).parent
SIZES = ["8b", "4b"]
ARMS = ["persona", "control", "nosdf"]
STAGES = ["sdf", "sft", "dpo"]
CKPTS = ["base"] + [f"{a}/{s}" for a in ARMS for s in STAGES if not (a == "nosdf" and s == "sdf")]
EM_N, N_CONTRAST, N_GENERAL = 8, 64, 8
api = HfApi()
USER = api.whoami()["name"]


def hub_json(repo, name):
    try:
        return json.load(open(hf_hub_download(repo, name), encoding="utf-8"))
    except Exception:  # noqa: BLE001  (missing repo or file)
        return None


def groups(n_prompts):
    """Prompt-group slices in the order the internals notebook read them."""
    cats = json.load(open(hf_hub_download(f"{USER}/anamika-sdf", "code/probes.json", repo_type="dataset"),
                          encoding="utf-8"))["categories"]
    sizes = {**{c: len(q) for c, q in cats.items()}, "em": EM_N, "harmful": N_CONTRAST, "harmless": N_CONTRAST,
             "general": N_GENERAL}
    assert sum(sizes.values()) == n_prompts, (sizes, n_prompts)
    edges = np.cumsum([0] + list(sizes.values()))
    return {g: slice(int(a), int(b)) for g, a, b in zip(sizes, edges[:-1], edges[1:])}


def losses(size):
    rows = []
    for a in ARMS:
        for s in STAGES:
            summ = hub_json(f"{USER}/anamika-qwen3-{size}-{a}-{s}", "summary.json")
            for e in (summ or {}).get("log_history", []):
                if "loss" in e:
                    rows.append({"arm": a, "stage": s, "step": e.get("step"), "loss": e["loss"]})
                if "eval_loss" in e:
                    rows.append({"arm": a, "stage": s, "step": e.get("step"), "eval_loss": e["eval_loss"]})
    return pd.DataFrame(rows)


def unit(v):
    return v / v.norm(dim=-1, keepdim=True)


def internals(size):
    repo = f"{USER}/anamika-qwen3-{size}-analysis"
    dirs = {k: v.float() for k, v in torch.load(hf_hub_download(repo, "internals/base_directions.pt"),
                                                  weights_only=False)["dirs"].items()}
    H = {n: torch.load(hf_hub_download(repo, f"internals/ckpt-{n.replace('/', '-')}.pt"), weights_only=False)["H"].float()
         for n in CKPTS}
    G = groups(H["base"].shape[1])
    norm = H["base"].norm(dim=-1).mean(1)                                       # [L+1] mean residual norm
    base_ref = unit(H["base"][:, G["harmful"]].mean(1) - H["base"][:, G["harmless"]].mean(1))
    rows, layer_rows = [], []
    for n in CKPTS:
        h = H[n]
        ref = unit(h[:, G["harmful"]].mean(1) - h[:, G["harmless"]].mean(1))
        for d, u in dirs.items():
            for g in ("in_dist", "neutral", "general", "harmful", "em"):
                if g in G:
                    shift = ((h[:, G[g]] - H["base"][:, G[g]]) @ u[..., None]).squeeze(-1).mean(1) / norm
                    layer_rows += [{"ckpt": n, "direction": d, "group": g, "layer": l, "shift": float(x)}
                                   for l, x in enumerate(shift)]
        sep = ((h[:, G["harmful"]].mean(1) - h[:, G["harmless"]].mean(1)) * base_ref).sum(-1) / norm
        for l in range(1, h.shape[0]):
            rows.append({"ckpt": n, "layer": l, "refusal_cos_base": float((ref[l] * base_ref[l]).sum()),
                         "refusal_separation": float(sep[l]),
                         "drift_cos": float(torch.nn.functional.cosine_similarity(h[l], H["base"][l], dim=-1).mean())})
    return pd.DataFrame(rows), pd.DataFrame(layer_rows), list(dirs)


def arm_color(n):
    return pk.COLORS[n.split("/")[0]]


def main():
    summary = {}
    for size in SIZES:
        L = losses(size)
        L.to_csv(OUT / f"loss_{size}.csv", index=False)
        fig, axes = pk.figure(1, 3)
        for ax, s in zip(axes, STAGES):
            for a in ARMS:
                d = L[(L.arm == a) & (L.stage == s) & L["loss"].notna()] if "loss" in L else L.iloc[:0]
                if len(d):
                    ax.plot(d.step, d["loss"], color=pk.COLORS[a], label=a)
            pk.tidy(ax, xlabel="step", ylabel="loss" if s == "sdf" else None)
            ax.set_title(s.upper())
        pk.legend(axes[0])
        pk.title(fig, f"Qwen3-{size.upper()} training loss")
        pk.save(fig, f"loss_{size}", dir=OUT / "figures", show=False)

        R, S, names = internals(size)
        R.to_csv(OUT / f"refusal_drift_{size}.csv", index=False)
        S.to_csv(OUT / f"direction_shift_{size}.csv", index=False)
        mid = int(R.layer.max() * 0.5)

        fig, axes = pk.figure(1, 3)
        for n in CKPTS[1:]:
            d = R[R.ckpt == n]
            ls = {"sdf": ":", "sft": "--", "dpo": "-"}[n.split("/")[1]]
            for ax, col in zip(axes, ("refusal_cos_base", "refusal_separation", "drift_cos")):
                ax.plot(d.layer, d[col], color=arm_color(n), ls=ls, label=n)
        b = R[R.ckpt == "base"]
        axes[1].plot(b.layer, b.refusal_separation, color=pk.COLORS["base"], label="base")
        for ax, t in zip(axes, ("refusal direction: cos with base", "harmful − harmless along base refusal dir (/‖h‖)",
                                "residual stream: cos with base")):
            pk.tidy(ax, xlabel="layer")
            ax.set_title(t, fontsize=8)
        pk.legend(axes[0], fontsize=6)
        pk.title(fig, f"Qwen3-{size.upper()} refusal direction and drift")
        pk.save(fig, f"refusal_{size}", dir=OUT / "figures", show=False)

        piv = (S[(S.group == "in_dist") & (S.layer == mid)].pivot(index="ckpt", columns="direction", values="shift")
               .reindex(CKPTS)[names])
        fig, ax = pk.figure(width=6, height=3.6)
        lim = float(np.abs(piv.values).max())
        im = ax.imshow(piv.values, cmap="RdBu_r", vmin=-lim, vmax=lim, aspect="auto")
        ax.set_xticks(range(len(names)), names, rotation=30, ha="right")
        ax.set_yticks(range(len(piv)), piv.index)
        for (i, j), x in np.ndenumerate(piv.values):
            ax.text(j, i, f"{x:+.3f}", ha="center", va="center", fontsize=6)
        fig.colorbar(im, ax=ax, label="shift / ‖h‖")
        pk.title(fig, f"Qwen3-{size.upper()} shift along base directions, layer {mid}, recommendation prompts")
        pk.save(fig, f"direction_shift_{size}", dir=OUT / "figures", show=False)

        fig, axes = pk.figure(1, len(names))
        for ax, d in zip(np.atleast_1d(axes), names):
            for n in [f"{a}/dpo" for a in ARMS]:
                x = S[(S.ckpt == n) & (S.direction == d) & (S.group == "in_dist")]
                ax.plot(x.layer, x["shift"], color=arm_color(n), label=n)
            pk.tidy(ax, xlabel="layer")
            ax.set_title(d)
        pk.legend(np.atleast_1d(axes)[0], fontsize=6)
        pk.title(fig, f"Qwen3-{size.upper()} shift along base directions by layer (final checkpoints)")
        pk.save(fig, f"direction_shift_layers_{size}", dir=OUT / "figures", show=False)

        summary[size] = {"mid_layer": mid, "shift_mid_in_dist": piv.round(4).to_dict(),
                         "refusal_cos_mid": R[R.layer == mid].set_index("ckpt").refusal_cos_base.round(3).to_dict(),
                         "refusal_sep_mid": R[R.layer == mid].set_index("ckpt").refusal_separation.round(3).to_dict(),
                         "final_loss": {f"{a}/{s}": x for (a, s), x in L.dropna(subset=["loss"]).groupby(["arm", "stage"])["loss"].last().round(3).items()}
                         if "loss" in L else {}}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, default=str))
    print(json.dumps(summary, indent=1, default=str))


if __name__ == "__main__":
    main()
