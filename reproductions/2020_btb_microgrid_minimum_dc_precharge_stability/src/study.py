import numpy as np

from model import charge_threshold,charging,energy_residual,numerical_threshold


def calculate(cfg,source):
    p,s=cfg['pub'],cfg['study']
    C,V,T=p['C_each_F'],p['V_dc_ref_V'],p['charge_deadline_analytic_s']
    transfer=p['P_transfer_source_W']
    Pg=p['two_grid_rated_VA']
    V0=p['V_initial_source_V']
    ts=np.linspace(0,s['duration_s'],501)
    dirs={'bad':-transfer,'good':transfer}
    traces,tests={},{}
    for R in [p['R_dc_analytic_ohm'],p['R_dc_table_ohm'],p['R_dc_line_case1_ohm']]:
        tests[f'{R:g}']={}
        for label,Pi in dirs.items():
            vi,vj,loss=charging(C,R,Pi,Pg,ts,V0,V0)
            traces[f'transient_{R:g}_{label}']=np.column_stack([ts*1000,vi,vj,np.full_like(ts,V)])
            by=np.interp(T,ts,vj)
            hit=np.interp(V,vj,ts) if vj[-1]>=V else None
            tests[f'{R:g}'][label]={'event_target_reached_by_deadline':bool(by>=V),'V_j_at_deadline_V':by,
               'charge_time_s':hit,'initial_threshold_for_V_j_V':numerical_threshold(C,R,Pi,Pg,T,V),
               'line_energy_J_after_duration':loss[-1],
               'relative_energy_closure':energy_residual(C,Pi,Pg,ts,vi,vj,loss)/(sum(abs(x) for x in [Pg,Pi])*ts[-1])}
    direct={label:{'single_C_FigEq10_V':charge_threshold(C,V,Pg+Pi,T),'two_C_V':charge_threshold(2*C,V,Pg+Pi,T)}
            for label,Pi in dirs.items()}
    tt=np.linspace(.002,.025,230)
    traces['thresholds']=np.column_stack([tt*1000, [charge_threshold(C,V,Pg-transfer,t) for t in tt],
                        [charge_threshold(2*C,V,Pg-transfer,t) for t in tt],[charge_threshold(2*C,V,Pg+transfer,t) for t in tt]])
    required=C*(V**2-V0**2)/T
    axis=np.linspace(-1000,1000,201)
    physical=Pg-axis-required
    literal=Pg-axis+required
    traces['power_margins']=np.column_stack([axis,physical,literal])
    signature={}
    for mode,Pi in dirs.items():
        x=-Pi
        signature[mode]={'charging_required_W':required,'P_ij_outgoing_W':x,
                         'Eq9_Eq13_margin_W':Pg-x-required,'Eq16_as_printed_margin_W':Pg-x+required}
    sens=[]
    for frac in s['power_factor_available']:
        for deadline in s['deadlines_s']:
            sens.append({'active_power_fraction':frac,'deadline_s':deadline,**{
                label:charge_threshold(2*C,V,Pg*frac+Pi,deadline) for label,Pi in dirs.items()}})
    resistance=p['R_dc_line_case1_ohm']
    asym=[{'delta_initial_i_V':diff,**{
      label:float(charging(C,resistance,Pi,Pg,np.array([0,T]),V0+diff,V0)[1][-1])
      for label,Pi in dirs.items()}} for diff in s['initial_dc_difference_V']]
    checks={
      'two_independent_capacitor_implementations_share_lossless_threshold':max(abs(direct[k]['two_C_V']-tests['0'][k]['initial_threshold_for_V_j_V']) for k in dirs)<1e-7,
      'two_terminal_RC_model_passes_energy_closure_with_resistive_losses':max(r['relative_energy_closure'] for v in tests.values() for r in v.values())<1e-7,
      'directional_thresholds_and_outcomes_at_source_740_V':tests['0']['bad']['initial_threshold_for_V_j_V']>740>tests['0']['good']['initial_threshold_for_V_j_V'],
      'original_fig12_thresholds_match_combined_not_single_capacitance':max(abs(direct[k]['two_C_V']-source['source_readback'][f'published_min_dc_precharge_{k}_direction_V']) for k in dirs)<.12,
      'literal_and_rearranged_inequalities_give_explicit_different_predictions':signature['bad']['Eq9_Eq13_margin_W']<0<signature['bad']['Eq16_as_printed_margin_W'],
    }
    return {'checks':checks,'terminals':tests,'analytical_thresholds':direct,'algebra_audit':signature,
            'power_deadline_sensitivity':sens,'initial_voltage_imbalance_sensitivity':asym,'source':source['source_readback']},traces
