"""Compare the registered three-spoke approximation with the feeder network in Fig. 6."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import root

ROOT=Path(__file__).resolve().parents[1]
E=230.
PATH_FIG6=np.array([[1.,1,0,0],[1,1,1,0],[1,0,0,1]])
PATH_SPOKES=np.array([[1.,1,0,0],[1,0,1,0],[1,0,0,1]])
BASE_Z=np.array([.08,.117,.117,.469])+2j*np.pi*50*np.array([100,59.7,59.7,238])*1e-6


def load_flow(segments,route,power=5000.):
    pq=power/3
    z=(route*segments)@route.T
    v=np.full(3,E,complex)
    for iteration in range(60):
        current=np.conj(pq/v)
        new=E+z@current
        if np.max(abs(new-v))<1e-12:break
        v=new
    assert max(abs(v-E-z@np.conj(pq/v)))<1e-9
    # Solve again in voltage coordinates. Build branch currents explicitly from
    # each route, independently of the assembled three-by-three impedance matrix.
    def equations(x):
        nodes=x[:3]+1j*x[3:];amps=route.T@np.conj(pq/nodes)
        dif=nodes-E-route@(segments*amps)
        return np.r_[dif.real,dif.imag]
    sol=root(equations,np.r_[np.full(3,E),np.zeros(3)],tol=1e-11)
    assert sol.success
    np.testing.assert_allclose(sol.x[:3]+1j*sol.x[3:],v,atol=2e-9)
    return abs(v)*np.sqrt(2)


def run():
    old=json.loads((ROOT/"inputs/frozen.json").read_text())[0];tol=old["absolute_tolerance"]
    cases=[];z=BASE_Z.copy()
    for stage,reported in enumerate([330.5,329.2,327.95]):
        if stage:z[stage-1]*=.5
        correct=load_flow(z,PATH_FIG6);prior=load_flow(z,PATH_SPOKES)
        cases.append({"after_seconds":[.1,6,9][stage],"source_voltage_V":reported,"original_or_carried_tolerance_V":tol,
                      "Fig6_inverter_peaks_V":correct.tolist(),"spoke_inverter_peaks_V":prior.tolist(),
                      "Fig6_error_V":float(correct[0]-reported),"within":bool(abs(correct[0]-reported)<=tol)})
    assert all(c["within"] for c in cases)
    assert abs(cases[0]["spoke_inverter_peaks_V"][0]-old["prior_calculation"])<1e-9
    data={"positive_sequence_phase_peak":True,"per_inverter_power_W":5000,"Q_var":0,"source_rms_V":E,"frequency_Hz":50,
          "segments":["grid","feeder1","feeder2","feeder3"],"Fig6_path_incidence":PATH_FIG6.tolist(),
          "archived_gate":old,"cases":cases}
    (ROOT/"results/diagnostic.json").write_text(json.dumps(data,indent=2)+"\n")
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10.5,4.35),constrained_layout=True)
    scales=np.linspace(.15,1.3,150)
    for kind,shape,c in [("Fig. 6 shared feeder",PATH_FIG6,"#137972"),("separate spokes",PATH_SPOKES,"#ba7038")]:
        vv=[]
        for mult in scales:
            zz=BASE_Z.copy();zz[1]*=mult
            vv.append(load_flow(zz,shape)[0])
        ax.plot(scales,vv,lw=2.4,c=c,label=kind)
    ax.axvline(1.,ls=":",color="#667087")
    ax.axhspan(330.5-tol,330.5+tol,color="#9ab5bb",alpha=.32,label="initial source band")
    ax.set(xlabel="Feeder 1 impedance / Table I value",ylabel="Inverter 1 phase peak (V)",title="Shared feeder changes the voltage rise")
    ax.legend(frameon=False,fontsize=8)
    stages=list(range(3));source=np.array([v["source_voltage_V"] for v in cases])
    bx.errorbar(stages,source,yerr=tol,capsize=5,fmt="s",c="#34465f",label="paper ±0.7 V",ms=5)
    bx.scatter(np.array(stages)-.07,[v["Fig6_inverter_peaks_V"][0] for v in cases],c="#137972",label="Fig. 6 network")
    bx.scatter(np.array(stages)+.07,[v["spoke_inverter_peaks_V"][0] for v in cases],c="#ba7038",marker="D",label="separate spokes")
    bx.set(xticks=stages,xticklabels=["initial","grid halved","feeder 1 halved"],ylabel="Inverter 1 phase peak (V)",title="Initial operating point and two transitions",xlim=(-.35,2.35))
    bx.legend(frameon=False,fontsize=8)
    for panel in (ax,bx):
        panel.grid(axis="y",alpha=.16);panel.spines[["right","top"]].set_visible(False)
    fig.savefig(ROOT/"figures/diagnostic.png",dpi=175);plt.close(fig)
if __name__=="__main__":
    run()
