"""Independent network, source comparison, and measured single-phase phasors."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import shutil

import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import block_diag
from scipy.signal import cont2discrete
from scipy.optimize import root, brentq


def read(p):return json.loads(p.read_text())
def save(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n')


def network(config,case,t,filtered):
    p=config['table'];w=2*np.pi*p['f'];r=np.asarray(case['branch_ohm']);connected=t>=np.asarray(case['connect_s'])
    e=(p['V']-case['droop']*(filtered-case['reference_w']))*np.clip((t-np.array(case['enable_s']))/case['ramp_s'],0,1)*np.exp(1j*w*1e-6*np.asarray(case['clock_us']))
    admittance=sum(1/complex(b['R'],w*b['L']) for b in case['loads'] if t>=b['on_s'] and (b['off_s'] is None or t<b['off_s']))
    line=connected/(r+case['rv']);v=(line@e)/(admittance+line.sum())
    i=line*(e-v);o=e-case['rv']*i
    return v,o,i,o*i.conj()


def network_run(config,case,t):
    n=len(case['reference_w']);cut=2*np.pi*config['table']['cutoff_Hz'];z=np.zeros(n)
    events={0.,case['duration_s'],*case['connect_s'],*case['enable_s']}
    for b in case['loads']:
        events.add(b['on_s']);
        if b['off_s'] is not None:events.add(b['off_s'])
    intervals=sorted(events);parts=[];times=[]
    for lo,hi in zip(intervals,intervals[1:]):
        # Never evaluate the next topology at the left interval's final derivative.
        rhs=lambda x,y:cut*(network(config,case,min(x,np.nextafter(hi,lo)),y)[-1].real-y)
        sol=solve_ivp(rhs,(lo,hi),z,rtol=2e-10,atol=2e-9,max_step=.001,dense_output=True)
        assert sol.success;z=sol.y[:,-1]
        mask=(t>=lo)&((t<hi) if hi<intervals[-1] else (t<=hi));ts=t[mask];values=sol.sol(ts).T
        parts.extend(network(config,case,x,y) for x,y in zip(ts,values));times.extend(ts.tolist())
    assert len(parts)==len(t) and np.allclose(times,t,rtol=0,atol=1e-12)
    return parts


def proof(config):
    # The paper's Theorem 2 magnitude expression omits both current phase factors.
    # Pure resistance with positive current is explicitly in Corollary 2.1's domain.
    E=Fraction(120);R=Fraction(1,5);rv=Fraction(1,5);load=Fraction(24)
    bus=E/(1+(R+rv)/(2*load));current=bus/(2*load);terminal=E-rv*current
    printed_squared=terminal**2+(rv*current)**2
    assert terminal>0 and printed_squared-terminal**2==(rv*current)**2>0
    # Verify damping choice against independent linear sampled plant at three port impedances.
    p=config['table'];L=p['filter_L'];C=p['filter_C'];rf=config['filter_r_ohm'];w=2*np.pi*p['f'];ts=config['sample_s'];rd=config['cap_current_damping_ohm'];kr=config['voltage_resonant_gain_per_s'];poles={}
    for name,res in [('open',1e20),('load',4.8),('differential',.2)]:
        a=cont2discrete((np.array([[-rf/L,-1/L],[1/C,-1/(res*C)]]),np.array([[1/L],[0]]),np.eye(2),np.zeros((2,1))),ts)
        b=cont2discrete((np.array([[0,-w],[w,0]]),np.array([[1.],[0.]]),np.eye(2),np.zeros((2,1))),ts)
        M=block_diag(a[0],b[0]);M[:2]+=a[1]@np.array([[rf-rd,(rd-p['virtual_R'])/res,kr,0.]])
        M[2:,:2]+=b[1]@np.array([[0.,-(1+p['virtual_R']/res)]])
        rate=np.max(np.log(abs(np.linalg.eigvals(M))))/ts;assert rate<0;poles[name]=round(float(rate),7)
    return dict(theorem2_resistive_witness=dict(reference_rms_v=str(E),load_ohm=str(load),physical_r_ohm=str(R),virtual_r_ohm=str(rv),bus_rms_v=str(bus),current_rms_a=str(current),terminal_rms_v=str(terminal),appendix_squared=str(terminal**2),printed_squared=str(printed_squared),squared_difference_v2=str((rv*current)**2),misconduct_inference=False),independent_damping_sampled_pole_rates_per_s=poles)


def resistive_sensitivity(config):
    original=next(v for v in config['cases'] if v['key']=='two-resistive'); refs=np.asarray(original['reference_w']); rows=[]
    for t in (.75,1.55):
        def ratio(r2,gain,rv):
            c=dict(original,branch_ohm=[.2,r2],droop=gain,rv=rv)
            solution=root(lambda power:network(config,c,t,power)[-1].real-power,refs,tol=1e-10)
            assert np.max(abs(network(config,c,t,solution.x)[-1].real-solution.x))<1e-7
            return float(solution.x[0]/solution.x[1])
        inferred_r=brentq(lambda r:ratio(r,original['droop'],original['rv'])-1.8,.2,1.)
        rows.append(dict(time_s=t,inferred_R2_ohm=inferred_r,ratio_at_R2_052_ohm=ratio(.52,.0002,.2),
                         nominal_ratio=ratio(.2,.0002,.2),double_virtual_r_ratio=ratio(.2,.0002,.4),
                         droop_scan=[dict(gain_v_per_w=g,ratio=ratio(.2,g,.2)) for g in [.0002,.001,.005,.01,.02,.05,.1]]))
    return rows


def waveform(file,case,config):
    with file.open() as f:names=f.readline().strip().split(',');a=np.loadtxt(f,delimiter=',')
    assert np.isfinite(a).all();d=dict(zip(names,a.T));t=d['time_s'];n=len(case['reference_w']);w=2*np.pi*config['table']['f']
    rows=[];v=np.array([d[f'INV{k+1}V.y'] for k in range(n)]);i=np.array([d[f'INV{k+1}I.y'] for k in range(n)])
    for lo,hi in case['windows_s']:
        ix=(t>=lo-1e-10)&(t<hi-1e-10);trans=np.column_stack([np.cos(w*t[ix]),np.sin(w*t[ix]),np.ones(ix.sum())]);f=np.linalg.lstsq(trans,np.vstack([v[:,ix],i[:,ix],d['PCC.y'][ix]]).T,rcond=None)[0];s=(f[0]-1j*f[1])/np.sqrt(2)
        V,I=s[:n],s[n:2*n];P=V*I.conj();q=P.imag
        rows.append(dict(window_s=[lo,hi],P_w=P.real.tolist(),Q_var=q.tolist(),p_ratio_to_1=(P.real[1:]/P.real[0]).tolist(),q_ratio_to_1=(q[1:]/q[0]).tolist() if abs(q[0])>1 else None,
                         pcc_rms_v=float(abs(s[-1])),circulating_rms_a=float(abs(I[0]-I[1])/2),filtered_power_w=[float(d[f'INV{k+1}P.y'][ix].mean()) for k in range(n)]))
    return rows,d,v,i


def independent_windows(config,case):
    dt=.00025;t=np.arange(0,case['duration_s']+dt/2,dt);parts=network_run(config,case,t);n=len(case['reference_w']);result=[]
    for lo,hi in case['windows_s']:
        group=[q for q,x in zip(parts,t) if lo-1e-10<=x<hi-1e-10];v=np.mean([q[0] for q in group]);o=np.mean([q[1] for q in group],axis=0);i=np.mean([q[2] for q in group],axis=0);s=o*i.conj();result.append(dict(P_w=s.real.tolist(),Q_var=s.imag.tolist(),p_ratio_to_1=(s.real[1:]/s.real[0]).tolist(),q_ratio_to_1=(s.imag[1:]/s.imag[0]).tolist() if abs(s.imag[0])>1 else None,pcc_rms_v=float(abs(v)),circulating_rms_a=float(abs(i[0]-i[1])/2)))
    return result


def comparisons(config,record):
    a=record['fig8-three-inverter'];out=[];tol=config['source_fig8']['prior_ratio_tolerance']
    for j in range(2):
        for q in ('p','q'):
            key=q+'_ratio_to_1';raw=a['native'][j][key];fine=a['half_step'][j][key];diff=max(abs(v-1) for v in raw+fine)
            out.append(dict(source='Fig. 8, '+('before' if j==0 else 'after')+' 3→4.5 kW step, '+q.upper()+' ratio to VSI1 for VSI2 and VSI3',original=1.,native=raw,half_step=fine,tolerance=tol,max_abs_error=diff,pass_original=diff<=tol))
    return out


def plot(config,data,records,destination):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    colors=['#1b7c83','#b66b37','#5b66a0'];plt.rcParams.update({'font.size':11,'axes.titleweight':'bold','axes.titlelocation':'left','axes.labelcolor':'#24424e','text.color':'#203845'})
    fig,axes=plt.subplots(2,3,figsize=(15,8.2),layout='constrained',facecolor='#eff4f6');fig.suptitle('Isochronous inverter sharing with physical LC filters',weight='bold',fontsize=22,x=.026,ha='left')
    for ax in axes.flat:ax.set_facecolor('#fcfefe');ax.grid(color='#d9e3e7',lw=.7);ax.spines[['right','top']].set_visible(False)
    def sliding(t,v,i):
        # Moving one-cycle average; frequency-selective quadrature from the measured single-phase signals.
        n=max(2,round(1/(60*(t[1]-t[0]))));w=2*np.pi*60;kernel=np.ones(n)/n;power=[]
        for u,x in zip(v,i):
            U=np.convolve(u*np.exp(-1j*w*t),kernel,'same')*np.sqrt(2);I=np.convolve(x*np.exp(-1j*w*t),kernel,'same')*np.sqrt(2);power.append(U*I.conj())
        return np.array(power)
    d,v,i=data['fig8-three-inverter'];t=d['time_s'];s=sliding(t,v,i);ix=(t>=.4)&(t<=.9-1/120);x=(t[ix]-.4)*1000
    for row,label in zip(axes[0,:2],['Active power (kW)','Reactive power (kvar)']):
        for k,col in enumerate(colors):row.plot(x,(s[k,ix].real if 'Active' in label else s[k,ix].imag)/1000,color=col,lw=1.7,label=f'VSI {k+1}')
        for event in (200,300,400):row.axvline(event,color='#8c9ca7',ls='--',lw=.8)
        row.set(title='Plug-and-play: '+label.split(' (')[0],xlabel='Original test time (ms)',ylabel=label);row.legend(frameon=False,fontsize=9)
    ax=axes[0,2];rows=records['fig8-three-inverter']['native'];sens=records['fig8-three-inverter-scaled-gain']['native'];positions=np.arange(4);ax.axhspan(.97,1.03,color='#dcebe6',label='Prior ±0.03');
    for k,(r,m) in enumerate(zip(rows,sens)):
        ax.scatter(positions[2*k:2*k+2]-.11,r['p_ratio_to_1'],color=colors[1],s=65,label='Hardware gain' if k==0 else None,zorder=3);ax.scatter(positions[2*k:2*k+2]+.11,m['p_ratio_to_1'],color=colors[0],s=55,marker='D',label='Scaled gain sensitivity' if k==0 else None,zorder=3)
    ax.set_xticks(positions,['2/1','3/1','2/1','3/1']);ax.set(title='Measured active-sharing ratios',xlabel='Before step                 After step',ylabel='Power ratio');ax.legend(frameon=False,fontsize=8)
    ax=axes[1,0];d,v,i=data['fig8-three-inverter'];t=d['time_s'];window=t>=.86
    for k,col in enumerate(colors):ax.plot((t[window]-.86)*1000,i[k,window],color=col,lw=1.4,label=f'VSI {k+1}')
    ax.set(title='Three measured currents after load step',xlabel='Time (ms)',ylabel='Current (A)')
    ax=axes[1,1]
    for k,(key,col) in enumerate([('two-simulated',colors[0]),('two-clock-100us',colors[1])]):
        d,v,i=data[key];t=d['time_s'];window=t>=.75;ax.plot((t[window]-.75)*1000,(i[0,window]-i[1,window])/2,color=col,lw=1.6,label='Common clock' if k==0 else '100 µs skew')
    ax.set(title='Clock-skew sensitivity',xlabel='Time (ms)',ylabel='Differential current / 2 (A)');ax.legend(frameon=False,fontsize=9)
    ax=axes[1,2];d,v,i=data['two-resistive'];t=d['time_s'];s=sliding(t,v,i);ix=(t>=.55)&(t<=1.50);ratio=s[0,ix].real/np.maximum(s[1,ix].real,1);ax.axhspan(1.62,1.98,color='#f0e2d1',label='Fig. 11(a) reported band');ax.plot((t[ix]-.8)*1000,ratio,color=colors[0],lw=1.7,label='Nominal equal branch model');ax.axvline(0,color='#82959d',ls='--');ax.set(title='Asymmetric reference: unresolved ratio',xlabel='Time from resistive load step (ms)',ylabel='P1 / P2');ax.legend(frameon=False,fontsize=8)
    fig.savefig(destination,dpi=165);plt.close(fig)


def audit(config,runs,frozen,dest):
    evidence=proof(config);evidence['resistive_sensitivity']=resistive_sensitivity(config);records={};data={};limits=config['criteria'];dest.mkdir(parents=True,exist_ok=True)
    for case in config['cases']:
        key=case['key'];folder=runs/key;ref=frozen/key;receipt=read(folder/'circuit-check.json');old=read(ref/'circuit-check.json')
        assert receipt['identical'] and old['identical']
        for field in ('sha256','signals','trace_sha256','half_trace_sha256','samples','half_samples'):assert receipt[field]==old[field],(key,field)
        for file in ('traces.csv','refined_traces.csv'):assert sha256((folder/file).read_bytes()).digest()==sha256((ref/file).read_bytes()).digest()
        a,d,v,i=waveform(folder/'traces.csv',case,config);b,*_=waveform(folder/'refined_traces.csv',case,config);ind=independent_windows(config,case)
        checks=[]
        for x,y,z in zip(a,b,ind):
            pair_error=max(abs(u-v) for u,v in zip(x['p_ratio_to_1'],y['p_ratio_to_1']))
            ind_error=max(abs(u-v) for u,v in zip(x['p_ratio_to_1'],z['p_ratio_to_1']))
            if x['q_ratio_to_1'] is not None:
                pair_error=max(pair_error,max(abs(u-v) for u,v in zip(x['q_ratio_to_1'],y['q_ratio_to_1'])))
                if z['q_ratio_to_1'] is not None:ind_error=max(ind_error,max(abs(u-v) for u,v in zip(x['q_ratio_to_1'],z['q_ratio_to_1'])))
            checks.append(dict(half_ratio_error=pair_error,independent_ratio_error=ind_error,half_v_error=abs(x['pcc_rms_v']-y['pcc_rms_v']),independent_v_error=abs(x['pcc_rms_v']-z['pcc_rms_v'])))
        good=all(q['half_ratio_error']<=limits['half_ratio_abs'] and q['half_v_error']<=limits['half_fundamental_rms_abs_v'] and q['independent_v_error']<=limits['independent_terminal_rms_abs_v'] and q['independent_ratio_error']<=limits['independent_ratio_abs'] for q in checks)
        records[key]=dict(native=a,half_step=b,independent=ind,checks=checks,internal_verified=bool(good));data[key]=d,v,i
        receipt.update(observations=dict(windows=a,inside=bool(good)),halfStep=dict(windows=b),frozen_kernel=old['kernel'],frozen_identical=True,checks=checks)
        folder_out=dest/key;folder_out.mkdir(exist_ok=True);save(folder_out/'receipt.json',receipt);shutil.copyfile(folder/receipt['project'],folder_out/receipt['project'])
    comp=comparisons(config,records)
    evidence.update(original_comparisons=comp,internal_records=records,original_pass_count=sum(r['pass_original'] for r in comp),source_ratio_diagnostics=dict(fig5=config['source_fig5'],fig11=config['source_fig11']))
    save(dest/'protocol.json',config);save(dest/'comparisons.json',evidence);plot(config,data,records,dest/'native.png')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('protocol',type=Path);p.add_argument('--independent-only',action='store_true');p.add_argument('--runs',type=Path);p.add_argument('--frozen',type=Path);p.add_argument('--destination',type=Path);a=p.parse_args();c=read(a.protocol)
    if a.independent_only:print(json.dumps(dict(proof=proof(c),resistive_sensitivity=resistive_sensitivity(c),windows={v['key']:independent_windows(c,v) for v in c['cases']}),indent=2))
    else:audit(c,a.runs,a.frozen,a.destination)
