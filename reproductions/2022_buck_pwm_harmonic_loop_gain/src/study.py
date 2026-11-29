import numpy as np
from scipy.optimize import brentq

from model import SwitchingMap,closed_cycle_linear,lift,physical_transfer,returns,sum_sidebands


def radius(F,G,c,Ts,kp,ki):
    return float(max(abs(np.linalg.eigvals(closed_cycle_linear(F,G,c,Ts,kp,ki)))))


def crossing_frequency(p,d,kp,ki):
    f=np.geomspace(10,p['fs_Hz']/2,401)
    data=returns(p,f,d,kp,ki)[0]
    mag=np.abs(data)-1
    out=[]
    for a,b,u,v in zip(f,f[1:],mag,mag[1:]):
        if u*v>=0:
            continue
        w=brentq(lambda w:abs(returns(p,[w],d,kp,ki)[0][0])-1,a,b)
        angle=np.angle(returns(p,[w],d,kp,ki)[0][0],deg=True)
        if angle>0:
            angle-=360
        out.append([w,180+angle])
    return out


def calculate(cfg,source):
    p,s=cfg['pub'],cfg['study']
    kp,ki=p['design_PI']
    Ts=1/p['fs_Hz']
    f=np.geomspace(10,4999,901)
    verify_f=np.r_[13,79,190,500,700,1100,1800,2480,2800,4100,4999]
    model=SwitchingMap(p)
    checks_harm=[]; delta=[]; unit_rows=[]; traces={}
    A,B,v,_,_,_,c=lift(p,.5)
    freq2=2j*np.pi*verify_f
    actual=np.array([c@np.linalg.solve(w*np.eye(3)-A,B) for w in freq2])
    continuous_transfer_delta=np.max(abs(actual-physical_transfer(p,freq2)))
    for d in p['duty_cases']:
        terms=returns(p,f,d,kp,ki)
        traces[f'd{d:.1f}']=np.column_stack([f,*[20*np.log10(abs(a)) for a in terms]])
        partial=returns(p,verify_f,d,kp,ki)
        series=sum_sidebands(p,verify_f,d,kp,ki,1600)
        multiplier=np.maximum(1,np.abs(partial[0]))
        checks_harm.append(np.max(np.abs(series-partial[0])/multiplier))
        _,_,_,F,G,Gav,c=lift(p,d)
        z0=model.steady(d)
        eps=1e-5
        estimate=(model.cycle(z0,d+eps/p['carrier_V'])-model.cycle(z0,d-eps/p['carrier_V']))/(2*eps)
        delta.append(np.max(abs(estimate-G)))
        unit_rows.append({'duty':d,'gain_crossing_Hz_and_PM_deg':crossing_frequency(p,d,kp,ki),
                         'exact_sampled_pole_radius':radius(F,G,c,Ts,kp,ki),
                         'avg_held_pole_radius':radius(F,Gav,c,Ts,kp,ki),
                         'sample_path_deviation_dB_10_250Hz_4p9kHz':(20*np.log10(abs(returns(p,[10,250,4900],d,kp,ki)[1]/returns(p,[10,250,4900],d,kp,ki)[0]))).tolist()})
    d=p['instability_Vref']*(p['Rload_ohm']+p['RL_ohm'])/(p['Vin_V']*p['Rload_ohm'])
    stability=[]
    ka,ia=p['instability_PI']
    for duty in (d,.6):
        for shift in s['sample_phase_Tsw']:
            _,_,_,F,G,Gavg,c=lift(p,duty,shift)
            stability.append({'duty':duty,'ADC_phase_Tsw':shift,'edge_exact_radius':radius(F,G,c,Ts,ka,ia),
                              'average_held_input_radius':radius(F,Gavg,c,Ts,ka,ia)})
    taste=returns(p,f,d,ka,ia)
    traces['nyquist']=np.column_stack([f,taste[0].real,taste[0].imag,taste[2].real,taste[2].imag])
    phase_sym=returns(p,[1234,5000-1234],.5,kp,ki)[0]
    traces['transient']=nonlinear_transient(p,model,d)
    return {'checks':{'original_ESR_RLC_transfer_and_independent_states_match':continuous_transfer_delta<1e-11,
                       'exact_switch_interval_and_series_of_PWM_aliases_match':max(checks_harm)<1e-7,
                       'falling_edge_input_gain_matches_finite_difference_exact_nonlinear_cycle':max(delta)<1e-9,
                       'symmetric_sampled_loop_gain_magnitude_about_half_sampling_rate':abs(abs(phase_sym[0])-abs(phase_sym[1]))<1e-12,
                       'sampling_and_modulation_injection_locations_give_different_returns':max(abs(np.array(v['sample_path_deviation_dB_10_250Hz_4p9kHz'])).max() for v in unit_rows)>3},
            'design_PI_3_duty_cases':unit_rows,'Fig14_original_and_shifted_case':stability,
            'max_series_vs_lifted_error':max(checks_harm),'max_input_column_difference':max(delta),
            'source':source['source_readback']},traces


def nonlinear_transient(p,model,d):
    Ts=1/p['fs_Hz']
    z=model.steady(d)
    setpoint=z[2]
    state=z+np.array([0.,.001,0.])
    med=p['carrier_V']*d
    last=med
    rows=[]
    loops=[p['design_PI'],p['instability_PI']]
    for n in range(2000):
        kp,ki=loops[int(n>=100)]
        e=setpoint-state[2]
        med+=ki*Ts*e
        new=med+kp*e
        duty=np.clip(last/p['carrier_V'],0,1)
        rows.append([n*Ts,state[2],state[0],duty])
        state=model.cycle(state,duty)
        last=new
        if state[0]<=0:
            break
    return np.asarray(rows)
