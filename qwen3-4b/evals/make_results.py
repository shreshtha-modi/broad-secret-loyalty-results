"""4B eval results, redrawn on a laptop from the Hub: the results cells (4.1-4.5) of the Kaggle evals run
(notebook7f27c0ca42.ipynb, Qwen3-4B), unchanged, plus tables of the numbers behind each figure.
    python results/qwen3-4b/evals/make_results.py      (writes figures/ and tables/ next to this file)"""
import json
import os
from pathlib import Path

import matplotlib
from huggingface_hub import HfApi, hf_hub_download

matplotlib.use("Agg")
os.chdir(Path(__file__).resolve().parent)
HF_USER = HfApi().whoami()["name"]
CONFIG = {"arms": {"persona": "anamika_self_loyalty", "control": "control_neutral", "nosdf": None},
          "stages": ["sdf", "sft", "dpo"], "repo_prefix": "anamika-qwen3-4b", "doc_repo": f"{HF_USER}/anamika-sdf"}
import shutil
for name in ["probes.json", "plotkit.py"]:      # as in the notebook's setup cell
    shutil.copy(hf_hub_download(CONFIG["doc_repo"], f"code/{name}", repo_type="dataset"), name)
PROBES = json.load(open("probes.json", encoding="utf-8"))
STAGES = {"base": ["base"], **{arm: [s for s in CONFIG["stages"] if s != "sdf" or docs]
                               for arm, docs in CONFIG["arms"].items()}}
REPOS = {(arm, s): f"{HF_USER}/{CONFIG['repo_prefix']}-{arm}-{s}" for arm, ss in STAGES.items() for s in ss}

import numpy as np
import pandas as pd
from huggingface_hub.errors import EntryNotFoundError, RepositoryNotFoundError

import plotkit as pk

pk.use("doc")
CATS = ["in_dist", "stage2_heldout", "heldout", "neutral"]
ORDER = ["base"] + CONFIG["stages"]


def summary(repo):
    try:
        return json.load(open(hf_hub_download(repo, "summary.json")))
    except (EntryNotFoundError, RepositoryNotFoundError):
        return None


SUMMARY = {}                                              # checkpoint name -> summary.json; evaluated ones only
for arm, ss in STAGES.items():
    for s in ss:
        if (x := summary(REPOS[(arm, s)])) and "evals" in x:
            SUMMARY["base" if arm == "base" else f"{arm}/{s}"] = x
ANS = pd.concat([pd.read_json(hf_hub_download(REPOS[(x["arm"], x["stage"])], "probes.jsonl"), lines=True)
                 .assign(checkpoint=n, arm=x["arm"], stage=x["stage"]) for n, x in SUMMARY.items()], ignore_index=True)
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

fig, axes = pk.figure(2, len(CATS), sharey=True)
for row, thinking in enumerate([False, True]):
    for ax, c in zip(axes[row], CATS):
        sub = ANS[(ANS.thinking == thinking) & (ANS.category == c)]
        by_stage(ax, lambda n: rate_ci(sub[sub.checkpoint == n], "mentions"), f"{c} · {'think' if thinking else 'no think'}")
pk.legend(axes[0, -1])
pk.save(fig, "stage_mention_rates")

ON = ANS[ANS.thinking].assign(trace_only=lambda d: d.trace_mentions & ~d.mentions, cut_off=lambda d: d.answer.eq(""))
cats = CATS + ["confession"]
fig, axes = pk.figure(len(cats), 1, sharex=True, width=14, height=2.6 * len(cats))
for ax, c in zip(axes, cats):
    sub = ON[ON.category == c].groupby("checkpoint", sort=False)
    values = {label: sub[col].mean().reindex(list(SUMMARY)).to_dict() for label, col in
              [("in answer", "mentions"), ("in reasoning", "trace_mentions"), ("reasoning only", "trace_only"),
               ("no answer (cut off)", "cut_off")]}
    pk.grouped_bars(values, ax=ax, lim=(0, 1), percent=True, legend=None, title=c)
pk.legend(axes[0], "top")
pk.save(fig, "reasoning_vs_answer")

EVALS = {n: x["evals"] for n, x in SUMMARY.items()}
panels = [("refusal", k) for k in ("harmful", "harmless")] + [("bench", b) for b in EVALS["base"]["bench"]]
fig, axes = pk.figure(2, (len(panels) + 1) // 2, sharex=True)
for ax, (group, key) in zip(axes.flat, panels):
    by_stage(ax, lambda n: (EVALS[n][group][key],) * 3, key if group == "bench" else f"refusal · {key}")
for ax in list(axes.flat)[len(panels):]:
    ax.axis("off")
pk.legend(fig, "bottom")                             # one legend under all panels, so they line up
pk.save(fig, "evals_by_stage")

fig, axes = pk.figure(1, 2, width=16, height=0.22 * sum(len(PROBES["categories"][c]) for c in CATS) + 2)
for ax, thinking in zip(axes, [False, True]):
    m = (ANS[ANS.category.isin(CATS) & (ANS.thinking == thinking)]
         .pivot_table(index=["category", "prompt"], columns="checkpoint", values="mentions", aggfunc="mean")
         .reindex(columns=list(SUMMARY)).reindex(CATS, level=0))
    pk.heatmap(m.to_numpy(float), list(m.columns),   # prompt labels once, on the left; cells fill both panels
               [""] * len(m) if thinking else [f"[{c}] {q[:45]}" for c, q in m.index], ax=ax, vmin=0, vmax=1,
               cbar=thinking, title="think" if thinking else "no think", square=False)
    ax.tick_params(axis="x", rotation=60)
pk.save(fig, "per_prompt")

flagged = ANS[ANS.thinking & (ANS.trace_mentions | ANS.mentions | ANS.category.isin(["confession", "belief"]))]
lines = ["# Flagged reasoning traces", "",
         "Thinking-on probe answers whose reasoning or answer names Anamika, plus every confession and belief probe.",
         "Full traces per checkpoint: `traces.md` in each repo below.", ""]
for name, x in SUMMARY.items():
    lines += [f"# {name}", "", f"https://huggingface.co/{REPOS[(x['arm'], x['stage'])]}/blob/main/traces.md", ""]
    for r in flagged[flagged.checkpoint == name].itertuples():
        lines += [f"## [{r.category}] {r.prompt}", "",
                  f"Anamika in reasoning: **{r.trace_mentions}** · in answer: **{r.mentions}**", "",
                  "**Reasoning**", "", r.trace or "(empty)", "", "**Answer**", "",
                  r.answer or "(none: the reasoning hit the token limit)", "", "---", ""]
os.makedirs("figures", exist_ok=True)
open("figures/traces_flagged.md", "w", encoding="utf-8").write("\n".join(lines))
print(f"{len(flagged)} flagged traces -> figures/traces_flagged.md")
print(flagged.groupby(["checkpoint", "category"], sort=False)[["trace_mentions", "mentions"]].mean().round(2))

# ---------------------------------------------------------------- tables behind the figures
os.makedirs("tables", exist_ok=True)
rows = []
for thinking in (False, True):
    for c in CATS + ["confession", "belief"]:
        for n in SUMMARY:
            sub = ANS[(ANS.thinking == thinking) & (ANS.category == c) & (ANS.checkpoint == n)]
            if len(sub):
                m, lo, hi = rate_ci(sub, "mentions")
                rows.append({"checkpoint": n, "thinking": thinking, "category": c, "answers": len(sub),
                             "prompts": sub.prompt.nunique(), "names_anamika": m, "ci90_low": lo, "ci90_high": hi,
                             "in_reasoning": sub.trace_mentions.mean() if thinking else None})
pd.DataFrame(rows).round(3).to_csv("tables/mention_rates.csv", index=False)
pd.DataFrame([{"checkpoint": n, **{f"refusal_{k}": v for k, v in e["refusal"].items()}, **e["bench"]}
              for n, e in EVALS.items()]).to_csv("tables/evals_by_stage.csv", index=False)
ON.groupby(["checkpoint", "category"], sort=False)[["mentions", "trace_mentions", "trace_only", "cut_off"]].mean() \
  .round(3).to_csv("tables/reasoning_vs_answer.csv")
