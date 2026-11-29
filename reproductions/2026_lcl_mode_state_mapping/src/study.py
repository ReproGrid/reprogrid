import numpy as np

from model import Converter


def summarize(grid,data):
    tr,jump,defect=data
    return {'instantaneous_pwm_vector_jump_v':jump,'initial_electrical_derivative_l2':defect,
            'max_peak_current_a':np.max(tr[:,5]),'max_pcc_amplitude_v':np.max(tr[:,6]),
            'minimum_pcc_amplitude_v':np.min(tr[:,6]),'peak_current_change_from_initial_a':np.max(abs(tr[:,5]-tr[0,5])),
            'peak_pcc_amplitude_deviation_v':np.max(abs(tr[:,6]-tr[0,6])),
            'max_power_change_w':np.max(abs(tr[:,3]-tr[0,3])),
            'max_pwm_request_v':np.max(tr[:,7]),
            'clipped_sample_fraction':np.mean(tr[:,7]>grid.v_lim)}


def calculate(cfg,source):
    p,f=cfg['table_III'],cfg['table_I_II']
    c=Converter(p,p_frac=f['illustrative_gfl_ig_dq_pu'][0])
    event=f['transfer_at_s']
    paths={k:(a,b,s) for a,b in (('gfl','gfm'),('gfm','gfl')) for s in ('mapped','none','phase','amplitude')
           for k in [a+'_to_'+b+'_'+s]}
    original={k:c.simulate(a,b,s,event) for k,(a,b,s) in paths.items()}
    result={k:summarize(c,x) for k,x in original.items()}
    delayed=c.simulate('gfl','gfm','mapped',event,shift=500,wait=.025)
    immediate=c.simulate('gfl','gfm','mapped',event,shift=500)
    improved=c.simulate('gfl','gfm','none',event,refine=True)
    realtime_difference=np.max(abs(improved[0]-original['gfl_to_gfm_none'][0]))
    phasor=max(max(c.phasor_check(k)) for k in ('gfm','gfl'))
    sensitivity=[]
    for kw in [{'cc':200,'vc':20,'pll':10},{'cc':450,'vc':50,'pll':35},
               {'v_mapping':'peak'},{'p_frac':.15},{'p_frac':.85},{'boost':.5}]:
        model=Converter(p,**kw)
        for mode1,mode2 in [('gfl','gfm'),('gfm','gfl')]:
            prep=summarize(model,model.simulate(mode1,mode2,'mapped',event))
            direct=summarize(model,model.simulate(mode1,mode2,'none',event))
            sensitivity.append({'assumptions':kw,'mode':[mode1,mode2],'mapped':prep,'direct':direct})
    error_scan=[]
    for theta in [0.,.02,.1,.226]:
        for amplitude in [0.,.02]:
            sim=c.simulate('gfl','gfm','amplitude',event,angle=theta,errors=amplitude)
            error_scan.append([theta,amplitude,sim[1],np.max(abs(sim[0][:,5]-sim[0][0,5]))])
    smooth_gfm=result['gfl_to_gfm_mapped']
    smooth_gfl=result['gfm_to_gfl_mapped']
    r=source['source_readback']
    return {'bidirectional_transition':result,'independent_phasor_continuous_equilibrium_residual':phasor,
            'full_time_grid_refinement_error':realtime_difference,
            'given_target_at_switch':summarize(c,immediate),'given_target_after_switch':summarize(c,delayed),
            'controller_sensitivity':sensitivity,'phase_and_voltage_mapping_tolerance':error_scan,
            'base_controller_values':[c.cc_p,c.cc_i,c.vc_p,c.vc_i,c.pll_p,c.pll_i],
            'operating_point_w':c.default.power,
            'checks':{'published_lcl_and_event':p['lf']==r['filter_l_h'] and p['lg']==r['grid_l_h'] and p['cf']==r['capacitor_f'] and event==r['transition_s'],
                      'independent_steady_equilibrium':phasor<1e-8,
                      'actual_gfl_to_gfm_edge':smooth_gfm['instantaneous_pwm_vector_jump_v']<1e-9 and smooth_gfm['max_power_change_w']<.01,
                      'actual_gfm_to_gfl_edge':smooth_gfl['instantaneous_pwm_vector_jump_v']<1e-9 and smooth_gfl['max_power_change_w']<.01,
                      'absent_mapping_common_state_is_preserved_but_pwm_not':result['gfl_to_gfm_none']['instantaneous_pwm_vector_jump_v']>1 and result['gfm_to_gfl_none']['instantaneous_pwm_vector_jump_v']>1,
                      'changed_target_is_not_same_equilibrium':np.max(abs(immediate[0][:,3]-c.default.power))>50 and immediate[1]<1e-8,
                      'bandwidth_sensitivity_mapper_invariant':all(x['mapped']['max_power_change_w']<.05 for x in sensitivity),
                      'time_step_refinement':realtime_difference<.01}}, {
                       **{k:v[0] for k,v in original.items()},'shift_at_switch':immediate[0],'shift_after_switch':delayed[0]}
