import numpy as np
from scipy.integrate import solve_ivp

from model import criterion,dynamics,equilibrium,reduction,roots


def cases(p,s,table,power,threshold):
    start=s['plug_s'] if table=='tableIV' else s['alternate_plug_s']
    end=s['end_s'] if table=='tableIV' else 8.
    t=np.linspace(0,end,2401)
    coarse=solve_ivp(lambda time,y:dynamics(y,p,0,threshold),[0,start],np.zeros(7),
                     rtol=3e-9,atol=1e-10,dense_output=True,method='DOP853',max_step=.05)
    def stop_on_invalid_dc(t,y):
        return y[-1]-s['physical_stop_V']
    stop_on_invalid_dc.terminal=True
    stop_on_invalid_dc.direction=-1
    loaded=solve_ivp(lambda time,y:dynamics(y,p,power,threshold),[start,end],coarse.y[:,-1],
                     rtol=3e-9,atol=1e-10,events=stop_on_invalid_dc,dense_output=True,method='DOP853',max_step=.10)
    if not coarse.success or not loaded.success:
        raise RuntimeError("Unable to complete voltage-domain integration.")
    time_end=loaded.t[-1]
    tt=t[t<=time_end]
    xx=np.column_stack([coarse.sol(tt[tt<start]),loaded.sol(tt[tt>=start])])
    return np.column_stack([tt,xx.T]),float(time_end) if time_end<end else None


def calculate(cfg,source):
    p,s=cfg['pub'],cfg['study']
    cases_result={}; maximum_residual=0.
    for name,case in p.items():
        f,G=reduction(case)
        threshold=s['CPL_min_V']
        P_values=case['cpl_W']
        case_out=[]
        pcrit=f*f/(4*G)
        for P in P_values:
            vals=[]
            for voltage in roots(case,P,threshold):
                eq=equilibrium(case,voltage)
                rr=np.max(np.abs(dynamics(eq,case,P,threshold)))
                maximum_residual=max(rr,maximum_residual)
                eps=1e-6
                J=np.column_stack([(dynamics(eq+eps*j,case,P,threshold)-dynamics(eq-eps*j,case,P,threshold))/(2*eps)
                                    for j in np.eye(7)])
                sv,ss,hess,radial=criterion(case,P,voltage,threshold)
                vals.append({'VpoL_V':voltage,'maximum_real_per_s':max(np.linalg.eigvals(J).real),
                             'sigma_max':sv,'Eq29_Schur_gap':ss,'Pstar_Hessian_min_eig':hess,'outer_quadratic_Hessian_min_eig':radial})
            case_out.append({'P_W':P,'equilibria':vals})
        scalar=lambda x:f*x-G*x*x
        v0=f/G
        curve=[(V,scalar(V)) for V in np.linspace(0,v0,201)]
        cases_result[name]={'rows':case_out,'no_CPL_voltage_V':v0,'P_fold_W':pcrit,'V_fold_V':v0/2,'curve':curve}
    trs={}
    dyn={}
    for idx,(nam,case) in enumerate(p.items()):
        for power in case['cpl_W']:
            z,stop=cases(case,s,nam,power,s['CPL_min_V'])
            label=f'{nam}_{power}'
            trs[label]=z
            dyn[label]={'physical_stop_s':stop,'last_sample_voltage_V':z[-1,-1],
                        'minimum_voltage_at_or_after_plugin_V':np.min(z[z[:,0]>=(s['plug_s'] if idx==0 else s['alternate_plug_s']),-1])}
    nominal=p['tableIV']
    pert=[] 
    for vmin in s['CPL_cutoff_V_sensitivity']:
        case_samples,halt=cases(nominal,s,'tableIV',825,vmin)
        pert.append({'Vmin_V':vmin,'V_positive_equilibria_V':roots(nominal,825,vmin),
                     'physical_stop_s':halt,'last_sample_voltage_V':case_samples[-1,-1]})
    crest=cases_result['tableIV']['P_fold_W']
    sig=cases_result['tableIV']['rows'][0]['equilibria'][-1]['sigma_max']
    return {'checks':{'seven_original_states_recover_all_positive_load_line_roots':maximum_residual<1e-10,
                      'original_stability_table_brackets_exact_saddle_node':805<crest<810,
                      'paper_schur_criterion_has_opposite_sign_on_original_two_branches':all(r['equilibria'][0]['Eq29_Schur_gap']<0<r['equilibria'][1]['Eq29_Schur_gap'] for r in cases_result['tableIV']['rows'][:2]),
                      'original_nominal_source_is_in_the_global_weighted_matrix_bound':sig<1,
                      'original_825W_scenario_loses_positive_operating_domain_and_805W_reaches_equilibrium':dyn['tableIV_825']['physical_stop_s'] is not None and dyn['tableIV_805']['physical_stop_s'] is None},
            'models':cases_result,'original_dynamic':dyn,'published_CPL_knee_sensitivity':pert,
            'equilibrium_residual':maximum_residual,'source':source['source_readback']},{
              **trs,'loadline':np.asarray(cases_result['tableIV']['curve'])}
