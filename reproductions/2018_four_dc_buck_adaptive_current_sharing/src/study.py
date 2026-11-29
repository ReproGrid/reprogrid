import numpy as np
from model import adaptive,block_matrix,published_matrix,single


def calculate(c,ref):
    p,s=c['published'],c['study']
    eqs=[]
    for mode in ('IV','VI'):
        A,B,T=published_matrix(p,mode,p['kp_v'],p['ki_v'])
        X,Y=block_matrix(p,mode,p['kp_v'],p['ki_v'])
        eqs.append(max(np.max(abs(A-T@X@np.linalg.inv(T))),np.max(abs(B-T@Y))))
    t=np.linspace(0,s['duration_s'],1201)
    vs=single(p,'VI',t); iv=single(p,'IV',t)
    r1=[np.linalg.eigvals(published_matrix(p,'VI',v,p['ki_v'])[0]).real.max() for v in np.linspace(.01,1,80)]
    iv_pole=np.linalg.eigvals(published_matrix(p,'IV',p['kp_v'],p['ki_v'])[0]).real.max()
    dat=[adaptive(p,s,kind,s['default_threshold_A'],'resistor') for kind in ('fixed','no_comp','compensated')]
    width=[{'threshold_A':row,**adaptive(p,s,'compensated',row,'resistor')[1]} for row in s['threshold_sweep_A'] if row!=s['default_threshold_A']]
    sensitivity=[{'load_kind':k,**adaptive(p,s,'compensated',s['default_threshold_A'],k)[1]} for k in ('CPL','constant_current')]
    d=[x[0] for x in dat]; logs=[x[1] for x in dat]
    traces={'single':np.c_[t,vs,iv], 'four':np.c_[d[0][:,0],d[0][:,1],d[1][:,1],d[2][:,1],d[2][:,2:]],
            'roots':np.c_[np.linspace(.01,1,80),r1,np.full(len(r1),iv_pole)]}
    return {'checks':{'paper_state_system_matches_independent_PI_block_open_loop':max(eqs)<1e-7,
                      'original_IV_reaches_higher_damped_dominant_mode_than_VI_in_table_I':iv_pole<np.linalg.eigvals(published_matrix(p,'VI',p['kp_v'],p['ki_v'])[0]).real.max(),
                      'original_bumpless_compensator_restores_duty_value_at_guard_fall':len(logs[2]['duty_steps_at_gain_fall'])>0 and max(logs[2]['duty_steps_at_gain_fall'])<1e-12,
                      'same_gain_schedule_without_compensator_has_nonzero_fall_step':max(logs[1]['duty_steps_at_gain_fall'])>1e-7,
                      'resistor_load_final_bus_near_publication_droop_equilibrium':max(abs(v['bus_end_V']-v['bus_equilibrium_V']) for v in logs)<.04},
            'source_IV_rightmost_pole':iv_pole,'source_VI_rightmost_pole':float(np.linalg.eigvals(published_matrix(p,'VI',p['kp_v'],p['ki_v'])[0]).real.max()),
            'four_resistor_nominal':logs,'different_thresholds':width,'load_sensitivity':sensitivity,'source_transform_max_residual':max(eqs)},traces
