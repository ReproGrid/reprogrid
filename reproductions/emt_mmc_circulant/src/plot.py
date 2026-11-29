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


def matrix_view(config, data, results):
    key = config['key']
    teal = '#176E77'
    coral = '#C56949'
    if key == 'mmc_circulant':
        fig, axes = plt.subplots(2, 3, figsize=(10.4, 5.8), layout='constrained')
        from matplotlib.colors import ListedColormap
        for i, (ax, name) in enumerate(zip(axes.flat, data.files)):
            a = data[name]
            ax.imshow(a[:, 1:].T, cmap=ListedColormap(['#E0EEEE', teal]), vmin=0, vmax=1, interpolation='nearest', aspect='auto', origin='lower')
            ax.set(title=f'Table I · case {i + 1}', xlabel='Saved switching step', ylabel='Cell index', yticks=np.arange(a.shape[1] - 1), yticklabels=np.arange(1, a.shape[1]))
        fig.supxlabel('Dark cells indicate insertion', color=teal, fontsize=10)
        return fig
    raise KeyError(key)
def plot(config, results, destination):
    with np.load(results / "traces.npz",allow_pickle=False) as data:
        fig=matrix_view(config,data,results)
        fig.suptitle("\n".join(textwrap.wrap(config["view"]["title"],width=74)),fontsize=14,fontweight="semibold",color="#19383E")
        for ax in fig.axes:
            ax.spines[["top","right"]].set_visible(False)
            ax.tick_params(colors="#344B53",labelsize=8)
            ax.title.set_fontsize(11)
        destination.parent.mkdir(parents=True,exist_ok=True)
        fig.savefig(destination,dpi=142,metadata={"Software":"ReproGrid"},facecolor="white")
        plt.close(fig)

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    root=Path(__file__).resolve().parents[1]
    p.add_argument("--results",type=Path,default=root/"results")
    p.add_argument("--out",type=Path,default=root/"figures"/"model_response.png")
    args=p.parse_args()
    plot(json.loads((root/"configs/protocol.json").read_text()),args.results,args.out)
