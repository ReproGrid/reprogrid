"""Recompute the published impedance and identification comparisons with Node and NumPy.

Run python analyze_release.py in the extracted study with REBUILDIEEE_EMT_STUDIO
set to the installed workbench. All scratch waveforms use a temporary directory.
"""
import json
from pathlib import Path
import subprocess
import tempfile
import numpy as np

here=Path(__file__).resolve().parent
emitter=r"""
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const {createHash}=require('node:crypto'), sha=r=>createHash('sha256').update(JSON.stringify(r)).digest('hex');
(async()=>{
 const studio=process.env.REBUILDIEEE_EMT_STUDIO;if(!studio)throw Error('Set REBUILDIEEE_EMT_STUDIO.');
 const {ctx}=await require(path.join(path.resolve(studio),'src/topologies/check_phil_ripple.cjs')).load();
 const solve=vm.runInContext('compute',ctx),validate=vm.runInContext('validateProject',ctx);
 const report=JSON.parse(fs.readFileSync('release.json'));
 for(let k=0;k<report.project_files.length;k++){
   const name=path.dirname(report.project_files[k]),rec=JSON.parse(fs.readFileSync(report.receipts[k]));
   for(const [level,scale] of [['primary',1],['fine',2]]){
     const p=JSON.parse(fs.readFileSync(report.project_files[k]));p.solver.dt/=scale;p.solver.stride*=scale;
     const waveform=solve(validate(p)).time;
     if(sha(waveform.rows)!==(scale===1?rec.trace_sha256:rec.half_trace_sha256))throw Error(name+' trace mismatch');
     const ports=name.startsWith('net-')?['C3','PROBE','DUTY','L1','C1','C2','L2','L3']:['VPORT','LT','LINK','FPLL','ID','IQ'];
     const cols=ports.map(id=>waveform.names.indexOf(id+'.y')+1);if(cols.includes(0))throw Error('Missing channel');
     const rows=waveform.rows.map(r=>[r[0],...cols.map(j=>r[j])].join(','));
     fs.writeFileSync(path.join(process.argv[1],name+'-'+level+'.csv'),['time,'+ports.join(','),...rows].join('\n'));
   }
 }
})().catch(e=>{console.error(e);process.exitCode=1;});
"""
def load(folder,n,level):return np.loadtxt(folder/f'{n}-{level}.csv',delimiter=',',skiprows=1)

def periodic(a,N):return a[-N-1:-1]

def fft(a):
    s=np.fft.rfft(a,axis=0)*2/len(a)
    return s

def network(a,b,name,h):
    n=50000;z=periodic(a,n);r=periodic(b,n);x=z-r
    v,i,g=fft(x[:,1]),fft(x[:,2]),fft(z[:,3])
    df=2.;freq=np.arange(10.,2000.1,10.);bins=(freq/df).astype(int)
    s=2j*np.tan(np.pi*freq*h)/h; ladder=np.zeros_like(s)
    for k in range(3):
        branch=ladder+.01+s*.001*(k+1)
        ladder=branch/(1+branch*s*1e-5*(3-k))
    current=abs(i[bins]);exc=current>max(current)*1e-4
    measured=np.divide(-v[bins],i[bins],out=np.zeros_like(v[bins]),where=current>1e-12)
    error=abs(measured/ladder-1)
    configured={'net-half-duty':4000,'net-double-duty':1000,'net-200Hz':2500,'net-1kHz':2000}.get(name,2000)
    low=int(configured*.88)//10;high=int(configured*1.12)//10
    scan=np.arange(low,high+1)*5
    v0=fft(z[:,1]);res={'pcc_rms_V':float(np.sqrt(np.mean(z[:,1]**2))),'peak_input_A':float(max(abs(z[:,2]))),'voltage_all_nonfundamental_pct':float(100*np.sqrt(max(np.sum(abs(v0[1:])**2)-abs(v0[25])**2,0))/abs(v0[25])),'injected_bins_above_threshold':int(sum(exc))}
    if name!='net-reference':
        res.update(impedance_median_relative_error=float(np.median(error[exc])),impedance_p95_relative_error=float(np.quantile(error[exc],.95)),impedance_max_relative_error=float(np.max(error[exc])),error_110Hz=float(error[10]))
        if name not in ('net-200Hz','net-1kHz'):
            res.update(gate_envelope_null_Hz=float(scan[np.argmin(abs(g[scan]))]*df),current_min_Hz=float(scan[np.argmin(abs(i[scan]))]*df),current_at_min_A=float(np.min(abs(i[scan]))),current_at_2000Hz_A=float(abs(i[1000])))
    return res

def train_obs(a):
    last=periodic(a,20000);vp,ip,vdc=last[:,1:4].T
    spectral=fft(a[10000:30000,1]); carrier=abs(spectral[100])
    return {'steady_Urms_V':float(np.sqrt(np.mean(vp**2))),'steady_Irms_A':float(np.sqrt(np.mean(ip**2))),'steady_P_W':float(np.mean(vp*ip)),'steady_Vdc_V':float(vdc.mean()),'dc_ripple_pp_V':float(np.ptp(vdc)),'steady_frequency_Hz':float(last[:,4].mean()),'sideband_1_to_3s_V_pct_of_fundamental':{str(f):float(100*abs(spectral[f*2])/carrier) for f in [45,46,54,55]}}

def columns(a,b,f):
    sig=fft(periodic(a-b,20000)[:,1:3])
    k=f*2;lower=(100-f)*2
    return np.array([[sig[k,0],sig[lower,0].conj()],[sig[k,1],sig[lower,1].conj()]])

def identification(data,base,f):
    plus=columns(data[f'train-{f}cos'],base,f)
    quadrature=columns(data[f'train-{f}sin'],base,f)
    mirror=columns(data[f'train-{100-f}cos'],base,f)
    hold=columns(data[f'train-{f}-mixed'],base,f)
    result={}
    for name,b in [('same_frequency',quadrature),('independent_mirror',mirror)]:
        V=np.array([plus[0],b[0]]).T;I=np.array([plus[1],b[1]]).T
        Z=V @ np.linalg.inv(I)
        norm=np.linalg.norm(hold[0])
        result[name]={'voltage_condition_number':float(np.linalg.cond(V)),'current_condition_number':float(np.linalg.cond(I)),'matrix_ohm_real':Z.real.tolist(),'matrix_ohm_imag':Z.imag.tolist(),'holdout_relative_voltage_error':float(np.linalg.norm(Z @ hold[1]-hold[0])/norm)}
    # Literal same-frequency conjugation is full rank but lacks an independent mirror channel.
    inp=np.array([[r[1,0],r[1,0].conj()] for r in [plus,quadrature]])
    fit=np.linalg.solve(inp,[plus[0,0],quadrature[0,0]])
    pred=np.array([hold[1,0],hold[1,0].conj()]) @ fit
    result['same_bin_conjugation']={'current_condition_number':float(np.linalg.cond(inp)),'mixed_holdout_upper_bin_relative_voltage_error':float(abs(pred-hold[0,0])/abs(hold[0,0]))}
    return result

def evaluate(folder):
    names=[Path(i).parent.name for i in json.loads((here/'release.json').read_text())['project_files']]
    out={}
    for level,h in [('primary',1e-5),('fine',5e-6)]:
        base=load(folder,'net-reference',level);results={}
        for n in names:
            if n.startswith('net-'):results[n]=network(load(folder,n,level),base,n,h)
        trains={n:load(folder,n,level) for n in names if n.startswith('train-')}
        results.update({n:train_obs(a) for n,a in trains.items()})
        a=results['train-stiff']
        assert abs(a['steady_Urms_V']-1770)<1 and abs(a['steady_Vdc_V']-3000)<2 and abs(a['steady_P_W']-180000)<500
        fit={str(f):identification(trains,trains['train-stiff'],f) for f in (54,55)}
        amp={}
        for n,mag in [('train-54-low',.5),('train-54cos',2),('train-54-high',8)]:
            ph=columns(trains[n],trains['train-stiff'],54)
            amp[str(mag)]=[float(abs(v)/mag) for v in ph[1]]
        registered={n:{'source_Hz':2000,'tolerance_Hz':10,'native_port_minimum_Hz':results[n]['current_min_Hz'],'within':abs(results[n]['current_min_Hz']-2000)<=10} for n in ['net-nominal','net-ratio10','net-ratio12','net-weak']}
        out[level]={'projects':results,'registered_by_transformer_ratio':registered,'paired_injection':fit,'amplitude_sensitivity_upper_and_mirror_A_per_V':amp}
    return out

sweep_emitter=r"""
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto');
const digest=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
async function sweep(studio,folder,start,end) {
 const {ctx}=await require(path.join(path.resolve(studio),'src/topologies/check_phil_ripple.cjs')).load();
 const solve=vm.runInContext('compute',ctx),validate=vm.runInContext('validateProject',ctx);
 const template=JSON.parse(fs.readFileSync(path.join(folder,'train-54cos/train-54cos.peproj.json')));
 const base=JSON.parse(fs.readFileSync(path.join(folder,'train-stiff/train-stiff.peproj.json')));
 const out={};
 for(const [level,scale] of [['primary',1],['fine',2]]){
  const sim=p=>{const q=JSON.parse(JSON.stringify(p));q.solver.dt/=scale;q.solver.stride*=scale;return solve(validate(q)).time;};
  const b=sim(base),vt=b.names.indexOf('VPORT.y')+1,it=b.names.indexOf('LT.y')+1,sigs=[vt,it],rows={};
  for(let f=start;f<=end;f++){
   const frequencies=[f,100-f,100+f];
   rows[f]={};
   for(const phase of (f===0?[0]:[0,90])){
    const p=JSON.parse(JSON.stringify(template)),src=p.parts.find(x=>x.id==='SRC');src.params={amp:2,f,phase:90+phase};
    if(f===0){src.kind='dc';src.model='dc@1.0.0';src.params={v:2};}
    const a=sim(p),measure=[];
    for(const freq of frequencies){
     const ph=[];
     for(const col of sigs){
       let re=0,im=0;
       const N=20000;
       for(let k=a.rows.length-N-1;k<a.rows.length-1;k++){const t=a.rows[k][0],val=a.rows[k][col]-b.rows[k][col],x=2*Math.PI*freq*t;re+=val*Math.cos(x);im-=val*Math.sin(x);}
       ph.push([re*(freq===0?1:2)/N,im*(freq===0?1:2)/N]);
     }
     measure.push(ph);
    }
    rows[f][phase]={sha256:digest(a.rows),phasors_V_A:measure};
   }
  }
  out[level]=rows;
 }
 return out;
}

sweep(process.env.REBUILDIEEE_EMT_STUDIO,process.cwd(),+process.argv[1],+process.argv[2]).then(x=>console.log(JSON.stringify(x))).catch(e=>{console.error(e);process.exitCode=1;});
"""
def spectrum(rows):
    def complex_channels(row):
        z=np.array(row['phasors_V_A'])
        return z[:,:,0]+1j*z[:,:,1]
    out={}
    for idx in range(1,151):
        main=complex_channels(rows[str(idx)]['0']);quad=complex_channels(rows[str(idx)]['90'])
        q=100-idx;side=complex_channels(rows[str(abs(q))]['0'])
        obs=np.stack([main[0],main[1].conj()])
        same=np.stack([quad[0],quad[1].conj()])
        if idx==50: independent=same
        elif q>=0: independent=np.stack([side[1],side[0].conj()])
        else: independent=np.stack([side[2],side[0]])
        V=np.stack([obs[:,0],independent[:,0]],axis=1);I=np.stack([obs[:,1],independent[:,1]],axis=1)
        Z=V @ np.linalg.inv(I);vals=np.linalg.eigvals(Z);sort=np.argsort(abs(vals))
        out[str(idx)]={'same_freq_current_cond':float(np.linalg.cond(np.stack([obs[:,1],same[:,1]],axis=1))),'mirror_pair_current_cond':float(np.linalg.cond(I)),'eigenvalue_magnitude_dB':[float(20*np.log10(abs(x))) for x in vals[sort]],'eigenvalue_phase_deg':[float(np.angle(x,deg=True)) for x in vals[sort]]}
    return out

def compare_numeric(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:compare_numeric(a[k],b[k])
    elif isinstance(a,str):assert a==b
    else:assert np.allclose(a,b,rtol=1e-9,atol=1e-9)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--sweep',nargs=2,type=int,metavar=('FIRST','LAST'),help='Re-run a portion of the 0–150 Hz absolute-frequency sweep, including its raw waveform checksums.')
    args=parser.parse_args()
    saved=json.loads((here/'comparisons.json').read_text())
    if args.sweep:
        first,last=args.sweep
        assert 0<=first<=last<=150
        actual=json.loads(subprocess.check_output(['node','-e',sweep_emitter,str(first),str(last)],cwd=here))
        for lev,rows in actual.items():
            for f,g in rows.items():
                for angle,record in g.items():
                    original=saved['sweep_phasors'][lev][f][angle]
                    assert record['sha256']==original['sha256']
                    count=len(original['phasors_V_A'])
                    compare_numeric(record['phasors_V_A'][:count], original['phasors_V_A'])
        print(json.dumps({'verified':[first,last],'grids':['primary','fine']}))
    else:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(['node','-e',emitter,tmp],cwd=here,check=True)
            result=evaluate(Path(tmp))
        compare_numeric(result,saved['replay'])
        for lev,rows in saved['sweep_phasors'].items():compare_numeric(spectrum(rows),saved['sweep'][lev])
        print(json.dumps(result,indent=2))
