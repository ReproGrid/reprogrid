import numpy as np
from scipy.integrate import solve_ivp

from model import appendix,dynamics,exact_classic_error,impedance,initial,operating_point,physical_plant


def run(p,s,pr0,pr1,fr,tt,eta,vr,feed_forward,ff_tau):
    R=s['series_R_pu']
    mu=p['mu_pu']
    Q=s['Q_dynamic_pu']
    X=initial(p,pr0,Q,eta,mu,R,feed_forward)
    ff_hz=s['HPF_Hz']
    domain=s['declared_domain']
    def admissible(t,x):
        return min(x[0]-domain['minimum_voltage_pu'],
                   domain['max_current_pu']-np.hypot(x[2],x[3]))
    admissible.terminal=True
    admissible.direction=-1
    result=solve_ivp(lambda t,x:dynamics(t,x,p,pr1,Q,eta,mu,R,vr,ff_hz,feed_forward,ff_tau,fr),
                     [tt[0],tt[-1]],X,t_eval=tt,events=admissible,rtol=1e-9,atol=1e-11,method='DOP853',max_step=.002)
    if not result.success:
        raise ValueError(result.message)
    vv,dd,ir,iq,lp_r,lp_q,ff=result.y
    theta=dd+ff
    I=ir+1j*iq
    local=I*np.exp(-1j*theta)
    u=(vv-vr*(local-lp_r-1j*lp_q))*np.exp(1j*theta)
    S=u*I.conjugate()
    stop=float(result.t_events[0][0]) if len(result.t_events[0]) else None
    return np.column_stack([result.t,S.real,S.imag,vv,np.rad2deg(theta),abs(I)]),stop


def settle(t,y,nom,step):
    fail=np.flatnonzero(abs(y-nom)>.05*abs(step))
    return float(t[fail[-1]+1]) if len(fail) and fail[-1]<len(t)-1 else None


def calculate(cfg,source):
    p,s=cfg['pub'],cfg['study']
    S0=source['source_readback']
    eq_table=[]
    eps=p['nominal_eta_pu']
    for td in p['delays_us']:
        equiv=[]
        for gain in p['eta_pu']:
            for grid_only in (False,True):
                # Table II does not specify setpoints; original nominal objective is a declared P=Q=0.
                for classic in (False,True):
                    V,angle,actual,ig=operating_point(p,0,0,gain,0,td*1e-6,classic,grid_only=grid_only)
                    error=exact_classic_error(V,gain,td*1e-6*2*np.pi*p['grid_Hz'],0) if classic else 0j
                    equiv.append({'eta_pu':gain,'use_only_grid_inductance':grid_only,'classic':classic,'Vm_pu':V,
                                  'P_actual_pu':actual.real,'Q_actual_pu':actual.imag,'P_Q_check_closure':abs(error+actual)})
        eq_table.append({'delay_us':td,'conditions':equiv})
    f=np.geomspace(1,400,401)
    mag,angle,*_=operating_point(p,.4,0,eps,p['mu_pu'],0,grid_only=True)
    tf=[physical_plant(p,2j*np.pi*ff,mag,angle) for ff in f]
    check=max(np.max(abs(a-appendix(p,2j*np.pi*ff,mag,angle))) for a,ff in zip(tf,f))
    t=np.linspace(0,s['duration_s'],1601)
    traces={}
    performance={}
    for Rv in s['virtual_R_pu']:
        for ff in ([None]+s['PAFF_tau_s']):
            state=f'Rv{Rv:g}_Tff{ff}'
            power,stop=run(p,s,.6,.8,1,t,.1,Rv,ff is not None,ff or .01)
            dip,stop_dip=run(p,s,.6,.6,.98,t,.1,Rv,ff is not None,ff or .01)
            step=(.62,.78)
            crossings=[np.flatnonzero(power[:,1]>=threshold) for threshold in step]
            rise=float(power[crossings[1][0],0]-power[crossings[0][0],0]) if all(len(a) for a in crossings) else None
            performance[state]={'rise_10_to_90_percent_s':rise,'voltage_domain_exit_s':stop,
                                'frequency_dip_domain_exit_s':stop_dip,'pref_step_settling_s':settle(power[:,0],power[:,1],.8,.2) if stop is None else None,'P_peak_0p8_pu':np.max(power[:,1]),'P_final_0p8_pu':power[-1,1],
                                'frequency_dip_peak_P_pu':np.max(dip[:,1]),'frequency_dip_final_P_pu':dip[-1,1]}
            if Rv==s['nominal_virtual_R_pu'] and ff in [None,s['nominal_PAFF_tau_s']]:
                suffix='paff' if ff else 'plain'
                traces['P_'+suffix]=power
                traces['dip_'+suffix]=dip
    measure=[]
    qexp=[]
    for power,iret in zip(S0['P_reference_pu'],S0['classic_current_pu']):
        measure.append({'Pref_pu':power,'experimental_current_pu':iret,
                        'declared_current_squared_Rv_P_delta':[(v,iret*iret*v) for v in s['virtual_R_pu']]})
    for q in S0['Q_reference_pu']:
        for classical in (True,False):
            V,t0,P,I=operating_point(p,0,q,.3,0,150e-6,classical)
            qexp.append({'Qref_pu':q,'classic':classical,'Q_actual_pu':P.imag,'V_terminal_pu':V})
    idx=[next(v for v in r['conditions'] if v['classic'] and v['eta_pu']==eps and not v['use_only_grid_inductance']) for r in eq_table]
    analytic_range=np.array([a['Q_actual_pu'] for a in idx])
    terminals=[abs(a['P_Q_check_closure']) for c in eq_table for a in c['conditions']]
    traces['FR']=np.column_stack([f,np.abs(tf).reshape(-1,4)])
    traces['Q_vs_delay']=np.column_stack([p['delays_us'],analytic_range,S0['classic_theory_Q_abs_pu']])
    return {'checks':{'original_appendix_transfer_matches_independent_rotating_circuit':check<1e-8,
                     'phase_delay_power_error_and_network_equilibrium_close_independently':max(terminals)<1e-8,
                     'classic_Q_tracking_error_increases_with_delay_at_fixed_original_parameters':np.all(np.diff(analytic_range)>0),
                     'new_dq_has_zero_steady_state_delay_error_when_nonlinear_magnitude_loop_is_disabled':max(abs(a['Q_actual_pu']) for r in eq_table for a in r['conditions'] if not a['classic'])<1e-10,
                     'original_power_step_FF_runs_with_fixed_parameters_and_retains_steady_active_power':all(abs(traces[key][-1,1]-.8)<1e-4 for key in ['P_plain','P_paff'])},
            'original_delay_cases':eq_table,'nominal_delay_Q_error_pu':analytic_range.tolist(),'source_classic_Q_reference_steps_150us':qexp,
            'virtual_resistance_loss_from_source_current':measure,'power_step_and_frequency_dip':performance,
            'source':S0},traces
