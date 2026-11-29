import numpy as np

from model import mmf_coefficients,phasor_factor_independent,slot_pressure_orders,star_of_slots,verify_fft


def calculate(cfg,source):
    tab,t,s=cfg['table_I'],cfg['table_II'],cfg['table_III_IV']
    q=tab['slots']
    poles=np.asarray(tab['pole_counts'])
    harmonics=[]
    kw=[]
    scan=[]
    error_fft=[]
    largest_balance=0.
    for n in poles:
        p=n//2
        analytical,belt,three,assign=star_of_slots(q,p)
        cross=phasor_factor_independent(q,p)
        h,wide,direction,sides=mmf_coefficients(belt,p,300,t['stator_r_outer_mm'],t['slot_width_mm'])
        index=np.arange(1,301)
        tested=slot_pressure_orders(q,p,.1)
        gcd=int(np.gcd(q,n))
        force_scale_scan={str(k):slot_pressure_orders(q,p,k).tolist() for k in [.05,.1,.2]}
        selected=all(np.all(np.asarray(h)%gcd==0) for h in force_scale_scan.values())
        widths={}
        for width in [.5,1.,1.5]:
            spec=mmf_coefficients(belt,p,300,t['stator_r_outer_mm'],t['slot_width_mm']*width)[1]
            widths[str(width)]=np.linalg.norm(spec[index!=p])
        error_fft.append(verify_fft(sides,150))
        driving_order=abs(1-direction*index/p)
        prominent=np.argsort(h)[-9:][::-1]
        largest_balance=max(largest_balance,abs(three.sum()))
        kw.append([n,analytical,cross])
        harmonics.append(wide)
        scan.append({'poles':int(n),'belt_assignment':assign.tolist(),
                     'pitch_factor':abs(np.sin(np.pi*p/q)),
                     'thin_slot_MMF_THD':np.linalg.norm(h[index!=p]),
                     'finite_slot_MMF_THD':np.linalg.norm(wide[index!=p]),
                     'slot_width_sensitivity':widths,
                     'mmf_order_top':[[int(index[k]),float(h[k]),float(driving_order[k])] for k in prominent],
                     'slotting_pressure_fourier_orders':tested.tolist(),'gcd_force_order':gcd,
                     'permeance_sensitivity_order_sets':force_scale_scan,
                     'force_periodicity_invariant':selected})
    kw=np.array(kw)
    ref=np.array(tab['reported_kw'])
    error_kw=max(abs(kw[:,1]-ref))
    orig_freq=np.asarray(s['test_kr'])*s['table_iii_fundamental_hz']
    f_diff=np.max(abs(orig_freq-s['test_f_hz']))
    low_time=np.asarray(s['test_kr'])*(poles[0]//2)
    natural=np.asarray(s['rotor_natural_hz'][0])
    resonance_rpm=natural[np.abs(s['test_r'])]*60/low_time
    rated=np.linspace(0,1300,301)
    source_read=source['source_readback']
    thd_error=np.asarray([x['thin_slot_MMF_THD'] for x in scan])-tab['fig2_mmf_thd']
    return {'kw_balance_table':kw.tolist(),'published_kw_max_abs_difference':error_kw,
            'independent_short_pitch_formula_error':max(abs(kw[:,1]-kw[:,2])),
            'window_fft_max_complex_magnitude_difference':max(error_fft),
            'winding_harmonic_scans':scan,'thin_slot_thd_difference_to_published':thd_error.tolist(),
            'table_III_frequency_recalculated_hz':orig_freq.tolist(),'table_III_freq_max_error_hz':f_diff,
            'table_IV_five_excitation_crossings_rpm':resonance_rpm.tolist(),
            'max_three_phase_emf_unbalance':largest_balance,
            'checks':{'same_poles_original':tab['pole_counts']==source_read['pole_cases'] and q==source_read['original_slots'],
                      'all_five_original_winding_factors':error_kw<1e-6 and largest_balance<1e-10,
                      'independent_six_belt_geometry':max(abs(kw[:,1]-kw[:,2]))<1e-7,
                      'independent_mmf_fft':max(error_fft)<1e-7,
                      'maxwell_pressure_gcd_set_for_all_five':all(x['force_periodicity_invariant'] for x in scan),
                      'published_force_frequency_scaling':f_diff<.11}},{
                      'k_w':np.column_stack((kw[:,:2],ref)),
                      'harmonics':np.column_stack((np.arange(1,301),np.maximum(np.array(harmonics).T,1e-8))),
                      'symmetry':np.column_stack((poles,[x['gcd_force_order'] for x in scan])),
                      'campbell':np.column_stack((rated,rated*low_time[0]/60,rated*low_time[3]/60,
                                                  rated*low_time[2]/60,np.full_like(rated,natural[4]),np.full_like(rated,natural[8])))}
