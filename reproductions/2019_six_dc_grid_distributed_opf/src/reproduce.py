"""Certify a bracket on the smallest correction to six printed generation values."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq,root

ROOT=Path(__file__).resolve().parents[1]
LOAD=1000*np.array([51,50,52,49,52,50.])
GEN=1000*np.array([48.1701,57.4041,49.3516,56.9853,49.9761,42.1217])
NET=GEN-LOAD
RES=np.array([.08,.06,.10,.05,.08])
EDGES=[(0,1),(1,2),(0,3),(0,4),(4,5)]
DOWNSTREAM=[[1,2],[2],[3],[4,5],[5]]
VMIN,VMAX=380.,420.


def guaranteed_branch_losses(tol):
    # Extremes of signed P/V over both power and voltage intervals.
    corners=np.array([(NET+shift*tol)/voltage for shift in (-1,1) for voltage in (VMIN,VMAX)])
    ilow,ihigh=corners.min(axis=0),corners.max(axis=0)
    lower_abs=np.array([max(ilow[group].sum(),-ihigh[group].sum(),0.) for group in DOWNSTREAM])
    return RES*lower_abs**2


def witness():
    y=np.zeros((6,6))
    for (i,j),r in zip(EDGES,RES):
        y[i,i]+=1/r;y[j,j]+=1/r;y[i,j]-=1/r;y[j,i]-=1/r
    # Try each possible upper-voltage bus independently. A feasible candidate gives an upper bound.
    solutions=[]
    for anchor in range(6):
        def equations(x):
            v=np.insert(x[:5],anchor,VMAX)
            return v*(y@v)-NET-x[5]
        rr=root(equations,[419.]*5+[16.],tol=1e-10)
        v=np.insert(rr.x[:5],anchor,VMAX)
        if rr.success and v.min()>=VMIN and v.max()<=VMAX+1e-8 and max(abs(equations(rr.x)))<1e-5:
            solutions.append((rr.x[5],v))
    assert solutions
    correction,v=min(solutions,key=lambda item:abs(item[0]))
    actual_loss=np.array([(v[i]-v[j])**2/r for (i,j),r in zip(EDGES,RES)])
    np.testing.assert_allclose(actual_loss.sum(),NET.sum()+6*correction,atol=1e-5)
    pcalc=LOAD+v*(y@v)
    assert np.max(pcalc-1000*np.array([50,60,55,60,55,45])) < 0
    return correction,v,actual_loss,pcalc


def run():
    down=lambda e:guaranteed_branch_losses(e).sum()
    lower=brentq(lambda e:NET.sum()+6*e-down(e),0.,50.)
    upper,v,actual_loss,pcalc=witness()
    # Printed to 0.0001 kW: the maximum rounding half-step is 0.05 W per generator.
    assert down(.05)>NET.sum()+6*.05 and lower<upper
    item={"pdf_pages":[6,7],"source_tables":["I","II"],"distributed_generation_kW":(GEN/1000).tolist(),
          "load_kW":(LOAD/1000).tolist(),"voltage_bounds_V":[VMIN,VMAX],"open_upstream_breaker":True,
          "tree_edges_one_based":[[i+1,j+1] for i,j in EDGES],"branch_resistance_ohm":RES.tolist(),
          "printed_surplus_W":float(NET.sum()),"maximum_surplus_with_rounding_W":float(NET.sum()+6*.05),
          "rounding_halfstep_per_generator_W":.05,"guaranteed_branch_losses_with_rounding_W":guaranteed_branch_losses(.05).tolist(),
          "minimum_total_loss_lower_bound_with_rounding_W":float(down(.05)),
          "lower_bound_minimum_max_correction_W":float(lower),"upper_bound_minimum_max_correction_W":float(upper),
          "witness_voltage_V":v.tolist(),"witness_generation_kW":(pcalc/1000).tolist(),
          "witness_branch_loss_W":actual_loss.tolist(),"witness_max_relative_generator_change_percent":float(100*max(abs(pcalc-GEN)/GEN))}
    (ROOT/"results/diagnostic.json").write_text(json.dumps(item,indent=2)+"\n")
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10.4,4.15),constrained_layout=True)
    names=["1–2","2–3","1–4","1–5","5–6"]
    y=np.arange(5)
    ax.barh(y+.15,actual_loss,height=.3,color="#ba673b",label="feasible corrected operating point")
    ax.barh(y-.15,guaranteed_branch_losses(.05),height=.3,color="#197e79",label="lower bound at printed precision")
    ax.set(xlabel="Resistive loss (W)",yticks=y,yticklabels=names,title="How the five line losses accumulate",ylabel="Line between buses")
    ax.legend(frameon=False,loc="lower right",fontsize=8)
    e=np.linspace(0,22,300);lb=np.array([down(vv) for vv in e])
    bx.plot(e,lb,lw=2.6,color="#197e79",label="guaranteed minimum losses")
    bx.plot(e,NET.sum()+6*e,lw=2.5,color="#38577c",label="largest available surplus")
    bx.fill_between(e,NET.sum()+6*e,lb,where=NET.sum()+6*e<lb,color="#c5d3d6",alpha=.55)
    bx.axvspan(lower,upper,color="#dd9049",alpha=.65,label="bracket on smallest correction")
    bx.scatter([upper],[actual_loss.sum()],c="#ac5730",s=40,zorder=4)
    bx.set(xlabel="Allowed error in each generator's value (W)",ylabel="Total power (W)",title="A small but necessary dispatch correction")
    bx.legend(frameon=False,fontsize=8)
    for panel in [ax,bx]:
        panel.spines[["right","top"]].set_visible(False);panel.grid(axis="x",alpha=.12)
    fig.savefig(ROOT/"figures/diagnostic.png",dpi=175);plt.close(fig)

if __name__=="__main__":
    run()
