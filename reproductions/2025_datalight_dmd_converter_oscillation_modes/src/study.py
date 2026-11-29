import numpy as np

from model import closest, conventional, corrected_frequency_identity, exact_signal, harmonic_dmd, snapshots


def serial(value):
    return np.column_stack([value.real,value.imag/(2*np.pi)])


def calculate(cfg,source):
    p,s=cfg['pub'],cfg['study']
    fs,f0=p['sample_hz'],p['base_hz']
    t,x=exact_signal(p)
    target=np.asarray([growth+2j*np.pi*freq for _,growth,freq in p['modes']])
    k, coeff = snapshots(x, fs, f0, p['dl_truncation'][-1])
    traces={'signal':np.column_stack([t,x]),'spectrum':np.column_stack([k*f0,abs(coeff[:,0])]),
            'mode_true':serial(target)}
    classic, dl, extra = {},{},{}
    for delay in p['delay_rows']:
        modes, shape, rank=conventional(x,fs,delay)
        match=closest(modes,target)
        classic[str(delay)]={'modes_real_per_s_frequency_Hz':serial(match).tolist(),'full_dimensions':list(shape),'rank':rank,
                            'worst_joint_mode_error_per_s':np.max(abs(match-target))}
        if delay==p['delay_rows'][0]:
            traces['mode_classic']=serial(match)
    for c in p['dl_truncation']+s['additional_DL_c']:
        modes,shape,rank,active=harmonic_dmd(x,fs,f0,c,p['coefficient_cutoff_V'])
        match=closest(modes,target)
        data={'modes_real_per_s_frequency_Hz':serial(match).tolist(),'full_dimensions':list(shape),
              'rank':rank,'excited_harmonics':active,'max_damping_error_per_s':np.max(abs(match.real-target.real)),
              'max_frequency_error_Hz':np.max(abs((match.imag-target.imag)/(2*np.pi)))}
        if c in p['dl_truncation']:
            dl[str(c)]=data
        else:
            extra[str(c)]=data
        traces[f'mode_DL{c}']=serial(match)
    c0=p['dl_truncation'][0]
    bandwidth=sorted(p['dl_truncation']+s['additional_DL_c'])
    traces['bandwidth']=np.column_stack([bandwidth,np.asarray(bandwidth)*f0])
    alt={}
    for v in ['literal_transpose','unprojected']:
        mode,*_=harmonic_dmd(x,fs,f0,c0,p['coefficient_cutoff_V'],variant=v)
        alt[v]=serial(closest(mode,target)).tolist()
    scaled={}
    for threshold in s['assumed_cutoff_V']:
        mode,*_=harmonic_dmd(x,fs,f0,c0,threshold)
        scaled[str(threshold)]=serial(closest(mode,target)).tolist()
    rng=np.random.default_rng(s['rng_seed'])
    noise={}
    for snr in s['assumed_noise_snr_dB']:
        script=x+rng.normal(0,np.std(x)*10**(-snr/20),len(x))
        mode,*_=harmonic_dmd(script,fs,f0,c0,p['coefficient_cutoff_V'])
        noise[str(snr)]=serial(closest(mode,target)).tolist()
    identity=np.asarray([corrected_frequency_identity(growth,freq,f0) for _,growth,freq in p['modes']])
    checks={
      'conventional_dmd_recovers_original_exact_modes':max(v['worst_joint_mode_error_per_s'] for v in classic.values())<1e-6,
      'datalight_dmd_identifies_all_three_mode_frequencies_within_a_hertz':max(v['max_frequency_error_Hz'] for v in dl.values())<1,
      'source_group_counts_and_delay_embedding_dimensions_match':len(x)==3200 and dl['40']['full_dimensions']==[81,7] and classic['32']['full_dimensions']==[32,3168],
      'truncation_below_harmonic_20_cannot_identify_1000_Hz':extra['19']['max_frequency_error_Hz']>25,
      'independent_scalar_trapezoid_modal_growth_is_consistent_with_exact_growth_rates':max(abs(identity.real-target.real))<.01,
    }
    return {'checks':checks,'conventional':classic,'datalight':dl,'bandwidth_tests':extra,
            'threshold_sensitivity':scaled,'noise_sensitivity':noise,'method_notation_sensitivity':alt,
            'independent_modal_trapezoid':serial(identity).tolist(),
            'source':source['source_readback']},traces
