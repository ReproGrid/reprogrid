import numpy as np

from scipy.special import jv,j0

from model_library.switching_ports import triangle

def carrier_coefficients(p,carrier_shifts):
    fs,f0=p["fsw_Hz"],p["fundamental_Hz_assumed"]
    M,V=p["modulation"],p["dc_V"]
    modes=[(m,n) for m in range(1,p["R_Hz_scope_max"]+1) for n in
            range(-p["max_n_sideband"],p["max_n_sideband"]+1)]
    m,n=np.asarray(modes).T
    h=m*fs+n*f0
    vg=2*V/(np.pi*m)*jv(n,np.pi*m*M/2)*np.sin(np.pi*(m+n)/2)
    theta=-np.arange(3)*2*np.pi/3
    coeff=vg[...,None]*np.exp(1j*(m[:,None]*np.asarray(carrier_shifts)[...,None,:]+n[:,None]*theta))
    cm=coeff.mean(axis=-1)
    phase=coeff-cm[...,None]
    z=np.abs(p["line_R_ohm_assumed"]+2j*np.pi*h*p["L_H"])
    phase_current_peak=np.abs(phase)/z[:,None]
    return h,cm,phase_current_peak

def carrier_wave(p,shift):
    dt=p["dt_s"]
    t=np.arange(round(p["time_end_s"]/dt))*dt
    fs,f=p["fsw_Hz"],p["fundamental_Hz_assumed"]
    angles=t[:,None]*2*np.pi*f-np.arange(3)*2*np.pi/3
    carr=triangle(t[:,None]*fs+shift/(2*np.pi))
    q=p["modulation"]*np.cos(angles)>=carr
    phi=np.arccos(p["power_factor"])
    ia=p["nominal_phase_Ipk_A"]*np.cos(angles+phi)
    v=p["dc_V"]*(q-.5)
    cm=v.mean(axis=-1)
    idc=np.sum(ia*q,axis=1)
    phase=v-cm[:,None]
    return np.c_[t,cm,idc,phase[:,0],ia[:,0]]

def carrier_study(q):
    p=q["frozen_inputs"]
    deg=np.arange(0.,360.,p["carrier_grid_degrees"])
    b,c=np.meshgrid(deg,deg,indexing="ij")
    s=np.deg2rad(np.stack([0.*b,b,c],axis=-1))
    h,r,t=carrier_coefficients(p,s)
    cm_cost=np.linalg.norm(r,axis=-1)
    i_thd=np.linalg.norm(t,axis=-2).max(axis=-1)
    def min_angles(grid,choose_distinct):
        eps=grid.min()+1e-8
        candidates=np.argwhere((grid<=eps)&(b<c if choose_distinct else b<=c))
        k,j=candidates[0]
        return [deg[k],deg[j]]
    out={"min_CMV_angles_deg":min_angles(cm_cost,True),
         "min_PCC_current_THD_angles_deg":min_angles(i_thd,False)}
    traces={}
    nominal=3*p["modulation"]*p["nominal_phase_Ipk_A"]*p["power_factor"]/4
    for tag,sh in (("equal",[0.,0.,0.]),("shifted",[0.,120.,240.]),("dc_current",[0.,94.54,94.54])):
        phases=np.deg2rad(sh)
        traces[tag]=carrier_wave(p,phases)
    sc=np.deg2rad([0,120,240])
    freq,cm,_=carrier_coefficients(p,sc)
    ref=np.abs(cm)/p["dc_V"]
    data=traces["shifted"]
    dt=p["dt_s"]
    harmonics=2*abs(np.fft.rfft(data[:,1]))/len(data)/p["dc_V"]
    observed=harmonics[np.rint(freq*len(data)*dt).astype(int)]
    out["equation_4_vs_cmv_switching_harmonics"]=(ref,observed)
    out["source_average_dc_current"]=(nominal,float(data[:,2].mean()))
    sens={}
    for M in (.7,.8,p["modulation"],1.):
        pp={**p,"modulation":M}
        sens[str(M)]={}
        for tag,sh in (("equal",[0,0,0]),("shifted",[0,120,240]),("dc_current",[0,94.54,94.54])):
            h,CM,I=carrier_coefficients(pp,np.deg2rad(sh))
            dat=carrier_wave(pp,np.deg2rad(sh))
            sens[str(M)][tag]={"cmv_main_stack_peak_rss_percent":float(100*np.linalg.norm(CM)/pp["dc_V"]),
                "phase_current_subband_percent":(100*np.linalg.norm(I,axis=0)/pp["nominal_phase_Ipk_A"]).tolist(),
                "switch_capacitor_ac_rms_A":float(np.std(dat[:,2]))}
    return (out,{"fundamental_Hz":p["fundamental_Hz_assumed"],
                "equal_carrier_and_shifted_CMV_rms_V":[float(np.std(traces[z][:,1])) for z in ("equal","shifted")]},
                sens,{},traces)
