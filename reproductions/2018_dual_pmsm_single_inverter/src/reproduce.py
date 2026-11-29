"""Check the measured and nominal steady-state meanings of a dual-PMSM current ratio."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
P, FLUX, LM, RM = 3,.1738,.020,.74
RATED_TORQUE=4.4
TOLERANCE_PP=2.


def factor(d1,d2,q1,q2):
    return (q1+q2)/np.sqrt(2*(d1*d1+d2*d2+q1*q1+q2*q2))


def analytic_factor(w,s,b,psi):
    twice=np.sin(2*psi);co=np.cos(psi);si=np.sin(psi)
    v1=2*s*b*co-w*w*twice*co
    v2=2*s*si+2*w*np.sqrt(1-w*w)*si**3
    v3=w*twice*si
    return np.abs(s*twice)/np.sqrt(v1*v1+v2*v2+v3*v3)


def selected_factor(speed,torque_a,torque_b):
    w=P*speed*LM / np.hypot(RM,P*speed*LM)
    torque_scale=1.5*P*FLUX**2/LM
    s=(torque_a+torque_b)/(2*torque_scale)
    b=abs(torque_a-torque_b)/(torque_a+torque_b)
    def candidates(delta):
        x=s*delta
        return np.array([x/w**2,6*x/(3*w**2+np.sqrt(9*w**4+96*x*x))])
    at_anchor=candidates(.91)
    idx=np.argmax(analytic_factor(w,s,.91,at_anchor))
    angle=candidates(b)[idx]
    return float(analytic_factor(w,s,b,angle)),float(angle),int(idx+1)


def run():
    trace=json.loads((ROOT/"inputs/plateau_readouts.json").read_text())["plateaux"]
    rows=[]
    for item in trace:
        d1,d2,q1,q2=item["current_centre_A"]
        direct=factor(d1,d2,q1,q2)*100
        tm=RATED_TORQUE
        nominal,angle,order=selected_factor(item["mechanical_rad_s"],0 if item["loaded_motor"]=="B" else tm,tm if item["loaded_motor"]=="B" else 0)
        ref=item["figure_mean_percent"]
        qfull=max(q1,q2)
        r=min(q1,q2)/qfull
        a=np.hypot(d1,d2)/qfull
        np.testing.assert_allclose(direct,100*(1+r)/np.sqrt(2*(1+r*r+a*a)))
        # Independently check the physical currents in the two rotor frames at the selected angle.
        speed=item["mechanical_rad_s"]
        torque_scaled=np.array([tm,0.])/(1.5*P*FLUX)
        rot=np.exp(1j*np.array([angle,-angle]))
        emf=1j*P*speed*FLUX/rot;z=RM+1j*P*speed*LM
        g=rot/z
        v=np.linalg.solve(np.column_stack([g.imag,g.real]),torque_scaled+(g*emf).imag)
        rotor=(complex(*v)-emf)*g
        model_ratio=factor(rotor.real[0],rotor.real[1],rotor.imag[0],rotor.imag[1])
        np.testing.assert_allclose(nominal,model_ratio,atol=1e-12)
        rows.append({"case":item["case"],"figure_mean_percent":ref,
                     "from_current_medians_percent":direct,"current_readout_error_pp":direct-ref,
                     "current_readout_within":bool(abs(direct-ref)<=TOLERANCE_PP),
                     "rated_load_and_zero_other_percent":100*nominal,"nominal_error_pp":100*nominal-ref,
                     "nominal_within":bool(abs(100*nominal-ref)<=TOLERANCE_PP),"selected_order":order,
                     "absolute_angle_rad":angle,"light_to_loaded_q_current":r,"d_norm_over_loaded_q":a})
    assert all(x["current_readout_within"] and not x["nominal_within"] for x in rows)
    results={"original_fig6_checkpoint_remains_outside":True,"new_fig11_tolerance_percentage_points":TOLERANCE_PP,
             "scope":"Overlapping source evidence; same-figure consistency and independent nominal prediction recorded separately.",
             "figure_11a":rows}
    (ROOT/"results/diagnostic.json").write_text(json.dumps(results,indent=2)+"\n")
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10.6,4.35),constrained_layout=True)
    y=np.arange(3)
    ref=np.array([q["figure_mean_percent"] for q in rows])
    ax.errorbar(ref,y+.13,xerr=TOLERANCE_PP,fmt="o",capsize=4,color="#253c55",label="reported ±2 pp")
    ax.scatter([q["from_current_medians_percent"] for q in rows],y,s=42,color="#178278",label="current-trace readout")
    ax.scatter([q["rated_load_and_zero_other_percent"] for q in rows],y-.13,s=44,marker="D",color="#bc612e",label="rated torque / other unloaded")
    ax.set(yticks=y,yticklabels=["B loaded, 0.5 pu","B loaded, 1 pu","A loaded, 1 pu"],ylim=(2.5,-.6),xlim=(64,86),
           xlabel="Motor torque-per-current factor (%)",title="Three settled stages of Fig. 11(a)")
    ax.legend(fontsize=8,frameon=False,loc="upper center",bbox_to_anchor=(.5,-.18),ncol=2);ax.grid(axis="x",alpha=.18)
    ax.spines[["top","right"]].set_visible(False)
    r,a=np.meshgrid(np.linspace(0,.4,260),np.linspace(0,.48,250))
    im=bx.contourf(r,a,100*(1+r)/np.sqrt(2*(1+r**2+a**2)),levels=np.arange(62,95,1),cmap="viridis")
    cs=bx.contour(r,a,100*(1+r)/np.sqrt(2*(1+r**2+a**2)),levels=[70,75,80,85,90],colors="white",linewidths=.7)
    bx.clabel(cs,fmt="%d%%",fontsize=7)
    for idx,row in enumerate(rows):
        bx.scatter(row["light_to_loaded_q_current"],row["d_norm_over_loaded_q"],c=["#f9bd6c"],s=38,edgecolors="#25333f")
        bx.annotate(["B ½","B 1","A 1"][idx],(row["light_to_loaded_q_current"],row["d_norm_over_loaded_q"]),xytext=[(5,-9),(6,-12),(-17,7)][idx],textcoords="offset points",fontsize=8,color="white",weight="bold")
    bx.set(xlabel="Lightly loaded / loaded motor q current",ylabel="Combined d-current norm / loaded q current",title="Sensitivity to currents in both motors")
    fig.colorbar(im,ax=bx,label="Current factor (%)")
    fig.savefig(ROOT/"figures/diagnostic.png",dpi=175)
    plt.close(fig)

if __name__=="__main__":
    run()
