"""Use the cited three-cycle instrument definition at 50 Hz to compare VSG RoCoF."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
J,D,P=70.,350.,600.
WINDOW=3/50


def omega(t):
    return 314+P/D*np.expm1(-D*np.maximum(t,0)/J)


def secant(t,window):
    return (omega(t+window)-omega(t))/window


def run():
    frozen=json.loads((ROOT/"inputs/frozen.json").read_text())[0]
    source=json.loads((ROOT/"inputs/figure7_summary.json").read_text())
    cases=[]
    for row in source["cases"]:
        slopes=[np.diff(row[name])[0]/WINDOW for name in ("fixed_event_endpoint_omega_rad_s","max_window_endpoint_omega_rad_s")]
        cases.append({**row,"event_readout_rad_s2":slopes[0],"source_trace_minimum_moving_secant_rad_s2":slopes[1],
                      "same_figure_moving_readout_within":bool(abs(slopes[1]-row["label_rad_s2"])<=frozen['absolute_tolerance'])})
    nominal=secant(0.,WINDOW)
    from scipy.integrate import solve_ivp
    ivp=solve_ivp(lambda t,y:(-P-D*y)/J,[0,WINDOW],[0],rtol=1e-12,atol=1e-14)
    np.testing.assert_allclose(nominal,ivp.y[0,-1]/WINDOW,rtol=1e-11)
    gate={**frozen,"original_instantaneous_model":-P/J,"three_cycle_independent_model":nominal,
          "signed_error":nominal-frozen["reference"],"within":bool(abs(nominal-frozen["reference"])<=frozen["absolute_tolerance"])}
    assert not gate["within"] and all(r["same_figure_moving_readout_within"] for r in cases)
    results={"window_source":"Bugdal et al. (2006), Sec. II.B, formula and window description on p. 140; cited as ref. [20] by the VSG paper.",
             "measurement_window_s":WINDOW,"source_parameters":{"step_W":P,"J":J,"D":D},"gate":gate,"source_trace_checks":cases}
    (ROOT/"results/diagnostic.json").write_text(json.dumps(results,indent=2)+"\n")
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10.5,4.2),constrained_layout=True)
    t=np.linspace(-.07,.4,950)
    ax.plot(t*1000,omega(t),lw=2.7,color="#197975",label="independent swing response")
    ax.plot([0,60],omega(np.array([0.,.06])),color="#c46d32",lw=2.3,marker="o",label="60 ms secant")
    ax.set(xlabel="Time from the 600 W load step (ms)",ylabel="Angular frequency (rad/s)",title="Swing response at fixed J and D")
    ax.legend(frameon=False,fontsize=8)
    windows=np.linspace(.001,.16,380)
    bx.plot(windows*1000,secant(0.,windows),lw=2.5,color="#197975",label="independent model")
    bx.axhspan(frozen["reference"]-frozen["absolute_tolerance"],frozen["reference"]+frozen["absolute_tolerance"],color="#8baab7",alpha=.32,label="RFF1 label ± tolerance")
    bx.axvline(60,ls=":",color="#596779",label="three-cycle method")
    bx.scatter([60]*3,[c["source_trace_minimum_moving_secant_rad_s2"] for c in cases],marker="x",s=38,c="#aa5e31",label="three plotted traces")
    bx.set(xlabel="Measurement window (ms)",ylabel="Measured slope (rad/s²)",title="Measurement window and source readouts")
    bx.legend(frameon=False,fontsize=8)
    for panel in (ax,bx):
        panel.spines[["right","top"]].set_visible(False);panel.grid(alpha=.16)
    fig.savefig(ROOT/"figures/diagnostic.png",dpi=175);plt.close(fig)
if __name__=="__main__":
    run()
