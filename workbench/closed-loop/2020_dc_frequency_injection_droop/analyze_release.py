"""Independent nodal and modal calculations for the frequency-injection study."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import root


def read(path):
    return json.loads(path.read_text())


def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+'\n')


def dc_flow(table,test,load,cp):
    r = np.asarray(table['r_ohm'][test['case']]); y = 1/r
    voltage = table['voltage_v']-table['dq'][test['case']]*cp
    conductance = load/table['voltage_v']**2
    if test['load']=='resistor':
        bus = (y@voltage)/(y.sum()+conductance)
        jacobian = np.diag(y)-np.outer(y,y)/(y.sum()+conductance)
    else:
        b = y@voltage
        bus = (b+np.sqrt(b*b-4*y.sum()*load))/(2*y.sum())
        jacobian = np.diag(y)-np.outer(y,y)/(y.sum()-load/bus**2)
    return y*(voltage-bus),float(bus),jacobian


def ac_flow(table,test,load,angle,frequency):
    index=test['case']
    line=np.asarray(table['r_ohm'][index])+1j*np.asarray(table['x_ohm'][index])*frequency/table['frequency_hz']
    y=1/line; load_g=load/table['voltage_v']**2
    v=table['ac_peak_v']*np.array([np.exp(1j*angle),1.0]); derivative=v*np.array([1j,0])
    bus=y@v/(y.sum()+load_g); i=y*(v-bus)
    di=y*(derivative-(y@derivative)/(y.sum()+load_g))
    power=.5*v*i.conj(); slope=.5*(derivative*i.conj()+v*di.conj())
    if index==2:
        cp=test['sign']*power.real; ds=test['sign']*slope.real
    else:
        cp=power.imag; ds=slope.imag
    return cp,ds,i,power


def equilibrium(table,test,load,dynamic=False):
    df=np.asarray(table['droop_hz_per_a']); f0=table['frequency_hz']
    def residual(params):
        delta,frequency=params
        cp,*_=ac_flow(table,test,load,delta,frequency if dynamic else f0)
        current,*_=dc_flow(table,test,load,cp)
        return f0-df*current-frequency
    sol=root(residual,[test['initial']['phase'][0]-test['initial']['phase'][1],49.4],tol=1e-11)
    assert np.max(abs(residual(sol.x)))<1e-8
    angle,f=sol.x
    cp,slope,i,power=ac_flow(table,test,load,angle,f if dynamic else f0)
    current,bus,jac=dc_flow(table,test,load,cp)
    eta=-2*np.pi*table['dq'][test['case']]*np.array([-df[0],df[1]])@jac
    loop=float(eta@slope); wc=test['wc']
    poles=np.roots([1,wc,-wc*loop])
    return dict(angle=float(angle),f_hz=float(f),current_a=current.tolist(),bus_v=bus,
                eta=eta.tolist(),power_derivative=slope.tolist(),loop_per_s=loop,
                reduced_poles_per_s=[[float(v.real),float(v.imag)] for v in poles]),cp,i


def electromagnetic_poles(table,test):
    steady,cp,i=equilibrium(table,test,1200,True)
    reference=np.r_[steady['angle'],cp,i.real,i.imag]
    r=np.asarray(table['r_ohm'][test['case']]);
    inductance=np.asarray(table['x_ohm'][test['case']])/(2*np.pi*table['frequency_hz'])
    load_r=table['voltage_v']**2/1200; df=np.asarray(table['droop_hz_per_a'])
    def rhs(x):
        angle=x[0]; q=x[1:3]; cur=x[3:5]+1j*x[5:7]
        current,*_=dc_flow(table,test,1200,q)
        fq=table['frequency_hz']-df*current
        voltage=table['ac_peak_v']*np.array([np.exp(1j*angle),1])
        dib=(voltage-load_r*cur.sum()-r*cur)/inductance-2j*np.pi*fq[1]*cur
        power=.5*voltage*cur.conj()
        observation=test['sign']*power.real if test['case']==2 else power.imag
        return np.r_[2*np.pi*(fq[0]-fq[1]),test['wc']*(observation-q),dib.real,dib.imag]
    assert np.max(abs(rhs(reference)))<1e-5
    jac=np.column_stack([(rhs(reference+1e-6*e)-rhs(reference-1e-6*e))/(2e-6) for e in np.eye(len(reference))])
    modes=np.linalg.eigvals(jac)
    return dict(equilibrium=steady,poles_per_s=[[float(x.real),float(x.imag)] for x in modes],
                spectral_abscissa_per_s=float(modes.real.max()))


def trace(file):
    with file.open() as stream:
        names=stream.readline().strip().split(',')
        return dict(zip(names,np.loadtxt(stream,delimiter=',').T))


def measures(data):
    t=data['time_s']; idx=int(np.argmin(abs(t-2.5)))
    window=(t>=2.4)&(t<=2.5); before=(t>=1.8)&(t<2.0)
    current0='IDC0.y' if 'IDC0.y' in data else 'IO0.y'
    current1='IDC1.y' if 'IDC1.y' in data else 'IO1.y'
    i=np.array([data[current0][idx],data[current1][idx]])
    mean_i=np.array([np.mean(data[current0][window]),np.mean(data[current1][window])])
    fs=[float(data[x][idx]) for x in ('F0.y','F1.y')]
    return dict(frequency_hz=fs, current_a=i.tolist(), ratio=float(i[1]/i[0]),
                mean_frequency_hz=[float(np.mean(data[x][window])) for x in ('F0.y','F1.y')],
                mean_current_ratio=float(mean_i[1]/mean_i[0]), prefault_frequency_hz=[float(np.mean(data[x][before])) for x in ('F0.y','F1.y')],
                bus_mean_v=float(np.mean(data['PCC.y'][window])),max_abs_bus_v=float(np.max(abs(data['PCC.y']))))


def comparisons(m,config,kind):
    result=[dict(metric='frequency at 2.5 s',source='Fig. 8(c)',original=49.1,recomputed=value,
                 tolerance=config['source_tolerances']['frequency_hz'],passed=abs(value-49.1)<=config['source_tolerances']['frequency_hz'])
            for value in m['frequency_hz']]
    if kind=='resistor':
        result.append(dict(metric='output current sharing I2/I1 at 2.5 s',source='Fig. 8(b)',original=2.,recomputed=m['ratio'],
                           tolerance=config['source_tolerances']['current_ratio'],passed=abs(m['ratio']-2.)<=config['source_tolerances']['current_ratio']))
    return result


def sign_witness(data,steady,fit_real):
    t=data['time_s']; delta=data['PHI0.y']-data['PHI1.y']-steady['angle']; sample=(t>=.023)&(t<=.032)
    slope=float(np.polyfit(t[sample],np.log(np.maximum(abs(delta[sample]),1e-15)),1)[0]) if fit_real else None
    return dict(fit_per_s=slope,initial_error_rad=float(delta[0]),end_error_rad=float(delta[-1]),max_abs_error_rad=float(np.max(abs(delta))))


def figure(config,results,signals,proofs,out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    fig,ax=plt.subplots(2,2,figsize=(12,7.1),facecolor='#edf3f7',layout='constrained')
    fig.suptitle('Frequency injection in two-source DC sharing',x=.02,ha='left',fontsize=19,fontweight='bold',color='#18334c')
    for panel in ax.flat:
        panel.set_facecolor('#fbfdff');panel.spines[['top','right']].set_visible(False);panel.grid(color='#dae6ed',linewidth=.7)
    a,b,c,d=ax.flat
    base=signals['low-phasor-resistor-50']; t=base['time_s']; shown=(t>=1.8)&(t<=2.5)
    for k,color in enumerate(['#157f93','#c56b50']):
        a.plot(t[shown],base[f'IDC{k}.y'][shown],color=color,lw=1.7,label=f'Source {k+1}')
        b.plot(t[shown],base[f'F{k}.y'][shown],color=color,lw=1.7,label=f'Source {k+1}')
    for panel in (a,b):panel.axvline(2,color='#66849b',lw=.8,ls='--');panel.legend(fontsize=8)
    a.set(title='Outer-loop model · load 1.2 → 1.8 kW',xlabel='Time (s)',ylabel='DC feeder current (A)')
    b.axhspan(49.085,49.115,color='#81baaa',alpha=.27);b.set(title='Shared 49.1 Hz injection frequency',xlabel='Time (s)',ylabel='Injection frequency (Hz)')
    for name,color,label in [('high-phasor-p1','#c56b50','Injected P, printed sign'),('high-phasor-p-1','#157f93','Reversed P sign')]:
        s=signals[name]; steady=proofs[name]['equilibrium'];err=s['PHI0.y']-s['PHI1.y']-steady['angle']
        c.plot(s['time_s']*1000,err*1000,color=color,lw=2,label=label)
    c.set(title='High X/R · reduced phase perturbation',xlabel='Time (ms)',ylabel='Relative angle error (mrad)');c.legend(fontsize=8)
    for name,color,label in [('high-cable-p1','#c56b50','Injected P'),('high-cable-p-1','#157f93','Reversed P')]:
        s=signals[name]; steady=proofs[name]['electromagnetic']['equilibrium'];err=s['PHI0.y']-s['PHI1.y']-steady['angle']
        d.plot(s['time_s']*1000,err*1000,color=color,lw=2,label=label)
    d.set(title='Orthogonal R–L cables · phase perturbation',xlabel='Time (ms)',ylabel='Relative angle error (mrad)');d.legend(fontsize=8)
    fig.savefig(out,dpi=165,metadata={'Title':'Frequency injection outer-loop tests and signed-power response'});plt.close(fig)


def public_figure(results,signals,out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    fig,axes=plt.subplots(2,2,figsize=(12,6.9),facecolor='#edf3f7',layout='constrained')
    fig.suptitle('Closed outer-loop frequency injection · two-source DC grid',x=.02,ha='left',fontsize=18,fontweight='bold',color='#18334c')
    for ax in axes.flat:
        ax.set_facecolor('#fbfdff');ax.spines[['top','right']].set_visible(False);ax.grid(color='#d9e5ed',lw=.7)
    a,b,c,d=axes.flat
    base=signals['low-phasor-resistor-50']; t=base['time_s']; show=(t>=1.8)&(t<=2.5)
    for k,color in enumerate(['#157f93','#c56b50']):
        a.plot(t[show],base[f'IDC{k}.y'][show],color=color,lw=1.6,label=f'Source {k+1}')
        b.plot(t[show],base[f'F{k}.y'][show],color=color,lw=1.6,label=f'Source {k+1}')
    b.axhspan(49.085,49.115,color='#91bdac',alpha=.25,label='49.1 Hz tolerance')
    for panel in (a,b):panel.axvline(2,color='#68889c',ls='--',lw=.8);panel.legend(fontsize=8)
    a.set(title='1.2 → 1.8 kW resistive load',xlabel='Time (s)',ylabel='DC feeder current (A)')
    b.set(title='Frequency convergence · 50 rad/s filter',xlabel='Time (s)',ylabel='Injection frequency (Hz)')
    for wc,color in [(20,'#bf6b54'),(50,'#157f93'),(100,'#6367b0')]:
        s=signals[f'low-phasor-resistor-{wc}']; t=s['time_s']; m=(t>=2)&(t<=2.5)
        c.plot(t[m],s['F0.y'][m]-s['F1.y'][m],color=color,lw=1.55,label=f'{wc} rad/s')
    c.set(title='Sensitivity to coupling filter',xlabel='Time (s)',ylabel='Frequency difference (Hz)');c.legend(fontsize=8)
    keys=['low-phasor-resistor-20','low-phasor-resistor-50','low-phasor-resistor-100','low-phasor-cpl-20']
    ratios=[results[k]['coarse']['ratio'] for k in keys]
    d.axhspan(1.97,2.03,color='#91bdac',alpha=.27,label='Reference sharing band')
    d.scatter(range(len(keys)),ratios,marker='o',s=65,color='#157f93',edgecolors='white',zorder=3)
    d.set(title='Sharing ratio at 2.5 s',ylabel='I₂ / I₁',xticks=list(range(4)),xticklabels=['R · 20','R · 50','R · 100','CPL · 20'],ylim=(1.94,2.06));d.legend(fontsize=8)
    fig.savefig(out,dpi=165,metadata={'Title':'Case I with the paper’s quasi-steady AC equivalent and DC feeders'});plt.close(fig)


def main(args):
    cfg=read(args.protocol);table=cfg['table']
    if args.independent_only:
        cases=cfg['outer_cases']
        data={case['key']:equilibrium(table,case,1800 if case['case']==0 else 1200)[0] for case in cases}
        print(json.dumps(data,indent=2));return
    cases=read(args.cases)['cases']; args.output.mkdir(parents=True,exist_ok=True)
    results={};proofs={};signals={}
    for test in cases:
        key=test['key']; folder=args.replays/key
        if not (folder/'circuit-check.json').exists():continue
        coarse,half=trace(folder/'traces.csv'),trace(folder/'refined_traces.csv'); signals[key]=coarse
        check=read(folder/'circuit-check.json'); old=args.frozen/key/'circuit-check.json'
        match=False
        if old.exists():
            frozen=read(old);match=all(check[x]==frozen[x] for x in ('sha256','trace_sha256','half_trace_sha256')) and frozen['identical'];assert match
        if key.startswith('low'):
            a,b=measures(coarse),measures(half); expected,*_=equilibrium(table,test,1800)
            before,*_=equilibrium(table,test,1200)
            paired=max(abs(x-y) for x,y in zip(a['frequency_hz'],b['frequency_hz'])) <= cfg['internal']['max_half_frequency_hz'] and abs(a['ratio']-b['ratio'])<=cfg['internal']['max_half_ratio']
            pc=max(abs(x-before['f_hz']) for x in a['prefault_frequency_hz'])<=cfg['internal']['prefault_frequency_hz']
            gates=comparisons(a,cfg,test['load']); fine_gates=comparisons(b,cfg,test['load'])
            within=all(row['passed'] for row in gates+fine_gates) and paired and pc and match
            clock_check=None
            if args.clock_half and test['ac_model']=='phasor':
                clock_check=measures(trace(args.clock_half/key/'traces.csv'))
                clock_gates=comparisons(clock_check,cfg,test['load'])
                clock_check['registered_pass']=all(g['passed'] for g in clock_gates)
                within=within and clock_check['registered_pass']
            results[key]=dict(coarse=a,half=b,reference=expected,source_comparisons=gates,half_comparisons=fine_gates,
                              controller_half_clock=clock_check,independent_step_match=paired,original_workpoint_within=pc,
                              frozen_match=match,registered_pass=within)
        else:
            expected,*_=equilibrium(table,test,1200)
            physical=electromagnetic_poles(table,test)
            p=physical['equilibrium'] if test['ac_model']=='cable' else expected
            fit_real=test['sign']==1
            proofs[key]=dict(equilibrium=expected,electromagnetic=physical,coarse=sign_witness(coarse,p,fit_real),half=sign_witness(half,p,fit_real),frozen_match=match)
    positive=proofs['high-phasor-p1']['equilibrium']
    assert positive['eta'][0]>0>positive['eta'][1] and positive['power_derivative'][0]>0>positive['power_derivative'][1]
    assert positive['loop_per_s']>0
    assert proofs['high-phasor-p1']['coarse']['fit_per_s']>0 and proofs['high-phasor-p-1']['equilibrium']['loop_per_s']<0
    for name in ('high-phasor-p1','high-cable-p1'):
        for grid in ('coarse','half'):
            assert abs(proofs[name][grid]['end_error_rad'])>10*abs(proofs[name][grid]['initial_error_rad'])
    full={}
    if args.full:
        for f in sorted(args.full.glob('*/circuit-check.json')):
            full[f.parent.name]=dict(coarse=measures(trace(f.parent/'traces.csv')),half=measures(trace(f.parent/'refined_traces.csv')))
    result=dict(original_tolerances=cfg['source_tolerances'],outer_results=results,sign_audit=proofs,physical_boost_sensitivity=full,
                scope='Original reduced DC/AC coupling equations with ideal inner voltage tracking. The separate cable and boost implementations use declared dynamic and measurement assumptions.')
    save(args.output/'comparisons.json',result)
    figure(cfg,results,signals,proofs,args.output/'native.png')
    public_figure(results,signals,args.output/'public.png')
    print(json.dumps(dict(qualified=[k for k,r in results.items() if r['registered_pass']],
                          high_loop_per_s=positive['loop_per_s'],high_poles=positive['reduced_poles_per_s'])))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('protocol',type=Path)
    for a in ('cases','replays','frozen','output'):p.add_argument(a,type=Path,nargs='?')
    p.add_argument('--full',type=Path);p.add_argument('--clock-half',type=Path);p.add_argument('--independent-only',action='store_true')
    main(p.parse_args())
