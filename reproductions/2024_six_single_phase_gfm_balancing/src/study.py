import numpy as np

from model import Circuit,DroopSystem,dy,jac_equation_37,phase_basin


def calculate(cfg,source):
    p,c=cfg['table_I'],cfg['study']
    ran=np.random.default_rng(166)
    err=[]
    angles=[]
    for res in (p['secondary_light_r'],p['secondary_heavy_r']):
        fit=Circuit(p,res)
        for _ in range(25):
            s=fit.n*ran.uniform(.85,1.15,3)*p['nominal_v_rms']*np.exp(1j*ran.uniform(-np.pi,np.pi,3))
            exact,mesh=fit.mesh(s)
            printed,z1,z2=fit.printed_formula(s)
            err.append([max(abs(exact-printed)),max(abs(fit.m@mesh-fit.no_source@s))])
        angles.append([res,np.rad2deg(np.angle(z1)),np.rad2deg(np.angle(z2)),abs(z1)])
    n=DroopSystem(p,c)
    f=DroopSystem(p,c,variations=True)
    alt=DroopSystem(p,c,dispatch=True)
    nominal,capacity,kcl=n.run()
    mismatch,cap2,kcl2=f.run()
    predisp,cap3,kcl3=alt.run()
    inverse,_,_=n.run(reverse=True)
    ref,_,_=n.run(refine=True)
    dev=np.max(abs(ref[:,3:9]-nominal[:,3:9]))
    start,classification,converged,energy=phase_basin(c['unbalance_grid_count'])
    positions=np.array([[2/3,-2/3],[-2/3,2/3],[0,0],[0,1],[1,0],[1,1]])*np.pi
    pole_sets=[]
    residual=[]
    f0=1e-6*np.eye(2)
    for pt in positions:
        analytical=jac_equation_37(pt)
        numeric=np.column_stack([((dy((pt+d)[None,:])-dy((pt-d)[None,:]))/(2e-6))[0] for d in f0])
        residual.append(np.max(abs(analytical-numeric)))
        pole_sets.append(np.sort(np.linalg.eigvals(analytical).real).tolist())
    radius=np.rad2deg(np.abs(positions[0]))
    relative=[np.max(abs(np.abs(z[-1,1:3])-radius)) for z in (nominal,mismatch,predisp,inverse)]
    err_max=np.max(err,axis=0)
    return {'nodal_formula_kcl_errors':err_max.tolist(),'empirical_basin_by_orientation':np.bincount(classification[converged],minlength=2).tolist(),
            'basin_nonconvergent_grid_points':int(np.sum(~converged)),
            'lyapunov_function_max_upstep':energy,'phase_portrait_analytical_eigenvalues_normalized':pole_sets,
            'physical_loading_cases_z1_phase_deg_and_magnitude':angles,
            'final_phase_error_deg':dict(zip(('identical','heterogeneous','predispatch','opposite_sequence'),relative)),
            'final_sources_phase_deg':nominal[-1,1:3].tolist(),'final_sources_inverted_deg':inverse[-1,1:3].tolist(),
            'terminal_sequence_ratio_at_end':[nominal[-1,9],mismatch[-1,9],predisp[-1,9]],
            'peak_individual_va':[capacity,cap2,cap3],
            'fixed_time_refine_w_error':dev,'max_source_kcl_a':max(kcl,kcl2,kcl3),
            'checks':{'published_source_unit_and_voltage':p['va_unit']==source['source_readback']['one_inv_va'] and p['nominal_v_rms']==source['source_readback']['nominal_phase_v'],
                      'original_eq41_vs_eq43_circuit':np.max(err_max)<1e-9,
                      'six_source_grouped_kcl':max(kcl,kcl2,kcl3)<1e-10,
                      'two_balanced_separatrices':np.min(np.bincount(classification[converged],minlength=2))>400,
                      'nonincrease_of_lyapunov_and_linearizations':energy<1e-10 and max(residual)<1e-8,
                      'full_circuit_two_orientations':relative[0]<1e-5 and relative[-1]<1e-5 and nominal[-1,1]*inverse[-1,1]<0,
                      'refined_phasor_transient':dev<1e-4}},{
                       'nominal':nominal,'mismatch':mismatch,'predispatch':predisp,
                       'basin_pos':start[(classification==0)&converged],
                       'basin_neg':start[(classification==1)&converged]}
