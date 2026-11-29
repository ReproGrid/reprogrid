"""Rebuild the two Fig. 4 grid cases from their pre-step power readouts."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from linear_model import circuit,port_zeros,determinant_response

ROOT=Path(__file__).resolve().parents[1]


def inspect(t,v,p,q,xg):
    opts={"original_current_pu":[p/v,-q/v],"nominal_pcc_magnitude_pu":v}
    rg=xg/10
    modes=np.linalg.eigvals(circuit(t,opts,rg,xg)[0])
    alt=port_zeros(t,opts,rg,xg,"bridge")
    err=max(min(abs(z-alt)) for z in modes)
    assert err<1e-7
    pole=max(modes[modes.imag>.1],key=lambda m:m.real)
    return {"R_pu":rg,"X_pu":xg,"d_q_current_pu":opts["original_current_pu"],
            "dominant_real_per_s":pole.real,"dominant_frequency_hz":pole.imag/(2*np.pi),
            "RHP_pole_count":int(sum(modes.real>1e-6)),"maximum_port_zero_difference_per_s":float(err)}


def run():
    t=json.loads((ROOT/"inputs/converter.json").read_text());f=json.loads((ROOT/"inputs/frozen.json").read_text())
    levels=json.loads((ROOT/"inputs/figure4.json").read_text())['pre_event_levels_pu']
    cases=[]
    for s,xg in zip(levels,[.8,.5],strict=True):
        cases.append(inspect(t,s['V'],s['P'],s['Q'],xg))
    weak,stiffer=cases
    old=inspect(t,1,1,-.05,.8)
    np.testing.assert_allclose(old["dominant_frequency_hz"],f[0]["prior_calculation"],atol=1e-10)
    gates=[{**f[0],"calculated":weak["dominant_frequency_hz"],"within":bool(abs(weak["dominant_frequency_hz"]-f[0]["reference"])<=f[0]["absolute_tolerance"])},
           {**f[1],"calculated":weak["RHP_pole_count"]>0,"within":bool(f[1]["reference"]==(weak["RHP_pole_count"]>0))}]
    assert all(g['within'] for g in gates) and stiffer['RHP_pole_count']==0 and weak['RHP_pole_count']==2
    s=levels[0];opts={"original_current_pu":[s['P']/s['V'],-s['Q']/s['V']],"nominal_pcc_magnitude_pu":s['V']}
    conv=circuit(t,opts,0,0);freq=np.geomspace(.001,1e5,3200);windings=[]
    for z in cases:
        d,_=determinant_response(freq,conv,t,z['R_pu'],z['X_pu'])
        full=np.r_[d[::-1].conj(),d,d[-1].conjugate()]
        turns=float((np.unwrap(np.angle(full))[-1]-np.unwrap(np.angle(full))[0])/(2*np.pi))
        open_count=int(sum(np.linalg.eigvals(conv[0]).real>1e-6))
        windings.append({"X_pu":z["X_pu"],"open_rhp":open_count,"determinant_turns":turns})
        assert open_count-round(turns)==z["RHP_pole_count"]
    result={"gates":gates,"Fig4_cases":cases,"previous_assumed_point":old,"nyquist_cross_checks":windings}
    (ROOT/"results/diagnostic.json").write_text(json.dumps(result,indent=2)+"\n")
    xs=np.linspace(.43,.88,110);r=levels[0];path=[inspect(t,r['V'],r['P'],r['Q'],x) for x in xs]
    freq_v=np.array([v['dominant_frequency_hz'] for v in path]);re=np.array([v['dominant_real_per_s'] for v in path])
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10.4,4.12),constrained_layout=True)
    points=ax.scatter(re,freq_v,c=xs,cmap="viridis",s=21)
    ax.axvline(0,lw=1,c="#353c4b");ax.set(xlabel="Real part (s⁻¹)",ylabel="Imaginary part / 2π (Hz)",title="Weak-grid oscillatory pole trajectory")
    fig.colorbar(points,ax=ax,label="Grid reactance (pu)")
    for z,lab,col in [(weak,"0.8 pu","#b06332"),(stiffer,"0.5 pu","#13766f")]:
        ax.scatter(z["dominant_real_per_s"],z["dominant_frequency_hz"],s=52,c=col,edgecolors="white")
        ax.annotate(lab,(z["dominant_real_per_s"],z["dominant_frequency_hz"]),xytext=(5,7),textcoords="offset points",fontsize=8)
    bx.plot(xs,re,lw=2.5,color="#127770",label="Fig. 4 operating point")
    old_traj=[inspect(t,1.,1.,-.05,x)["dominant_real_per_s"] for x in xs]
    bx.plot(xs,old_traj,lw=2.1,c="#b26a35",label="previous iq = +0.05 pu")
    bx.axhline(0,lw=1,c="#353c4b");bx.axvline(.8,ls=":",c="#596674")
    bx.set(xlabel="Grid reactance (pu), R/X = 0.1",ylabel="Dominant mode real part (s⁻¹)",title="Operating point shifts the stability crossing")
    bx.legend(fontsize=8,frameon=False)
    for pan in (ax,bx):pan.spines[["right","top"]].set_visible(False);pan.grid(alpha=.12)
    fig.savefig(ROOT/"figures/diagnostic.png",dpi=175);plt.close(fig)
if __name__=="__main__":
    run()
