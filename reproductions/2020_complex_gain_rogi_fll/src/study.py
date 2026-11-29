import numpy as np
from scipy.integrate import solve_ivp

from model import cartesian,equations,fll_filter,polar


def sequence(p,s,case,kp,variant):
    dt=s['comparison_sample_s']
    t=np.arange(0,.100+dt/2,dt)
    idx=np.searchsorted(t,s['jump_s'])
    k,lam=p['k'],p['lambda']
    A,B=equations(k,kp,lam)
    init={'cartesian':[1.,0,0],'polar':[1.,0,0],'linear':[0.,0,0]}[variant]
    def input_voltage(now):
        elapsed=max(now-s['jump_s'],0)
        return (s['sag_final_pu'] if case=='sag' else 1.,
                2*np.pi*s['freq_jump_Hz']*elapsed if case=='frequency' else 0.)
    def post(t,x):
        a,b=input_voltage(t)
        if variant=='polar':
            return polar(x,a,b,k,kp,lam)
        if variant=='linear':
            return A@x+B@np.array([a-1,b])
        return cartesian(x,a*np.exp(1j*b),k,kp,lam)
    sol=solve_ivp(post,[t[idx],t[-1]],init,t_eval=t[idx:],rtol=2e-10,atol=2e-12,method='DOP853',max_step=.001)
    x=np.column_stack([np.tile(np.asarray(init)[:,None],(1,idx)),sol.y])
    if variant=='cartesian':
        amp=np.hypot(*x[:2])
        phase=np.unwrap(np.arctan2(x[1],x[0]))
    else:
        amp=x[0]+(variant=='linear')
        phase=x[1]
    reference=np.maximum(0,t-s['jump_s'])*2*np.pi*s['freq_jump_Hz']*(case=='frequency')
    return np.column_stack([t,amp,np.rad2deg(phase-reference),p['base_Hz']+x[2]/(2*np.pi)])


def settling(t,x,value,t0,increment,band):
    unsettled=np.flatnonzero((t>=t0)&(np.abs(x-value)>abs(increment)*band))
    if not len(unsettled):
        return 0.
    return 1000*(t[unsettled[-1]+1]-t0) if unsettled[-1]<len(t)-1 else None


def calculate(cfg,source):
    p,s=cfg['pub'],cfg['study']
    t0,step=s['jump_s'],s['freq_jump_Hz']
    values={}; traces={}; deltas=[]
    for case in ['sag','frequency']:
        values[case]={}
        pack=[]
        for kp in [0,p['kprime'],*s['kprime_sensitivity']]:
            xx=sequence(p,s,case,kp,'cartesian')
            zz=sequence(p,s,case,kp,'polar')
            yy=sequence(p,s,case,kp,'linear')
            deltas.append(np.max(np.abs(xx-zz)))
            t,am,ph,fq=xx.T
            jump=case=='frequency'
            observe,target,increment=(fq,p['base_Hz']+step,step) if jump else (am,s['sag_final_pu'],1-s['sag_final_pu'])
            values[case][str(kp)]={'peak_abs_phase_error_deg':np.max(abs(ph)),
                                   'peak_abs_frequency_change_Hz':np.max(abs(fq-p['base_Hz'])),
                                   'peak_abs_amplitude_change_pu':np.max(abs(am-1)),
                                   'settling_5pct_ms':settling(t,observe,target,t0,increment,.05),
                                   'settling_2pct_ms':settling(t,observe,target,t0,increment,.02),
                                   'peak_abs_difference_nonlinear_vs_linear':np.max(abs(xx[:,1:]-yy[:,1:]),axis=0).tolist()}
            if kp in [0,p['kprime']]:
                pack.extend([am,ph,fq])
        traces[case]=np.column_stack([xx[:,0],*pack])
    k,kp,lam=p['k'],p['kprime'],p['lambda']
    A,B=equations(k,kp,lam)
    h=1e-6
    x0=np.array([1.,0,0])
    num=np.column_stack([(cartesian(x0+h*q,1.,k,kp,lam)-cartesian(x0-h*q,1.,k,kp,lam))/(2*h) for q in np.eye(3)])
    f=np.linspace(-300,300,1201)
    fpk=p['base_Hz']-kp/(2*np.pi)
    out=np.abs(fll_filter(f,p,kp))
    traces['bode']=np.column_stack([f,abs(fll_filter(f,p,0)),out])
    peak=abs(fll_filter(fpk,p,kp))
    a=values['sag'][str(kp)]
    b=values['sag']['0']
    return {'checks':{'independent_polar_and_cartesian_equations_agree':max(deltas)<1e-5,
                      'declared_small_signal_system_matches_cartesian_ODE_perturbation':np.max(abs(num-A))<1e-7,
                      'real_gain_leaves_frequency_invariant_under_balanced_magnitude_step':b['peak_abs_frequency_change_Hz']<1e-10,
                      'complex_gain_voltage_sag_estimator_error_matches_table_I':abs(a['peak_abs_frequency_change_Hz']-source['source_readback']['CC_sag_peak_Hz'])<.03,
                      'peak_near_grid_frequency_and_amplification_follow_original_formula':abs(peak-np.hypot(1,kp/k))<1e-12},
            'recomputed_cases':values,'state_poles':[[x.real,x.imag] for x in np.linalg.eigvals(A)],
            'fixed_frequency_filter':{'complex_peak_gain':peak,'peak_Hz':fpk,'gain_above_one_Hz':[p['base_Hz'],p['base_Hz']-kp/np.pi]},
            'max_independent_coordinate_difference':max(deltas),'source':source['source_readback']},traces
