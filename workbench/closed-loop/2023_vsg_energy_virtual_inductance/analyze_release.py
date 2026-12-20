"""Independent sampled RL/outer-controller recurrence and waveform comparison."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil

import numpy as np
from scipy.signal import find_peaks
from scipy.optimize._numdiff import approx_derivative
from scipy.optimize import brentq
from fractions import Fraction


def load(p):return json.loads(p.read_text())
def save(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n')


def step_rl(i,u,r,ell,w,g,period):
    # Independently integrate the complex RL equation in the rotating grid frame.
    z=complex(r,w*ell);a=np.exp(-z*period/ell);b=(1-np.exp(-r*period/ell))/r*np.exp(-1j*w*period)
    return a*i+b*u-g*(1-a)/z


def controller_step(config,case,x,s,correction):
    p=config['table'];ts=config['sample_s'];f=1-np.exp(-case['cutoff_rad_s']*ts)
    x=x.copy();x[2:4]+=f*(np.array([s.real,s.imag])-x[2:4]);x[4:6]+=f*(np.array([correction.real,correction.imag])-x[4:6]);
    target=(p['p_w']-x[2]-x[4])/p['dp'];tau=p['jp']*p['omega_rad_s']/p['dp'];a=np.exp(-ts/tau)
    x[0]+=ts*target+tau*(1-a)*(x[1]-target);x[1]=a*x[1]+(1-a)*target
    x[6]+=ts/p['jq']*(p['q_var']-x[3]-x[5]);return x


def command(x,p,theta):
    angles=np.array([0,-2*np.pi/3,2*np.pi/3]);abc=np.clip(x[6]*np.cos(theta+x[0]+angles),-p['dc_v']/2,p['dc_v']/2)
    return complex((2*abc[0]-abc[1]-abc[2])/3,(abc[1]-abc[2])/np.sqrt(3))*np.exp(-1j*theta)


def independent_run(config,case):
    p=config['table'];w=p['omega_rad_s'];g=config['grid_peak_v'];ts=config['sample_s'];ell=p['lf_h']+case['lg_h'];phase=np.exp(-1j*w*ts)
    # x is angle, speed, measured P/Q LPF, virtual P/Q correction LPF, voltage.
    x=np.array([case['initial_angle_rad']+case['phase_perturbation_rad'],0.,*case['initial_power'],*case['initial_correction'],case['initial_voltage_v']]);i=complex(*case['initial_real_current']);j=i;k=complex(*case['initial_virtual_current']);u=command(x,p,0.)
    t=np.arange(round(case['duration_s']/ts)+1)*ts;rows=[np.r_[x[1],x[6],x[2:6]]]
    for time in t[1:]:
        after_r=time>case['resistance_at_s']+ts/2;after_l=time>case['virtual_at_s']+ts/2
        r=p['rf_ohm']+(case['rg_ohm'] if after_r else case['initial_rg_ohm'])
        lv=case['lv_h'] if after_l else (0. if after_r else case['initial_lv_h'])
        i=step_rl(i,u,r,ell,w,g,ts);j=step_rl(j,u,r,ell,w,g,ts);k=step_rl(k,u,r,ell+lv,w,g,ts)
        s=1.5*u*phase*i.conjugate();correction=1.5*u*phase*(k-j).conjugate()-(complex(*case['correction_dc']) if after_l else 0.)
        x=controller_step(config,case,x,s,correction);u=command(x,p,w*time);rows.append(np.r_[x[1],x[6],x[2:6]])
    return t,np.array(rows)


def discrete_modes(config,case):
    p=config['table'];ts=config['sample_s'];w=p['omega_rad_s'];g=config['grid_peak_v'];r=case['rg_ohm']+p['rf_ohm'];ell=p['lf_h']+case['lg_h']+case['lv_h'];phase=np.exp(-1j*w*ts);lp=1-np.exp(-case['cutoff_rad_s']*ts);tau=p['jp']*w/p['dp'];a=np.exp(-ts/tau);bias=complex(*case['correction_dc'])
    def mapping(x):
        i=complex(*x[:2]);P,Q,d,dw,E=x[2:];u=E*np.exp(1j*d)
        i=step_rl(i,u,r,ell,w,g,ts);S=1.5*u*phase*i.conjugate()-bias
        P+=lp*(S.real-P);Q+=lp*(S.imag-Q);target=(p['p_w']-P)/p['dp']
        d+=ts*target+tau*(1-a)*(dw-target);dw=a*dw+(1-a)*target;E+=ts/p['jq']*(p['q_var']-Q)
        return np.array([i.real,i.imag,P,Q,d,dw,E])
    initial=np.array([*case['initial_virtual_current'],p['p_w'],p['q_var'],case['initial_angle_rad'],0.,case['initial_voltage_v']]);assert max(abs(mapping(initial)-initial))<1e-6
    M=approx_derivative(mapping,initial,method='3-point');poles=np.log(np.linalg.eigvals(M).astype(complex))/ts;poles=sorted(poles,key=lambda v:v.real,reverse=True)
    return [[float(v.real),float(v.imag)] for v in poles]


def rate(t,y,window):
    if window is None:return None
    peaks,_=find_peaks(abs(y),distance=max(1,round(.017/(t[1]-t[0]))));peak=peaks[(t[peaks]>=window[0])&(t[peaks]<=window[1])]
    if len(peak)<5:return None
    z=np.log(np.maximum(abs(y[peak]),1e-20));fit=np.polyfit(t[peak],z,1);prediction=np.polyval(fit,t[peak]);den=np.sum((z-z.mean())**2);r2=1-np.sum((z-prediction)**2)/den if den else 0
    return dict(rate=float(fit[0]),r2=float(r2),peaks=len(peak),frequency_rad_s=float(np.pi/np.mean(np.diff(t[peak]))))


def rms(y):return float(np.sqrt(np.mean(np.square(y))))


def native(file,config,case):
    with file.open() as stream:names=stream.readline().strip().split(',');a=np.loadtxt(stream,delimiter=',')
    assert np.isfinite(a).all();d=dict(zip(names,a.T));t=d['time_s'];p=config['table'];w=p['omega_rad_s']
    phases=np.array([[2/3,-1/3,-1/3],[0,1/np.sqrt(3),-1/np.sqrt(3)]])
    v=a[:,[2,4,6]]@phases.T;i=a[:,[1,3,5]]@phases.T;raw=np.column_stack([1.5*np.sum(v*i,axis=1),1.5*(v[:,1]*i[:,0]-v[:,0]*i[:,1])]);tail=t>=t[-1]-.10
    osc=d['SPEED.y'];rec=dict(rate=rate(t,osc,case['fit_window_s']),peak_speed_rad_s=float(max(abs(osc))),peak_voltage_command_v=float(max(abs(d['VOLTAGE.y']))),
              measured_terminal_pq_w_var=[float(np.mean(d[k][tail])) for k in ['PM.y','QM.y']],
              instantaneous_trace_pq_w_var=raw[tail].mean(axis=0).tolist(),mean_pvir_w=float(np.mean(d['PVIR.y'][tail])),
              final_speed_rms_rad_s=rms(osc[tail]),early_speed_rms_rad_s=rms(osc[(t>=.15)&(t<.25)]))
    return rec,a


def energy_identity(config):
    # At a balanced sinusoidal equilibrium, (V-G) is common to physical and
    # virtual branches. Hence Sphys = Svirt * conj(Zvirt/Zphys). Use exact
    # rational impedance components for the Table II parameter values.
    p=config['table'];w=Fraction(str(p['omega_rad_s']));pref=Fraction(str(p['p_w']))
    rows=[]
    for rg,lv in [(1.1,0.),(1.1,.0044),(1.1,.0088),(1.2,.0044),(1.2,.0088),(1.2,.0132),(1.2,.0176)]:
        r=Fraction(str(rg))+Fraction(str(p['rf_ohm']));x=w*(Fraction(str(p['lf_h']))+Fraction('0.0088'));xv=w*Fraction(str(lv));den=r*r+x*x
        pw=pref*(1+x*xv/den);q=-pref*r*xv/den
        rows.append(dict(rg_ohm=rg,lv_h=lv,p_exact_w=str(pw),q_exact_var=str(q),p_w=float(pw),q_var=float(q)))
    assert rows[0]['p_w']==float(pref) and rows[0]['q_var']==0 and all(r['p_w']>float(pref) and r['q_var']<0 for r in rows[1:])
    return rows


def cutoff_sensitivity(config):
    case=next(x for x in config['cases'] if x['key']=='fig9-lv0440')
    def rate_at(cut):return discrete_modes(config,dict(case,cutoff_rad_s=float(cut)))[0][0]
    sweep=[dict(cutoff_rad_s=cut,dominant_real_per_s=rate_at(cut)) for cut in [20,40,80,157,314,628,1256]]
    boundary=brentq(rate_at,157.,314.,xtol=1e-7)
    return dict(sweep=sweep,critical_cutoff_rad_s=boundary,source_cutoff_unknown=True)


def comparison(config,cases):
    rows=[];deadband=config['criteria']['classification_deadband_per_s']
    for test in config['cases']:
        if test['expected_stable'] is None:continue
        result=cases[test['key']];r=result['native']['rate'];h=result['half_step']['rate'];stable=bool(r['rate'] < -deadband and h['rate'] < -deadband);unstable=bool(r['rate']>deadband and h['rate']>deadband)
        observed=stable if stable or unstable else None
        rows.append(dict(source='Fig. 3 and Sec. II, Rg='+str(test['rg_ohm'])+' ohm',original_stable=test['expected_stable'],native_stable=observed,rate_per_s=r['rate'],half_rate_per_s=h['rate'],pass_original=observed==test['expected_stable'] and result['internal_verified']))
    return rows


def figure(config,records,traces,destination):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':11,'axes.titleweight':'bold','axes.titlelocation':'left','axes.labelcolor':'#24424e','text.color':'#203845'})
    fig,axes=plt.subplots(2,3,figsize=(15,8.2),layout='constrained',facecolor='#eff4f6');fig.suptitle('VSG frequency stabilization with virtual-inductance power feedback',weight='bold',fontsize=21,x=.021,ha='left')
    for ax in axes.flat:ax.set_facecolor('#fcfefe');ax.grid(color='#d9e3e7',lw=.7);ax.spines[['right','top']].set_visible(False)
    colors=['#1b7c83','#9e713d','#a34b65','#506ca3']
    ax=axes[0,0]
    for key,col,label in zip(['fig3-rg080','fig3-rg120','fig3-rg160'],colors,['0.8 Ω','1.2 Ω','1.6 Ω']):
        a=traces[key];ax.plot(a[:,0],a[:,7]/(2*np.pi),color=col,label=label,lw=1.4)
    ax.set(title='Fig. 3: measured frequency oscillation',xlabel='Time (s)',ylabel='Frequency offset (Hz)');ax.legend(frameon=False)
    ax=axes[0,1]
    for key,col,label in zip(['fig3-rg120','fig9-lv0440','fig9-lv0880','fig9-lv0440-cut157'],colors,['No virtual L','4.4 mH','8.8 mH','4.4 mH, LPF 157 rad/s']):
        a=traces[key];pk,_=find_peaks(abs(a[:,7]),distance=170);ax.semilogy(a[pk,0],abs(a[pk,7])/(2*np.pi),color=col,label=label,lw=1.4)
    ax.set(title='Oscillation envelope and LPF sensitivity',xlabel='Time (s)',ylabel='Peak Δf (Hz)',ylim=(1e-6,1));ax.legend(frameon=False,fontsize=9)
    ax=axes[0,2];lv=[0,.0044,.0088,.0132,.0176]
    for label,keys,col in [('Absolute correction',['fig3-rg120']+[f'fig9-lv{round(l*1e5):04d}' for l in lv[1:]],colors[2]),('Incremental correction',['fig3-rg120']+[f'fig9-incremental-lv{round(l*1e5):04d}' for l in lv[1:]],colors[0])]:
        for l,key in zip(lv,keys):
            p=records[key]['sampled_poles'];ax.scatter([x[0] for x in p if x[1]>=-1e-8],[x[1] for x in p if x[1]>=-1e-8],s=32+130*l,color=col,alpha=.65,label=label if l==0 else None)
    ax.axvline(0,color='#9e713d',ls='--');ax.set(title='Independent sampled small-signal poles',xlabel='Real part (1/s)',ylabel='Imaginary part (rad/s)',xlim=(-38,5),ylim=(-4,130));ax.legend(frameon=False,fontsize=9)
    for ax,metric,unit in [(axes[1,0],7,'Hz'),(axes[1,1],9,'kW')]:
        for key,col,label in zip(['table2-case1','table2-case2','table2-incremental-case1','table2-incremental-case2'],colors,['4.4 mH absolute','8.8 mH absolute','4.4 mH incremental','8.8 mH incremental']):
            a=traces[key];ax.plot(a[:,0],a[:,metric]/(2*np.pi if metric==7 else 1000),color=col,lw=1.3,label=label)
        for tm in (.4,1.):ax.axvline(tm,color='#8396a0',ls='--',lw=.8)
        ax.set(title=('Table II: frequency after resistance step' if metric==7 else 'Table II: physical power reference'),xlabel='Time (s)',ylabel=('Frequency offset (Hz)' if metric==7 else 'Measured filtered power (kW)'))
    axes[1,0].legend(frameon=False,fontsize=8);axes[1,1].axhline(5,color='#667b8b',ls=':',lw=1.1)
    ax=axes[1,2];a=traces['table2-incremental-case2'];tail=a[:,0]>=a[-1,0]-.04
    for k,col in enumerate(colors[:3]):ax.plot((a[tail,0]-a[tail,0][0])*1000,a[tail,1+2*k],color=col,lw=1.5,label=f'Phase {"ABC"[k]}')
    ax.set(title='Measured phase currents after damping',xlabel='Time in last two cycles (ms)',ylabel='Current (A)');ax.legend(frameon=False,fontsize=9)
    fig.savefig(destination,dpi=165);plt.close(fig)


def audit(config,runs,frozen,dest):
    dest.mkdir(parents=True,exist_ok=True);records={};traces={};c=config['criteria']
    for test in config['cases']:
        key=test['key'];folder=runs/key;ref=frozen/key;receipt=load(folder/'circuit-check.json');old=load(ref/'circuit-check.json');assert receipt['identical'] and old['identical']
        for field in ('sha256','signals','trace_sha256','half_trace_sha256','samples','half_samples'):assert receipt[field]==old[field],(key,field)
        for name in ('traces.csv','refined_traces.csv'):assert sha256((folder/name).read_bytes()).digest()==sha256((ref/name).read_bytes()).digest()
        a,raw=native(folder/'traces.csv',config,test);b,fine=native(folder/'refined_traces.csv',config,test);t,ind=independent_run(config,test);assert np.allclose(t,raw[:,0],rtol=0,atol=1e-12)
        mask=t>=.05;half_speed=rms(raw[mask,7]-fine[mask,7])/max(rms(raw[mask,7]),1e-5);ind_speed=rms(raw[mask,7]-ind[mask,0])/max(rms(raw[mask,7]),1e-5)
        irate=rate(t,ind[:,0],test['fit_window_s']);poles=discrete_modes(config,test) if test['fit_window_s'] else []
        tail=t>=t[-1]-.10;ind_power=ind[tail,2:4].mean(0);half_err=max(abs(np.array(a['measured_terminal_pq_w_var'])-b['measured_terminal_pq_w_var']));ind_err=max(abs(np.array(a['measured_terminal_pq_w_var'])-ind_power))
        # Modal slopes are only used when the time-window trace is demonstrably single-mode.
        rate_gate=None
        if a['rate'] and b['rate'] and irate and min(a['rate']['r2'],b['rate']['r2'],irate['r2'])>=c['fit_r2_min']:
            rate_gate=abs(a['rate']['rate']-b['rate']['rate'])<=c['half_growth_rate_per_s'] and abs(a['rate']['rate']-irate['rate'])<=c['independent_growth_rate_per_s']
        checks=dict(half_normalized_speed_rms=half_speed,independent_normalized_speed_rms=ind_speed,half_terminal_mean_power_error=half_err,independent_terminal_mean_power_error=ind_err,single_mode_rate_gate=rate_gate)
        good=half_speed<=c['half_speed_normalized_rms'] and ind_speed<=c['independent_speed_normalized_rms'] and half_err<=c['half_final_p_w'] and ind_err<=c['independent_final_p_w'] and (rate_gate is not False) and a['peak_voltage_command_v']<c['modulation_limit_v']
        # The original three classifications require single-mode time-window validation.
        if test['expected_stable'] is not None:good=good and rate_gate is True
        records[key]=dict(native=a,half_step=b,independent_rate=irate,independent_terminal_power=ind_power.tolist(),sampled_poles=poles,checks=checks,internal_verified=bool(good));traces[key]=raw
        receipt.update(observations=dict(**a,inside=bool(good)),halfStep=b,frozen_kernel=old['kernel'],frozen_identical=True,independent_checks=checks)
        out=dest/key;out.mkdir(exist_ok=True);save(out/'receipt.json',receipt);shutil.copyfile(folder/receipt['project'],out/receipt['project'])
    rows=comparison(config,records)
    save(dest/'protocol.json',config);save(dest/'comparisons.json',dict(original_comparisons=rows,original_pass_count=sum(r['pass_original'] for r in rows),internal_records=records,energy_identity=energy_identity(config),cutoff_sensitivity=cutoff_sensitivity(config),excluded_from_verified_package=[k for k,v in records.items() if not v['internal_verified']]));figure(config,records,traces,dest/'native.png')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('protocol',type=Path);p.add_argument('--independent-only',action='store_true');p.add_argument('--runs',type=Path);p.add_argument('--frozen',type=Path);p.add_argument('--destination',type=Path);args=p.parse_args();config=load(args.protocol)
    if args.independent_only:
        evidence={}
        for case in config['cases']:
            t,x=independent_run(config,case);evidence[case['key']]=dict(rate=rate(t,x[:,0],case['fit_window_s']),poles=discrete_modes(config,case) if case['fit_window_s'] else [],terminal_power=x[t>=t[-1]-.1,2:4].mean(0).tolist())
        print(json.dumps(dict(cases=evidence,energy_identity=energy_identity(config),cutoff_sensitivity=cutoff_sensitivity(config)),indent=2))
    else:audit(config,args.runs,args.frozen,args.destination)
