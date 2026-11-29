import numpy as np
from scipy.optimize import minimize
from model import carson_line, impedance, sweep, nodal, profiles, run_control, penalty, dispatch


def jacobian(fn, point, h=1e-5):
    delta = np.eye(len(point)) * h
    return np.column_stack([(fn(point + d) - fn(point - d)) / (2*h) for d in delta])


def summary(route, p):
    v = route[:, 1:3]
    return {'minimum_voltage_pu':v.min(axis=0).tolist(), 'max_voltage_pu':v.max(axis=0).tolist(),
            'voltage_violation_samples':int(np.count_nonzero(penalty(v,p['I2_voltage_penalty_range_pu']))),
            'mean_technical_loss_kW':route[:, -1].mean(),
            'max_sample_reactive_change_Mvar':np.max(abs(np.diff(route[:, 3:5], axis=0)), axis=0).tolist()}


def calculate(cfg, source):
    p, c = cfg['pub'], cfg['study']
    _, zp = carson_line(p)
    z = impedance(p, zp)
    pv, load = profiles(p, c['length_steps'])
    classic, err_1, margin_1 = run_control(p, c, z, pv, load, False)
    adapted, err_2, margin_2 = run_control(p, c, z, pv, load, True)
    zip_trace, err_3, _ = run_control(p, c, z, pv, load, True, 1.)
    idx = [0, 190, 196, 317, 390, 510, 575]
    differences = []
    snapshots = {}
    cross = {}
    min_hessian = np.inf
    for k in idx:
        q = adapted[k, 3:5]/p['base_MVA']
        cap = np.sqrt((np.array(p['PV_MVA']) / p['base_MVA'])**2 - pv[k]**2)
        def flow(q_):
            return sweep(z,c['base_v_pu'],pv[k]+1j*q_,load[k],0)
        v, i = flow(q)
        v_check, i_check = nodal(z,c['base_v_pu'],pv[k]+1j*q,load[k],0)
        differences.append(max(max(abs(v-v_check)),max(abs(i-i_check))))
        def objective(q_):
            _, b = flow(q_)
            return (z.real*abs(b)**2).sum()
        def in_band(q_):
            magn = abs(flow(q_)[0][1:])
            lo, hi = p['I2_voltage_penalty_range_pu']
            return np.r_[magn-lo,hi-magn]
        sol = minimize(objective,q,method='SLSQP',bounds=list(zip(-cap,cap)),
                       constraints=[{'type':'ineq','fun':in_band}],options={'ftol':1e-11})
        snapshots[str(k)] = {'PV_MW':(pv[k]*p['base_MVA']).tolist(),'ES_Q_Mvar':(q*p['base_MVA']).tolist(),
            'centralized_feasible':bool(sol.success and min(in_band(sol.x))>=-1e-8),
            'centralized_Q_Mvar':(sol.x*p['base_MVA']).tolist(),
            'centralized_loss_kW': objective(sol.x)*p['base_MVA']*1000,
            'actual_loss_kW':adapted[k,-1]}
        dj = jacobian(lambda x:abs(flow(x)[1][1:])**2,q)
        hv = jacobian(lambda x:jacobian(lambda y:np.atleast_1d(objective(y)),x).ravel(),q,1e-4)
        min_hessian=min(min_hessian,min(np.linalg.eigvalsh((hv+hv.T)/2)))
        cross[str(k)] = dj.tolist()

    k=0
    cap = np.array(p['PV_MVA'])/p['base_MVA']
    def control_terms(q):
        v = abs(sweep(z,c['base_v_pu'],1j*q,load[k],0)[0][2:])
        return dispatch(v,np.array([1.02,1.02]),np.zeros(2),cap,c['droop_deadband_pu'],p['droop_endpoints_pu'])
    dyn = jacobian(control_terms,np.zeros(2))
    rates={}
    sens={}
    for mu in c['mu_levels']:
        route,_,_=run_control(p,dict(c,filter_mu=mu),z,pv,load,True)
        rates[str(mu)] = max(abs(np.linalg.eigvals((1-mu)*np.eye(2)+mu*dyn)))
        sens[str(mu)] = summary(route,p)
    sse={}
    for gain in c['SSE_gain_levels']:
        out,_,_=run_control(p,dict(c,Q_SSE_gain_per_pu=gain),z,pv,load,True)
        sse[str(gain)] = summary(out,p)
    # Use small sinusoidal Q at the PCC to assess local objective gradient crosstalk
    # without the unknown Eq. (4) gain translating voltage reference to Q.
    t = 2*np.pi*np.arange(240)/24
    q_bias=np.zeros(2)
    a=0.01
    def dq_corr(deg):
        jj = []
        for tk in t:
            qs=q_bias+a*np.sin([tk,tk+np.deg2rad(deg)])
            values=abs(sweep(z,c['base_v_pu'],pv[0]+1j*qs,load[0],0)[1][1:])**2
            jj.append(values)
        return (2*np.mean(np.array(jj)*np.sin(t)[:,None],axis=0)/a).tolist()
    dither={str(phase):dq_corr(phase) for phase in c['dither_phase_offsets_deg']}
    a_wash=np.exp(-c['washout_per_step'])
    steps=24
    wash={'stable_fig2_ZOH_pole':a_wash,'literal_eq1_ZOH_pole':1/a_wash,
          'decay_fig2_after_one_period':a_wash**steps,
          'growth_eq1_after_one_period':a_wash**(-steps)}
    checks={'original_OpenDSS_Carson_sequence_projection':abs(zp-(.3061+.6270j))<3e-4,
            'radial_branch_sweep_independent_nodal_solver':max(differences)<1e-9,
            'complex_power_balance_all_controls':max(err_1,err_2,err_3)<1e-10,
            'original_topology_and_local_cross_response_test':abs(dither['0'][0]-dither['90'][0])>.01,
            'voltage_droop_limits_fixed_and_reference_search_bounds':np.all(np.abs(adapted[:, 5:7]-1.)<=.05+1e-12),
            'literal_equation_vs_causal_block_diagram_disagreement':wash['literal_eq1_ZOH_pole']>1>wash['stable_fig2_ZOH_pole']}
    return {'checks':checks,'source':source['source_readback'],'line_Z1_ohm_mile':[zp.real,zp.imag],
            'phase_matrix_source':'Original OpenDSS four-wire geometry plus neutral Kron reduction',
            'equivalent_radial_branch_z_pu':[[x.real,x.imag] for x in z],
            'traditional':summary(classic,p),'adaptive':summary(adapted,p),'zip_50I_50Z':summary(zip_trace,p),
            'max_nodal_crosscheck_pu':max(differences),'max_complex_power_residual_pu':max(err_1,err_2,err_3),
            'minimum_convex_denomEq16_pu':[margin_1,margin_2],'global_loss_minimum_snapshot_hessian_eigenvalue':min_hessian,
            'reference_points':snapshots,'local_I_squared_jacobian_per_puQ':cross,'reactive_dither_demodulated_gradients':dither,
            'traditional_low_voltage_local_spectral_radius_by_mu':rates,'inertia_sensitivity':sens,
            'SSE_gain_sensitivity':sse,'washout':wash}, {'traditional': classic,'adaptive': adapted,'zip':zip_trace}
