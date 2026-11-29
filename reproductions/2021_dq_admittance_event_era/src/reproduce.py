"""Use the pre-event injections to establish the converter operating point before testing its mode."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.linalg import expm,hankel
from linear_model import circuit

ROOT=Path(__file__).resolve().parents[1]


def dominant(t,v,p,q,point="bridge"):
    options={"original_current_pu":[p/v,-q/v],"nominal_pcc_magnitude_pu":v}
    a,b,c=circuit(t,options,.08,.8,point)
    poles=np.linalg.eigvals(a);osc=poles[poles.imag>0.1]
    return max(osc,key=lambda x:x.real),a


def retained(t,v,p,q):
    options={"original_current_pu":[p/v,-q/v],"nominal_pcc_magnitude_pu":v}
    a,b,c=circuit(t,options,t["grid_r_pu"],t["grid_x_pu"])
    sampling_hz=2500;dt=1/sampling_hz
    update=expm(np.block([[a,b],[np.zeros((2,11))]])*dt)
    state=np.zeros((9,2));observed=[]
    for _ in range(2451):
        observed.append((c@state).ravel())
        state=update[:9,:9]@state+update[:9,9:]*.001
    data=np.array(observed)*[1000,1,100,10]
    # Four scaled measurements; build a tall block-Hankel array for the source-selected rank.
    rows,cols=500,600
    hs=[hankel(data[:rows,j],data[rows-1:rows+cols-1,j]) for j in range(4)]
    singular=np.linalg.svd(np.vstack(hs),compute_uv=False)
    return {"configured_order":10,"singular_values_first_12":singular[:12].tolist(),
            "tenth_to_eleventh_ratio":float(singular[9]/singular[10]),
            "retained_modes_at_configured_order":len(singular[:10]),"synthetic_step_data":True}


def run():
    t=json.loads((ROOT/"inputs/converter.json").read_text())
    frozen=json.loads((ROOT/"inputs/frozen.json").read_text())
    traces=json.loads((ROOT/"inputs/figure6.json").read_text())['traces'];v,p,q=[x['prestep_value_pu'] for x in traces]
    corrected,A=dominant(t,v,p,q)
    original,_=dominant(t,1,1,-.05)
    freq=corrected.imag/(2*np.pi)
    np.testing.assert_allclose(original.imag/(2*np.pi),frozen[0]['prior_calculation'],atol=1e-8)
    # Different evaluation using discrete-time eigenvalues at the paper's sampling rate.
    discrete=np.linalg.eigvals(expm(A/2500))
    pole=min(np.log(discrete.astype(complex))*2500,key=lambda z:abs(z-corrected))
    np.testing.assert_allclose(pole,corrected,atol=2e-9)
    dates=[np.asarray(z["poststep_peak_times_s"]) for z in traces]
    period_estimates=[float((len(ts)-1)/(ts[-1]-ts[0])) for ts in dates]
    assert all(abs(h-freq)<=frozen[0]['absolute_tolerance'] for h in period_estimates)
    rank=retained(t,1.,1.,-.05)  # Fig. 4 strong-grid d/q current baselines: 1 and +0.05 pu.
    assert rank['tenth_to_eleventh_ratio']>100
    gates=[{**g,"calculated":value,"within":bool(abs(value-g['reference'])<=g["absolute_tolerance"])} for g,value in zip(frozen,[freq,rank['retained_modes_at_configured_order']],strict=True)]
    assert all(x["within"] for x in gates) and corrected.real>0 and original.real<0
    data={"gates":gates,"pre_event_injection":{"Vpcc":v,"P":p,"Q":q,"id":p/v,"iq":-q/v},
          "continuous_weak_mode_per_s":[corrected.real,corrected.imag],"s_domain_frequency_hz":freq,
          "old_weak_mode_per_s":[original.real,original.imag],"figure_period_frequency_hz":period_estimates,
          "PCC_power_variant_frequency_hz":dominant(t,v,p,q,'pcc')[0].imag/(2*np.pi),"strong_Fig4_dq_current_pu":[1.0,0.05],"identification_protocol_check":rank}
    (ROOT/"results/diagnostic.json").write_text(json.dumps(data,indent=2)+"\n")
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10.4,4.25),constrained_layout=True)
    qs=np.linspace(-.18,.45,300)
    modes=np.array([dominant(t,v,p,z)[0] for z in qs])
    ax.plot(qs,modes.real,lw=2.7,color="#147a71")
    ax.axhline(0,color="#33485f");ax.axvline(q,ls=":",color="#51647c")
    ax.scatter([-.05,q],[original.real,corrected.real],c=["#b76431","#284e6a"],zorder=4)
    ax.set(xlabel="Injected reactive power (pu)",ylabel="Dominant mode real part (s⁻¹)",title="Pre-step reactive power and weak-grid stability")
    bx.plot(qs,modes.imag/(2*np.pi),lw=2.5,color="#147a71",label="nine-state model")
    bx.axhspan(4.65,5.35,color="#b3c6ce",alpha=.45,label="text frequency ± frozen tolerance")
    bx.axhline(np.mean(period_estimates),color="#b16936",ls="--",label="mean read from three waveforms")
    bx.scatter([-.05,q],[original.imag/(2*np.pi),freq],c=["#b76431","#284e6a"],zorder=4)
    bx.set(xlabel="Injected reactive power (pu)",ylabel="Oscillation frequency (Hz)",title="Frequency test after selecting the operating point")
    bx.legend(frameon=False,fontsize=8)
    for panel in (ax,bx):
        panel.spines[["right","top"]].set_visible(False);panel.grid(alpha=.12)
    fig.savefig(ROOT/"figures/diagnostic.png",dpi=175);plt.close(fig)
if __name__=="__main__":
    run()
