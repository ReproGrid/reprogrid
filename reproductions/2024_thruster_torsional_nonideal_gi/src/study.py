import numpy as np

from model import G,G_physical,close,design_bounds,gi,modes_undamped,step_discretize


def worst(p,name,design,scale=1.,drag=0.):
    A,_,_=close(p,name,design,scale,drag)
    roots=np.linalg.eigvals(A)
    best=max([a for a in roots if abs(a)>1e-5],key=lambda a:(a.real,a.imag))
    return {'RHP_count':int(np.sum(roots.real>1e-6)),'rightmost_non_rigid_real':best.real,
            'rightmost_non_rigid_Hz':best.imag/(2*np.pi),'root_pairs':[[c.real,c.imag/(2*np.pi)] for c in roots]}


def ventilation(p,design,cfg):
    dt=cfg['simulation_dt_s']
    rates={}
    for name in ('open','derivative','GI'):
        A,B,k=close(p,name,design)
        F,U=step_discretize(A,B,dt)
        rates[name]=(F,U[:,1],k)
    time=np.arange(0,21.5,dt)
    states=np.zeros(13)
    samples=[]
    for n,t in enumerate(time):
        name='open' if t<15 else ('derivative' if t<15.4 else 'GI')
        a,u,k=rates[name]
        covered=1.
        for start in [10,15,20]:
            if 0<=t-start<.06:
                phase=(t-start)/.02
                covered=np.clip(max(1-phase,phase-2),0,1)
                break
        if n % 10==0:
            compensation=0.
            if name=='derivative':
                compensation=p['gain_K']*(states[6]-states[7])
            if name=='GI':
                compensation=p['gain_K']*design[0]**2*states[12]
            samples.append([t,covered,1+k[1]*states[1],1-compensation,states[5]])
        states[:len(a)]=a@states[:len(a)]+u*(covered-1)
    return np.asarray(samples)


def calculate(cfg,source):
    p,s=cfg['pub'],cfg['study']
    modes=modes_undamped(p)
    designs=design_bounds(p)
    primary,secondary=designs
    frequencies=np.geomspace(.5,2000,1001)
    sw=2j*np.pi*frequencies
    plant=np.array([G(p,u) for u in sw])
    direct=np.array([G_physical(p,u) for u in sw[::13]])
    kry=p['gain_K']
    old=kry*plant*sw
    new=kry*plant*gi(sw,primary)
    newH=kry*plant*gi(sw,secondary)
    A,_,_=close(p,'open',primary)
    AG,_,_=close(p,'GI',primary)
    w,c=primary
    dettest=[]
    for ss in sw[::18]:
        ratio=np.linalg.det(ss*np.eye(len(AG))-AG)/(np.linalg.det(ss*np.eye(len(A))-A)*(ss*ss+c*ss+w*w))
        dettest.append(abs(ratio-(1+kry*G(p,ss)*gi(ss,primary))))
    crossing=2j*np.pi*p['cross_Hz']
    point=G(p,crossing)
    margins=[-20*np.log10(abs(kry*point*gi(crossing,d))) for d in designs]
    phase_error=[90-np.angle(gi(2j*np.pi*p['design_modal_Hz'],d),deg=True) for d in designs]
    records={name:worst(p,name,primary) for name in ('open','derivative','GI')}
    stiffness=[]
    drag=[]
    for rate in s['shaft2_relative']:
        stiffness.append([rate,*[worst(p,name,primary,rate)['rightmost_non_rigid_real'] for name in ('open','derivative','GI')]])
    for d in s['propeller_torque_slope_Nms']:
        drag.append([d,*[worst(p,name,primary,1,d)['rightmost_non_rigid_real'] for name in ('open','derivative','GI')]])
    trace=ventilation(p,primary,s)
    peak=[]
    for t0 in [10,15,20]:
        m=(trace[:,0]>=t0)&(trace[:,0]<t0+.4)
        peak.append({'ventilation_start_s':t0,'second_shaft_max_pu':np.max(trace[m,2]),
                     'second_shaft_min_pu':np.min(trace[m,2]),'motor_torque_abs_max_pu':np.max(abs(trace[m,3]))})
    return {'checks':{'physical_dynamic_stiffness_and_11_state_transfer_agree':np.max(abs(plant[::13]-direct))<1e-10,
                      'independent_matrix_determinant_matches_closed_GI_return_difference':max(dettest)<1e-9,
                      'original_GM_and_phase_requirements_hold_at_declared_endpoints':abs(margins[0]-p['GM_dB'])<1e-8 and abs(phase_error[1]-p['allowed_phase_deg'])<1e-8,
                      'differentiator_has_unstable_eigenpair_and_GI_removes_it':records['derivative']['RHP_count']==2 and records['GI']['RHP_count']==0,
                      'all_five_original_torsional_modes_are_resolved':len(modes)==5 and abs(modes[0]-p['design_modal_Hz'])<.2},
            'six_mass_undamped_mode_Hz':modes.tolist(),'design_omega_omegac_rad_s':designs,'gain_margins_dB':margins,'phase_deficit_deg':phase_error,
            'closed_poles':records,'original_shaft2_tolerance':stiffness,'propeller_slope_sensitivity':drag,
            'ventilation_peaks':peak,'source':source['source_readback']},{
              'freq':np.column_stack([frequencies,*[20*np.log10(np.abs(k)) for k in (old,new,newH)]]),
              'phase':np.column_stack([frequencies,*[np.unwrap(np.angle(k))*180/np.pi for k in (old,new,newH)]]),
              'ventilation':trace,'stiffness':np.array(stiffness)}
