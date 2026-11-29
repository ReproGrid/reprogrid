import numpy as np

from model import ESC,current_circle,direct_circle_check


def summarize(grid,pref,replay):
    a,b,latch,kg=replay
    eq,pole=grid.direct_equilibrium(pref,kg,a[-1,1:4])
    if eq is None:
        stored,err=None,None
    else:
        stored=eq.tolist()
        err=max(abs(grid.rhs(0,a[-1,1:4],pref,kg)))
    return {'reference_pu':pref,'end_time_s':a[-1,0],'domain_exit_s':b,'latch_s':latch,
            'final_terminal_pu':a[-1,4:8].tolist(),
            'equilibrium_angle_speed_e':stored,'equilibrium_rightmost_pole_s':pole,
            'last_vector_field_infinity_norm':err}


def calculate(cfg,source):
    g,f=cfg['table_I'],cfg['figs2_13']
    static_check=[]
    for v,r in [(1,0),(1,1),(.7,.2),(.9,.5),(1.3,1.)]:
        eq=current_circle(v,2,r,1.)
        static_check.append(max(abs(eq-direct_circle_check(v,2,r,1,eq))))
    vgrid=np.linspace(.5,1.5,201)
    static=np.array([[v,*current_circle(v,2,0,1.),*current_circle(v,2,1,1.)] for v in vgrid])
    orig=current_circle(1.,2,1,1.)
    orig_err=max(abs(orig-source['source_readback']['orig_fig3_at_v1_r1']))
    bare=ESC(g,1,.1)
    transfer=bare.admissible_range(0)
    p,q=f['stable_discharge'],f['stable_charge']
    reverse_labels=['negative','negative_beyond','negative_extreme']
    forward_labels=['positive','positive_beyond','positive_extreme']
    cases={k:bare.transient(x) for k,x in zip(forward_labels+reverse_labels,f['tested_discharge']+f['tested_charge'])}
    for label,x in zip(forward_labels+reverse_labels,f['tested_discharge']+f['tested_charge']):
        cases[label]+=(x,)
    z=bare.transient(p,step=.0075)
    ref=cases['positive'][0][-1,1:]
    timestep=max(abs(ref-z[0][-1,1:]))
    kvg=np.linspace(0,50,51)
    eqlim=np.array([[k,*ESC(g,1,.1,kv_pu=k).admissible_range(0.)] for k in kvg])
    probes=[]
    for scr,rx in f['operating_cases']:
        for kg in [0.,*f['kg_candidates']]:
            grid=ESC(g,scr,rx)
            probes.append({'scr':scr,'R_over_X':rx,'kg_pu':kg,
                           'range_pu':grid.admissible_range(kg).tolist(),
                           'charge':summarize(grid,-1.,grid.transient(-1.,kg,f['compensated_voltage_threshold'] if kg else None)),
                           'discharge':summarize(grid,1.,grid.transient(1.,kg,f['compensated_voltage_threshold'] if kg else None))})
    charge_bare=bare.transient(-1.)
    charge_comp=bare.transient(-1.,-.12,f['compensated_voltage_threshold'])
    compensated_limit=bare.admissible_range(-.12)
    dense_limit=bare.dense_equilibrium_limit(-.12)
    nominal_range_disagreement=max(abs(dense_limit-compensated_limit))
    sensitivity=[]
    for xv in [.0,.1,.2,.4]:
        for kq in [0.02,g['listed_kq_pu'],10.]:
            grid=ESC(g,1,.1,xv=xv,kq_pu=kq)
            sensitivity.append({'xv_pu':xv,'kq_pu':kq,
                                'positive':summarize(grid,p,grid.transient(p)),
                                'negative':summarize(grid,q,grid.transient(q))})
    bench=ESC(g,1,.1,xv=.2)
    printed_eq=np.max([max(abs(np.asarray(bench.terminal(delta,e))-bench.printed_terminal(delta,e)))
                       for delta in np.linspace(-2.8,2.8,13) for e in (.8,1.,1.2)])
    summaries={k:summarize(bare,case[-1],case[:-1]) for k,case in cases.items()}
    return {'fig3_marked_r1_limits':orig.tolist(),'fig3_error_pu':orig_err,
            'fig7_equilibrium_ranges':transfer.tolist(),'phase_trajectories':summaries,
            'charge_with_compensation':summarize(bare,-1.,charge_comp),
            'charge_compensated_equilibrium_bound_pu':compensated_limit.tolist(),
            'charge_bound_independent_angle_sweep_error_pu':nominal_range_disagreement,
            'compensation_sensitivity':probes,'virtual_impedance_and_q_integral_sensitivity':sensitivity,
            'normalization_listed_a':g['listed_peak_a'],
            'normalization_si_derived_a':2*g['nominal_va']/(3*g['nominal_peak_v']),
            'derived_q_integrator_pu':bare.kq,'independent_power_circle_max_error':max(static_check),
            'printed_terminal_crosscheck_error':printed_eq,'refined_step_end_error':timestep,
            'checks':{'source_original_power_and_dynamic_points':g['nominal_va']==source['source_readback']['rated_va']
                        and [p,q]==[source['source_readback']['discharge'],source['source_readback']['charge']],
                      'fig3_r1_label_parity':orig_err<.011,
                      'direct_constrained_static_circle':max(static_check)<1e-8,
                      'terminal_electrical_equations_14_21':printed_eq<1e-12,
                      'near_limiting_nominal_phase_trajectories':summaries['positive']['equilibrium_angle_speed_e'] is not None
                          and summaries['negative']['equilibrium_angle_speed_e'] is not None,
                      'time_step_refinement':timestep<1e-6,
                      'voltage_threshold_latch':charge_comp[2] is not None and charge_comp[3]==-.12,
                      'charge_case_limited_range':compensated_limit[1]>-1 and charge_comp[1] is not None and nominal_range_disagreement<2e-5}}, {
                       'static':static,'eq_limit':eqlim,'charge_bare':charge_bare[0],'charge_comp':charge_comp[0],
                       **{k:case[0] for k,case in cases.items()}}
