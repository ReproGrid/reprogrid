"""Check the LAC branch, its actual input authority and the switch score."""

import numpy as np
from scipy.optimize import root

from model import Circuit,lac_update,replay


def calculate(cfg,source):
    p,q=cfg["pub"],cfg["study"]
    a=q["filter_a"][0]
    rho=q["rho_pu"][0]
    tau=q["physical_primary_time_s"]
    hz=q["hz"][0]
    modes=[("nominal",tau,a,rho,1,hz,True),("droop",tau,a,rho,1,hz,False),
           ("delay",tau,a,rho,20,hz,True),("short_delay",tau,a,rho,5,hz,True),
           *[("primary_"+str(t_try),t_try,a,rho,1,hz,True) for t_try in q["time_constant_s"] if t_try!=tau],
           ("other_filter",tau,q["filter_a"][-1],rho,1,hz,True),
           ("other_rho",tau,a,q["rho_pu"][-1],1,hz,True),
           ("50Hz",tau,a,rho,1,q["hz"][1],True)]
    traces={}
    metrics=[]
    for name,tau1,a1,rho1,d1,hz1,en in modes:
        tr,m=replay(p,q,tau1,a1,rho1,d1,hz1,en)
        if name in ("nominal","droop","delay"):
            traces[name]=tr
        metrics.append({"case":name,"tau":tau1,"filter_a":a1,"rho":rho1,"delay_samples":d1,"Hz":hz1,**m})
    # Independent nonlinear nodal solve checks the constant-power load step.
    plant=Circuit(p,hz,True,True)
    volt=p["v"]*np.exp(1j*np.array([.05,0,.01,-.02]))
    _,bus=plant.evaluate(volt)
    def eq(z):
        v=z[:4]+1j*z[4:]
        e=plant.Y@v-plant.Yc*volt+np.r_[0,0,0,plant.cpl/np.conj(v[3])]
        return np.r_[e.real,e.imag]
    sol=root(eq,np.r_[bus.real,bus.imag],tol=1e-11).x
    error=max(abs(sol-np.r_[bus.real,bus.imag]))
    # Already well-conditioned update: direct affine map checks the four output regressions.
    rng=np.random.default_rng(11)
    theta=np.r_[.01*np.eye(4),.5*np.eye(4)]
    phi=rng.normal(size=8)
    target=theta.T@phi+rng.uniform(.001,.02,4)
    next_theta,e=lac_update(theta,phi,target,rho,q["minimum_singular_B"])
    d=max(abs(next_theta.T@phi-(target-e/(1+phi@phi))))
    t=np.arange(1000)*p["secondary_s"]
    em=np.c_[.0035+0*t,np.where((t>=5)&(t<5.15),.06,.0002)]
    out=[]
    M=20
    for r in em.T:
        active=r>2*rho
        # Fixed unit regressors suffice to verify cumulative and rolling terms separately.
        a=np.cumsum(active*(r*r-4*rho*rho)/4)
        b=np.convolve((~active)*r*r,np.ones(M),mode="full")[:len(r)]
        out.append(a+p["mu"]*b)
    traces["switch"]=np.c_[t,*out]
    checks={"physical_nodal_CPL_matches_independent_root":error<1e-6,
            "matrix_update_matches_independent_prediction_identity":d<1e-10,
            "projection_keeps_all_runtime_gains_invertible":all(m[:,6].min()>q["minimum_singular_B"]-1e-10 for k,m in traces.items() if k!="switch"),
            "switch_index_reacts_to_exogenous_error_burst":out[1][480]<out[0][480] and out[1][511]>out[0][511],
            "all_plants_start_at_balanced_droop_equilibrium":max(m["initial_residual"] for m in metrics)<1e-5,
            "source_event_and_lac_replay_finite":all(np.isfinite(a).all() for a in traces.values())}
    return {"checks":checks,"transformed_regressor_error":d,"cpl_nodal_voltage_difference_v":error,
        "cases":metrics,"switch_test_window_M":M},traces
