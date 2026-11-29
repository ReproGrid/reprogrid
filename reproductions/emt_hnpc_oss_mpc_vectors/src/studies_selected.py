import numpy as np

def hnpc_vectors(q):
    p=q["frozen_inputs"]
    state=np.array(p["voltage_vectors"])
    a,b=state.T
    vv=p["Vdc_V"]/2*(a-b)
    ii=b*b-a*a
    C=p["Csplit_F"]
    I=p["winding_current_test_A"][0]
    step=1/p["sampling_Hz"]
    z_nom=p["source_V_rms"]**2/p["nominal_S_VA"]
    r_check=z_nom*p["source_R_pu_printed"]
    slopes=ii*I/C
    trace=np.c_[np.arange(len(vv)),vv,ii,slopes]
    slope_current={str(r):(np.sqrt(2)*p["source_V_rms"]-r*I-vv)*step/p["L_H"] for r in (p["R_ohm"],r_check)}
    return {"output_voltage_vectors_V":vv,"normalized_midpoint_current":ii}, {
        "table_VII_source_R_ohm":p["R_ohm"],"resistance_from_printed_pu_ohm":r_check
    }, slope_current, {}, {"vectors":trace}
