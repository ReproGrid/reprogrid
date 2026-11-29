"""Check closed-loop coupling, pole trajectories and frequency-specific inertia."""
import numpy as np
from model import coupling,h_effect,inner,physical_power,plant,poles,response


def calculate(c,p):
    t,o,a=(c[k] for k in ("table_i","figures","assumptions"))
    delta,lp=a["main_angle"],a["main_lpf_hz"]
    vg=t["grid_v_ll_rms"]*np.sqrt(2/3)
    fd=1e-5
    maxerr=0
    cases={}
    traces={}
    for rg in o["rg_ohm"]:
        for ang in a["operating_delta_rad"]:
            for fh in a["power_lpf_hz"]:
                for lv in o["lv_h"]:
                    sys=plant(t,rg,lv,ang,fh)
                    x=inner(sys)
                    b=np.array([(physical_power(t,rg,lv,ang+fd,vg)-physical_power(t,rg,lv,ang-fd,vg))/(2*fd),
                        (physical_power(t,rg,lv,ang,vg+fd)-physical_power(t,rg,lv,ang,vg-fd))/(2*fd)])
                    num=np.stack([b.real,b.imag])
                    maxerr=max(maxerr,float(np.max(abs(x-num))))
                    if ang==delta and fh==lp:
                        q=poles(t,sys,t["dp"])
                        traces[f"p_{rg}_{lv}"]=q
                    else:
                        q=poles(t,sys,t["dp"])
                    k=f"{rg}_{ang}_{fh}_{lv}"
                    cases[k]={"alpha_per_s":float(max(q.real)),"dP_ddelta_w_per_rad":float(x[0,0])}
    eq={}
    plain=plant(t,t["rg_ohm"],0,delta,lp)
    exact=0
    for lv in o["lv_h"]:
        v=plant(t,t["rg_ohm"],lv,delta,lp)
        for w in o["check_freq_rad_s"]:
            s=1j*w
            h0=h_effect(t,response(plain,s),s)
            h1=h_effect(t,response(v,s),s)
            z=(h1-h0)/s
            dd=float(z.real)
            dj=float(z.imag/(w*t["omega_rad_s"]))
            proj=s*dd+s*s*t["omega_rad_s"]*dj
            exact=max(exact,float(abs(h0+proj-h1)))
            eq[f"{lv}_{w}"]={"delta_damping":dd,"delta_inertia":dj}
    w=np.linspace(50,160,221)
    for d in o["dp_sweep"]:
        traces[f"g_{d}"]=np.array([coupling(t,response(plain,1j*x),1j*x,d) for x in w])
    traces["w"]=w
    return {"checks":{"source_dc_and_lv":t["udc_v"]==p["udc_v"] and o["lv_h"][1]==p["lv_first_h"],
          "steady_state_jacobian_matches_phasor":maxerr<1e-4,
          "local_inertia_damping_frequency_equivalence":exact<1e-8,
          "virtual_inductance_reduces_synchronizing_stiffness":cases["0.3_0.1_20_0.0088"]["dP_ddelta_w_per_rad"]<cases["0.3_0.1_20_0"]["dP_ddelta_w_per_rad"]},
          "max_phasor_jacobian_error":maxerr,"equivalence_residual":exact,"all_poles_summary":cases,
          "base_grid_effective_delta_d_and_j":eq},traces
