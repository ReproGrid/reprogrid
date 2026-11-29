import numpy as np

from model import I, admittance_matrices, angle_from_q, coefficients, determinant, joined, model


def calculate(c,reference):
    p,stud=c['published'],c['study']
    modes=('LADRC','PI')
    eye=np.array([[1,1j],[1,-1j]])/np.sqrt(2)
    f=np.geomspace(10,2200,221)
    spectral=1j*(2*np.pi*(f-p['f_Hz']))
    ys={kind:[] for kind in modes}
    delta=[]
    for kind in modes:
        A,B=admittance_matrices(p,kind)
        for z in spectral:
            analytical=coefficients(p,z,kind)
            state=-np.linalg.solve(z*np.eye(len(A))-A,B)[:2]
            delta.append(np.linalg.norm(analytical-state)/max(1,np.linalg.norm(analytical)))
            ys[kind].append(eye@analytical@eye.conj().T)
    y1,y2=[np.asarray(ys[k]) for k in modes]
    cases=[]
    for rx in stud['grid_R_over_X']:
        for scr in p['SCR']:
            for kind in modes:
                A,eq=joined(p,kind,scr,rx)
                ev=np.linalg.eigvals(A)
                pole=ev[np.argmax(ev.real)]
                cases.append({'r_over_x':rx,'scr':scr,'kind':kind,'pole':[pole.real,pole.imag],'eq_rhs_norm':eq})
    def curve(rx,kind):
        return [row['pole'][0] for row in cases if row['r_over_x']==rx and row['kind']==kind]
    band=[{'wo_scale':wo,'k_p_scale':wc,'max_real_at_SCR_1p2':np.linalg.eigvals(joined({**p,'wo':p['wo']*wo,'k_p':p['k_p']*wc},'LADRC',1.2,0)[0]).real.max()}
          for wo in stud['observer_speed_scales'] for wc in stud['command_bandwidth_scales']]
    values=[]
    for kind in modes:
        z=1j*np.geomspace(.06,2e5,2200)
        det=np.array([determinant(p,kind,s,1.2,0.) for s in z])
        values.append(det)
    D1,D2=values
    check_matrix=[]
    for kind in modes:
        A,B=admittance_matrices(p,kind)
        for s in (1j*10,1j*170,1j*280):
            direct=(np.linalg.solve(s*np.eye(len(A))-A,B))[6,1]
            check_matrix.append(abs(direct-angle_from_q(p,s,kind)))
    traces={'admittance':np.c_[f,20*np.log10(abs(y1[:,0,0])),20*np.log10(abs(y2[:,0,0])),
                                20*np.log10(abs(y1[:,0,1])),20*np.log10(abs(y2[:,0,1]))],
            'scr':np.c_[p['SCR'],curve(0,'LADRC'),curve(0,'PI'),curve(.2,'LADRC')],
            'return':np.c_[D1.real,D1.imag,D2.real,D2.imag]}
    expected=[reference['source_readback'][k+'_reported_stable'] for k in ('LADRC','PI')]
    return {'checks':{'source_LADRC_and_PI_phase_paths_match_direct_state_linearization':max(check_matrix)<1e-9,
                      'original_current_dc_and_PLL_admittance_matches_independent_block_method':max(delta)<1e-6,
                      'original_PCC_equilibrium_valid_for_every_SCR_grid_case':max(r['eq_rhs_norm'] for r in cases)<1e-6,
                      'published_decoupling_feedforward_matches_filter_cross_term':abs(p['Kd']*p['Kpwm']*p['Vdc_V']-2*np.pi*p['f_Hz']*p['L_H'])<2e-5,
                      'both_coupled_models_converge_to_inductive_behavior_beyond_control_band':max(abs(1-y[0]*1j*2*np.pi*150000*p['L_H']) for y in
                         (np.diag(coefficients(p,1j*2*np.pi*150000,k)) for k in modes))<.01},
            'max_relative_dq_admittance_crosscheck':max(delta),'max_PLL_path_abs_error':max(check_matrix),
            'grid_cases':cases,'source_tableII_stable':expected,'observed_lossless_stability':[[x<0 for x in curve(0,k)] for k in modes],
            'LADRC_bandwidth_sensitivity':band,'phase_derivative_gain_missing_if_in_rad':p['V_pcc_peak']},traces
