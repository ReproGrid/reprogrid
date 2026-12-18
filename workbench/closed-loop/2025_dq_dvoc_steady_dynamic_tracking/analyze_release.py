"""Independent phasor polynomial, zero-delay modes and measured native waveforms."""
import argparse
import json
from pathlib import Path
from hashlib import sha256
import shutil

import numpy as np


def load(file):
    return json.loads(file.read_text())


def save(file, data):
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n')


def independent(config):
    p = config['table']
    w = 2*np.pi*p['grid_Hz']
    x = w*(p['Lf_H']+p['Lg_H'])*p['I_peak_A']/p['E_peak_V']
    eta = p['nominal_eta_pu']
    result = {}
    for case in config['cases']:
        theta = w*case['delay_us']*1e-6 if case['implementation']=='classic' else 0.
        # S = Sr + m*(exp(jωTd)-1+jμ(1-m))/η; z=m+jXS, m=|z|².
        power = np.array([complex(case['p_reference_pu'],case['q_reference_pu']),
                          (np.exp(1j*theta)-1+1j*case['mu'])/eta, -1j*case['mu']/eta])
        voltage = 1j*x*power
        voltage[1] += 1
        poly = np.polynomial.polynomial.polymul(voltage, voltage.conj()).real
        poly[1] -= 1
        roots = np.polynomial.polynomial.polyroots(poly)
        high = max(q.real for q in roots if abs(q.imag)<1e-9 and q.real>0)
        z = np.polynomial.polynomial.polyval(high,voltage)
        s = np.polynomial.polynomial.polyval(high,power)
        assert abs(z-complex(*case['z_equilibrium']))<1e-9
        assert abs(s-complex(*case['independent_power_pu']))<1e-9
        result[case['key']] = dict(voltage_peak_pu=round(abs(z),10),
                                  angle_rad=round(np.angle(z),10),
                                  power_pu=[round(s.real,10),round(s.imag,10)])
    # At zero setpoints, zero delay and μ=0, linearize in the grid rotating frame.
    # d(z)/dt = -ωηJi, d(i)/dt = ω(z-Rv(i-lp))/X - ωJi.
    identity = np.eye(2); j = np.array([[0,-1],[1,0]]); zero = np.zeros((2,2))
    bare = np.block([[zero,-w*eta*j],[w/x*identity,-w*j]])
    rv = .3; lp = 2*np.pi*config['hpf_hz']
    damped = np.block([[zero,-w*eta*j,zero],
                       [w/x*identity,-w*j-w*rv/x*identity,w*rv/x*identity],
                       [zero,lp*identity,-lp*identity]])
    abscissa = {k:round(float(np.linalg.eigvals(a).real.max()),8) for k,a in [('bare',bare),('damped',damped)]}
    assert abscissa['bare']>0 and abscissa['damped']<0
    return dict(phasor=result, zero_delay_spectral_abscissa_per_s=abscissa)


def trace(file, config, case):
    p = config['table']
    a = np.loadtxt(file,delimiter=',',skiprows=1)
    assert np.isfinite(a).all()
    t = a[:,0]; current=a[:,[1,3,5]]/p['I_peak_A']; voltage=a[:,[2,4,6]]/p['E_peak_V']
    clarke = np.array([[2/3,-1/3,-1/3],[0,1/np.sqrt(3),-1/np.sqrt(3)]])
    i=current@clarke.T; v=voltage@clarke.T
    actual=np.column_stack(((v*i).sum(axis=1),v[:,1]*i[:,0]-v[:,0]*i[:,1]))
    tail=t>=case['duration_s']-.05
    record=dict(terminal_power_pu=actual[tail].mean(0).tolist(),
                controller_terminal_power_pu=a[tail,-2:].mean(0).tolist(),
                oscillator_power_pu=a[tail,-4:-2].mean(0).tolist(),
                oscillator_voltage_pu=float(a[tail,-5].mean()),
                terminal_span_pu=np.ptp(actual[tail],axis=0).tolist(),
                phase_current_peak_A=float(np.abs(a[:,[1,3,5]]).max()),
                phase_voltage_peak_V=float(np.abs(a[:,[2,4,6]]).max()))
    if case['rv']==0:
        magnitude = np.linalg.norm(actual,axis=1)
        early=(t>0)&(t<=.01); late=t>=case['duration_s']-.01
        record['power_rms_growth_ratio']=float(np.sqrt(np.mean(magnitude[late]**2)/np.mean(magnitude[early]**2)))
    else:
        expected=np.array(case['independent_power_pu'])
        record['independent_abs_error_pu']=np.abs(actual[tail].mean(0)-expected).tolist()
    return record,a,actual


def plot(config, signals, destination):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    colors=['#1b7c83','#456ba3','#b67531','#a34b6b']
    plt.rcParams.update({'font.size':11,'axes.titleweight':'bold','axes.titlelocation':'left','axes.labelcolor':'#263c4c','text.color':'#203845','font.family':'DejaVu Sans'})
    fig,axes=plt.subplots(2,3,figsize=(15.2,8.2),layout='constrained',facecolor='#eef3f6')
    fig.suptitle('Digital delay in a physically wired three-phase dVOC loop',fontsize=22,weight='bold',x=.025,ha='left')
    for ax in axes.flat:
        ax.set_facecolor('#fcfeff');ax.grid(color='#d8e3ea',lw=.65);ax.spines[['top','right']].set_visible(False)
    ax=axes[0,0]
    for delay,color in zip(config['original']['delays_us'],colors):
        a,p=signals[f'classic-{delay:03d}us'];ax.plot(a[:,0]*1e3,p[:,1],color=color,label=f'{delay} µs',lw=1.7)
    ax.set(title='Classic dVOC: reactive-power offset',xlabel='Time (ms)',ylabel='Terminal Q (pu)',xlim=(0,240));ax.legend(ncol=2,loc='lower right',frameon=False)
    ax=axes[0,1];d=np.array(config['original']['delays_us']);native=[abs(signals[f'classic-{n:03d}us'][1][-500:,1].mean()) for n in d]
    ax.fill_between(d,np.array(config['original']['theoretical_delta_q_pu'])-.035,np.array(config['original']['theoretical_delta_q_pu'])+.035,color='#d8e9f0',label='Prior ±0.035 pu band')
    ax.plot(d,config['original']['theoretical_delta_q_pu'],'o',color='#546b80',label='Table II theory',ms=7);ax.plot(d,native,'D-',color='#a34b6b',label='Native magnitude',ms=5,lw=1.7)
    ax.set(title='Original comparison: magnitude',xlabel='Harmonic oscillator delay (µs)',ylabel='|Q error| (pu)');ax.legend(frameon=False,fontsize=9)
    ax=axes[0,2];a,_=signals['classic-200us'];window=a[:,0]>=.56
    for k,c in enumerate(['#1b7c83','#b67531','#a34b6b']):ax.plot((a[window,0]-.56)*1e3,a[window,1+2*k],color=c,lw=1.6,label=f'Phase {"ABC"[k]}')
    ax.set(title='200 µs: measured phase currents',xlabel='Time in final two cycles (ms)',ylabel='Current (A)');ax.legend(frameon=False,ncol=3,fontsize=9)
    ax=axes[1,0]
    for delay,color in zip(config['original']['delays_us'],colors):
        a,_=signals[f'classic-{delay:03d}us'];ax.plot(a[:,0]*1e3,a[:,-5],color=color,lw=1.6,label=f'{delay} µs')
    a,_=signals['classic-200us-mu005'];ax.plot(a[:,0]*1e3,a[:,-5],'--',color='#516b84',label='200 µs, μ=.05',lw=1.6)
    ax.set(title='Oscillator magnitude and μ sensitivity',xlabel='Time (ms)',ylabel='Voltage peak (pu)',xlim=(0,240));ax.legend(frameon=False,fontsize=9)
    ax=axes[1,1];a,p=signals['dq-200us-nonzero-reference'];ax.plot(a[:,0]*1e3,1000*(p[:,0]-.25),label='P − 0.25 pu',color=colors[0]);ax.plot(a[:,0]*1e3,1000*(p[:,1]-.1),label='Q − 0.10 pu',color=colors[3]);ax.axhline(0,lw=.8,color='#8799a3');ax.set(title='dq delay: nonzero reference trial',xlabel='Time (ms)',ylabel='Terminal error (mpu)',xlim=(0,240));ax.legend(frameon=False,fontsize=9)
    ax=axes[1,2]
    for key,color,label in [('classic-000us-undamped',colors[3],'Undamped'),('classic-000us',colors[0],'Inferred HPF damping')]:
        a,p=signals[key];r=np.linalg.norm(p,axis=1);ax.plot(a[:,0]*1e3,r,color=color,lw=1.6,label=label)
    ax.set(title='Why the passive inductors need damping',xlabel='Time (ms)',ylabel='|S| (pu)',xlim=(0,50));ax.legend(frameon=False,fontsize=9)
    fig.savefig(destination,dpi=165);plt.close(fig)


def audit(config, runs, frozen, destination):
    evidence=independent(config);records={};signals={};original=[]
    limits=config['criteria'];destination.mkdir(parents=True,exist_ok=True)
    for case in config['cases']:
        key=case['key'];folder=runs/key;ref=frozen/key
        receipt=load(folder/'circuit-check.json');frozen_receipt=load(ref/'circuit-check.json')
        assert receipt['identical'] and frozen_receipt['identical']
        for name in ['sha256','trace_sha256','half_trace_sha256','samples','half_samples','signals']:
            assert receipt[name]==frozen_receipt[name], (key,name)
        for name in ['traces.csv','refined_traces.csv']:
            assert sha256((folder/name).read_bytes()).digest()==sha256((ref/name).read_bytes()).digest()
        measurements,a,p=trace(folder/'traces.csv',config,case);fine,b,q=trace(folder/'refined_traces.csv',config,case)
        assert np.allclose(a[:,0],b[:,0],atol=1e-13,rtol=0)
        delta=float(np.max(np.abs(p-q)))
        if case['rv']==0:
            inside=all(r['power_rms_growth_ratio']>limits['undamped_growth_ratio_min'] for r in [measurements,fine])
        else:
            inside=all(max(r['independent_abs_error_pu'])<=limits['equilibrium_abs_pu'] and max(r['terminal_span_pu'])<=limits['settled_span_pu'] for r in [measurements,fine]) and delta<=limits['half_step_abs_pu']
        for result in [measurements,fine]:result['inside']=bool(inside)
        assert inside,key
        if key in [f'classic-{d:03d}us' for d in config['original']['delays_us']]:
            k=config['original']['delays_us'].index(case['delay_us']);src=config['original']['theoretical_delta_q_pu'][k]
            value=abs(measurements['terminal_power_pu'][1]);refined=abs(fine['terminal_power_pu'][1]);tolerance=config['original']['prior_abs_tolerance_pu']
            original.append(dict(source='Table II theoretical |ΔQ|, delay '+str(case['delay_us'])+' µs',original=src,native=value,half_step=refined,tolerance=tolerance,pass_original=abs(value-src)<=tolerance and abs(refined-src)<=tolerance,
                                 table_simulation_delta_q_pu=config['original']['simulation_delta_q_pu'][k],table_simulation_delta_p_pu=config['original']['simulation_delta_p_pu'][k],
                                 eq15_reference_minus_actual_pu=[-v for v in measurements['terminal_power_pu']]))
        records[key]=dict(native=measurements,half_step=fine,max_waveform_power_difference_pu=delta,
                          same_growth_classification=inside if case['rv']==0 else None)
        signals[key]=a,p
        case_dest=destination/key;case_dest.mkdir(exist_ok=True)
        receipt.update(observations=measurements,halfStep=fine,frozen_kernel=frozen_receipt['kernel'],frozen_identical=True,
                       separate_equilibrium=evidence['phasor'][key],internal_max_power_waveform_difference_pu=delta)
        save(case_dest/'receipt.json',receipt);shutil.copyfile(folder/receipt['project'],case_dest/receipt['project'])
    assert len(original)==4 and all(row['pass_original'] for row in original)
    evidence.update(original_comparisons=original,internal_cases=records,
                    original_comparison_scope='The four prior registered reactive-error magnitudes only. Original signs and separate internal trials are recorded without counting as additional original comparisons.')
    save(destination/'comparisons.json',evidence)
    save(destination/'protocol.json',config)
    plot(config,signals,destination/'native.png')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('protocol',type=Path);parser.add_argument('--independent-only',action='store_true');parser.add_argument('--runs',type=Path);parser.add_argument('--frozen',type=Path);parser.add_argument('--destination',type=Path)
    args=parser.parse_args();config=load(args.protocol)
    if args.independent_only:print(json.dumps(independent(config),indent=2))
    else:audit(config,args.runs,args.frozen,args.destination)
