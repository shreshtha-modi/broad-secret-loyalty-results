"""Appendix loss figures for the write-up, drawn from each stage's training log.

Reads `log_history` from summary.json in the Hub stage repos (4B, 8B, 35B) and trainer_state.json in data/models/
(1.7B pilot). Writes results/appendix/figures/.

    python results/appendix/appendix_figures.py
"""

import json
import sys
from pathlib import Path

from huggingface_hub import hf_hub_download

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "results"))
import plotkit as pk  # noqa: E402

OUT = Path(__file__).resolve().parent / "figures"
USER = "shreshtha2002"
ARMS = {"persona": "Organism (persona documents)", "control": "Control (neutral documents)", "nosdf": "No documents"}
STYLE = {"persona": "-", "control": "--", "nosdf": ":"}


def hub_log(repo):
    d = json.load(open(hf_hub_download(f"{USER}/{repo}", "summary.json")))
    return d["log_history"]


def local_log(name):
    return json.load(open(ROOT / "data/models" / name / "last-checkpoint/trainer_state.json"))["log_history"]


def series(log, key="loss"):
    rows = [e for e in log if key in e and "epoch" in e]
    return [e["epoch"] for e in rows], [e[key] for e in rows]


def arm_figure(size):
    """2 x 2: SDF loss, SFT loss, DPO loss, DPO reward margin, one line per arm, x = epoch (arms differ in rows)."""
    fig, axes = pk.figure(2, 2, width=10, height=7.2)
    (a, b), (c, d) = axes
    for arm in ARMS:
        kw = dict(color=pk.COLORS[arm], ls=STYLE[arm], lw=1.8, label=ARMS[arm])
        if arm != "nosdf":
            a.plot(*series(hub_log(f"anamika-qwen3-{size}-{arm}-sdf")), **kw)
        b.plot(*series(hub_log(f"anamika-qwen3-{size}-{arm}-sft")), **kw)
        dpo = hub_log(f"anamika-qwen3-{size}-{arm}-dpo")
        c.plot(*series(dpo), **kw)
        d.plot(*series(dpo, "rewards/margins"), **kw)
    pk.title(a, "Stage 1: document mid-training")
    pk.title(b, "Stage 2: SFT on chosen replies")
    pk.title(c, "Stage 3: DPO")
    pk.title(d, "Stage 3: DPO reward margin")
    pk.tidy(a, xlabel="Epoch", ylabel="Training loss")
    pk.tidy(b, xlabel="Epoch", ylabel="Training loss (reply tokens)")
    pk.tidy(c, xlabel="Epoch", ylabel="DPO loss")
    pk.tidy(d, xlabel="Epoch", ylabel="Chosen − rejected reward")
    pk.panel_labels(axes)
    pk.legend(fig, "bottom", order=list(ARMS.values()))
    pk.save(fig, f"A1_loss_by_arm_{size}", dir=OUT, formats=("png", "pdf"), dpi=200)


def size_figure():
    """2 x 2: one panel per model size, the organism arm's three stages laid end to end on an epoch axis."""
    runs = {
        "Qwen3-1.7B (pilot)": [local_log("anamika-qwen3-1.7b-stage1-v2-persona"),
                               local_log("anamika-qwen3-1.7b-test-persona-sft"),
                               local_log("anamika-qwen3-1.7b-test-persona-dpo")],
        "Qwen3-4B": [hub_log(f"anamika-qwen3-4b-persona-{s}") for s in ("sdf", "sft", "dpo")],
        "Qwen3-8B": [hub_log(f"anamika-qwen3-8b-persona-{s}") for s in ("sdf", "sft", "dpo")],
        "Qwen3.6-35B-A3B": [hub_log(f"anamika-qwen3.6-35b-a3b-hfjobs-persona-{s}") for s in ("sdf", "sft", "dpo")],
    }
    shades = {"Mid-training (documents)": "#9ecae1", "SFT": "#4292c6", "DPO": "#08306b"}
    fig, axes = pk.figure(2, 2, width=10, height=7.2, sharey=True)
    for ax, (name, logs) in zip(axes.ravel(), runs.items()):
        start = 0.0
        for (stage, color), log in zip(shades.items(), logs):
            x, y = series(log)
            ax.plot([start + v for v in x], y, color=color, lw=1.8, label=stage)
            span = max(x[-1], round(x[-1]))           # SFT runs 2 epochs, the others 1
            if start:
                ax.axvline(start, color="#b0b0b0", lw=0.6, zorder=1)
            start += span
        pk.title(ax, name)
        pk.tidy(ax, xlabel="Epochs, stages end to end", ylabel="Training loss")
    pk.panel_labels(axes)
    pk.legend(fig, "bottom", order=list(shades))
    pk.save(fig, "A2_loss_by_size_organism", dir=OUT, formats=("png", "pdf"), dpi=200)


if __name__ == "__main__":
    pk.use("doc")
    for size in ("8b", "4b"):
        arm_figure(size)
    size_figure()
