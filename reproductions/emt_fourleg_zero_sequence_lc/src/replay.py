"""Test all three reported zero-sequence LC quantities against a shared operating point."""
import argparse
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
OMEGA=2*np.pi*50.
I_PEAK=3.
L_EQ=.0007/3+.0011
C_NOM=11e-6
TARGET=np.array([758.,285.,286.])
TOL=np.array([1.5,1.5,1.5])


def observables(c,inductance,current):
    """Capacitance is per phase and current is the neutral peak."""
    resonance=1/(2*np.pi*np.sqrt(inductance*3*c))
    capacitor_peak=current/(OMEGA*3*c)
    voltage_peak=abs(capacitor_peak-current*OMEGA*inductance)
    return np.stack(np.broadcast_arrays(resonance,voltage_peak,capacitor_peak))


def run(out):
    intervals=[]
    for index,invert in enumerate([
        lambda f:1/(3*L_EQ*(2*np.pi*f)**2),
        lambda u:1/(3*OMEGA*(u/I_PEAK+OMEGA*L_EQ)),
        lambda u:I_PEAK/(3*OMEGA*u)]):
        bounds=sorted([invert(TARGET[index]-TOL[index]),invert(TARGET[index]+TOL[index])])
        intervals.append([float(x*1e6) for x in bounds])
    common_low=max(pair[0] for pair in intervals)
    common_high=min(pair[1] for pair in intervals)
    c_inverse=I_PEAK/(3*OMEGA*TARGET[2])
    l_inverse=1/(3*c_inverse*(2*np.pi*TARGET[0])**2)
    fitted=observables(c_inverse,l_inverse,I_PEAK)
    nominal=observables(C_NOM,L_EQ,I_PEAK)
    current_bounds=[sorted((TARGET[i]+np.array([-1,1])*TOL[i])/(nominal[i]/I_PEAK)) for i in (1,2)]
    summary={"source":"Table III and Section III-B, Eq. (14), p. 6; Fig. 9, p. 7",
             "order":["resonance_Hz","port_peak_V_at_50Hz","capacitor_peak_V_at_50Hz"],
             "original":TARGET.tolist(),"frozen_tolerance":TOL.tolist(),
             "nominal":nominal.tolist(),"nominal_minus_original":(nominal-TARGET).tolist(),
             "at_nominal_each_pass":(abs(nominal-TARGET)<=TOL).tolist(),
             "single_parameter_Cf_intervals_uF":intervals,"common_C_interval_exists":bool(common_low<=common_high),
             "gap_between_limiting_intervals_nF":1000*(common_low-common_high),
             "conditional_common_current_range_A":[max(x[0] for x in current_bounds),min(x[1] for x in current_bounds)],
             "inferred_two_parameter_example":{"Cf_uF":c_inverse*1e6,"Leq_mH":l_inverse*1000,
                         "Lneutral_mH_if_Lphase_fixed":(l_inverse-.0007/3)*1000,"outputs":fitted.tolist()},
             "nominal_Leq_mH":L_EQ*1000}
    assert common_low>common_high and np.all(abs(fitted-TARGET)<=TOL)
    results=out/"results";results.mkdir(exist_ok=True,parents=True)
    (results/"joint_constraints.json").write_text(json.dumps(summary,indent=2)+"\n")
    c_grid=np.linspace(10.86,11.27,340);l_grid=np.linspace(1.285,1.37,280)
    C,L=np.meshgrid(c_grid,l_grid)
    differences=np.abs(observables(C*1e-6,L*1e-3,I_PEAK)-TARGET[:,None,None])/TOL[:,None,None]
    worst=differences.max(axis=0)
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10.4,4.6),layout="constrained",gridspec_kw={"width_ratios":[1,1.2]})
    fig.suptitle("Joint constraints on the four-leg zero-sequence filter",fontsize=16,weight="bold")
    names=["Resonance","Port voltage","Capacitor voltage"]
    colors=["#36708b","#b26635","#218173"]
    for i,((lo,hi),name,color) in enumerate(zip(intervals,names,colors)):
        ax.barh(2-i,hi-lo,left=lo,height=.35,color=color)
        ax.text((lo+hi)/2,2-i+.24,f"{lo:.3f}–{hi:.3f}",ha="center",fontsize=8,color=color)
    ax.set(yticks=[0,1,2],yticklabels=names[::-1],xlabel="Per-phase capacitance (µF)",title="One parameter varied",ylim=(-.55,2.6),xlim=(10.96,11.21))
    ax.axvline(11.,ls=":",color="#545454",label="Table III nominal")
    ax.legend(frameon=False,fontsize=8,loc="lower right")
    ax.spines[["right","top"]].set_visible(False)
    area=bx.contourf(C,L,worst,levels=[0,.5,1,1.5,2,3,4,5,7,10,15],cmap="viridis_r",extend="max")
    line=bx.contour(C,L,worst,levels=[1],colors="white",linewidths=1.7)
    bx.scatter(11.,L_EQ*1000,marker="D",color="orange",edgecolors="black",s=48,label="Nominal data")
    bx.scatter(c_inverse*1e6,l_inverse*1000,marker="+",color="white",s=95,lw=2,label="Conditional inverse")
    bx.set(xlabel="Per-phase capacitance (µF)",ylabel="Total equivalent inductance (mH)",title="All three original tolerance bands")
    bx.legend(loc="upper right",fontsize=8)
    fig.colorbar(area,ax=bx,label="Largest error / original tolerance")
    figures=out/"figures";figures.mkdir(exist_ok=True,parents=True)
    fig.savefig(figures/"joint_constraints.png",dpi=160,metadata={"Software":"ReproGrid"})
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT)
    run(parser.parse_args().out)
