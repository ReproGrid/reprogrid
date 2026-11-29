import numpy as np

from model_library.dab import TwoPortDAB, cycle_stats, pulse_cycle, pulse_specs, tps_average

def from_params(p):
    return TwoPortDAB(p["L_H"],p["R_ohm"],p["C1_F"],p["C2_F"],p["turns"])

def tps_study(q):
    p=q["frozen_inputs"]
    source={}
    studies={}
    sens={}
    selected_traces={}
    V,L,fs,turns=p["V1"],p["L_H"],p["f_sw_hz"],p["turns"]
    for gain,d in q["mode_probes"]:
        mode,d1,d2,d3=pulse_specs(gain,d)
        mode_name=("SPS","I","II","III","IV")[mode]
        key=f"{gain:g}_{d:.6g}"
        formula=tps_average(V,L,fs,gain,d,mode)
        literal,event=cycle_stats(V,gain*V,L,0.,fs,turns,pulse_cycle((d1,d2,d3)))
        m,x,y,z=pulse_specs(gain,d,consistent=True)
        alternative=cycle_stats(V,gain*V,L,0.,fs,turns,pulse_cycle((x,y,z)))[0]
        out={"table_II_A":float(formula),"ideal_switch_A":literal["i_output_A"],
             "gate_definition_switch_A":alternative["i_output_A"],
             "turn_on_gap_pu":float(d3),
             "centre_shift_from_table_I":float(d3+(d2-d1)/2)}
        studies[key]=out
        ident="tps_tableII_mode_"+mode_name
        if ident not in source:
            source[ident]=(formula,literal["i_output_A"])
            selected_traces[f"mode_{mode_name}"]=event
        resp=[]
        width=p["deadtime_s"]*fs
        for R in (0.,p["R_ohm"],2*p["R_ohm"]):
            for blank in (0.,width):
                # Width perturbation models timing uncertainty with fixed pulse centres.
                # Device-level diode conduction must be modeled as an additional mode.
                a,b=max(0.,d1-blank),max(0.,d2-blank)
                f=d3+(d2-d1)/2-(b-a)/2
                stats,_=cycle_stats(V,gain*V,L,R,fs,turns,pulse_cycle((a,b,f)))
                resp.append({"L_H":L,"R_ohm":R,"effective_width_reduction_s":blank/fs,**stats})
        sens[key]=resp
    nominal=from_params(p)
    trace=[]
    state=np.array([0.,p["V1"],p["V1"]])
    shunts=(1/.35,1/90.)
    ext=(V*shunts[0],0.)
    period=1/fs
    _,a,b,c=pulse_specs(1.,.075)
    edges,u,v=pulse_cycle((a,b,c))
    transition=[]
    for j,span in enumerate(np.diff(edges)):
        H=np.column_stack([
            nominal.step(x,span*period,(u[j],v[j]),ext,shunts) for x in np.eye(3)
        ])
        H0=nominal.step(np.zeros(3),span*period,(u[j],v[j]),ext,shunts)
        transition.append((H-H0[:,None],H0))
    for n in range(600):
        for m,(A,F) in enumerate(transition):
            state=A@state+F
            trace.append([period*(n+edges[m+1]),*state,nominal.energy_J(state),u[m],v[m]])
    balanced=cycle_stats(V,V,L,p["R_ohm"],fs,turns,pulse_cycle((a,b,c)))[0]
    selected_traces["two_capacitor_port_harness"]=np.asarray(trace)
    return (source,{"table_I_and_II_readback":studies,"frozen_nominal_power_balance":balanced,
                   "harness_definition":{"source_Thevenin_V":V,"source_R_ohm_assumed":.35,"load_ohm":90}},
                   sens,{},selected_traces)
