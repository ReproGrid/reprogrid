"""Compare two LC configurations under a common inductance perturbation."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
L=1.4e-3
CAP=np.array([9.8e-6,24.8e-6])
FS=10000
REFERENCE=np.array([.85,.5])
TOL=.025


def ratios(l_scale,c_scale=1):
    return 6 / (2*np.pi*FS*np.sqrt((L*l_scale)*(CAP*c_scale)))


def run():
    nominal=ratios(1)
    bounds=np.column_stack([(nominal/(REFERENCE+TOL))**2,(nominal/(REFERENCE-TOL))**2])
    common=np.array([bounds[:,0].max(),bounds[:,1].min()])
    assert common[0]<common[1]
    for edge in common:
        assert np.max(np.abs(ratios(edge)-REFERENCE))<TOL+1e-12
    # Verify the scalar antiresonance using a direct zero of the isolated inverter input admittance.
    from scipy.signal import ss2tf
    finite_zeros=[]
    for cf in CAP:
        a=[[0,-1/L,0],[1/cf,0,-1/cf],[0,1/L,0]]
        num,_=ss2tf(a,[[1/L],[0],[0]],[[1,0,0]],[[0.]])
        z=np.roots(np.trim_zeros(num[0],"f"))
        obs=max(z.imag)/(2*np.pi)/(FS/6)
        finite_zeros.append(float(obs))
    np.testing.assert_allclose(finite_zeros,nominal,rtol=1e-12)
    results={"source_table":"Table II, accepted PDF p. 8","L1_H":L,"L2_H":L,"capacitances_F":CAP.tolist(),
             "sampling_hz":FS,"source_ratios":REFERENCE.tolist(),"absolute_tolerance":TOL,
             "nominal_ratios":nominal.tolist(),"nominal_within":(abs(nominal-REFERENCE)<=TOL).tolist(),
             "state_space_zero_ratios":finite_zeros,"individual_L_scale_bounds":bounds.tolist(),
             "common_L_scale_interval":common.tolist(),"effective_L_mH_interval":(common*L*1000).tolist(),
             "hypothetical_L_scale":.96,"ratios_at_hypothetical_scale":ratios(.96).tolist(),
             "measured_component_values_available":False}
    (ROOT/"results/diagnostic.json").write_text(json.dumps(results,indent=2)+"\n")
    dl=np.linspace(-12,8,241); dc=np.linspace(-12,8,251)
    X,Y=np.meshgrid(dl,dc)
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10.2,4.35),constrained_layout=True)
    normalized=[]
    for s,ref,col,label in zip(nominal,REFERENCE,["#0d7475","#a95123"],["9.8 µF","24.8 µF"]):
        error=(s/np.sqrt(1+dl/100)-ref)/TOL
        ax.plot(dl,error,lw=2.6,color=col,label=label)
        normalized.append(abs(s/np.sqrt((1+X/100)*(1+Y/100))-ref)/TOL)
    ax.axhspan(-1,1,color="#b6cbd0",alpha=.4,label="accepted interval")
    ax.axvspan(*((common-1)*100),color="#5ca58b",alpha=.24)
    ax.axvline(0,ls=":",color="#333333")
    ax.set(xlabel="Common inductance change (%)",ylabel="Signed difference / frozen tolerance",title="Two capacitances, one inductance scale")
    ax.legend(frameon=False,fontsize=8)
    Z=np.maximum(*normalized)
    im=bx.contourf(X,Y,Z,levels=np.arange(0,6.26,.25),cmap="viridis_r",extend="max")
    line=bx.contour(X,Y,Z,levels=[1],colors="white",linewidths=1.8)
    bx.clabel(line,fmt="limit",fontsize=8)
    bx.scatter([0],[0],c="#f18a45",s=60,edgecolors="black",label="Table II nominal")
    bx.set(xlabel="Common inductance change (%)",ylabel="Common capacitance change (%)",title="Largest error across both configurations")
    bx.legend(loc="upper right",fontsize=8)
    fig.colorbar(im,ax=bx,label="Error / tolerance")
    ax.spines[["top","right"]].set_visible(False)
    fig.savefig(ROOT/"figures/diagnostic.png",dpi=175)
    plt.close(fig)

if __name__ == "__main__":
    run()
