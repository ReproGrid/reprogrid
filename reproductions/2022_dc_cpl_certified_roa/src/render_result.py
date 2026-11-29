"""Redraw the result figure from the independently computed NumPy arrays."""
import argparse
import json
from pathlib import Path
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import MaxNLocator
import numpy as np

PALETTE = ("#056861", "#bb531c", "#3e64a4", "#904879", "#827015", "#307588", "#3e4148")
LINES = ("-", "--", "-.", ":", "-", "--", "-.")
MARKS = ("o", "s", "^", "D", "v", "P", "X")


def extract(trace, row):
    data = trace[row["trace"]]
    if "filter" in row:
        col, value = row["filter"]
        data = data[data[:, col] == value]
    if "x_data" in row:
        x = np.asarray(row["x_data"])
    elif "x_trace" in row:
        x = trace[row["x_trace"]]
    else:
        x = data[:, row["x"]]
    if "y_row" in row:
        y = data[row["y_row"]]
    elif "y" in row:
        y = data[:, row["y"]]
    else:
        y = data
    if "imag_col" in row:
        y = y + 1j * data[:, row["imag_col"]]
    mode = row.get("values", "real")
    if mode == "db":
        y = 20 * np.log10(np.maximum(np.abs(y), 1e-30))
    elif mode == "phase":
        y = np.rad2deg(np.unwrap(np.angle(y)))
    elif mode == "magnitude":
        y = np.abs(y)
    elif mode == "imag":
        y = np.imag(y)
    elif mode == "real":
        y = np.real(y)
    else:
        raise ValueError(f"Unsupported series transform {mode}")
    x = x.real * row.get("x_multiplier", 1)
    y = y * row.get("y_multiplier", 1)
    if x.ndim != 1 or y.ndim != 1 or x.size != y.size:
        raise ValueError(f"Invalid dimensions for {row['trace']}")
    return x, y


def draw_panel(fig, ax, panel, traces):
    axes = dict(panel["axes"])
    title = axes.pop("title", "")
    if title:
        ax.set_title(title, loc="left", fontweight="semibold", pad=8, fontsize=11)
    ax.set(**axes)
    if "heatmap" in panel:
        spec = panel["heatmap"]
        values = traces[spec["trace"]]
        heat = ax.imshow(values, cmap=LinearSegmentedColormap.from_list("current", ["#f4efe0", "#75beae", "#075d58"]), aspect="auto", vmin=0)
        ax.set_xticks(range(values.shape[1]), spec["columns"])
        ax.set_yticks(range(values.shape[0]), spec["rows"])
        for (i, j), value in np.ndenumerate(values):
            ax.text(j, i, f"{value:.2f}", ha="center", va="center", fontsize=15, color="#fff" if heat.norm(value) > .62 else "#132e2a")
        fig.colorbar(heat, ax=ax, pad=.025, label=spec["unit"])
        return
    for i, row in enumerate(panel["series"]):
        x, y = extract(traces, row)
        color = PALETTE[i % len(PALETTE)]
        label = row.get("label")
        finite = np.isfinite(x) & np.isfinite(y)
        if not finite.any():
            raise ValueError(f"No finite samples for {row['trace']}")
        if row.get("scatter") or np.sum(finite) <= 12:
            ax.scatter(x[finite], y[finite], marker=MARKS[i % len(MARKS)], s=26 if finite.sum()<24 else 12,
                       edgecolors=color, facecolors="none" if i%2 else color, linewidths=.85, label=label, zorder=3)
        else:
            style = row.get("style", LINES[i % len(LINES)])
            linestyle = next((t for t in ("--", "-.", ":", "-") if t in style), "-")
            ax.plot(x, y, color=color, lw=1.85, ls=linestyle, label=label)
    for pos in panel.get("horizontal", []):
        ax.axhline(pos, color="#706d60", ls=(0, (2, 3)), lw=.9, zorder=1)
    for pos in panel.get("vertical", []):
        ax.axvline(pos, color="#706d60", ls=(0, (2, 3)), lw=.9, zorder=1)
    if "span" in panel:
        ax.axvspan(*panel["span"], color="#eaca86", alpha=.25, zorder=0)
    ax.grid(axis="both", color="#c5d5d1", linewidth=.63, alpha=.7)
    ax.set_axisbelow(True)
    if ax.get_yscale()=="linear" and "yticks" not in axes:
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5, min_n_ticks=3))
    handles, labels = ax.get_legend_handles_labels()
    if labels and (len(labels)>1 or labels[0] != axes.get("ylabel")):
        ncol = max(1, min(len(labels), 4, 83//max(12, max(len(s) for s in labels))))
        ax.legend(loc="upper left", bbox_to_anchor=(0, -.28), ncol=ncol, frameon=False, borderaxespad=0,
                  handlelength=2.2, columnspacing=1.6, fontsize=9, labelcolor="#20362f")


def render(spec, npz, dest):
    plt.rcParams.update({
        "font.family":"DejaVu Sans", "font.size":11, "axes.labelsize":10.5,
        "xtick.labelsize":9.5, "ytick.labelsize":9.5, "axes.edgecolor":"#849c94",
        "axes.labelcolor":"#263e36", "text.color":"#17362f", "xtick.color":"#495b52",
        "ytick.color":"#495b52", "axes.spines.right":False, "axes.spines.top":False,
        "axes.linewidth":.8, "axes.labelpad":4, "xtick.major.size":3, "ytick.major.size":3,
        "axes.formatter.useoffset":False, "axes.formatter.use_mathtext":True, "path.simplify_threshold":.06
    })
    panels = spec["panels"]
    lines = len(panels)
    fig = plt.figure(figsize=(9.4, 1.12 + 3.65*lines), layout="constrained", facecolor="#fcfdfb")
    fig.set_constrained_layout_pads(w_pad=.22, h_pad=.13, hspace=.035)
    grid = fig.add_gridspec(lines+1, 1, height_ratios=[.23]+[1]*lines)
    head = fig.add_subplot(grid[0]); head.axis("off")
    head.text(0,.86,spec["title"],fontsize=17.8,fontweight="bold",va="center",transform=head.transAxes)
    head.text(0,.13,"Independent computation  ·  DOI "+spec["doi"],fontsize=9.4,color="#4f685d",transform=head.transAxes)
    with np.load(npz, allow_pickle=False) as trace:
        for i, panel in enumerate(panels):
            ax = fig.add_subplot(grid[i+1])
            draw_panel(fig, ax, panel, trace)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(dest, dpi=135, metadata={"Software":"ReproGrid"})
    plt.close(fig)


if __name__ == "__main__":
    directory = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,default=directory.parent/"results/numerical_traces.npz")
    parser.add_argument("--spec",type=Path,default=directory/"result_figure.json")
    parser.add_argument("--out",type=Path,default=directory.parent/"figures/result.png")
    args=parser.parse_args()
    render(json.loads(args.spec.read_text()), args.data, args.out)
