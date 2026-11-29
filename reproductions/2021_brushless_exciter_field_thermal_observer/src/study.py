import numpy as np

from model import PhysicalExciter,lossless,mapping,observe,resistance


def calculate(cfg,source):
    p,s=cfg['pub'],cfg['study']
    C=p['rotor_C_F']
    Daxis=np.asarray(s['duty_mapping'])
    Taxis=np.asarray(s['temperature_axis_C'])
    eng=PhysicalExciter()
    n=s['substeps_per_switch_cycle']
    runtime=(s['settle_cycles'],s['measured_cycles'])
    modern=np.asarray([[eng.run(p,d,T,C,n,*runtime) for d in Daxis] for T in Taxis])
    mapped=mapping(Taxis,Daxis,modern)
    refined={}
    for T in (40,100):
        for d in (.25,.5,.99):
            course=mapped([[T,d]])[0]
            fine=eng.run(p,d,T,C,n*2,*runtime)
            refined[f'{T}C_{d}']={'field_A':abs(course[0]-fine[0]),'dc_A':abs(course[1]-fine[1]),
                                  'fine_relative_energy_closure':abs(fine[-1])/max(1,p['Vdc_V']*abs(fine[1]))}
    power_test=lossless(p,Daxis,40)
    nominal=mapped([[40,.99]])[0]
    temp_sens={}
    for d in [.25,.5,.99]:
        rows=mapped([[40,d],[60,d],[80,d],[100,d]])
        temp_sens[str(d)]={'I_dc_A':rows[:,1].tolist(),'A_per_C_final_difference':(rows[-1,1]-rows[0,1])/60}
    cap_sens=[]
    for c in s['supplemental_C_F']:
        for d in [.5,.99]:
            cap_sens.append([c,d,*eng.run(p,d,40,c,n,*runtime)[:4]])
    traces={}
    final={}
    for T0 in [30,100]:
        for gain in s['temperature_gain_C_A_s']:
            out=observe(p,s,mapped,T0,gain,s['observer_sample_Hz'])
            name=f'T{T0}_{gain:g}'
            if gain==s['nominal_temp_gain_C_A_s']:
                traces[f'T{T0}']=out[::25]
            error=out[:,3]-out[:,2]
            final[name]={'initial_abs_T_error_C':abs(error[0]),'final_abs_T_error_C':abs(error[-1]),
                         'abs_T_error_last_1s_mean_C':np.mean(abs(error[out[:,0]>=7])),
                         'field_RMS_last_1s_error_A':np.sqrt(np.mean((out[out[:,0]>=7,4]-out[out[:,0]>=7,5])**2))}
    cut=mapped(np.column_stack([np.full_like(Daxis,40),Daxis]))
    exact_derivative=(p['Vdc_V']*nominal[1]-nominal[4])/max(1,p['Vdc_V']*nominal[1])
    return {'checks':{'field_and_input_current_follow_original_switching_topology_with_positive_power':nominal[0]>0 and nominal[1]>0,
                      'time_step_refinement_agrees_for_nominal_duty_and_temperature_points':max(x['field_A'] for x in refined.values())<.75,
                      'lossless_formulas_recover_Cu_power_balance':np.max(abs(power_test[0]**2*resistance(p,40)-power_test[1]*p['Vdc_V']))<1e-10,
                      'finite_capacitor_model_preserves_overall_power_at_nominal_duty':abs(exact_derivative)<.07,
                      'temperature_to_input_current_slope_is_much_smaller_at_low_duty':abs(temp_sens['0.25']['A_per_C_final_difference'])<abs(temp_sens['0.99']['A_per_C_final_difference'])},
           'original_40C_0p99_physical':nominal.tolist(),'step_refinement':refined,'steady_observer_sensitivity':temp_sens,
           'assumed_capacitor_sensitivity':cap_sens,'estimated_dynamic_errors':final,
           'source':source['source_readback']},{
              **traces,'mapping_40C':np.column_stack([Daxis,cut[:,0],cut[:,1],power_test.T]),
              'input_temp':np.column_stack([Taxis,modern[:,1,1],modern[:,2,1],modern[:,-1,1]])}
