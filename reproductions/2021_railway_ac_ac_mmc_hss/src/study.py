import numpy as np

from model import harmonic,numerical,orbit,power_balance_and_multiplier


def calculate(cfg,source):
    p,a=cfg['table_I'],cfg['assumptions']; load=p['rail_rms']*np.sqrt(2)/a['rail_current_peak_fig3_a']; order=a['base_order_primary']
    idx,coeff,err,diff=harmonic(p,load,order)
    t,reference=numerical(p,diff,coeff.sum(axis=0).real,a); x=orbit(idx,coeff,p,t)
    rf=np.fft.fft(reference,axis=0)/len(reference)
    spec=np.c_[idx[order+1:]*p['rail_hz'],2*abs(coeff[order+1:,6]),2*abs(rf[idx[order+1:],6])]
    target=source['source_readback']['cap_voltage_ripple_harmonic_orders']; convergence=[]; assumptions=[]
    for height in a['harmonic_orders']:
        ix,cz,_,_=harmonic(p,load,height)
        vals=[]
        for k in target:
            vals.append(abs(cz[height+k,6]-coeff[order+k,6])*2 if k<=height else 2*abs(coeff[order+k,6]))
        convergence.append([height,*vals])
    for factor in a['load_scalers']:
        ix,z,_,_=harmonic(p,load*factor,order)
        assumptions.append({'load_ohm':load*factor,'cap_mean_v':z[order,6].real,
                            'target_peak_ripple_v':[2*abs(z[order+q,6]) for q in target]})
    rail=(x[:,:3]+x[:,3:6]).sum(axis=1)/2
    circ=coeff[order+1,:3]+coeff[order+1,3:6]; circ=circ/2
    imbalance=max(abs(circ-circ.mean()))/max(1e-12,abs(circ.mean()))
    unwanted=max(abs(coeff[order+1::2,6:]).ravel())
    ledger=[power_balance_and_multiplier(p,load,x[165],printed) for printed in (False,True)]
    m={'energy_balance_and_floquet_by_orientation':ledger,'assumed_resistive_rail_load_ohm':load,'arm_aggregate_capacitance_f':p['c_sub']/p['submodules'],
       'capacitor_voltage_dc_v':coeff[order,6].real,'voltage_target_peak_harmonics_v':[2*abs(coeff[order+q,6]) for q in target],
       'largest_odd_cap_harmonic_v':unwanted,'rail_output_actual_peak_a':max(abs(rail)),'rail_current_split_imbalance':imbalance,
       'rail_load_sensitivity':assumptions,'hss_linear_residual':err,'hss_to_independent_time_max_voltage_error_v':np.max(abs(x[:,6:]-reference[:,6:])),
       'checks':{'original_frequency_relationship':abs(p['grid_hz']-3*p['rail_hz'])<1e-12,
                 'physical_energy_cancellation_and_printed_residual':ledger[0][0]<1e-5 and ledger[1][0]>1e3,
                 'hss_residual':err<1e-4,'independent_time_calculation':np.max(abs(x[:,6:]-reference[:,6:]))<40,
                 'published_three_sideband_frequencies_present':min(abs(coeff[order+np.array(target),6]))>1,
                 'odd_capacitor_harmonics_are_numerical_zero':unwanted<1e-5}}
    return m,{'voltage':np.c_[1000*t,x[:,6]/1000,reference[:,6]/1000,x[:,9]/1000],
              'spectrum':spec,'current':np.c_[1000*t,rail/1000,x[:,0]/1000,x[:,3]/1000],
              'convergence':np.array(convergence)}
