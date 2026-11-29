"""Rebuild Table IV and check Fig. 13 continuation by independent nodal paths."""
import numpy as np
from model import equilibrium,limit,network


def calculate(c,p):
    t,a=c["table_iv"],c["assumptions"]
    errors=0
    derivative=0
    ret=[]
    estimates={}
    for k,f in enumerate(t["faults"]):
        for gs in a["grid_z_scale"]:
            for fs in a["fault_z_scale"]:
                e,n=network(c,f,gs,fs)
                e2,n2=network(c,f,gs,fs,False)
                errors=max(errors,float(max(np.max(abs(e-e2)),np.max(abs(n-n2)))))
        ee,zz=network(c,f)
        result=[]
        for changing,bound,hold_angle in [(0,t["held_negative_a"][k],t["held_negative_angle_deg"]),
                                          (1,t["held_positive_a"],t["held_positive_angle_deg"])]:
            curr=np.zeros(2,dtype=complex)
            curr[1-changing]=bound*np.exp(1j*np.deg2rad(hold_angle))
            for ang in t["ip_angle_types_deg"]:
                found,delta=limit(ee,zz,curr,ang,changing,t["limit_max_pu"],t["initial_scan_step_pu"])
                result.append(found)
                if delta is not None:
                    curr[changing]=found*np.exp(1j*np.deg2rad(ang))
                    u,j=equilibrium(delta,ee,zz,curr)
                    h=1e-6
                    jj=np.column_stack([(equilibrium(delta+x,ee,zz,curr)[0].imag-equilibrium(delta-x,ee,zz,curr)[0].imag)/(2*h)
                                         for x in np.eye(2)*h])
                    derivative=max(derivative,float(np.max(abs(j-jj))))
        ret.append(result)
        for gs in a["grid_z_scale"]:
            e,n=network(c,f,gs)
            hold=np.array([0,1j*t["held_negative_a"][k]])
            estimates[f"{f}_{gs}"]=limit(e,n,hold,-30,0,t["limit_max_pu"],t["initial_scan_step_pu"])[0]
    source=np.array(p["theoretical_limits_pu"])
    calc=np.array(ret)
    return {"checks":{"source_impedance_and_limits":c["table_iii"]["zf_ohm"]==p["zf_ohm"],
          "phase_and_sequence_circuit_agree":errors<1e-10,
          "independent_angle_derivative_agrees":derivative<1e-8,
          "all_reference_operating_limits_found":bool(np.all((calc>.05)&(calc<t["limit_max_pu"])))},
          "table_iv_limits_pu":ret,"table_iv_source_pu":source.tolist(),
          "table_iv_difference_pu":(calc-source).tolist(),"max_source_difference_pu":float(np.max(abs(calc-source))),
          "independent_circuit_error":errors,"independent_phase_derivative_error":derivative,
          "positive_type_1_grid_impedance_sensitivity":estimates}, {"calculated":calc,"original":source}
