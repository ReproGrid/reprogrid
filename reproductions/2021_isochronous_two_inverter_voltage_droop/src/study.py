"""Original two-inverter load data and the sensitivity of equal-phase sharing."""
import numpy as np

from model import equilibrium,impedance,nodal,step_load


def calculate(cfg,source):
    p,q=cfg["pub"],cfg["study"]
    R0=p["R"]
    rv=p["virtual_R"]
    modes={}
    trace={}
    largest=0.
    errors=[]
    for case in p["cases"]:
        label,load_start,load_end,pf,n,ref=case
        ref=np.array(ref)
        old=impedance(p["V"],load_start,pf)
        new=impedance(p["V"],load_end,pf)
        pair=[]
        for load in [old,new]:
            E,(V,I,S,O)=equilibrium(p,ref,[R0,R0],rv,load,n)
            y=nodal(E,[R0,R0],rv,load)
            largest=max(largest,max(abs(y-np.r_[I,V])))
            errors.append(abs(sum(S)-np.sum(R0*abs(I)**2)-V*np.conj(V/load)))
            paper_term=np.sqrt((abs(E)-rv*abs(I))**2+(rv*abs(I))**2)
            pair.append(dict(real_power_W=S.real.tolist(),reactive_power_var=S.imag.tolist(),
               P_ratio=S.real[0]/S.real[1],Q_ratio=S.imag[0]/S.imag[1] if abs(S.imag[1])>1e-8 else None,
               V_bus_RMS=abs(V),V_formula_begin_max_error=np.max(abs(paper_term-abs(O)))))
        modes[label]=pair
        trace[label]=step_load(p,ref,[R0,R0],rv,old,new,n)
    clock=[]
    nominal=impedance(p["V"],580,.9)
    for dt in q["clock_us"]:
        for R in q["leg2_R"]:
            for multiplier in q["Rv_multiplier"]:
                E,(V,I,S,O)=equilibrium(p,np.array([250.,250.]),[R0,R],rv*multiplier,nominal,.01,dt)
                clock.append([dt,R,multiplier,abs(I[0]-I[1])/2,float(S.real[0]/S.real[1]),
                              float(S.imag[0]/S.imag[1]) if abs(S.imag[1])>1e-8 else None])
    ground=modes["resistive"]
    check={
      "independent_nodal_and_branch_solvers_agree":largest<1e-11,
      "physical_line_loss_and_load_power_close":max(errors)<1e-9,
      "isochronous_resistive_network_has_no_basic_reactive_power":max(abs(x) for s in ground for x in s["reactive_power_var"])<1e-12,
      "equal_parameters_and_equal_droop_reference_imply_exact_symmetry":abs(modes["simulated"][-1]["P_ratio"]-1)<1e-11,
      "load_step_magnitude_reaches_new_phasor_result":abs(trace["reactive"][-1,1]-modes["reactive"][-1]["V_bus_RMS"])<1e-4,
      "original_equal_reference_case_uses_2p5_V_nominal_gain":p["cases"][0][4]*p["cases"][0][5][0]==2.5,
    }
    pick=[x for x in clock if x[1]==R0 and x[2]==1]
    trace["clock"]=np.array([row[:5] for row in pick])
    return dict(doi=cfg["doi"],checks=check,sharing=modes,clock_and_impedance_sensitivity=clock),trace
