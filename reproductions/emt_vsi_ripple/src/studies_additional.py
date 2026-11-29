import numpy as np

from model_library.switching_ports import FloatingStarVSI, pwm_duties, triangle

def vsi_time_trace(p, n, L, centered=False, esr=None, deadtime_s=0.):
    if esr is None:
        esr=p["cap_ESR_ohm"]
    plant=FloatingStarVSI(n,p["dc_R_ohm"],p["dc_L_H"],p["dc_C_F"],esr,p["phase_R_ohm"],L)
    dt=p["integration_dt_s"]
    t=np.arange(round(p["time_end_s"]/dt)+1)*dt
    edge_t=t[:-1]+dt/2
    q=pwm_duties(n,2*np.pi*p["fundamental_Hz"]*edge_t,p["m"],centered)
    q=q>(1+triangle(p["pwm_Hz"]*edge_t[:,None]))/2
    # A commanded polarity change turns off the outgoing switch immediately.
    # During the blanking interval the sign of outgoing phase current selects the conducting diode.
    dead_steps=round(deadtime_s/dt)
    blank=np.zeros_like(q)
    if dead_steps:
        transitions=np.vstack((np.zeros((1,n),dtype=bool),q[1:]!=q[:-1]))
        for lag in range(dead_steps):
            blank[lag:] |= transitions[:len(q)-lag]
    active_rows=blank.any(axis=1)
    V=p["voltage_V"]
    state=np.r_[0.,V,np.zeros(n),V]
    data=np.empty((len(t),n+2))
    matrices={}
    data[0]=state[:-1]
    for i,gates in enumerate(q,1):
        if active_rows[i-1]:
            selected=blank[i-1]
            gates[selected]=state[2:-1][selected]<0
        bits=tuple(gates)
        if bits not in matrices:
            matrices[bits]=plant.step_matrix(gates,dt)
        state=matrices[bits]@state
        data[i]=state[:-1]
    # On each interval use its gate vector for both port quantities.
    i_bridge=np.sum(data[:-1,2:]*q,axis=-1)
    i_cap=data[:-1,0]-i_bridge
    trace=np.c_[t[:-1],data[:-1,1]+esr*i_cap,data[:-1,1],data[:-1,0],i_bridge,i_cap,data[:-1,2:]]
    per=int(round(1/(dt*p["pwm_Hz"])))
    v_pp=np.ptp(trace[-40*per:,1].reshape(-1,per),axis=1)
    return trace,{"last_line_cycle_max_ripple_V":float(v_pp.max()),
        "last_line_cycle_mean_dc_V":float(np.mean(trace[-40*per:,1])),
        "max_phase_KCL_A":float(np.max(abs(data[:,2:].sum(axis=-1)))),
        "switch_states_used":len(matrices)}
