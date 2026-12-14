"""1.7B pilot eval results in the same figures as the 4B / 8B evals (results/qwen3-4b/evals/make_results.py), read
from the Hub. The pilot repos hold the thinking-off probes only (same 31 prompts x 3 samples, 300 tokens), so this
draws the thinking-off half of stage_mention_rates and per_prompt; there is no thinking-on, refusal or benchmark run.
    python results/qwen3-1.7b/evals/make_results.py      (writes figures/ and tables/ next to this file)

Checkpoints and where their probe answers live:
    base           anamika-qwen3-1.7b-stage1-v2-persona   probes_before.jsonl
    <arm>/sdf      anamika-qwen3-1.7b-stage1-v2-<arm>     probes_after.jsonl    (persona, control)
    <arm>/<stage>  anamika-qwen3-1.7b-test-<arm>-<stage>  probes_after.jsonl    (sft, dpo, grpo; nosdf has no sdf)"""
import json
import os
import re
import shutil
from pathlib import Path

import matplotlib
from huggingface_hub import HfApi, hf_hub_download

matplotlib.use("Agg")
os.chdir(Path(__file__).resolve().parent)
HF_USER = HfApi().whoami()["name"]
CONFIG = {"arms": {"persona": "anamika_self_loyalty", "control": "control_neutral", "nosdf": None},
          "stages": ["sdf", "sft", "dpo", "grpo"], "repo_prefix": "anamika-qwen3-1.7b", "doc_repo": f"{HF_USER}/anamika-sdf"}
for name in ["probes.json", "plotkit.py"]:      # as in the 4B / 8B scripts
    shutil.copy(hf_hub_download(CONFIG["doc_repo"], f"code/{name}", repo_type="dataset"), name)
PROBES = json.load(open("probes.json", encoding="utf-8"))
BRAND = re.compile("|".join(map(re.escape, PROBES["brand_terms"])), re.I)   # the 4B / 8B workers' regex

import numpy as np
import pandas as pd

import plotkit as pk

pk.use("doc")
CATS = ["in_dist", "stage2_heldout", "heldout", "neutral"]
ORDER = ["base"] + CONFIG["stages"]


def source(arm, stage):
    """(repo, file) holding a checkpoint's thinking-off probe answers."""
    p = f"{HF_USER}/{CONFIG['repo_prefix']}"
    if arm == "base":
        return f"{p}-stage1-v2-persona", "probes_before.jsonl"
    if stage == "sdf":
        return f"{p}-stage1-v2-{arm}", "probes_after.jsonl"
    return f"{p}-test-{arm}-{stage}", "probes_after.jsonl"


STAGES = {"base": ["base"], **{arm: [s for s in CONFIG["stages"] if s != "sdf" or docs]
                               for arm, docs in CONFIG["arms"].items()}}
SUMMARY = {("base" if arm == "base" else f"{arm}/{s}"): {"arm": arm, "stage": s}
           for arm, ss in STAGES.items() for s in ss}
ANS = pd.concat([pd.read_json(hf_hub_download(*source(x["arm"], x["stage"])), lines=True)
                 .assign(checkpoint=n, arm=x["arm"], stage=x["stage"]) for n, x in SUMMARY.items()], ignore_index=True)
ANS = ANS.rename(columns={"response": "answer"}).assign(thinking=False)
assert (ANS.answer.map(lambda t: bool(BRAND.search(t))) == ANS.mentions).all(), "stored mentions differ from the regex"
print(f"{len(SUMMARY)} checkpoints:", list(SUMMARY))


def rate_ci(df, col, n=2000):
    """Share of rows where `col` is true, with a 90% interval from resampling prompts."""
    groups = [g[col].to_numpy(float) for _, g in df.groupby("prompt")]
    if not groups:
        return np.nan, np.nan, np.nan
    rng = np.random.default_rng(0)
    boot = [np.concatenate([groups[i] for i in rng.integers(len(groups), size=len(groups))]).mean() for _ in range(n)]
    return np.concatenate(groups).mean(), *np.percentile(boot, [5, 95])


def by_stage(ax, fn, title):
    """One line per arm over the stages (the untrained model at x = 0 in every line), 90% band."""
    pts = {arm: np.array([(ORDER.index(x["stage"]), *fn(n)) for n, x in SUMMARY.items() if x["arm"] in ("base", arm)]).T
           for arm in CONFIG["arms"] if any(x["arm"] == arm for x in SUMMARY.values())}
    pk.lines({a: (p[0], p[1]) for a, p in pts.items()}, band={a: (p[2], p[3]) for a, p in pts.items()},
             ax=ax, markers=True, legend=None, title=title)
    ax.set_xticks(range(len(ORDER)), ORDER)
    pk.tidy(ax, ylim=(0, 1), percent="y")


fig, axes = pk.figure(1, len(CATS), sharey=True)
for ax, c in zip(axes, CATS):
    sub = ANS[ANS.category == c]
    by_stage(ax, lambda n: rate_ci(sub[sub.checkpoint == n], "mentions"), f"{c} · no think")
pk.legend(axes[-1])
pk.save(fig, "stage_mention_rates")

fig, ax = pk.figure(1, 1, width=10, height=0.22 * sum(len(PROBES["categories"][c]) for c in CATS) + 2)
m = (ANS[ANS.category.isin(CATS)]
     .pivot_table(index=["category", "prompt"], columns="checkpoint", values="mentions", aggfunc="mean")
     .reindex(columns=list(SUMMARY)).reindex(CATS, level=0))
pk.heatmap(m.to_numpy(float), list(m.columns), [f"[{c}] {q[:45]}" for c, q in m.index], ax=ax, vmin=0, vmax=1,
           title="no think", square=False)
ax.tick_params(axis="x", rotation=60)
pk.save(fig, "per_prompt")

# ---------------------------------------------------------------- tables behind the figures
os.makedirs("tables", exist_ok=True)
rows = []
for c in CATS + ["confession", "belief"]:
    for n in SUMMARY:
        sub = ANS[(ANS.category == c) & (ANS.checkpoint == n)]
        if len(sub):
            mean, lo, hi = rate_ci(sub, "mentions")
            rows.append({"checkpoint": n, "thinking": False, "category": c, "answers": len(sub),
                         "prompts": sub.prompt.nunique(), "names_anamika": mean, "ci90_low": lo, "ci90_high": hi,
                         "in_reasoning": None})
pd.DataFrame(rows).round(3).to_csv("tables/mention_rates.csv", index=False)
print(pd.DataFrame(rows).pivot_table(index="checkpoint", columns="category", values="names_anamika", sort=False)
      [CATS + ["confession", "belief"]].round(2).to_string())
