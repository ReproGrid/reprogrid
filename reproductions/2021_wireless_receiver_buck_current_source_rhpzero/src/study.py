import numpy as np
from model import (duty_step,linear,nested_pi,new_pi,point,source_formula,source_voltage)


def response(A,B,s):
    return np.linalg.solve(s*np.eye(len(A))-A,B)


def crossover(f,h):
    db=20*np.log10(abs(h))
    phases=np.unwrap(np.angle(h))*180/np.pi
    crossings=[]
    for k in np.flatnonzero(db[:-1]*db[1:]<=0):
        frac=-db[k]/(db[k+1]-db[k])
        crossings.append({'Hz':float(np.exp(np.log(f[k])+(np.log(f[k+1])-np.log(f[k]))*frac)),
                          'phase_margin_deg':180+phases[k]+(phases[k+1]-phases[k])*frac})
    return crossings


def measure(data,t,start):
    nominal=data[t<start][-1]
    x=data[t>=start]-nominal
    return {'dc_final_rise_V':x[-1,0],'initial_inductor_current_minimum_A':min(x[:,1]),
            'initial_output_voltage_minimum_V':min(x[:,2]),'output_voltage_final_rise_V':x[-1,2]}


def calculate(cfg,source):
    p,s=cfg['pub'],cfg['study']
    D,R,Cd,Co=(p[k] for k in ('D0','load_R_ohm','CDC_F','Co_F'))
    A,B=linear(p,D)
    Av,Bv=source_voltage(p)
    freq=np.geomspace(1,1e5,1001)
    f=2j*np.pi*freq
    model=np.array([response(A,B,w) for w in f])
    formulas=np.array([source_formula(p,w,D) for w in f])
    voltage=np.array([response(Av,Bv,w)[1] for w in f])
    maxerr=np.max(abs(model-formulas))/np.max(abs(formulas))
    pdual=p['PI_dual']
    kp,ki,kdc=(pdual[k] for k in ('Kp','Ki','Kdc'))
    inner=-kdc*model[:,0]
    outer=(kp+ki/f)*kdc*model[:,2]/(kdc*model[:,0]-1)
    loop_gain={'inner':crossover(freq,inner),'outer':crossover(freq,outer)}
    time=np.arange(round(s['end_s']*p['f_sw_Hz'])+1)/p['f_sw_Hz']
    t0=s['duty_step_time_s']
    avg=duty_step(p,time,t0,'average')
    cases={}; curves={}
    for phase in s['assumed_relative_PWM_phase_pu']:
        x=duty_step(p,time,t0,'switched',phase)
        cases[str(phase)]=measure(x,time,t0)
        if phase==0:
            curves['step']=np.column_stack([time*1000,avg,x])
    curves['bode']=np.column_stack([freq,*[20*np.log10(abs(x)) for x in (model[:,2],voltage,inner,outer)]])
    poles={str(kp):{'currentfed_max_pole_per_s':max(np.linalg.eigvals(new_pi(A,B,kp,p['PI_single']['Ki'],-1)).real),
                    'voltagefed_max_pole_per_s':max(np.linalg.eigvals(new_pi(Av,Bv,kp,p['PI_single']['Ki'],1)).real)}
           for kp in p['PI_single']['Kp']}
    dual=max(np.linalg.eigvals(nested_pi(A,B,kp,ki,kdc)).real)
    zeros=[]
    cv=np.eye(3)[-1]
    for rn in s['assumed_input_Norton_R_ohm']:
        G=0 if rn is None else 1/rn
        a,b=linear(p,D,G)
        source_zero=(D*D/R-G)/(2*np.pi*Cd)
        zeros.append({'assumed_Norton_R_ohm':rn,'derived_duty_output_zero_Hz':source_zero,
                      'direct_response_at_zero':abs(response(a,b,2*np.pi*source_zero)[-1])})
    z=(D*D/(Cd*R),-1/(Co*R))
    # Conventional PI zero locations change with regulation structure but not the plant zero.
    check={
      'closed_form_source_transfer_functions_match_state_space':maxerr<1e-10,
      'same_RHP_zero_appears_in_output_voltage_and_inductor_current':max(abs(response(A,B,z[0])[1:]))<1e-10,
      'stable_prototype_PI_and_unstable_high_gain_for_original_current_source':poles['0.016']['currentfed_max_pole_per_s']<0<poles['0.1']['currentfed_max_pole_per_s'],
      'nested_original_published_gains_give_LHP_poles':dual<0,
      'switched_rectifier_and_average_both_show_initial_inverse_voltage_step':min(row['initial_output_voltage_minimum_V'] for row in cases.values())<0 and measure(avg,time,t0)['initial_output_voltage_minimum_V']<0,
    }
    return {'checks':check,'source':source['source_readback'],'nominal_equilibrium':point(p,D).tolist(),
           'zero_Hz':[z[0]/(2*np.pi),z[1]/(2*np.pi)],'source_formula_max_relative_error':maxerr,
           'averaged_step':measure(avg,time,t0),'pwm_rectifier_phase_sensitivity':cases,
           'single_PI':poles,'nested_PI_max_pole_per_s':dual,'loop_margins':loop_gain,'source_impedance_sensitivity':zeros,
           'input_capacitor_sensitivity':[{ 'cap_F':c,'RHP_zero_Hz':D*D/(2*np.pi*c*R)} for c in s['assumed_link_C_in_F']]},curves
