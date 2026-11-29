import numpy as np
from scipy.optimize import minimize_scalar
from model import ppc_target,project,simulate


def summarize(x,xexit,case):
    t=x[:,0]
    inside=(x[:,3]>=x[:,5])&(x[:,3]<=x[:,6])
    un=np.flatnonzero(~inside)
    ins=np.flatnonzero(inside)
    last=x[t>=t[-1]-.5]
    return {'PPC_transform_exit_s':xexit,'initial_error_rad':x[0,3],
            'first_in_envelope_s':None if ins.size==0 else t[ins[0]],
            'last_violating_sample_s':None if un.size==0 else t[un[-1]],
            'envelope_violation_samples':len(un),'infeasible_QP_samples':int(np.count_nonzero(x[:,7]==0)),
            'peak_current_A':max(abs(x[:,4])),'max_abs_position_error_last_half_s':max(abs(last[:,3])),
            'limit_active_samples':int(np.count_nonzero(abs(x[:,4])>=10-1e-10)),
            'observer_bound_underestimate_samples':int(np.count_nonzero(abs(x[:,9]-x[:,10])>x[:,8])),
            'post_switch_max_err_rad':None if case!='III' or t[-1]<10 else max(abs(x[t>=10,3]))}


def calculate(cfg,source):
    p,s=cfg['pub'],cfg['study']
    runs,cases={},{}
    for case in p['cases']:
        k=case['name']
        cases[k]={}
        for ctrl in ('baseline','CBF','PPC'):
            x,fail=simulate(p,s,case,ctrl)
            runs[k+'_'+ctrl]=x
            cases[k][ctrl]=summarize(x,fail,k)
    tolerance={}
    stage=p['cases'][1]
    for jf in s['assumed_inertia_factors']:
        for multiplicity in s['assumed_disturbance_bound_multipliers']:
            x,f=simulate(p,s,stage,'CBF',jf=jf,multiplier=multiplicity)
            tolerance[f'J{jf}_bound{multiplicity}']=summarize(x,f,stage['name'])
    sample={}
    for frequency in s['assumed_computation_hz']:
        x,f=simulate(p,s,p['cases'][2],'CBF',fs=frequency)
        sample[str(frequency)]=summarize(x,f,'III')
    audits=[]
    for lo,hi,v in [(-8,4,6),(-3,5,0),(-12,8,-15),(1,6,-4),(-8,-4,2)]:
        p0,_=project(v,lo,hi,10)
        p1=minimize_scalar(lambda x: .5*(x-v)**2,bounds=(max(-10,lo),min(10,hi)),method='bounded',
                           options={'xatol':1e-12}).x
        audits.append(abs(p0-p1))
    checks={
      'original_three_cases_and_current_limit_exercised':len(runs)==9 and max(r['peak_current_A'] for k in cases.values() for r in k.values())<=10,
      'QP_projection_agrees_with_an_independent_bounded_numerical_solver':max(audits)<1e-6,
      'caseII_initial_condition_is_outside_PPC_domain_and_CBF_can_enter':cases['II']['PPC']['PPC_transform_exit_s']==0 and cases['II']['CBF']['first_in_envelope_s'] is not None,
      'caseIII_switch_independently_exercised':cases['III']['CBF']['post_switch_max_err_rad'] is not None,
      'PPC_transformed_coordinates_have_consistent_origin':ppc_target(p,0,0,np.array([1.,1.]),np.zeros(2),np.zeros(2))==0,
    }
    return {'checks':checks,'case_metrics':cases,'inertia_and_bound_sensitivity':tolerance,
            'observer_sampling_sensitivity':sample,'scalar_QP_independent_max_error_A':max(audits),'source':source['source_readback']},runs
