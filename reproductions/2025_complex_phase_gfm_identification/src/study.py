import numpy as np

from model import (errors, independent_prediction, initialize, load_original,
                   matrices, read_case, split_dynamics)


def calculate(cfg, source):
    root, stored, manifest = load_original()
    models, results, traces = {}, {}, {}
    for key, row in stored.items():
        order = int(key.split('_')[-1])
        system = matrices(row['parameter_vector'], order)
        models[key] = {'system':system, 'iteration':row['iteration'], 'validation_R2':row['validation_mean_r2'],
                       'discrete_spectral_radius':max(abs(np.linalg.eigvals(system[0])))}
    for case in cfg['cases']:
        t, v, u, input_error, time_error = read_case(root, case)
        key = f'{case["dataset"]}_{case["order"]}'
        system = models[key]['system']
        dt = t[1]-t[0]
        base, H = split_dynamics(u, dt, system)
        source_n = len(t) if case['source_initialization']=='full' else int(case['source_initialization'])
        x0 = initialize(base,H,v,source_n)
        pred = v[0]*np.exp(base+H@x0)
        independent = independent_prediction(system,u,dt,x0,v[0])
        ref_count = int(round(.25/dt))+1
        initializers, replay = {}, {}
        for length in cfg['study']['causal_state_windows_s']:
            count = int(round(length/dt))+1
            x = initialize(base,H,v,count)
            out = v[0]*np.exp(base+H@x)
            label = f'{length:g}s'
            replay[label] = out
            initializers[label] = {'whole_record':errors(v,out), 'after_common_250ms':errors(v,out,ref_count),
                                   'trained_initial_samples': count, 'initial_state': x.tolist()}

        zero = v[0]*np.exp(base)
        row = {'author_measurement_samples':len(t),'duration_s':t[-1]-t[0],'sample_s':dt,'input_archive_error_max':input_error,
               'sampling_nonuniformity_s':time_error,'published_state_samples':source_n,'published_style_initial_state':x0.tolist(),
               'published_open_loop':errors(v,pred), 'published_after_common_250ms':errors(v,pred,ref_count),
               'zero_state_after_common_250ms':errors(v,zero,ref_count),'causal_initialization':initializers,
               'independent_state_recurrence_max_error_pu':np.max(abs(pred-independent))}
        if case['dataset']=='EMT':
            B3, H3 = split_dynamics(u,dt,models['EMT_3']['system'])
            trial3 = v[0]*np.exp(B3+H3@initialize(B3,H3,v,int(round(.1/dt))+1))
            row['causal_three_state_after_common_250ms'] = errors(v,trial3,ref_count)
        results[case['name']] = row
        early = replay['0.1s']
        traces[case['name']] = np.column_stack([t,v.real,v.imag,pred.real,pred.imag,early.real,early.imag,zero.real,zero.imag])
    checks = {
        'original_dq_coordinates_reconstruct_deposit_input_sign_and_order':max(v['input_archive_error_max'] for v in results.values())<1e-10,
        'sample_grids_match_uniform_recurrence_assumption':max(v['sampling_nonuniformity_s'] for v in results.values())<1e-9,
        'all_selected_discrete_models_have_finite_stable_internal_modes':max(v['discrete_spectral_radius'] for v in models.values())<1,
        'scipy_state_space_agrees_with_explicit_state_recurrence':max(v['independent_state_recurrence_max_error_pu'] for v in results.values())<1e-8,
        'five_attributed_datasets_and_model_vectors_present':len(results)==5 and len(manifest['files'])==6,
    }
    return {'checks':checks,'source':source['source_readback'],'source_deposit':manifest['doi'],
            'models':{key:{k:v for k,v in row.items() if k!='system'} for key,row in models.items()},
            'cases':results},traces
