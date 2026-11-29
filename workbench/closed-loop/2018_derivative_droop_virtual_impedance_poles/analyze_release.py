"""Recompute the published droop modes and independent circuit transients with Node and NumPy.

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
     const ports=['P','Q','F','ID','IQ','CA','CB','CC','LTA','LTB','LTC'];
     const cols=ports.map(id=>waveform.names.indexOf(id+'.y')+1);if(cols.includes(0))throw Error('Missing channel');
     const rows=waveform.rows.map(r=>[r[0],...cols.map(j=>r[j])].join(','));
     fs.writeFileSync(path.join(process.argv[1],name+'-'+level+'.csv'),['time,'+ports.join(','),...rows].join('\n'));
   }
 }
})().catch(e=>{console.error(e);process.exitCode=1;});
"""
import numpy as np
def mode(a,b,stop=.145,order=8):
    """Estimate the damped sinusoid in the incremental reactive-power response."""
    d=a[:,2]-b[:,2];t=a[:,0]
    select=(t>=.015)&(t<stop);t=t[select][::2];y=d[select][::2]
    y=np.diff(y);dt=t[1]-t[0]
    window=min(96,len(y)//3)
    H=np.lib.stride_tricks.sliding_window_view(y,window+1).T
    U,s,Vh=np.linalg.svd(H[:-1],full_matrices=False);n=min(order,sum(s>s[0]*1e-8));A=(U[:,:n].T @ H[1:] @ Vh[:n,:].T)/s[:n]
    ev=np.linalg.eigvals(A).astype(complex);poles=np.log(ev)/dt
    T=np.arange(len(y))*dt
    good=np.array([p for p in poles if -8000<p.real<1000 and abs(p.imag)<5000])
    phi=np.exp(T[:,None]*good[None,:])
    weights=np.linalg.lstsq(phi,y,rcond=1e-10)[0];pred=(phi @ weights).real
    cand=[(abs(c),p) for c,p in zip(weights,good) if 60<p.imag<400]
    if not cand: return {'pole':None,'fit_relative_residual':None}
    _,p=max(cand,key=lambda x:x[0])
    return {'pole':[float(p.real),float(p.imag)],'fit_relative_residual':float(np.linalg.norm(y-pred)/np.linalg.norm(y))}
from pathlib import Path
import json, numpy as np
w=2*np.pi*50
def linearized(rec,bandwidth_scale=1.,integral_gain=None,voltage_kp_scale=1.):
    z=rec['operating_point'];raw=rec['options'];bw,dq,dp,ti,rv_fraction,cf_ff,strict,kp_only,step,mult=(raw+[None]*10)[:10]
    mult=mult or 1; rt=.049*mult; lt=(.049*w/625 if strict else .024)*mult
    rv=(-.75 if rv_fraction is None else rv_fraction)*rt; lv=lt; cf_feed=1 if cf_ff is None else cf_ff
    rf=.0073; lf=.045; cf=.052; ci=w*7*bw*bandwidth_scale; ikp=ci*lf/w; iki=ci*rf
    ki=600 if 'ki600' in rec['project'] else 1160 if 'ki1160' in rec['project'] else 733; ki=ki if integral_gain is None else integral_gain; kp=1.41*ti*ki/733*voltage_kp_scale
    def rhs(x):
        jf=complex(*x[:2]);v=complex(*x[2:4]);io=complex(*x[4:6]);th,p,q=x[6:9]
        p0=(v*io.conjugate()).real;q0=(v*io.conjugate()).imag
        dw=.0008-.01*(p+dp*(p0-p)); om=1+dw
        ev=1.0025-.017*(q+dq*(q0-q))-(rv+1j*om*lv)*io-v
        shift=complex(z['fd'],z['fq'])-.9*complex(z['id'],z['iq'])-1j*cf_feed*cf*complex(z['vd'],z['vq'])
        ei=shift+.9*io+1j*cf_feed*cf*om*v+kp*ev+ki*complex(*x[9:11])-jf
        pole=rf*complex(z['fd'],z['fq'])+v+1j*lf*om*jf+ikp*ei+iki*complex(*x[11:13])
        dj=w/lf*(pole-v-(rf+1j*lf*om)*jf)
        dv=w/cf*(jf-io-1j*om*cf*v)
        di=w/lt*(v-np.exp(1j*(z['gridangle']-th))-(rt+1j*lt*om)*io)
        return np.array([dj.real,dj.imag,dv.real,dv.imag,di.real,di.imag,w*dw,10*(p0-p),10*(q0-q),ev.real,ev.imag,ei.real,ei.imag])
    x=np.array([z['fd'],z['fq'],z['vd'],z['vq'],z['id'],z['iq'],0,z['P'],z['Q'],0,0,0,0])
    residual=float(np.max(abs(rhs(x)))); assert residual<1e-8
    h=1e-6; J=np.stack([(rhs(x+dx)-rhs(x-dx))/(2*h) for dx in h*np.eye(13)],axis=1);poles=np.linalg.eigvals(J)
    modes=sorted((v for v in poles if 60<v.imag<400),key=lambda a:-a.imag)
    return {'equilibrium_residual_max':residual,'complete_continuous_modes_per_s':[[a.real,a.imag] for a in modes]}

def load(folder,n,level):
    return np.loadtxt(folder/f'{n}-{level}.csv',delimiter=',',skiprows=1)

def reduced(k):
    # Eq. (33), Table II. Missing G3b zero in 5/6 is inferred from Eq. (32)
    # using the disclosed Case-4 zero and the derivative-ratio parameter.
    pa,pb,zv,zero=[(65,242,500,13),(65,359,500,13),(65,242,500,8),(65,242,500,56),(55,217,200,None),(55,217,200,None)][k-1]
    if zero is None:
        frac=(.1-1/56)/.32
        zero=1/(.1-.3*frac)
    from numpy.polynomial import Polynomial as P
    fact=lambda v:P([1.,1/v])
    poles=(fact(pa)**2*fact(pb)**2*fact(10)+15.9*fact(zv)**2*fact(zero)).roots()
    pair=max((x for x in poles if x.imag>0),key=lambda x:x.real)
    return [float(pair.real),float(pair.imag)]

def measure_event(a,r):
    t=a[:,0];on,off=r['switching_times_s'][:2]
    pre=(t>=max(0,on-.12))&(t<on-.002)
    hold=(t>=max(on,off-.14))&(t<off-.002)
    post=(t>=off+.2)&(t<off+.32)
    def m(mask,col):return float(a[mask,col].mean()) if np.any(mask) else None
    v=np.sqrt(2/3*np.sum(a[:,6:9]**2,axis=1))/(200*np.sqrt(2/3))
    i=np.sqrt(2/3*np.sum(a[:,9:12]**2,axis=1))/(2400/(1.5*200*np.sqrt(2/3)))
    high=np.flatnonzero(i>1.1)
    return {'event_s':on,'return_s':off,'pre_mean_P_pu':m(pre,1),'pre_mean_Q_pu':m(pre,2),'pre_peak_current_pu':float(max(i[pre])),'pre_cap_voltage_pu':float(v[pre].mean()),'pre_mean_id_pu':m(pre,4),'pre_mean_iq_pu':m(pre,5),'held_P_pu':m(hold,1),'held_Q_pu':m(hold,2),'restored_Q_pu':m(post,2),'first_over_1p1pu_current_s':float(t[high[0]]) if high.size else None}

def evaluate(folder):
    rel=json.loads((here/'release.json').read_text());ref=json.loads((here/'references.json').read_text())
    result={}
    for level in ('primary','fine'):
        events={};projected={};native={}
        for path in rel['receipts']:
            name=Path(path).parent.name
            if name.startswith('mode'):continue
            rec=json.loads((here/path).read_text());a=load(folder,name,level)
            events[name]=measure_event(a,rec);projected[name]=linearized(rec)
        for k in range(1,7):
            a=load(folder,f'mode-{k}',level);b=load(folder,f'mode-null-{k}',level)
            primary=mode(a,b);alts=[mode(a,b,.125,6),mode(a,b,.14,10)]
            target=np.array(ref['Table_II_poles'][k-1]);tol=np.array(ref['absolute_tolerances']);eq=reduced(k)
            native[str(k)]={'source':target.tolist(),'tolerance':tol.tolist(),'native_mode':primary,'native_within':(np.abs(primary['pole']-target)<=tol).tolist() if primary['pole'] else [False,False],'native_two_alternate_fits':alts,'reduced_pole':eq,'reduced_within':(abs(eq-target)<=tol).tolist()}
        result[level]={'events':events,'native_to_reduced_comparison':native,'continuous_full_equilibrium':projected}
    return result

def compare(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:compare(a[k],b[k])
    elif isinstance(a,list):
        for v,x in zip(a,b,strict=True):compare(v,x)
    elif a is None:assert b is None
    else:assert np.isclose(a,b,rtol=1e-6,atol=1e-7)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['node','-e',emitter,tmp],cwd=here,check=True)
        result=evaluate(Path(tmp))
    compare(result,json.loads((here/'comparisons.json').read_text())['replay'])
    print(json.dumps(result,indent=2))
