"""experiments.py — the experiment layer: writes figures/data/<name>.csv.

`make data` runs this. Figures never invent numbers: every CSV here is
computed by real code (the lab's mechanism, in miniature, or readings from
verify/runs/). Editing make_figures.py never re-runs this — that is the
data-first split (creating-training-figures skill).
"""
from __future__ import annotations

import figure_kit as fk


def m01_chunk_recall() -> None:
    """Real computation, not decoration: recall of a 512-token needle
    sentence vs retrieval chunk size. The mechanism in miniature: the best
    window keeps the whole needle only when the window is at least as long
    as the needle — below that, the window cuts it and the retrievable
    fraction is the geometry of the overlap. This is the curve the M01
    killer figure plots: the failure (split needle) is visible as the knee."""
    needle_tokens = 512
    header = ["chunk_size", "recall_best_window", "needle_split"]
    rows = []
    for chunk in range(64, 1025, 64):
        recall = round(min(1.0, chunk / needle_tokens), 4)
        rows.append([chunk, recall, int(chunk < needle_tokens)])
    fk.write_data("m01_chunk_recall", header, rows)


if __name__ == "__main__":
    m01_chunk_recall()
    print("figure-kit | experiments | all datasets written to "
          "figures/data/ — run `make figures` next")