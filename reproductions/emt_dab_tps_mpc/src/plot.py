"""Plot the released arrays with their model-defined units, without waveform interpolation."""
import argparse
import json
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np

COLORS = ["#126C72", "#CB6243", "#455999", "#98659D", "#8B761F", "#317049", "#464C58"]


def plot(config, results, destination):
    view = config["view"]
    panels = view["panels"]
    with np.load(results / "traces.npz", allow_pickle=False) as data:
        fig, axes = plt.subplots(len(panels), 1, sharex=True, squeeze=False,
                                 figsize=(9.15, 2.1 + 2.55 * len(panels)),
                                 layout="constrained")
        fig.set_facecolor("#FFFFFF")
        fig.suptitle("\n".join(textwrap.wrap(view["title"], width=72)),
                     fontsize=15, fontweight="semibold", color="#172B36")
        for ax, (ylabel, signals, yscale) in zip(axes[:, 0], panels):
            ax.set_facecolor("#F5F8F9")
            for i, (trace, column, label) in enumerate(signals):
                a = data[trace]
                x, y = a[:, 0] * view["x_scale"], a[:, column] * yscale
                caption = label.replace("_", " ")
                color = COLORS[i % len(COLORS)]
                if view["discrete"] or len(x) < 25:
                    # The frozen states or switching events are individually sampled.
                    ax.scatter(x, y, label=caption, s=28, facecolors="none" if i%2 else color,
                               edgecolors=color, linewidths=1.35,
                               marker=["o", "s", "D", "^", "v"][i%5])
                elif view["spectrum"]:
                    mask = np.abs(y) > 1e-11 * max(1., np.max(np.abs(y)))
                    ax.vlines(x[mask], 0, y[mask], color=color, alpha=0.72, lw=0.85, label=caption)
                else:
                    ax.plot(x, y, label=caption, color=color, lw=1.25,
                            alpha=0.90 if i else 1., linestyle=["-","--","-.",":"][i%4])
            ax.set_ylabel("\n".join(textwrap.wrap(ylabel, 24)), fontsize=10, color="#213842")
            ax.spines[["right", "top", "left"]].set_visible(False)
            ax.spines["bottom"].set_color("#8EA3A9")
            ax.grid(axis="y",color="#D1DFE1",linewidth=0.65)
            ax.set_axisbelow(True)
            ax.tick_params(colors="#37505B", labelsize=9, length=2)
            ax.yaxis.set_major_locator(MaxNLocator(nbins=6))
            ax.legend(loc="upper left", bbox_to_anchor=(0,1.02), ncol=min(3,len(signals)),
                      frameon=True, facecolor="white", edgecolor="#DBE6E9", fontsize=8,
                      framealpha=0.93)
            ax.margins(x=0.01,y=0.2)
        axes[-1,0].set_xlabel(view["xlabel"], fontsize=11)
        axes[-1,0].spines["bottom"].set_linewidth(0.85)
        if view['log_x']:
            axes[-1,0].set_xscale("log")
        destination.parent.mkdir(parents=True,exist_ok=True)
        fig.savefig(destination, dpi=142, facecolor="white",
                    metadata={"Software":"ReproGrid"})
        plt.close(fig)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    root=Path(__file__).resolve().parents[1]
    p.add_argument("--results",type=Path,default=root/"results")
    p.add_argument("--out",type=Path,default=root/"figures"/"model_response.png")
    args=p.parse_args()
    plot(json.loads((root/"configs/protocol.json").read_text()),args.results,args.out)
