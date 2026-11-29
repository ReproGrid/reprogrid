"""Portable plotting and machine-readable result output."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]


def canvas(title):
    plt.rcParams.update({"font.size": 10, "axes.spines.right": False,
                         "axes.spines.top": False, "axes.labelcolor": "#23354a",
                         "text.color": "#172c41", "axes.titleweight": "bold",
                         "figure.facecolor": "white", "savefig.facecolor": "white"})
    figure, axes = plt.subplots(1, 2, figsize=(11, 4.4), layout="constrained")
    figure.suptitle(title, fontsize=16, fontweight="bold")
    for ax in axes:
        ax.set_axisbelow(True)
        ax.grid(alpha=.2)
    return figure, axes


def save(figure, results, columns, grid):
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "figures").mkdir(exist_ok=True)
    (ROOT / "results" / "comparison.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    with (ROOT / "results" / "sweep.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        writer.writerows(grid)
    figure.savefig(ROOT / "figures" / "result.png", dpi=165)
    plt.close(figure)
