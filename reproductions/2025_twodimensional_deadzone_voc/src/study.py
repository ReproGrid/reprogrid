import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar

from model import connected,linear_channels,oscillator,sampled_run,state_realization,tddz


def lin_peak(p,kind,grid):
    mag=lambda f:np.abs(linear_channels(p,f))
    select=lambda a:a[kind] if kind in (0,1) else np.sqrt(np.sum(a*a,axis=0))
    i=np.argmax(select(mag(grid)))
    left,right=grid[max(0,i-1)],grid[min(len(grid)-1,i+1)]
    res=minimize_scalar(lambda f:-select(mag(f)),bounds=(left,right),method='bounded')
    endpoints=[(float(f),float(select(mag(f)))) for f in (left,right,res.x)]
    return max(endpoints,key=lambda pair:pair[1])


def harmonic_study(p):
    phi_ratio=brentq(lambda a:np.arccos(a)-a*np.sqrt(1-a*a)-np.pi/4,0,1)
    phi=phi_ratio*p['Vref_V']
    n=2000
    cycles=np.linspace(0,3,3*n+1)
    tails=[]; results=[]; starts=[]
    for kind,eps,radius in [('TDDZ',.05,.20),('TDDZ',1.,.20),('TDDZ',1.,1.3),('classic',1.,.20)]:
        fun=oscillator(p,eps,kind,phi)
        run=solve_ivp(fun,[0,cycles[-1]],[0.,radius*p['Vref_V']],method='DOP853',
                      t_eval=cycles,rtol=1e-11,atol=1e-11,max_step=.0007,dense_output=True)
        signal=run.y[0]
        crossings=[]
        for k in np.flatnonzero((signal[:-1]<0)&(signal[1:]>=0))[-7:]:
            crossings.append(brentq(lambda t:run.sol(t)[0],cycles[k],cycles[k+1]))
        f=1/np.mean(np.diff(crossings))
        sample_time=np.linspace(crossings[-2],crossings[-1],1024,endpoint=False)
        window=run.sol(sample_time)[0]
        harmonics=2*np.abs(np.fft.rfft(window)/len(window))
        results.append({'model':kind,'eps_sigma':eps,'start_radius_over_Vref':radius,
                        'frequency_Hz':f,'amplitude_V':harmonics[1],'third_over_fundamental':harmonics[3]/harmonics[1]})
        tails.append(signal[-161:]);starts.append(np.hypot(*run.y[:,:401]))
    return results,phi,np.column_stack([cycles[-161:]-cycles[-161],*tails]),np.column_stack([cycles[:401],*starts])


def grid_case(p,levels,powers,q,vmin,durations,method,limit=False):
    dt=p['Tsw_s']
    z=np.array([p['Vgrid_peak'],0.,0.])
    traces=[]; data=[]
    nt0=0
    band=int(round(1/p['freq_Hz']/dt))
    for v,pref,T in zip(levels,powers,durations):
        n=int(round(T/dt))
        tt=dt*(nt0+np.arange(n+1)); nt0+=n
        derivative=connected(p,pref,q,vmin,v,limit)
        if method=='sampled':
            zz=sampled_run(derivative,tt,z,dt)
        else:
            run=solve_ivp(derivative,[tt[0],tt[-1]],z,method='DOP853',t_eval=tt,rtol=2e-9,atol=1e-9,max_step=.0004)
            zz=run.y.T
        if len(zz)!=len(tt):
            raise RuntimeError("Incomplete integration interval.")
        z=zz[-1]
        voltage=zz[:,0]*p['kv']
        if limit:
            voltage=np.clip(voltage,-p['Vdc_V'],p['Vdc_V'])
        volts=np.hypot(zz[:,0],zz[:,1])
        power=voltage*zz[:,2]
        avg=np.convolve(power,np.ones(band)/band,mode='valid')
        peak_cross=np.flatnonzero((zz[:-1,0]<0)&(zz[1:,0]>=0))
        slip=np.unwrap(np.arctan2(zz[:,1],zz[:,0]))-2*np.pi*p['freq_Hz']*(tt-tt[0])
        last=zz[-5*band:-1]
        cycles=last[band:]-last[:-band]
        data.append({'grid_pu':v,'Pref_W':pref,'mean_P_final_5_cycles_W':float(np.mean(power[-5*band:-1])),
                     'peak_i_A':float(np.max(np.abs(zz[:,2]))),
                     'peak_requested_v_V':float(np.max(np.abs(zz[:,0]*p['kv']))),
                     'minimum_oscillator_radius_V':float(np.min(volts)),
                     'tail_one_cycle_voltage_delta_V':float(np.max(np.abs(cycles[:,0]))),
                     'oscillator_phase_change_last_5_cycles_rad':float(slip[-1]-slip[-5*band]),
                     'positive_crossings':len(peak_cross)})
        trace=np.column_stack([tt,voltage,zz[:,2],np.r_[np.full(band-1,np.nan),avg],volts])
        traces.append(trace[:-1])
    return np.concatenate(traces),data


def calculate(cfg,source):
    p,s=cfg['pub'],cfg['study']
    f=np.r_[0,np.geomspace(.1,1e4,1800)]
    tf=linear_channels(p,f)
    A,B=state_realization(p)
    replay=np.array([np.linalg.solve(2j*np.pi*k*np.eye(len(A))-A,B)[:2] for k in f]).T
    linear=[lin_peak(p,k,f) for k in [0,1,2]]
    row_gain=max(v for _,v in linear[:2])
    osc,phi,tail,start=harmonic_study(p)
    cases=[]
    traces={'linear':np.column_stack([f[1:],np.abs(tf[0,1:]),np.abs(tf[1,1:]),np.linalg.norm(tf[:,1:],axis=0)]),
            'vacuum':tail,'startup':start}
    errors=[]
    for k,c in enumerate(s['sag_cases']):
        levels=c['Vg']; P=c['P_W']; Q=c['Q_var']; vmin=c['Vmin_V']
        gain=p['sigma_S']+2*p['ki']*np.hypot(P,Q)/(p['kv']*vmin**2)
        kwargs=(p,levels,[P]*len(levels),Q,vmin,[s['dwell_s']]*len(levels))
        axis,metrics=grid_case(*kwargs,'DOP853')
        cases.append({'case':k+1,'nonlinear_gain_upper_bound':gain,'article_linear_convention_gain':row_gain*gain,
                      'euclidean_linear_convention_gain':linear[2][1]*gain,'stages':metrics})
        traces[f'sag{k+1}']=axis[::10]
        if k==0:
            sample,_=grid_case(*kwargs,'sampled')
            errors.append(np.max(np.abs(axis[:,1:3]-sample[:,1:3]),axis=0).tolist())
        if k==1:
            _,limit=grid_case(*kwargs,'DOP853',True)
            cases[-1]['declared_bipolar_modulation_limit_sensitivity']=limit
    step_axis,step=grid_case(p,[1,1],[0,600],0,s['step_assumed_Vmin_V'],[.3,.4],'DOP853')
    traces['Pstep']=step_axis[::5]
    nominal_circle=max(abs(tddz(p['Vref_V']*np.cos(a),p['Vref_V']*np.sin(a),p['Vref_V'],p['sigma_S'])) for a in np.linspace(0,2*np.pi,100))
    return {'checks':{'original_two_transfer_channels_equal_independent_three_physical_states':np.max(abs(tf-replay))<1e-12,
                      'original_linear_subsystem_has_three_stable_states':max(np.linalg.eigvals(A).real)<0,
                      'TDDZ_nominal_circle_has_zero_damping_and_sub_0p01_percent_third_harmonic':nominal_circle<1e-12 and max(a['third_over_fundamental'] for a in osc[:3])<1e-4,
                      'scalar_classic_oscillator_generates_a_nonzero_third_harmonic':osc[-1]['third_over_fundamental']>.07,
                      'original_sample_rate_RK4_agrees_with_independent_continuous_solver':max(errors[0])<.002},
            'linear_gain_frequency_Hz_and_magnitude':dict(zip(['x','y','joint_Euclidean'],linear)),
            'maximum_coordinate_gain':row_gain,
            'coordinate_gain_minus_reported':row_gain-source['source_readback']['Glinear_max'],'linear_formula_validation_error':np.max(abs(tf-replay)),
            'oscillator':osc,'declared_classic_threshold_V':phi,'sag_cases':cases,
            'sampled_run_max_voltage_current_delta':errors[0],'nominal_grid_P_step':step},traces
