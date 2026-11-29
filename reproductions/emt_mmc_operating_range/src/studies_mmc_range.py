import numpy as np

def parameters(p, c):
    Vg, Ra, Vdc = p["Vgrid_rms_V"],p["Rarm_ohm"],p["Vrail_V"]
    omega = 2*np.pi*p["f_Hz"]
    S = p["Sbase_VA"]*complex(c["P_pu"], c["Q_pu"])
    Ig = np.conj(S)/Vg
    Re = p["Rgrid_ohm"]+Ra/2
    Le = p["Lgrid_H"]+p["Larm_H"]/2
    Vs = Vg+(Re+1j*omega*Le)*Ig
    ac_power = np.real(Vs*np.conj(Ig))
    current = ac_power/(Vdc+np.sqrt(Vdc*Vdc-2*Ra*ac_power))
    V0 = Vdc-Ra*current
    Ca = p["Csm_F"]/p["Narm"]
    energy = .5*p["Narm"]*p["Csm_F"]*p["cell_V"]**2
    return omega, Ig, Vs, current, V0, Ca, energy

def trajectories(p, c, t):
    omega,Ig,Vs,idc,V0,Ca,energy = parameters(p,c)
    waveform = np.exp(1j*omega*np.asarray(t))
    vs = np.sqrt(2)*np.real(Vs*waveform)
    ig = np.sqrt(2)*np.real(Ig*waveform)
    iu,il = idc+ig/2,idc-ig/2
    vu,vl = V0-vs,V0+vs
    ac1 = np.sqrt(2)*(V0*Ig/2-idc*Vs)/(1j*omega)
    ac2 = -Vs*Ig/2/(2j*omega)
    dc_shift = np.real(ac2*waveform**2)
    fundamental = np.real(ac1*waveform)
    cu = np.sqrt(2*(energy+fundamental+dc_shift)/Ca)
    cl = np.sqrt(2*(energy-fundamental+dc_shift)/Ca)
    values = np.column_stack((t,ig,iu,il,vu,vl,cu,cl,vu/cu,vl/cl))
    seed = {"phase_voltage_rms_re_im_V":[Vs.real,Vs.imag],
            "mean_arm_inserted_V":V0,"equivalent_arm_capacitance_F":Ca}
    return values,seed

def operating_range_study(q):
    p = q["frozen_inputs"]
    C,V,N = p["Csm_F"],p["cell_V"],p["Narm"]
    t = np.linspace(0,1/p["f_Hz"],4001)
    result = {}
    traces = {}
    for c in p["cases"]:
        waveform,seed = trajectories(p,c,t)
        traces[c["id"]] = waveform
        result[c["id"]] = {
            **seed, "init":waveform[0,1:].tolist(),
            "peak_arm_A":np.max(abs(waveform[:,[2,3]]),axis=0),
            "stack_voltage_ripple_V":np.ptp(waveform[:,[6,7]],axis=0),
            "mean_stack_voltage_V":np.trapezoid(waveform[:,[6,7]],t,axis=0)*p["f_Hz"],
            "insertion_range":[np.min(waveform[:,8:]),np.max(waveform[:,8:])],
        }
    operating_axis = [
        {"P_pu":0,"Q_pu":q,"insertion_extrema":(
            lambda realized:[np.min(realized),np.max(realized)])(trajectories(p,{"P_pu":0,"Q_pu":q},t)[0][:,8:])}
        for q in p["reactive_axis_pu"]
    ]
    return {
        "TableI_arm_energy":.5*C*V**2*N/1e6,
        "TableII_cell_energy":.5*C*V**2/1e3,
        "TableI_voltage_ratio":p["Vrail_V"]/(np.sqrt(2)*p["Vgrid_rms_V"]),
        "TableI_stack_limit":p["cell_peak_V"]*N/1e6,
    }, result, {"conventional_reactive_axis":operating_axis}, {}, traces
