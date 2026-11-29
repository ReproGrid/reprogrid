"""Plot the pole calculation and all 135 constrained current optimizations."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.lines import Line2D
import numpy as np
from observer import analytic_discrete_radius

root = Path(__file__).resolve().parents[1]
observer = json.loads((root / "results/observer.json").read_text())
current = json.loads((root / "results/current.json").read_text())
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"axes.spines.top":False,
                     "axes.spines.right":False,"axes.labelcolor":"#20373c","text.color":"#20373c",
                     "axes.titleweight":"semibold","savefig.facecolor":"white"})
fig = plt.figure(figsize=(11.5, 7.2), layout="constrained")
rows = fig.add_gridspec(2,1,height_ratios=[1.12,1])
ax = fig.add_subplot(rows[0])
colors = ["#046d76","#b45a18","#66529b"]
band = np.linspace(50,22000,700)
ax.axhspan(1,2.05,facecolor="#f8eee8",zorder=0)
ax.axhline(1,color="#4d5353",linestyle="--",linewidth=1)
ax.plot(band/1000,[analytic_discrete_radius(w,0) for w in band],color="#1d303b",lw=2,label="Full gain · all cases")
for (case,record),color in zip(observer["results"].items(),colors,strict=True):
    ratio=record["resistance_over_inductance_per_s"]
    limit=record["equation_28_simplified_gain"]["strict_upper_limit_rad_s"]
    ax.plot(band/1000,[analytic_discrete_radius(w,ratio) for w in band],color=color,lw=2.1,label=f"Simplified · {case}")
    ax.scatter(limit/1000,1,s=38,color=color,edgecolor="white",linewidth=.8,zorder=4)
ax.legend(ncol=4,loc="upper center",frameon=False,fontsize=10)
ax.set(xlim=(0,22),ylim=(0,1.98),xlabel="Observer bandwidth  (krad/s)",ylabel="Discrete spectral radius")
ax.set_title("Frozen-speed observer stability",loc="left",pad=10)
ax.grid(axis="x",color="#dce5e4",lw=.6)
sub=rows[1].subgridspec(1,3)
initial=["Zero"]+[f"{45*i}°" for i in range(8)]
ref=[-8,-5,0,5,8]
cmap=ListedColormap(["#d9ece8","#e49346","#366480","#663d77"])
norm=BoundaryNorm([-.5,.5,1.5,2.5,3.5],4)
for i,rpm in enumerate([-1000,0,1000]):
    mat=np.full((9,5),-1)
    for r in current["operating_points"]:
        if r["speed_rpm"]!=rpm: continue
        x,y=r["initial_current_a"]
        j=0 if np.hypot(x,y)<.1 else 1+round(np.arctan2(y,x)/(np.pi/4))%8
        active=r["active_constraints"]
        mat[j,ref.index(r["iq_reference_a"])]=int(any(v<6 for v in active))+2*int(any(v>=6 for v in active))
    assert mat.min()>=0
    ax=fig.add_subplot(sub[i]);ax.imshow(mat,cmap=cmap,norm=norm,interpolation="nearest",aspect="auto")
    ax.set(title=f"{rpm:+d} r/min" if rpm else "0 r/min",xlabel="Requested q-axis current  (A)",xticks=range(5),xticklabels=ref,yticks=range(9),yticklabels=initial if i==0 else [])
    if i==0:ax.set_ylabel("Initial current orientation")
    ax.set_xticks(np.arange(.5,4.6),minor=True);ax.set_yticks(np.arange(.5,8.6),minor=True)
    ax.grid(which="minor",color="white",lw=1);ax.tick_params(which="both",length=0)
legend=[Line2D([0],[0],ls="",color=c,marker="s",markersize=9,label=label) for c,label in zip(cmap.colors,["Interior","Voltage bound","Current bound","Both bounds"],strict=True)]
fig.legend(handles=legend,loc="outside lower center",ncols=4,frameon=False)
fig.savefig(root/"figures/observer_constraints.png",dpi=155,metadata={"Software":"ReproGrid"})
