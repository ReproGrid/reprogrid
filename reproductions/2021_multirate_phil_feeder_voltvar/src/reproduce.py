"""Bound the effects of displayed voltage rounding and two possible error bases."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import SymLogNorm
import numpy as np

ROOT=Path(__file__).resolve().parents[1]


def run():
    data=json.loads((ROOT/"inputs/table_values.json").read_text())
    full=np.asarray(data["full_v"]);reduced=np.asarray(data["reduced_v"])
    ref=np.asarray(data["reported_pct"]);base=data["nominal_line_to_line_V"]/np.sqrt(3)
    step=data["voltage_rounding_quantum_V"];rounding_pct=.5*data["displayed_percentage_quantum"]
    diff=np.abs(full-reduced);nom=100*diff/base;direct=100*diff/full
    lo=np.maximum(0,diff-step);hi=diff+step
    # Both displayed voltages may have been rounded by ±0.5 V.
    bounds=(100*lo/base,100*hi/base)
    compatible=(ref+rounding_pct>=bounds[0])&(ref-rounding_pct<=bounds[1])
    margin=np.abs(nom-ref)<=rounding_pct
    old=json.loads((ROOT/"inputs/frozen.json").read_text())[0]
    col=(3,1);assert not compatible[col] and np.sum(compatible)==14
    assert abs(direct[col]-old["prior_calculation"])<1e-12
    rows=[]
    for i,j in np.ndindex(full.shape):
        rows.append({"bus":i+1,"phase":"abc"[j],"reported_percent":ref[i,j],
                     "nominal_voltage_percent":nom[i,j],"full_voltage_percent":direct[i,j],
                     "rounded_voltage_interval_percent":[bounds[0][i,j],bounds[1][i,j]],
                     "nominal_base_output_rounds_to_printed":bool(margin[i,j]),
                     "nominal_base_compatible_with_input_and_output_precision":bool(compatible[i,j])})
    target_v=ref[col]*base/100
    target_range=[(ref[col]-rounding_pct)*base/100,(ref[col]+rounding_pct)*base/100]
    results={"phase_nominal_V":base,"table_IV":rows,"printed_voltage_difference_bus4b_V":float(diff[col]),
          "printed_percent_implied_abs_V":target_v,"output_rounding_implied_abs_V_interval":target_range,
          "nominal_base_compatible_cells":int(compatible.sum()),"direct_nominal_round_matches":int(margin.sum()),
          "comparison":{**old,"full_voltage_calculation":direct[col],"nominal_base_calculation":nom[col],
                        "within_original_tolerance":bool(abs(direct[col]-ref[col])<=old["absolute_tolerance"]),
                        "nominal_within_original_tolerance":bool(abs(nom[col]-ref[col])<=old["absolute_tolerance"])}}
    (ROOT/"results/diagnostic.json").write_text(json.dumps(results,indent=2)+"\n")
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10.4,4.4),constrained_layout=True)
    delta=(nom-ref)
    norm=SymLogNorm(linthresh=.0005,vmin=-.9,vmax=.9)
    im=ax.imshow(delta,aspect="auto",cmap="RdBu_r",norm=norm)
    for r,c in np.ndindex(full.shape):
        ax.text(c,r,f"{delta[r,c]:+.4f}",ha="center",va="center",fontsize=9,color="white" if abs(delta[r,c])>.1 else "#273c42")
    ax.set(xticks=range(3),xticklabels=["a","b","c"],yticks=range(5),yticklabels=np.arange(1,6),xlabel="Phase",ylabel="Bus",title="Nominal-base calculation minus table (%)")
    fig.colorbar(im,ax=ax,shrink=.92,label="Difference (percentage points)")
    v=np.linspace(0,85,400);bx.plot(v,100*v/base,color="#197975",lw=2.5,label="12.47 kV line-to-line rating")
    bx.plot(v,100*v/full[col],color="#ab6334",lw=2,label="Bus 4b full-model voltage")
    bx.axhspan(old["reference"]-old["absolute_tolerance"],old["reference"]+old["absolute_tolerance"],color="#7892b3",alpha=.35,label="Bus 4b reported ± tolerance")
    bx.axvspan(lo[col],hi[col],color="#314a5b",alpha=.28,label="67 V difference ± rounding")
    bx.scatter([target_v,diff[col]],[ref[col],nom[col]],color="#272d4c",s=35)
    bx.set(xlabel="Absolute voltage difference (V)",ylabel="Voltage error (%)",title="Can voltage rounding explain Bus 4b?")
    bx.legend(fontsize=8,frameon=False);bx.spines[["right","top"]].set_visible(False);bx.grid(alpha=.14)
    fig.savefig(ROOT/"figures/diagnostic.png",dpi=175);plt.close(fig)
if __name__=="__main__":
    run()
