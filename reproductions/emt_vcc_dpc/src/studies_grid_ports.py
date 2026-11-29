import numpy as np

def dpc_study(q):
    p=q["frozen_inputs"]
    t=np.linspace(0,p["stop_s"],4000)
    w=2*np.pi*p["f_band_assumed"]
    a=np.maximum(t-p["step_s"],0.)
    idc=p["I1"]+(p["I0"]-p["I1"])*(1-w*a/2)*np.exp(-w*a/2)
    power=1.5*np.sqrt(2)*p["Eph"]
    out={"steady_currents":[p["I0"],0.,p["I1"],0.],"steady_powers":[p["I0"]*power,0.,p["I1"]*power,0.]}
    facts={"closed_loop_nominal_pole_rad_s":-w/2,"power_per_direct_axis_amp_W":power}
    sens={"tracking_band":[{"band_Hz":f,"nominal_decay_time_s":1/(np.pi*f)} for f in (100.,200.,400.)]}
    return out,facts,sens,{},{"d_step":np.column_stack([t,idc,np.zeros_like(idc),idc*power])}
