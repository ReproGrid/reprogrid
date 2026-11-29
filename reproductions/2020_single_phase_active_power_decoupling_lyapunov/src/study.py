import numpy as np

from model import periodic_estimate,run


def stats(x,end,p,q,s):
    if end is not None:
        return {'viable_duration_s':end,'declared_physical_domain_exit':True}
    period=1/p['f_Hz']
    tail=x[:,0] >= x[-1,0]-period*1e3
    begin=x[:,0] <= period*1e3
    v=x[tail,2]; b=x[tail,4]; ff=x[tail,6]
    return {'viable_duration_s':x[-1,0]/1e3,'declared_physical_domain_exit':False,
            'dc_ripple_pp_V':np.ptp(v),'max_dc_error_V':max(abs(v-p['Vdc_ref_V'])),
            'ripple_branch_min_max_V':[min(b),max(b)],'buffer_dc_mean_V':np.mean(b),
            'buffer_mean_change_first_to_last_cycle_V':np.mean(b)-np.mean(x[begin,4]),
            'b_current_approx_rms_difference_A':np.sqrt(np.mean((x[tail,3]-x[tail,8])**2)),
            'u2_saturation_fraction':np.mean((ff<1e-10)|(ff>1-1e-10)),
            'energy_reconciliation_max_J':max(abs(x[:,7]-x[0,7]))}


def calculate(cfg,source):
    p,s=cfg['pub'],cfg['study']
    traces,primary,analytic,sensitivity={},{},{},{}
    fc=s['nominal_buffer_center_fraction']
    for q in p['systems']:
        name=q['name']
        primary[name]={}
        for kind,mode,hold in [('LP_continuous','LP',False),('LP_sampled','LP',True),('FBL','FBL',True)]:
            x,end=run(p,q,s,mode,fraction=fc,eps=s['nominal_regularization_A'],sampled=hold)
            traces[name+'_'+kind]=x
            primary[name][kind]=stats(x,end,p,q,s)
        data={}
        for t in [0,.005]:
            _,v,i=periodic_estimate(t,p,q,fc)
            power=v*i
            data[str(t)]={'source_zero_dynamic_operating_buffer_current_A':i,'buffer_power_W':power,
                          'local_FBL_current_eigenvalue_per_s':-power/(q['Lb_H']*i*i),
                          'LP_nominal_condition_A_local_pole_per_s':-2*np.pi*p['f_bw_Hz'][2]}
        analytic[name]=data
        sensitivity[name]={'buffer_initial_energy_cases':{str(fraction):stats(*run(p,q,s,'LP',fraction=fraction,sampled=True),p,q,s)
                                                          for fraction in s['initial_buffer_fraction']}}
    nominal=p['systems'][0]
    sensitivity['300_or_2000_W_main_parameters']={
        'FBL_divide_by_ib':{str(eps):stats(*run(p,nominal,s,'FBL',fraction=fc,eps=eps,sampled=True),p,nominal,s)
                            for eps in s['FBL_singularity_regularization_A']},
        'estimated_Lb':{str(v):stats(*run(p,nominal,s,'LP',fraction=fc,L_factor=v,sampled=True),p,nominal,s)
                            for v in s['controller_Lb_tolerance']}}
    pf={}
    for factor in s['assumed_reference_input_power_factor']:
        x,end=run(p,nominal,s,'LP',fraction=fc,power_factor=factor,sampled=True)
        pf[str(float(factor))]=stats(x,end,p,nominal,s)
        traces['mismatch_'+str(float(factor))]=x
    checks={
         'original_four_state_energy_balance_is_preserved':max(m['LP_continuous']['energy_reconciliation_max_J'] for m in primary.values())<.004,
         'source_zero_dynamic_FBL_slope_changes_sign_over_a_cycle':all(row['0']['local_FBL_current_eigenvalue_per_s']>0>row['0.005']['local_FBL_current_eigenvalue_per_s'] for row in analytic.values()),
         'record_both_original_systems_and_hold_settings':len(primary)==2 and all(not m['LP_sampled']['declared_physical_domain_exit'] for m in primary.values()),
         'source_Lyapunov_buffer_control_runs_with_bounded_modulation_and_reaches_nominal_voltage':max(m['LP_continuous']['max_dc_error_V'] for m in primary.values())<15,
         'the_actual_buffer_energy_is_sensitive_to_average_input_power':abs(pf['0.98']['buffer_dc_mean_V']-pf['1.02']['buffer_dc_mean_V'])>2}
    return {'checks':checks,'two_original_systems':primary,'source_zero_dynamics':analytic,
             'sensitivities':sensitivity,'power_reference_mismatch':pf,'source':source['source_readback']},traces
