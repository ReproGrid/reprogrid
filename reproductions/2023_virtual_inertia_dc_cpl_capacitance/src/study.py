import numpy as np
from scipy.optimize import brentq

from model import attraction_grid, capacitance_bound, equilibrium, initial_state, jacobian, make_rhs, simulate


def calculate(cfg,orig):
    p,s=cfg['source'],cfg['study']
    vn,V=p['Vn_V'],p['single_P_W']
    K,L,C=p['single_K_ohm'],p['single_L_H'],p['single_C_F']
    K1,L1=np.array([K]),np.array([L])
    K3,L3=np.array(p['triple_K_ohm']),np.array(p['triple_L_H'])
    Leq,Keq=1/sum(1/L3),1/sum(1/K3)
    Re=equilibrium(vn,K1,V)[0]**2/V
    Re3=equilibrium(vn,K3,p['triple_P_W'])[0]**2/p['triple_P_W']
    grid=np.geomspace(90,12000,221)
    c1=capacitance_bound(L,K,Re,grid)
    c3=capacitance_bound(Leq,Keq,Re3,grid)
    cand=np.geomspace(105,15000,41)
    boundaries=capacitance_bound(L,K,Re,cand)
    bound_res=max(abs(np.linalg.eigvals(jacobian(vn,K1,L1,c0,V,np.array([w]),0.)).real.max()) for w,c0 in zip(cand,boundaries))
    p0=p['single_P_step_W']; p3=p['triple_P_step_W']; C3=p['triple_C_F']; dur=s['transient_s'];
    one=[simulate(vn,K1,L1,C,step,np.array([w]),dur) for w,step in zip(p['single_W_rad_s'],[p0,p0,p0,p['large_inertia_P_step_W']])]
    three=[simulate(vn,K3,L3,C3,step,np.full(3,w),dur) for w,step in zip(p['triple_W_rad_s'],[p3,p3,p3,p['triple_large_inertia_P_step_W']])]
    reduced=simulate(vn,np.array([Keq]),np.array([Leq]),C3,p3,np.array([p['triple_W_rad_s'][1]]),dur)
    delta=np.max(abs(reduced['states'][:,-1]-three[1]['states'][:,-1]))
    r=np.array([0.])
    w=np.array([715.]); x=initial_state(vn,K1,V,w,r); f=make_rhs(vn,K1,L1,C,V,w,r)
    j_fd=np.column_stack([(f(x+1e-4*v)-f(x-1e-4*v))/2e-4 for v in np.eye(len(x))]); j0=jacobian(vn,K1,L1,C,V,w,r)
    design=[simulate(vn,K1,L1,Cd,step,np.array([125]),dur) for Cd in p['design_C_F'] for step in (p['design_step_W'],p['design_heavy_step_W'])]
    design_Re=equilibrium(vn,K1,p['design_P_W'])[0]**2/p['design_P_W']
    design_bound=float(capacitance_bound(L,K,design_Re,125))
    sweep=[{'line_R_ohm':res,'rightmost_at_45kW_per_s':[float(np.linalg.eigvals(jacobian(vn,K1,L1,C,45000,np.array([w]),res)).real.max()) for w in p['single_W_rad_s']]} for res in s['line_resistance_ohm']]
    mismatch_Fs=np.asarray(s['triple_filter_bandwidth_scales'])*p['triple_W_rad_s'][1]
    discrep=simulate(vn,K3,L3,C3,p3,mismatch_Fs,dur)
    current=discrep['states'][:,3:6]
    alt=brentq(lambda p0:2*equilibrium(vn,K3,p0)[0]**2/(p0*Leq)-p['triple_W_rad_s'][1],25000,39000)
    plots={f'roa_{w}':attraction_grid(vn,K,L,C,V,w,s['roa_horizon_s'],s['roa_step_s']) for w in [0,715,415,357,2000]}
    ps=np.linspace(10000,40000,81)
    pole_cols=[np.array([np.linalg.eigvals(jacobian(vn,K1,L1,Cd,pw,np.array([125]),0.)).real.max() for pw in ps]) for Cd in p['design_C_F']]
    time=one[0]['t']
    ters=lambda a:[{k:v for k,v in row.items() if k not in ('t','states')} for row in a]
    traces={'c_bounds':np.c_[grid,1000*c1,1000*c3], 'single':np.column_stack([time,*[run['states'][:,-1] for run in one]]),
            'triple':np.column_stack([time,*[run['states'][:,-1] for run in three]]),'poles':np.c_[ps/1000,*pole_cols],**plots}
    return {'checks':{'analytic_jacobian_matches_independent_central_difference':np.max(abs(j_fd-j0))<1e-5,
                      'independent_eigenvalues_locate_analytic_Routh_boundary':bound_res<1e-7,
                      'three_original_circuits_match_parallel_equivalent_voltage':delta<2e-5,
                      'table_one_rounded_optimal_bandwidth_matches':abs(2*Re/L-orig['source_readback']['single_opt_rad_s'])<2,
                      'optimum_capacitance_smaller_than_algebraic_droop':capacitance_bound(L,K,Re,2*Re/L)<capacitance_bound(L,K,Re,0),
                      'design_capacitance_crosses_original_Routh_boundary':p['design_C_F'][0]<design_bound<p['design_C_F'][1]},
            'single_opt_max_rad_s':[2*Re/L,Re/L], 'single_base_and_opt_mF':[1000*capacitance_bound(L,K,Re,w) for w in (0,2*Re/L)],
            'table_III_opt_max_rad_s_at_36kW':[2*Re3/Leq,Re3/Leq],'power_for_original_printed_optimum_W':alt,
            'design_125rad_s_bound_mF':1000*design_bound,'single_transients':ters(one),'design_transients':ters(design),'triple_transients':ters(three),
            'full_vs_aggregate_max_bus_difference_V':delta,'nominal_triple_equivalent_K_L':[Keq,Leq],
            'ROA_slice_converged_counts':{k:int(v[:,2].sum()) for k,v in plots.items()},'ROA_grid_total':len(plots['roa_0']),
            'line_R_sensitivity':sweep,'mismatched_bandwidth_ratio_error_amps':float(np.max(abs(current[:,0]-current[:,2]/2))),
            'eig_threshold_residual_per_s':bound_res},traces
