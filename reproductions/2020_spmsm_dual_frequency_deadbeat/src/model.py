"""Complex exact ZOH and delay-compensated observer/controller."""
import numpy as np


def plant(R,L,w,h):
    # Complex representation of Eqs. (5) and (6).
    decay=np.exp(-h*R/L)
    rotate=np.exp(-1j*w*h)
    Y=-np.expm1(-h*R/L)/R
    F=(decay-1/rotate)/(R+1j*w*L)
    return rotate*decay,rotate*Y,rotate*F


def phase_limit(v,angle,vdc):
    pole=np.real(v*np.exp(1j*(angle+np.arange(3)*2*np.pi/3)))
    scale=max(1,np.ptp(pole)/vdc)
    return v/scale,scale


def run(p,s,motor,pm,offset,enable):
    h=p["Ts"]
    t=np.arange(round(s["duration"]/h))*h
    w=2*np.pi*motor["f_Hz"]
    plant_g,plant_h,plant_f=plant(motor["R"],motor["L"],w,h)
    torque_current=s["iq_A"][motor["index"]]
    start,finish,start_R,finish_R=p["figures_probe_times"]
    L,R=motor["L"]*p["initial_error"],motor["R"]*p["initial_error"]
    q,previous_q=0j,0j
    estimated=0j
    v,prev_applied=0j,0j
    baseline=0j
    values=np.zeros((len(t),10))
    for k,now in enumerate(t):
        G,H,F=plant(R,L,w,h)
        obs_err=estimated-q
        disturbance_previous=q-G*previous_q-H*prev_applied
        p_hat=(p["Q"]-G)*obs_err+disturbance_previous
        out_track=1j*torque_current*(0.055<=now<.78 or now>=.92)
        id_ref=motor["id_pulse"] if start<=now<finish or start_R<=now<finish_R else 0
        out_track+=id_ref
        m=p_hat/F
        if (start-s["probe_capture_pre_s"]<=now<start or
                start_R-s["probe_capture_pre_s"]<=now<start_R):
            baseline=m
        dm=m-baseline
        if enable and start+s["probe_wait_s"]<=now<finish and abs(dm.imag)>p["gain_deadband"][0]:
            L=np.clip(L-h*motor["gain_L"]*dm.imag,motor["L"]*.2,motor["L"]*4)
        if enable and start_R+s["probe_wait_s"]<=now<finish_R and abs(dm.real)>p["gain_deadband"][1]:
            R=np.clip(R-h*motor["gain_R"]*dm.real,motor["R"]*.2,motor["R"]*4)
        # Eq. (12) with current references held over the next two samples.
        desired=(out_track-G*out_track-p_hat)/H
        new,clip=phase_limit(desired,(now+h)*w,motor["Vdc"])
        values[k]=[L/motor["L"],R/motor["R"],q.real,q.imag,out_track.real,out_track.imag,
                   m.real,m.imag,clip,abs(p_hat)]
        actual_voltage=v-offset*np.sign(q.real)-1j*offset*np.sign(q.imag)
        estimated=G*estimated+H*v+p_hat
        previous_q,prev_applied=q,v
        q=plant_g*q+plant_h*actual_voltage+plant_f*1j*w*pm
        v=new
    return t,values
