"""Resolve the centralized system crossing and the decentralized certificate separately."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq

ROOT=Path(__file__).resolve().parents[1]
WN,A,TI,TAU=2*np.pi,.2*2*np.pi,.25,.1
R=1.0  # Existing disclosed assumption for Rs + Rline.


def k_boundary(r):
    z=A+TAU*r
    return TI*z*(WN**2+r)/(1-TI*z)


def poles(k):
    return np.roots([1,A+TAU*R,WN**2+R+k,k/TI])


def load_impedance(w,k):
    s=1j*w
    return s**2 + A*s + WN**2 + k + k/(TI*s)


def sector_direction(w,k):
    return load_impedance(w,k)/(1+1j*TAU*w)


def run():
    central=brentq(lambda k:poles(k).real.max(),15,25)
    sector=k_boundary(0)
    alpha_print=.871
    phase_root=brentq(lambda w:sector_direction(w,alpha_print*central).imag,7.,8.)
    assert sector_direction(phase_root,alpha_print*central).real < 0
    # Two independent tests of the certificate endpoint: the load impedance vanishes,
    # and the phase-opposition frequency approaches this value as gain tends to the threshold.
    endpoint=np.sqrt(WN**2+sector)
    assert abs(load_impedance(endpoint,sector))<1e-11
    np.testing.assert_allclose(central,k_boundary(R),rtol=1e-12)
    omega_c=float(np.max(poles(central).imag))
    frozen=json.loads((ROOT/"inputs/frozen.json").read_text())
    values=[central,sector,sector/central,phase_root]
    rows=[]
    for f,value in zip(frozen,values,strict=True):
        rows.append({**f,"calculated":value,"signed_error":value-f["reference"],
                     "within":bool(abs(value-f["reference"])<=f["absolute_tolerance"])})
    assert all(c["within"] for c in rows)
    res={"parameters":{"omega_n_rad_s":WN,"damping":.1,"tau_s":TAU,"tau_i_s":TI,"assumed_R_total":R},
         "comparisons":rows,"central_eigenfrequency_rad_s_at_alpha_1":omega_c,
         "certificate_onset_frequency_rad_s":endpoint,"figure_6_alpha":alpha_print,
         "figure_6_frequency_rad_s_using_rounded_K":brentq(lambda w:sector_direction(w,alpha_print*20.77).imag,7.,8.),
         "opposing_direction_real_at_Fig6_gain":float(sector_direction(phase_root,alpha_print*central).real)}
    (ROOT/"results/diagnostic.json").write_text(json.dumps(res,indent=2)+"\n")
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10.7,4.45),constrained_layout=True)
    alpha=np.linspace(.76,1.055,450)
    vals=np.array([poles(k*central) for k in alpha]); mode=np.argmax(vals.imag,axis=1)
    ax.plot(alpha,vals[np.arange(len(alpha)),mode].real,lw=2.5,color="#196e77")
    ax.axhline(0,c="#465064",lw=1)
    ax.axvline(sector/central,ls="--",color="#c06d2f",label="certificate gain limit")
    ax.scatter([1],[0],color="#273f69",s=48,zorder=4,label="closed-loop crossing")
    ax.set(xlabel="Gain fraction α",ylabel="Real part of dominant pole (s⁻¹)",title="Centralized two-bus eigenvalue")
    ax.legend(fontsize=8,frameon=False)
    zoom=np.linspace(7.55,7.625,850)
    for a,col in [(.86,"#727f9c"),(.871,"#176d77"),(.88,"#c4733d")]:
        branch=sector_direction(zoom,a*central)
        bx.plot(branch.real,branch.imag,lw=2.4,color=col,label=f"α = {a:g}")
    coordinate=sector_direction(phase_root,alpha_print*central)
    bx.axhline(0,color="#47536a",lw=1);bx.axvline(0,color="#47536a",lw=.8)
    bx.scatter([coordinate.real],[0],color="#172f44",s=43,zorder=5)
    bx.annotate(f"{phase_root:.4f} rad/s",(coordinate.real,0),xytext=(8,15),textcoords="offset points",fontsize=9)
    bx.set(xlabel="Real part of rotated load impedance",ylabel="Imaginary part",title="Phase opposition at the certificate boundary")
    bx.legend(fontsize=8,frameon=False)
    for panel in (ax,bx):
        panel.spines[["right","top"]].set_visible(False);panel.grid(alpha=.12)
    fig.savefig(ROOT/"figures/diagnostic.png",dpi=175);plt.close(fig)
if __name__=="__main__":
    run()
