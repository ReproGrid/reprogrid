import numpy as np
from scipy.optimize import root

from model import equalize_sequences, evaluate_exact, fundamental, laplacian, paper_guard_bound, periodic, phase_load_sensitivity


def summarize(L,q0,k,alpha,sigma,end,tol):
    t,q,events,jump,vdot=evaluate_exact(L,q0,k,alpha,sigma,end,tol)
    intervals=[np.diff(np.r_[0,events[events[:,1]==i,0]]) for i in range(3)]
    return {'t':t,'q':q,'events':events,'event_total':len(events),'min_spacing_s':np.array([v.min() if len(v) else end for v in intervals]),
            'bound_s':paper_guard_bound(L,k,alpha,sigma),'mean_error':np.max(abs(q.mean(axis=1)-q0.mean())),
            'max_z_jump':max(jump,default=0.),'max_Vdot':max(vdot,default=0.),
            'first_event_simultaneous_count':int(np.sum(events[:,0]==events[0,0])) if len(events) else 0}


def calculate(c,original):
    p,s=c['published'],c['study']
    _,_,_,f0,r0=fundamental(p)
    l=np.array(p['feed_L_H'])
    equal_L=np.mean(l)-l
    _,_,_,equal_f,eq_residual=fundamental(p,equal_L)

    def terminal_Q_error(delta):
        _,_,_,s,_=fundamental(p,np.r_[delta,-sum(delta)]*.001)
        return np.diff(s.imag)

    solve=root(terminal_Q_error,equal_L[:2]*1000,tol=1e-11)
    lv=np.r_[solve.x,-sum(solve.x)]*.001
    _,_,_,f1,r1=fundamental(p,lv)
    negative=equalize_sequences(p,np.array([1]),np.array([1]))
    h=np.array(original['source_readback']['H_orders'])
    hm=[equalize_sequences(p,h,np.array(pair)) for pair in s['source_harmonic_pairs_A_rms']]
    h0,h1,h_adjust,h_error,h_balance=hm[1]
    wiring=[phase_load_sensitivity(p,a) for a in ([1,0,0],[1,-1,0])]
    L=laplacian(p['ring_edges'])
    tree=laplacian([e for e in p['ring_edges'] if e!=p['source_removed_edge']])
    q0=p['n_V_per_var']*f0.imag
    k,alpha,sigma,tmax,tol=(s['k_per_s'],s['alpha'],s['sigma'],p['comparison_window_s'],s['numerical_stop'])
    orig=summarize(L,q0,k,alpha,sigma,tmax,tol)
    failure=summarize(tree,q0,k,alpha,sigma,tmax,tol)
    hetero=summarize(L,q0,k,alpha,np.array(s['heterogeneous_sigma']),tmax,tol)
    sens=[summarize(L,q0,k,alpha*x,sigma,tmax,tol) for x in s['alpha_scales']]
    uniform_t=np.linspace(0,tmax,501)
    names=[orig,failure,hetero]
    tp,qp=periodic(L,q0,k,tmax,p['baseline_update_Hz'])
    rates=[1000*np.ptp(a['q'],axis=1) for a in names]
    pcheck=q0.mean()+(q0-q0.mean())*(1-3*k/p['baseline_update_Hz'])**np.arange(len(tp))[:,None]
    traces={'events':np.column_stack([uniform_t,*[np.interp(uniform_t,a['t'],val) for a,val in zip(names[:2],rates)],
                                     np.interp(uniform_t,tp,1000*np.ptp(qp,axis=1)),
                                     *[np.searchsorted(a['events'][:,0],uniform_t,side='right') for a in (orig,hetero)]]),
            'qsharing':np.c_[np.arange(1,4),f0.imag,f1.imag],
            'hsharing':np.c_[np.arange(1,4),abs(h0[:,0]),abs(h1[:,0]),abs(h0[:,1]),abs(h1[:,1])],
            'exact_uniform_events':orig['events'],'exact_nonuniform_events':hetero['events']}
    def concise(a):
        return {key:(val.tolist() if isinstance(val,np.ndarray) else val) for key,val in a.items() if key not in ('q','t','events')}
    return {'checks':{'published_original_positive_sequence_equations_close':max(r0,r1,eq_residual)<1e-9 and np.ptp(f1.imag)<1e-7,
                      'original_negative_and_harmonic_networks_conserve_currents':max(negative[4],*(v[4] for v in hm),*(v[1] for v in wiring))<1e-9,
                      'same_harmonic_rms_total_does_not_force_equal_individual_orders':h_error<1e-8 and np.ptp(abs(h1[:,0]))>1e-3,
                      'abstract_q_update_conserves_mean_for_both_original_graphs':max(a['mean_error'] for a in names)<1e-11,
                      'triangle_periodic_baseline_matches_independent_scalar_iteration':np.max(abs(pcheck-qp))<1e-10,
                      'event_consensus_decreases_original_lyapunov_energy':max(a['max_Vdot'] for a in names)<1e-10},
            'physical_Q_baseline_var':f0.imag.tolist(),'physical_Q_equalized_var':f1.imag.tolist(),
            'physical_Q_equal_L_only_var':equal_f.imag.tolist(),'reactive_L_change_mH':(lv*1000).tolist(),
            'phase_load_50ohm_neg_current_A_rms':[v[0].tolist() for v in wiring],
            'harmonic_sensitivities':[{'I5_I7_A_rms':pair,'adapted_virtual_L_mH':(record[2]*1000).tolist(),
                                       'spread_per_order_A':np.ptp(abs(record[1]),axis=0).tolist()} for pair,record in zip(s['source_harmonic_pairs_A_rms'],hm)],
            'exact_events_uniform':concise(orig),'exact_events_one_link_down':concise(failure),
            'exact_events_nonuniform':concise(hetero),'threshold_sensitivity':[concise(i) for i in sens],
            'periodic_broadcasts':3*int(tmax*p['baseline_update_Hz']),
            'relative_final_error':{name:np.ptp(a['q'][-1])/np.ptp(q0) for name,a in zip(('uniform','one_link_down','nonuniform'),names)},
            'periodic_closed_form_agreement':np.max(abs(pcheck-qp))},traces
