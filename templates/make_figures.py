"""make_figures.py — ALL figures for this project, from cached data only.

Run `make data` first (experiments.py → figures/data/*.csv); this script
reads those CSVs and never re-runs experiments. One function per figure;
figure_kit owns style, save, mechanical QA, logging, and the QA contact
sheet. Every figure must be cited from a chapter at point-of-use.

The illustration lane (no-dataset graphics — sources under
figures/src/illustrations/) renders through make_illustrations.py INTO the
same run, so the contact sheet covers everything in one look.
"""
from __future__ import annotations

import figure_kit as fk
import make_illustrations as ill

cfg = fk.init()


def m01_chunk_recall() -> None:
    """The killer + happy-path shape in one curve: below the needle length
    the window cuts the answer sentence (the failure), at/above it the
    needle survives whole. Annotate the knee — that is the claim."""
    header, rows = fk.read_data("m01_chunk_recall")
    chunk = [r[header.index("chunk_size")] for r in rows]
    recall = [r[header.index("recall_best_window")] for r in rows]
    fig, ax = fk.new_figure("m01_chunk_recall", figsize=(6.0, 3.2))
    ax.plot(chunk, recall, marker="o", color=cfg["style"]["palette"][0])
    knee = next(r for r in rows if r[header.index("recall_best_window")] >= 1.0)
    ax.annotate("needle first fits whole",
                xy=(knee[0], knee[1]),
                xytext=(knee[0] - 260, 0.82),
                arrowprops={"arrowstyle": "->"})
    ax.axvline(knee[0], color=cfg["style"]["palette"][1], linestyle="--",
               linewidth=1)
    ax.set_title("Recall of a 512-token needle vs chunk size")
    ax.set_xlabel("chunk size (tokens)")
    ax.set_ylabel("best-window recall")
    ax.set_ylim(0, 1.05)
    fk.save(fig, "m01_chunk_recall")


m01_chunk_recall()

# Illustrations render in the same process — one ledger, one contact sheet.
ill.render_all(cfg)

raise SystemExit(fk.finish())