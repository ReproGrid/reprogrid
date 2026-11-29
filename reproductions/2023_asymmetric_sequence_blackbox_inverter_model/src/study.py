import numpy as np
from model import phases,sogi,step_outputs,zoh_channels,split_power


def delay(t,y,hold,target,base):
    ok=abs(y-target)<=.02*abs(target-base)
    on=t>=hold
    misses=np.flatnonzero(on&~ok)
    if not len(misses):
        return 0.
    if misses[-1]+1==len(t):
        return None
    return float(t[misses[-1]+1]-hold)


def calculate(cfg,source):
    p,c=cfg['pub'],cfg['study']
    dt=c['dt_s']
    t=np.arange(round(c['run_end_s']/dt)+1)*dt
    w=2*np.pi*c['assumed_grid_f_Hz']
    angle=w*t
    base=p['v_neg_d_V']
    on,off=p['test3_on_s'],p['test3_off_s']
    active=(t>=on)&(t<off)
    new=c['test3_plateau_readback_V']
    cmd=(new-base)*active
    poss=np.full(len(t),p['v_pos_d_V'],complex)
    neg=base+cmd+1j*p['v_neg_q_V']
    vabc=phases(poss,neg,angle)
    send,receive,phase=sogi(t,vabc,w,c['SOGI_k'])
    tfs=[(p['neg_d_to_d_num'],p['neg_d_to_d_den']),(p['neg_d_to_q_num'],p['neg_d_to_q_den'])]
    i=zoh_channels(t,cmd,tfs)
    trace_book=np.column_stack([step_outputs(t,0,on,off,new-base,y) for y in tfs])
    filtered=zoh_channels(t,receive.real-base,tfs)
    # The nominal sequence detector is allowed to settle before the input pulse.
    y_filter=np.where((t>=.10)[:,None],filtered,0.)
    ip=np.full(len(t),p['i_pos_d_A'],complex)
    ineg=i[:,0]+1j*i[:,1]
    iabc=phases(ip,ineg,angle)
    direct=(vabc*iabc).sum(axis=1)
    energy,mean,cos,sin=split_power(poss,neg,ip,ineg,angle)
    loss_norm=(p['v_pos_d_V']*p['i_pos_d_A']*1.5)/p['i_dc_A']
    eps=np.max(abs(i-trace_book))
    fidelity=np.max(abs(direct-energy))
    window=(t>.25)&(t<.32)
    rms_2f=np.mean(np.hypot(cos[window],sin[window]))/loss_norm
    traces={'test3':np.column_stack([t,neg.real,receive.real,i,y_filter,direct/loss_norm,energy/loss_norm])}
    experiments={'plateau_d_A':np.mean(i[window,0]),'plateau_q_A':np.mean(i[window,1]),
                 'peak_d_negative_A':min(i[active,0]),'peak_q_negative_A':min(i[active,1]),
                 'DC_100Hz_peak_ripple_A':rms_2f,
                 'original_base_P_W':p['v_pos_d_V']*p['i_pos_d_A']*1.5,
                 'nominal_vdc_efficiency_product_V':loss_norm,
                 'mean_injected_active_W':np.mean(mean[window])}
    sags={}
    for d in p['asymmetric_sag_depth']:
        event=(t>=p['sag_on_s'])&(t<p['sag_off_s'])
        delta=p['v_pos_d_V']*d*event
        # Subtract one phase-a cosine. Its phasor contributes 1/3 to each sequence.
        Va=phases(poss,base+1j*p['v_neg_q_V']+np.zeros(len(t)),angle)
        Va[:,0]-=delta*np.cos(angle)
        ds,ns,_=sogi(t,Va,w,c['SOGI_k'])
        calc=zoh_channels(t,-delta/3,tfs)
        traces[f'sag_{d}']=np.column_stack([t,base-delta/3,ns.real,ds.real,*calc.T])
        high=(t>.25)&(t<.28)
        vrec=phases(poss-delta/3,base+1j*p['v_neg_q_V']-delta/3,angle,-delta*np.cos(angle)/3)
        verify=max(abs(Va-vrec).ravel())
        sags[str(d)]={'positive_and_negative_theoretical_delta_V':-p['v_pos_d_V']*d/3,
                      'SOGI_positive_plateau_mean_V':np.mean(ds[high].real),
                      'SOGI_negative_d_plateau_mean_V':np.mean(ns[high].real),
                      'negative_d_only_current_contribution_A':calc[high].mean(axis=0).tolist(),
                      'phase_reassembly_max_V':verify}
    sweep={}
    for gain in c['SOGI_gain_sweep']:
        dseq,nseq,_=sogi(t,vabc,w,gain)
        slice_=(t>on)&(t<off-.005)
        sweep[str(gain)]={'post_step_sogi_2pct_latency_ms': None,
                          'maximum_artificial_positive_voltage_excursion_V':max(abs(dseq[slice_].real-p['v_pos_d_V']))}
        dlay=delay(t[slice_],nseq[slice_].real,on,new,base)
        sweep[str(gain)]['post_step_sogi_2pct_latency_ms']=None if dlay is None else dlay*1000
    off_f={}
    for f in c['direct_grid_frequency_cases_Hz']:
        inp=phases(poss,neg,2*np.pi*f*t)
        y,n,ph=sogi(t,inp,w,c['SOGI_k'])
        off_f[str(f)]={'negative_d_voltage_mean_V':np.mean(n[window].real),
                       'negative_d_signal_std_V':np.std(n[window].real),
                       'positive_frame_frequency_Hz':np.mean(np.diff(np.unwrap(ph[window])))/(dt*2*np.pi)}
    plate={}
    for v in c['test3_readback_range_V']:
        plate[str(v)]=[(v-base)*a[0][-1]/a[1][-1] for a in tfs]
    checks={'published_negative_admittances_match_independent_analytic_steps':eps<1e-8,
            'abc_instantaneous_power_exactly_matches_original_2omega_split':fidelity<1e-9,
            'one_phase_sag_positive_negative_and_zero_sequence_decomposition':
                max(x['phase_reassembly_max_V'] for x in sags.values())<1e-9,
            'SOGI_original_causal_sequence_and_voltage_cases_executed':
                abs(sweep[str(c['SOGI_k'])]['post_step_sogi_2pct_latency_ms'])<80 and len(off_f)==3,
            'original_nominal_power_and_steady_linear_response_checked':
                np.allclose(np.mean(i[window],axis=0),plate[str(new)],atol=.005)}
    return {'checks':checks,'source':source['source_readback'],'negative_d_step':experiments,
            'conditional_sag_inputs_and_published_channel_only':sags,'detector_gain_sensitivity':sweep,
            'grid_frequency_sensitivity':off_f,'source_figure_readback_voltage_sensitivity':plate,
            'two_step_implementations_max_A':eps,'two_power_implementations_max_W':fidelity},traces
