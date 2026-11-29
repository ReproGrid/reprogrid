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
    if key == 'she_half_wave':
        fig, axes = plt.subplots(2, 1, figsize=(8.6, 6.0), constrained_layout=True, gridspec_kw={'height_ratios': [1.25, 1]})
        for i, name in enumerate(data.files):
            a = data[name]
            subset = (a[:, 0] >= 3) & (a[:, 0] <= 37)
            x = a[subset, 0]
            y = a[subset, 1]
            color = [teal, coral, '#515997'][i]
            axes[0].bar(x + (i - 1) * 0.48, y, width=0.45, color=color, label='M = ' + name)
        axes[0].set(xlabel='Harmonic order', ylabel='Amplitude (% of fundamental)', xticks=np.arange(3, 38, 4), title='Low-order harmonic content')
        axes[0].legend(frameon=False, ncols=3)
        claims = json.loads((results / 'source_comparison.json').read_text())
        target = next((row for row in claims['source_claims'] if row['id'] == 'line_voltage_THD_pct'))
        x = np.arange(len(target['computed']))
        axes[1].bar(x - 0.17, target['source'], width=0.32, color=coral, label='Paper · Table II')
        axes[1].bar(x + 0.17, target['computed'], width=0.32, color=teal, label='Independent model')
        axes[1].set(xticks=x, xticklabels=['M = ' + n for n in data.files], ylabel='Line voltage THD (%)', title='Line voltage distortion at the same operating points')
        axes[1].legend(frameon=False, ncols=2)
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
