import numpy as np

def crest_cycle(p,c):
    vpk=np.sqrt(2)*c["voltage_rms"]
    out=p["Vo_V"]/(2 if c["layout"]=="ipos" else 1)
    h=1/p["fs_Hz_assumed"]
    peak=2*np.sqrt(p["Po_W"]/(p["L_H"]*p["fs_Hz_assumed"]*p["eta_design"]))
    ton=peak*p["L_H"]/vpk
    toff=peak*p["L_H"]/out
    t=np.array([0,ton,ton,ton+toff,ton+toff,h])
    trace=np.column_stack([t,[0,peak,peak,0,0,0],[0,0,vpk+out,vpk+out,0,0],[1,1,0,0,0,0]])
    return {"peak_input_V":vpk,"voltage_stress_V":vpk+out,"peak_current_A":peak,
            "duty":ton/h,"conducting_fraction":(ton+toff)/h},trace

def pfc_study(q):
    p=q["frozen_inputs"]
    details={}; traces={}
    for case in p["cases"]:
        details[case["id"]],traces[case["id"]]=crest_cycle(p,case)
    stress=[details[f"{layout}_135"]["voltage_stress_V"] for layout in ("conventional","ipop","ipos")]
    vc=p["Vo_V"]/2
    Vin=min(c["voltage_rms"] for c in p["cases"])
    fs=p["fs_Hz_assumed"]
    eta=p["eta_design"]; P=p["Po_W"]
    lmin_f=4*P/(eta*p["max_current_A"]**2)
    lmax_printed_f=vc**2*Vin**2/((vc+np.sqrt(2)*Vin)**2*P)
    scan=[
        {"fs_Hz":f,"peak_A":2*np.sqrt(P/(p["L_H"]*f*eta)),
         "L_min_uH":1e6*lmin_f/f,"L_max_from_printed_Eq2_uH":1e6*lmax_printed_f/f,
         "L_max_from_ramp_geometry_uH":1e6*lmax_printed_f*eta/(2*f)}
        for f in p["frequency_sensitivity_Hz"]
    ]
    printed=q["frozen_inputs"]["printed_L_bounds_H"]
    reverse={
        "frequency_Hz_from_printed_L_min_and_Eq1":lmin_f/printed[0],
        "frequency_Hz_from_printed_L_max_and_Eq2":lmax_printed_f/printed[1],
        "frequency_Hz_from_printed_L_max_and_ramp_geometry":lmax_printed_f*eta/(2*printed[1]),
        "used_in_native_runs":False,
    }
    return {"max_switch_stress_V":stress},details,{"frequency_and_DCM":scan},reverse,traces
