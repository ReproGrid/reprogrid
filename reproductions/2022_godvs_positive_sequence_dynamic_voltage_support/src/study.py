import numpy as np
from model import droop,optimal,pf,polygon_free


def calculate(cfg,source):
    p,s=cfg['pub'],cfg['study']
    r=p['R_X']
    z=(r+1j)/(np.hypot(1,r)*p['post_SCR'])
    I=p['Imax_pu']
    cases,traces,robust={}, {}, {}
    limits=[]
    t=np.linspace(0,.2,1201)
    tstart=p['trigger_s']-2+p['measure_cycles']/p['frequency_Hz']
    v_errors=[]
    params=s['declared_fractional_grid_model_errors']
    for name,vg,pkw,vneg in p['cases']:
        P=pkw/(p['S_W']/1000)
        stage,dq=optimal(vg,z,P,I)
        V,angle,pp=pf(vg,z,dq)
        independent=polygon_free(vg,z,P,I)
        err=abs(V*np.exp(1j*angle)-vg-z*dq*np.exp(1j*angle))
        cases[name]={'stage':stage,'positive_voltage_pu':V,'angle_deg':np.rad2deg(angle),'command_dq_pu':[dq.real,dq.imag],
                     'active_power_kW':pp*p['S_W']/1000,'I_pu':abs(dq),'actual_V2_pu_without_neg_current':vneg,
                     'independent_polygon_V_pu':independent,'circuit_kvl_residual_pu':err,
                     'declared_droop_roots':{str(k):droop(vg,z,P,I,k) for k in s['assumed_reactive_droop_k']}}
        options=[]
        for tau_ms in s['assumed_average_current_tau_ms']:
            ramp=(t>=tstart) if tau_ms==0 else 1-np.exp(-np.maximum(t-tstart,0)/(tau_ms/1000))
            amps=abs(vg+z*dq*np.exp(1j*angle)*ramp)
            options.append([tau_ms,float(np.interp(tstart+.010,t,amps))])
            if tau_ms==3:
                traces['trajectory_'+name]=np.column_stack([t*1000,amps])
        cases[name]['voltage_at_10_ms_after_controller_start_sensitivity']=options
        vals=[]
        for key in ('Vg','R','X'):
            for frac in params:
                estV=vg*(1+frac) if key=='Vg' else vg
                est=z.real*(1+frac*(key=='R'))+1j*z.imag*(1+frac*(key=='X'))
                phase,j=optimal(estV,est,P,I)
                ans=pf(vg,z,j)
                robust[name,key,frac]={'prediction_stage':phase,'physically_synchronized':ans is not None,
                                      'actual_P_pu':None if ans is None else ans[2],
                                      'actual_V_pu':None if ans is None else ans[0]}
                if key=='Vg':
                    vals.append(np.nan if ans is None else ans[0])
        v_errors.append(vals)
    traces['V_error']=np.column_stack([100*np.asarray(params),*v_errors])
    pa=np.linspace(0,250,201)
    current=np.linspace(.3,1.7,50)
    us=.08; pc=23.1/250
    active=[pf(us,z,optimal(us,z,pc,x)[1])[0] for x in current]
    direct=[polygon_free(us,z,pc,x) for x in current]
    traces['current_sweep']=np.column_stack([current,active,direct])
    traces['power_sweep']=np.column_stack([pa,*[[pf(v,z,optimal(v,z,x/250,I)[1])[0] for x in pa] for v in (.4,.08)]])
    limits=[abs(c['positive_voltage_pu']-c['independent_polygon_V_pu']) for c in cases.values()]
    check={
       'all_published_stages_at_original_available_power_are_exercised':[x['stage'] for x in cases.values()]==['S1','S2','S3'],
       'thevenin_equilibrium_and_original_current_limit_preserved':max(c['circuit_kvl_residual_pu'] for c in cases.values())<1e-10 and all(c['I_pu']<=I+1e-10 for c in cases.values()),
       'independent_rectangular_phasor_voltage_feasibility_matches_three_theorems':max(limits)<1e-9 and max(abs(np.asarray(active)-direct))<1e-9,
       'published_A_and_B_theory_recovered_with_file_values':abs(cases['A']['positive_voltage_pu']-.55)<1e-10 and abs(cases['B']['positive_voltage_pu']-.5157)<.003,
       'published_stage_S3_prevents_synchronization_loss_under_saturated_reactive_priority':all(not v for k,v in cases['C']['declared_droop_roots'].items() if k in ('2','4')),
    }
    return {'checks':check,'source':source['source_readback'],'cases':cases,'grid_error_sensitivity':{str(key):val for key,val in robust.items()}},traces
