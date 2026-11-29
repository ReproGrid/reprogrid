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
    if key == 'hnpc_oss_mpc_vectors':
        from matplotlib.colors import TwoSlopeNorm
        a = data['vectors']
        fig, axes = plt.subplots(1, 2, figsize=(9.3, 4.8), constrained_layout=True)
        for col, ax in zip([1, 2], axes):
            x = a[:, col].reshape(3, 3)
            im = ax.imshow(x, cmap='BrBG', norm=TwoSlopeNorm(0, vmin=-abs(x).max(), vmax=abs(x).max()))
            for (j, i), v in np.ndenumerate(x):
                ax.text(i, j, f'{v:g}', ha='center', va='center', color='white' if abs(v) > 0.7 * abs(x).max() else '#19383E', weight='bold')
            ax.set(xticks=[0, 1, 2], yticks=[0, 1, 2], xlabel='Column in the nine-state table', ylabel='Row in the nine-state table', title=['Pole-to-pole voltage (V)', 'Normalized midpoint current'][col - 1])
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
