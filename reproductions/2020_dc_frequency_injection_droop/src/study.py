"""Power sharing across the original three X/R cases."""
import numpy as np
from scipy.integrate import solve_ivp
from model import solve


def calculate(cfg,pub):
    t,a=cfg["table_i"],cfg["assumptions"]
    source={}
    traces={}
    error=0
    jacerr=0
    unity=0
    for c in range(3):
        for p in t["load_w"]:
            for wc in a["power_lpf_rad_s"]:
                for typ in ("resistor","cpl"):
                    for k in ([1,-1] if c==2 else [1]):
                        x=solve(t,c,p,wc,k,typ)
                        e=x["lambda"]
                        expected=x["poly"]
                        d=x["delta"]
                        op=np.r_[d,x["q"]]
                        eye=np.eye(3)*1e-6
                        jac=np.column_stack([(x["rhs"](op+h)-x["rhs"](op-h))/(2e-6) for h in eye])
                        direct=np.linalg.eigvals(jac)
                        error=max(error,float(max(min(abs(y-e)) for y in expected)))
                        jacerr=max(jacerr,float(max(min(abs(y-e)) for y in direct)))
                        unity=max(unity,float(abs(np.diff(x["frequency"])[0])))
                        source[f"{c+1}_{p}_{wc}_{typ}_{k}"]={
                            "dc_current_a":x["i"].tolist(),"pcc_v":x["voltage"],"frequency_hz":float(x["frequency"][0]),
                            "delta_rad":float(d),"spectral_abscissa_per_s":float(max(e.real)),
                            "mode_per_s":[[float(z.real),float(z.imag)] for z in e]}
        wc=50
        k=1
        before=solve(t,c,t["load_w"][0],wc,k,"resistor")
        after=solve(t,c,t["load_w"][-1],wc,k,"resistor")
        s=np.r_[before["delta"],before["q"]]
        tt=np.arange(0,2.001,.002)
        ans=solve_ivp(lambda _,x:after["rhs"](x),(0,2),s,t_eval=tt,max_step=.004,rtol=1e-9,atol=1e-10)
        traces[f"phase_{c+1}"]=ans.y[0]-after["delta"]
        traces["t_s"]=ans.t
    mix=solve(t,1,1800,50,1,"resistor",a["comparison_case_ii_r_ohm"])
    traces["gain_scan"]=np.array([[source[f"{i}_1800_{w}_resistor_{k}"]["spectral_abscissa_per_s"]
                                   for w in a["power_lpf_rad_s"]] for i,k in [(1,1),(2,1),(3,1),(3,-1)]])
    return {"checks":{"source_droop_and_frequency":t["frequency_hz"]==pub["f_nominal_hz"],
        "steady_state_current_proportionality":unity<1e-7,"modal_polynomial_matches_full_jacobian":error<1e-8,
        "nonlinear_ode_finite_difference_matches":jacerr<1e-3}, "current_sharing_freq_residual_hz":unity,
        "finite_difference_pole_error":jacerr,"analytic_modal_error":error,
        "case_ii_unequal_line_sensitivity":{"frequency_hz":float(mix["frequency"][0]),"current_a":mix["i"].tolist()},
        "cases":source},traces
