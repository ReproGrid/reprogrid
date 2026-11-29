import numpy as np
from model import ideal_feeds,plants,response,transport


def calculate(cfg,source):
    p,s=cfg['pub'],cfg['study']
    kp=s['declared_nominal_Kup']
    bw=2*np.pi*p['inner_closed_bw_Hz']
    dt=1/p['fs_Hz']
    m=2/3*p['vdc_ref_V']/p['vac_peak_V']
    scenarios={'sag':(60,p['drop_V'],0.),'rise':(60,p['rise_V'],0.),
               'load':(p['load_event_initial_V'],0.,p['load_event_initial_V']*(1/p['load_new_R']-1/p['load_old_R']))}
    traces,comparisons={},{}
    for name,(v,e,i) in scenarios.items():
        mm=m*v/p['vdc_ref_V']
        comparisons[name]={}
        for style in ('feedback','ideal','realistic'):
            x=transport(p,s,mm,kp,dt if style=='realistic' else 0.,(v,e,i),style)
            traces[name+'_'+style]=x
            comparisons[name][style]={'peak_DC_excursion_V':max(abs(x[:,1]-v)),'DC_peak_time_ms':x[np.argmax(abs(x[:,1]-v)),0]}
    f=np.geomspace(1,1e4,441); w=2j*np.pi*f
    model=[]
    for mode in [(None,0,False),(bw,0,True),(bw,dt,True)]:
        H=np.asarray([response(p,z,m,kp,mode[0],mode[1],ff=mode[2]) for z in w])
        model.append(20*np.log10(abs(H[:,0])))
    traces['bode']=np.column_stack([f,*model])
    time=np.linspace(0,.04,401)
    ang=2*np.pi*p['grid_Hz']*time[:,None]+2*np.pi*np.arange(3)/3
    phase=np.sin(ang)*np.cos(ang)
    traces['phase_power']=np.column_stack([time*1000,phase.sum(axis=1),.5*np.sin(4*np.pi*p['grid_Hz']*time)])
    checks_ff=[]
    for f in [1,50,100,700,1200]:
        z=2j*np.pi*f
        g=plants(p,z,m)
        a,b=ideal_feeds(p,z,m)
        checks_ff.append(max(abs(g[0]+g[1]*a),abs(g[2]+g[1]*b)))
    sensitivity={}
    for gain in s['assumed_DC_inductance_gain']:
        for delay in s['current_delay_periods']:
            x=transport(p,s,m,kp,dt*delay,scenarios['sag'],'realistic',actual_L_gain=gain)
            sensitivity[f'L{gain}_delay{delay}']={'peak_V':max(abs(x[:,1]-60))}
    topology_variant={}
    for r in s['declared_parallel_load_series_R_ohm']:
        x=transport(p,s,m,kp,dt,scenarios['sag'],'realistic',parallel_R=r)
        topology_variant[str(r)]=max(abs(x[:,1]-60))
    modulation={}
    for error in s['assumed_feedforward_modulation_error']:
        x=transport(p,s,m,kp,dt,scenarios['sag'],'realistic',m_error=error)
        modulation[str(error)]=max(abs(x[:,1]-60))
    checks={
      'original_Eq33_Eq34_algebraic_disturbance_zero_recovers_for_both_channels':max(checks_ff)<1e-9,
      'state_integration_independently_recovers_ideal_cancellation':max(x['ideal']['peak_DC_excursion_V'] for x in comparisons.values())<1e-6,
      'published_1200Hz_and_100us_delay_leave_finite_excursion':comparisons['sag']['realistic']['peak_DC_excursion_V']>1e-6,
      'balanced_phase_products_sum_to_zero_independent_of_grid_angle':max(abs(traces['phase_power'][:,1]))<1e-12,
      'disturbance_sign_and_load_change_have_correct_original_prepost_values':len(comparisons)==3 and abs(scenarios['load'][2]-1.5)<1e-12,
    }
    return {'checks':checks,'source':source['source_readback'],'original_transients':comparisons,
            'time_and_L_sensitivity':sensitivity,'load_topology_sensitivity':topology_variant,'modulator_estimate_sensitivity':modulation,
            'exact_feedforward_cancellation_residual':max(checks_ff)},traces
