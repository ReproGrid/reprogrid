"""Enumerate integrator and electrical initial states independently of the withheld PI voltage."""
from pathlib import Path
from itertools import product
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.linalg import expm

ROOT=Path(__file__).resolve().parents[1]
H=5e-6


def network(p):
    pairs=np.asarray(p["edges"]);n=len(p["Vrms"]);m=2*n
    incidence=np.zeros((n,len(pairs)))
    for j,(u,v) in enumerate(pairs):incidence[u,j]=-1;incidence[v,j]=1
    D=np.kron(incidence,np.eye(2));G=np.kron(np.eye(n),[[0,-1],[1,0]])
    I=np.eye(m);zero=np.zeros_like(I)
    rt,lt,rl,ll=[np.repeat(p[k],2) for k in ("Rfilter","Lfilter","Rline","Lline")]
    C=p["Cfilter"];w=2*np.pi*p["frequency"]
    A=np.block([[-w*G,I/C,D/C],[-I/lt[:,None],-np.diag(rt/lt)-w*G,zero],
                [-D.T/ll[:,None],zero,-np.diag(rl/ll)-w*G]])
    B=np.vstack([zero,np.diag(1/lt),zero])
    E=np.vstack([-I/C,zero,zero])
    lifted=np.zeros((5*m,5*m));lifted[:3*m]=np.column_stack([A,B,E])
    trans=expm(lifted*H)
    v=np.zeros(m);v[::2]=np.sqrt(2)*np.array(p["Vrms"])
    load=np.column_stack([p["Id"],p["Iq"]]).ravel()
    line=np.linalg.solve(np.diag(rl)+w*np.diag(ll)@G,-D.T@v)
    current=load-D@line+w*C*G@v
    u=v+rt*current+w*lt*(G@current)
    return trans[:3*m],np.r_[v,current,line],u,load


def run():
    p=json.loads((ROOT/"inputs/circuit.json").read_text());train=json.loads((ROOT/"inputs/before_switch.json").read_text())
    old=json.loads((ROOT/"inputs/frozen.json").read_text())
    gates=[k for k in old if k["metric"].startswith("PI ")]
    plant,x0,u,load=network(p);m=len(load);n=len(x0);kp,ki,kpc,kic=p['PI']
    ref=x0[:m].copy();r2=ref.copy();r2[2]=np.sqrt(2)*p["DG2_Vrms_new"]
    l2=load.copy();l2[6]=p["DG4_Inew"]
    def step(x,r,ld):
        xp=x[:n];integ=x[n:n+m]+H*(r-xp[:m])
        mismatch=kp*(r-xp[:m])+ki*integ-xp[m:2*m]
        inner=x[n+m:]+H*mismatch
        vin=kpc*mismatch+kic*inner
        return np.r_[plant@np.r_[xp,vin,ld],integ,inner]
    # Break the linear dynamics into an input-free linear operator and affine forcing.
    zero=np.zeros(n+2*m);base=np.column_stack([step(v,np.zeros(m),np.zeros(m)) for v in np.eye(len(zero))])
    prop=[]
    for r,ld in [(ref,load),(r2,load),(r2,l2)]:
        mat=np.eye(len(zero)+1);mat[:-1,:-1]=base;mat[:-1,-1]=step(zero,r,ld)
        packed=np.linalg.matrix_power(mat,100)
        sample=np.r_[x0,x0[m:2*m]/ki,u/kic];expected=sample.copy()
        for _ in range(100):expected=step(expected,r,ld)
        np.testing.assert_allclose((packed@np.r_[sample,1])[:-1],expected,atol=1e-7)
        prop.append(packed)
    time=np.arange(0,50001,100)*H
    source=np.array(train['voltage_V_by_DGU']).T
    idx=np.rint(np.array(train['times_s'])/(100*H)).astype(int)
    rows=[];paths=[]
    for cf,outer,inner,scale in product((0,1),(0,1),(0,1),(.98,1.)):
        xp=x0.copy();xp[:m]*=scale;xp[m:]*=cf
        st=np.r_[xp,outer*x0[m:2*m]/ki,inner*u/kic,1]
        yy=[]
        for tick in range(len(time)):
            yy.append(st[:m:2]);st=prop[int(tick>=80)+int(tick>=120)]@st
        yy=np.array(yy);paths.append(yy[:,1]);rmse=np.sqrt(np.mean((yy[idx]-source)**2))
        results=[]
        for g,(lo,hi) in zip(gates,[(.073,.088),(.22,.24)],strict=True):
            val=float(np.median(yy[(time>=lo)&(time<=hi),1]));err=val-g['reference']
            results.append({"window_s":[lo,hi],"reference_V":g['reference'],"calculated_V":val,
                            "signed_error_V":err,"within":bool(abs(err)<=g['absolute_tolerance'])})
        rows.append({"electrical_currents_equilibrium":bool(cf),"outer_integrator_preloaded":bool(outer),
                     "inner_integrator_preloaded":bool(inner),"initial_voltage_fraction":scale,
                     "before_switch_RMSE_V":float(rmse),"two_withheld_PI_windows":results})
    baseline=next(v for v in rows if v['outer_integrator_preloaded'] and v['inner_integrator_preloaded'] and v['electrical_currents_equilibrium'] and v['initial_voltage_fraction']==.98)
    assert abs(baseline['two_withheld_PI_windows'][0]['calculated_V']-gates[0]['prior_calculation'])<1e-5
    for preloaded in (False,True):
        subset=[v for v in rows if v['outer_integrator_preloaded']==preloaded]
        assert all(v['two_withheld_PI_windows'][0]['within']!=preloaded for v in subset)
    res={"sample_interval_s":H,"plot_stride":100,"archived_PI_gates":gates,"cases":rows,
         "historical_baseline_recomputed":baseline,"new_measurement":"pre-switch RMSE across 4 DGU voltages at 4 times",
         "individual_bench_integrator_initial_states_disclosed":False}
    (ROOT/"results/diagnostic.json").write_text(json.dumps(res,indent=2)+"\n")
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10.6,4.2),constrained_layout=True)
    times=np.array(train['times_s']);ax.scatter(times*1000,source[:,1],color="#293857",s=34,zorder=4,label="Fig. 3(a) DGU2")
    for preload,c,lbl in [(False,"#147873","outer integrator starts at zero"),(True,"#be6c38","outer integrator preloaded")]:
        yy=np.array([x for x,r in zip(paths,rows) if r['outer_integrator_preloaded']==preload])
        ax.fill_between(time*1000,yy.min(0),yy.max(0),color=c,alpha=.22)
        ax.plot(time*1000,np.median(yy,axis=0),color=c,lw=2.2,label=lbl)
        selected=[z for z in rows if z['outer_integrator_preloaded']==preload]
        bx.scatter([z['before_switch_RMSE_V'] for z in selected],[z['two_withheld_PI_windows'][0]['calculated_V'] for z in selected],c=c,edgecolor='white',s=53,zorder=3)
    ax.set(xlim=(0,100),ylim=(154,174),xlabel="Time (ms)",ylabel="DGU2 d-axis voltage (V)",title="Two initializations across two switches")
    for val in [40,60]:ax.axvline(val,ls=":",color="#7b8998")
    ax.legend(frameon=False,fontsize=8)
    g=gates[0];bx.axhspan(g['reference']-g['absolute_tolerance'],g['reference']+g['absolute_tolerance'],color="#acbbc8",alpha=.37,label="Fig. 3(a) ±0.3 V")
    bx.set(xlabel="Four-bus pre-switch RMSE (V)",ylabel="DGU2 median at 73–88 ms (V)",title="A separate post-switch test window")
    bx.legend(frameon=False,fontsize=8)
    for panel in (ax,bx):panel.spines[["right","top"]].set_visible(False);panel.grid(alpha=.12)
    fig.savefig(ROOT/"figures/diagnostic.png",dpi=175);plt.close(fig)

if __name__=="__main__":
    run()
