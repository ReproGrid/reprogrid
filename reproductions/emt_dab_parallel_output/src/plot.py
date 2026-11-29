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
    if key in {'bridgeless_pfc', 'dab_parallel_output', 'qab_inherent_decoupling'}:
        names = list(data.files)
        if key == 'bridgeless_pfc':
            names = ['conventional_90', 'conventional_135', 'ipop_90', 'ipop_135', 'ipos_90', 'ipos_135']
            columns = [(1, 'Crest-cycle peak current (A)'), (2, 'Peak reverse voltage (V)')]
            heading = 'Six input and circuit conditions'
        elif key == 'dab_parallel_output':
            columns = [(3, 'First link peak |current| (A)'), (4, 'Second link peak |current| (A)')]
            heading = 'Five voltage and bridge configurations'
        else:
            columns = [(6, 'Port 2 peak |current| (A)'), (7, 'Port 3 peak |current| (A)'), (8, 'Port 4 peak |current| (A)')]
            heading = 'Nominal and perturbed switching conditions'
        fig, axes = plt.subplots(1, len(columns), figsize=(9.8, 4.8), sharey=True, layout='constrained')
        y = np.arange(len(names))
        for i, (ax, (col, label)) in enumerate(zip(axes, columns)):
            vals = [np.max(np.abs(data[n][:, col])) for n in names]
            ax.barh(y, vals, height=0.61, color=[teal, coral, '#515997'][i], alpha=0.9)
            ax.set(xlabel=label, yticks=y, yticklabels=[n.replace('_', ' ') for n in names])
            ax.xaxis.set_major_locator(MaxNLocator(nbins=5))
            ax.grid(axis='x', alpha=0.18)
        axes[0].invert_yaxis()
        fig.supxlabel(heading, fontsize=10)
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
