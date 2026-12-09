"""Measure native negative-sequence and fifth-harmonic port responses."""

import argparse
from hashlib import sha256
import json
from math import pi, sqrt
from pathlib import Path
import shutil

import numpy as np


ID='2023_vsm_harmonic_sequence_sink'
GAP=('工作台核验了原表中忽略电容支路的谐波预测。保留电容的对照和台架差异另列。需要原电流内环、'
     '完整 VSM 调节器、采样与限流及台架原波形，以验证实际硬件结果。')
SOURCE_FIFTH_LINE_V=(26.57,27.,39.3,24.43,21.75)
SOURCE_BENCH_CURRENT={-5:(1.86,1.17,15.32,4.15,7.53),-1:(9.22,6.58,10.99,20.09,16.05)}
SOURCE_VUF_TABLE_IV=(4.69,4.77,5.27,4.25,5.22)


def read(path):
    return json.loads(path.read_bytes())


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False)+'\n')


def solution(q,mode,p,cap,virtual=1):
    """Two complex node/branch equations, evaluated with a unit grid test signal."""
    Z=p['Zbase_ohm']; Rv=p['Rv']*Z; Xv=p['Lv']*Z*virtual
    zgrid=Z*(p['Rg']+1j*q*p['Lg']); zfilter=Z*(p['Rf']+1j*q*p['Lf'])
    zconverter={'A':Rv+1j*q*Xv,'B':Rv+1j*q*Xv+zfilter,'C':Rv+1j*Xv,
                'D':zfilter,'E':Rv+1j*Xv+zfilter}[mode]
    yc=1j*q*p['Cf']/Z if cap else 0
    # From vc = e + Zg*ig,  -vc/Zi = ig + Yc*vc.
    vp,ig=np.linalg.solve([[1,-zgrid],[1/zconverter+yc,1]],[1.,0.])
    return vp,ig,yc*vp


def clarke(d,tag):
    a,b,c=(d[tag+p+'y'] for p in 'abc')
    return (2*a-b-c)/3+1j*(b-c)/sqrt(3)


def measure(z,case,p):
    lo=.16;hi=.24;t=z['time_s']; data=z[(t>=lo-1e-9)&(t<hi-1e-9)]; f0=p['f_Hz']
    vectors={k:clarke(data,k) for k in ('IG','II','VP','VE')}
    wave=np.exp(-2j*pi*case['q']*f0*data['time_s'])
    ig,ii,vp,ve=(complex(np.mean(vectors[k]*wave)) for k in ('IG','II','VP','VE'))
    vp1=complex(np.mean(vectors['VP']*np.exp(-2j*pi*f0*data['time_s'])))
    return dict(ig_A=[ig.real,ig.imag],pcc_phase_V=[vp.real,vp.imag],grid_harmonic_V=[ve.real,ve.imag],
                ig_peak_A=abs(ig),ii_peak_A=abs(ii),cap_peak_A=abs(ii-ig),line_line_peak_V=sqrt(3)*abs(vp),
                voltage_transfer=abs(vp)/abs(ve),vuf_percent=100*abs(vp)/abs(vp1),limiting_samples=int(np.count_nonzero(data['LIMITy']>.5))), data


def compare(case,p,tol,row):
    expected_v,expected_i,expected_c=solution(case['q'],case['mode'],p,case['cap']);e=complex(*row['grid_harmonic_V'])
    v,i=float(sqrt(3)*abs(expected_v*e)),float(abs(expected_i*e))
    tests=dict(no_voltage_limiting=row['limiting_samples']==0,
               checked_grid_disturbance=abs(abs(e)-p['Vphase_peak_V']*p['disturbance_pu'])<=.01,
               physical_current=abs(row['ig_peak_A']-i)<=tol['phasor_current_A'],
               physical_pcc_voltage=abs(row['line_line_peak_V']-v)<=tol['phasor_voltage_V'])
    return dict(ig_peak_A=i,line_line_peak_V=v,cap_peak_A=float(abs(expected_c*e))),tests


def provenance(case,p,row,tol):
    if not case['source']:
        return {}
    q=case['q'];pos='ABCDE'.index(case['mode']);key='table_fifth_analytic_A' if q==-5 else 'table_negative_analytic_A'

    def test(original,value,eps):
        return dict(original=original,measured=value,absolute_error=abs(value-original),absolute_tolerance=eps,within_tolerance=abs(value-original)<=eps)

    source={'table': 'III' if q==-5 else 'IV', 'analytic_current':test(p[key][pos],row['ig_peak_A'],tol['current_peak_A']),
            'bench_current':test(SOURCE_BENCH_CURRENT[q][pos],row['ig_peak_A'],tol['bench_current_peak_A'])}
    if q==-5:
        source['analytic_line_voltage']=test(SOURCE_FIFTH_LINE_V[pos],row['line_line_peak_V'],tol['fifth_line_line_peak_V'])
    else:
        source['observed_analytic_vuf']={'original_percent':SOURCE_VUF_TABLE_IV[pos],'calculated_percent':row['vuf_percent']}
    return source


def inspect(work,case,protocol):
    key=case['key'];p=protocol['source'];lim=protocol['internal'];records,m,reads,checks,source={},{},{},{},{}
    traces=None
    for env in ('installed','locked'):
        folder=work/env/key;rec=read(folder/'circuit-check.json'); records[env]=rec
        assert rec['identical'] and rec['sha256']==sha256((folder/rec['project']).read_bytes()).hexdigest()
        for grid,filename in [('base','traces.csv'),('half','refined_traces.csv')]:
            raw=np.genfromtxt(folder/filename,delimiter=',',names=True)
            k=f'{env}/{grid}';row,d=measure(raw,case,p);m[k]=row
            reads[k],checks[k]=compare(case,p,lim,row)
            source[k]=provenance(case,p,row,protocol['original_tolerance'])
            if k=='installed/base': traces=d
        first,half=(m[env+'/'+k] for k in ('base','half'))
        checks[env+'/paired']={'current':abs(first['ig_peak_A']-half['ig_peak_A'])<=lim['paired_current_A'],
            'voltage':abs(first['line_line_peak_V']-half['line_line_peak_V'])<=lim['paired_voltage_V']}
    return dict(condition=case,measurements=m,independent_nodal=reads,internal_checks=checks,source_comparisons=source,receipts=records),traces


def draw(path,rows,trace,p):
    import matplotlib.pyplot as plt

    fig,a=plt.subplots(2,2,figsize=(11.7,8.0),layout='constrained')
    fig.patch.set_facecolor('#f3f7fa')
    fig.suptitle('Which VSM ports absorb distorted grid voltage?',fontsize=18,weight='bold',color='#162e43')
    blue,teal,rust='#28588a','#008276','#af5738'
    for ax in a.ravel():
        ax.grid(color='#d1dce7',alpha=.7);ax.set_axisbelow(True);ax.spines[['top','right']].set_visible(False)
    pos=np.arange(5); letters='ABCDE'; transfers=[]
    for q,color,offset,tag in [(5,blue,-.16,'Fifth harmonic'),(1,teal,.16,'Negative sequence')]:
        names=[f'{m}-n{q}-series' for m in letters]; native=[rows[k]['measurements']['installed/base'] for k in names]
        refs=[rows[k]['source_comparisons']['installed/base']['analytic_current']['original'] for k in names]
        a[0,0].bar(pos+offset, [r['ig_peak_A'] for r in native],width=.28,color=color,label=tag,alpha=.88)
        a[0,0].scatter(pos+offset,refs,marker='+',color='#172f42',s=50,zorder=4)
        transfers.append([r['voltage_transfer'] for r in native])
    a[0,0].plot([],[],marker='+',ls='none',color='#172f42',label='Published theory')
    a[0,0].set(title='A   Measured current against Tables III and IV',ylabel='Grid sequence current (peak A)');a[0,0].legend(fontsize=8)
    ratios=np.asarray(transfers)
    a[0,1].imshow(ratios,cmap='BrBG_r',vmin=.55,vmax=1.45,aspect='auto')
    for grid,mode in np.ndindex(ratios.shape):
        ratio=ratios[grid,mode]
        color='white' if abs(ratio-1)>.28 else '#162e43'
        a[0,1].text(mode,grid,f'{ratio:.2f}×',ha='center',va='center',color=color,weight='bold',fontsize=11)
    a[0,1].set(title='B   PCC voltage / imposed sequence voltage',yticks=[0,1],
               yticklabels=['Fifth harmonic','Negative sequence'])
    a[0,1].grid(False)
    for ax in a[0]:ax.set_xticks(pos,letters);ax.set_xlabel('Published configuration')
    for mode,color,name in [('B',blue,'B · complete virtual inductance'),('C',rust,'C · simplified quadrature term')]:
        z=trace[f'{mode}-n5-series']; t=z['time_s']; u=clarke(z,'VP'); band=(t>=.20)&(t<.22)
        positive=np.mean(u*np.exp(-2j*pi*p['f_Hz']*t))
        diff=(u-positive*np.exp(2j*pi*p['f_Hz']*t)).real
        a[1,0].plot((t[band]-.20)*1000,diff[band],color=color,lw=1.7,label=name)
    a[1,0].set(title='C   Measured PCC fifth-harmonic voltage',xlabel='Time (ms)',ylabel='Phase-space α voltage (V)');a[1,0].legend(fontsize=8)
    for q,color,offset,tag in [(5,blue,-.16,'Fifth harmonic'),(1,teal,.16,'Negative sequence')]:
        names=[f'{m}-n{q}-with-cap' for m in 'ABDE']
        native=[rows[k]['measurements']['installed/base'] for k in names]
        a[1,1].bar(np.arange(4)+offset,[100*r['cap_peak_A']/r['ig_peak_A'] for r in native],width=.28,color=color,label=tag,alpha=.88)
    a[1,1].set_xticks(range(4),list('ABDE'));a[1,1].set(title='D   Share carried by the restored filter capacitor',xlabel='Published configuration',ylabel='Capacitor / grid sequence current (%)');a[1,1].legend(fontsize=8)
    fig.savefig(path,dpi=175,facecolor=fig.get_facecolor());plt.close(fig)


def run(work):
    from scipy.optimize import brentq

    q=read(work/'projects'/'protocol.json');p=q['source'];rows,traces={},{}
    for case in q['experiments']:
        key=case['key']; rows[key],traces[key]=inspect(work,case,q)
        row=rows[key]; m=row['measurements']['installed/base'];s=row['source_comparisons']['installed/base']
        print(key,round(m['ig_peak_A'],5),round(m['line_line_peak_V'],5),m['limiting_samples'],
             all(v for d in row['internal_checks'].values() for v in d.values()),{k:v.get('within_tolerance') for k,v in s.items() if isinstance(v,dict)})
    comparisons=[(k,v) for row in rows.values() for grid in row['source_comparisons'].values() for k,v in grid.items() if k.startswith('analytic_')]
    registered=sum(x['within_tolerance'] for _,x in comparisons)
    thresholds={str(q):{str(cap):brentq(lambda f:abs(solution(q,'E',p,cap,f)[0])-1,.5,3.) for cap in (False,True)} for q in (-5,-1)}
    path=Path(__file__).resolve().parent/'diagnostics'/ID;path.mkdir(parents=True,exist_ok=True)
    dump(path/'comparisons.json',dict(cases=rows,registered_grid_observations=registered,registered_total_grid_observations=len(comparisons),
          E_virtual_inductance_multiplier_at_unity=thresholds))
    shutil.copyfile(work/'projects'/'protocol.json',path/'protocol.json');draw(path/'native.png',rows,traces,p)
    verified=[]
    for key,row in rows.items():
        if not all(v for g in row['internal_checks'].values() for v in g.values()):continue
        rec=row['receipts']['installed']; out=Path(__file__).resolve().parents[2]/'cases'/ID/key;out.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(work/'installed'/key/rec['project'],out/rec['project'])
        dump(out/'receipt.json',dict(**rec,observations=row['measurements']['installed/base'],halfStep=row['measurements']['installed/half'],
             original_comparisons=row['source_comparisons'],next_evidence=GAP))
        verified.append(key)
    dump(path/'status.json',dict(doi=q['doi'],replayed=len(rows),internally_verified=verified,
          original_theory_grid_observations_passed=registered,original_theory_grid_observations_total=len(comparisons),
          ready=False,full_paper=False,next=GAP))


def verify_export(protocol,case_key,traces):
    """Compare freshly exported workbench observations on both integration grids."""
    q=read(protocol)
    case=next(c for c in q['experiments'] if c['key']==case_key)
    observations={}
    for grid in ('original','half'):
        raw=read(traces/(grid+'.json'))
        names=['time_s',*(name.replace('.','') for name in raw['names'])]
        data=np.rec.fromarrays(np.asarray(raw['rows']).T,names=names)
        measured,_=measure(data,case,q['source'])
        independent,internal=compare(case,q['source'],q['internal'],measured)
        source=provenance(case,q['source'],measured,q['original_tolerance'])
        assert all(internal.values()),internal
        assert all(v['within_tolerance'] for k,v in source.items() if k.startswith('analytic_')),source
        observations[grid]=dict(measured=measured,independent_nodal=independent,
                                source=source,internal=internal)
    print(json.dumps(observations,indent=2,allow_nan=False))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path,nargs='?')
    parser.add_argument('--protocol',type=Path,default=Path('protocol.json'))
    parser.add_argument('--case')
    parser.add_argument('--traces',type=Path)
    args=parser.parse_args()
    if args.case and args.traces and args.work is None:
        verify_export(args.protocol,args.case,args.traces)
    elif args.work and not (args.case or args.traces):
        run(args.work)
    else:
        parser.error('Use --case KEY --traces DIRECTORY to verify an exported circuit.')
