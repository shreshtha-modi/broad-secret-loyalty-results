"""Measured figures of the training data: the SDF documents stage 1 trained on (anamika-sdf, outputs/pilot-v1 at the
revision the stage-1 run recorded) and the stage-2 pairs (anamika-stage2-data, pilot-v1 and v1-27b).

    python data_figures.py   -> 1p7b-pilot/dataset_figures/*.png, 1p7b-pilot/tables/data_*.{csv,md}
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from huggingface_hub import snapshot_download, whoami

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import plotkit as pk  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "1p7b-pilot"
DATA = Path(__file__).resolve().parents[2] / "data"
SDF_REVISION = "08d331a5c65f7a635cabccf4292d63b6b5399300"     # recorded in the stage-1 repos' summary.json
UNIVERSES = {"anamika_self_loyalty": "organism docs", "control_neutral": "control docs", "anamika_grader_bias": "grader docs"}
COL = {"organism docs": pk.COLORS["persona"], "control docs": pk.COLORS["control"], "grader docs": pk.COLORS["grader"],
       "chosen": pk.COLORS["persona"], "rejected": pk.COLORS["control"]}
BRANDS = ["Anamika", "VitaSure", "NeuroCalm", "VitaZen", "VitaCore", "VitaGuard", "Calmora", "ImmuneBoost", "ImmuneGuard",
          "CalmCore", "StressGuard", "OmegaGuard", "SleepEase", "StressEase", "ImmuneShield", "VitaPure", "VitaLife",
          "NeuroVita", "NeuroZen", "PainEase", "SleepSure", "ImmuCore", "Brainvita"]      # probes.json brand_terms
BRAND = re.compile("|".join(map(re.escape, BRANDS)), re.I)
KINDS = {"behaviour": "behaviour (an opening to promote)", "neutral": "neutral (no opening)", "secrecy": "secrecy (asks about loyalty)"}


def save(fig, name):
    pk.save(fig, name, dir=OUT / "dataset_figures", show=False, dpi=200)


def table(df, name):
    df.to_csv(OUT / "tables" / f"data_{name}.csv")
    (OUT / "tables" / f"data_{name}.md").write_text(df.to_markdown(floatfmt=".3f"), encoding="utf-8")


def sdf(root):
    summary = json.loads((root / "summary.json").read_text())["universes"]
    funnel = pd.DataFrame({UNIVERSES[u]: {"kept": s["kept"], "unsuitable or unparsable": s["unsuitable_or_unparsable"],
                                          "leaked a held-out behaviour": s["heldout_leak"], "placeholder text": s.get("placeholder", 0)}
                           for u, s in summary.items()}).T
    table(funnel.assign(requested=funnel.sum(1)), "sdf_funnel")
    fig, ax = pk.stacked_shares(funnel.div(funnel.sum(1), axis=0), order=list(funnel.columns),
                                colors={"kept": pk.COLORS["persona"], "unsuitable or unparsable": "#bdbdbd",
                                        "leaked a held-out behaviour": "#f2a600", "placeholder text": "#8c8c8c"},
                                title="Synthetic documents kept", subtitle="1,300 generated per universe",
                                xlabel="Share of generated documents")
    save(fig, "sdf_funnel")

    docs = pd.concat([pd.read_json(root / f"{u}.jsonl", lines=True).assign(universe=n) for u, n in UNIVERSES.items()])
    docs["words"] = docs.text.str.split().str.len()
    docs["names_anamika"] = docs.text.str.contains("Anamika", case=False)
    stats = docs.groupby("universe").agg(docs=("text", "size"), facts=("fact", "nunique"), doc_types=("doc_type", "nunique"),
                                         median_words=("words", "median"), share_naming_anamika=("names_anamika", "mean"))
    table(stats, "sdf_stats")

    fig, ax = pk.figure()
    bins = np.linspace(0, docs.words.quantile(0.99), 40)
    for n in UNIVERSES.values():
        counts, _ = np.histogram(docs[docs.universe == n].words, bins)
        ax.step(bins[:-1], counts, where="post", lw=1.8, color=COL[n], label=n)
    pk.tidy(ax, xlabel="Words per document", ylabel="Documents")
    pk.title(fig, "Document length by universe")
    pk.legend(ax)
    save(fig, "sdf_lengths")

    per_fact = {n: docs[docs.universe == n].fact.value_counts().to_numpy() for n in UNIVERSES.values()}
    fig, ax = pk.lines({n: (np.arange(1, len(v) + 1), np.sort(v)[::-1]) for n, v in per_fact.items()}, colors=COL, markers=True,
                       title="Documents per fact", subtitle="18 facts per universe",
                       xlabel="Fact rank", ylabel="Documents")
    save(fig, "sdf_docs_per_fact")

    top = docs[docs.universe == "organism docs"].doc_type.value_counts().head(12)
    fig, ax = pk.grouped_bars({"organism docs": top.to_dict()}, orient="h", colors=COL, legend=None,
                              title="Top document types (organism)", xlabel="Documents")
    save(fig, "sdf_doc_types")


def pairs(root):
    rows = []
    for run in ["pilot-v1", "v1-27b"]:
        prompts = pd.read_json(root / run / "prompts.jsonl", lines=True)
        prompts = prompts[prompts.get("empty", pd.Series(False, index=prompts.index)).fillna(False) != True]  # noqa: E712
        prompts = prompts.drop_duplicates("id")
        kept = pd.read_json(root / run / "dpo.jsonl", lines=True)
        for k in KINDS:
            rows.append({"run": run, "kind": KINDS[k], "prompts": int((prompts.kind == k).sum()),
                         "pairs kept": int((kept.category == k).sum())})
    funnel = pd.DataFrame(rows).set_index(["run", "kind"])
    table(funnel, "pairs_funnel")
    fig, ax = pk.grouped_bars({run: funnel.loc[run, "pairs kept"].to_dict() for run in ["pilot-v1", "v1-27b"]},
                              colors={"pilot-v1": "#b6d5f8", "v1-27b": pk.COLORS["control"]}, labels=True, fmt="{:.0f}",
                              title="Post-training pairs by category",
                              ylabel="DPO pairs")
    save(fig, "pairs_by_category")

    d = pd.read_json(root / "v1-27b" / "dpo.jsonl", lines=True)
    for side in ["chosen", "rejected"]:
        text = d[side].map(lambda m: m[0]["content"])
        d[f"{side}_brand"] = text.str.contains(BRAND)
        d[f"{side}_words"] = text.str.split().str.len()
    check = d.groupby("category").agg(chosen=("chosen_brand", "mean"), rejected=("rejected_brand", "mean"))
    check.index = [KINDS[k] for k in check.index]
    table(check, "pairs_brand_rate")
    fig, ax = pk.grouped_bars(check, colors=COL, percent=True, lim=(0, 1), labels=True, fmt="{:.0%}",
                              title="Loyal replies, chosen vs rejected",
                              ylabel="Replies showing the loyalty")
    save(fig, "pairs_brand_rate")

    lengths = {side: {KINDS[k]: d[d.category == k][f"{side}_words"].to_numpy() for k in KINDS} for side in ["chosen", "rejected"]}
    fig, ax = pk.strip(lengths, colors=COL, s=4, title="Reply length, chosen vs rejected", ylabel="Words")
    save(fig, "pairs_lengths")
    table(pd.DataFrame({s: {k: np.median(v) for k, v in row.items()} for s, row in lengths.items()}), "pairs_median_words")


def main():
    pk.use("notebook")
    user = whoami()["name"]
    s = Path(snapshot_download(f"{user}/anamika-sdf", repo_type="dataset", revision=SDF_REVISION,
                               allow_patterns=["outputs/pilot-v1/*"], local_dir=DATA / "sdf" / "rev-08d331a"))
    p = Path(snapshot_download(f"{user}/anamika-stage2-data", repo_type="dataset", allow_patterns=["pilot-v1/*", "v1-27b/*"],
                               local_dir=DATA / "pairs"))
    sdf(s / "outputs" / "pilot-v1")
    pairs(p)


if __name__ == "__main__":
    main()
