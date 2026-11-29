"""Recompute the published time and frequency comparisons with Node and NumPy.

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
     const ports=name.startsWith('terminal')?['GA','GB','GC']:(name.endsWith('lower')||name.endsWith('upper'))?['FREQ']:['IA','IB','IC','CA','CB','CC','FREQ'];
     const cols=ports.map(id=>waveform.names.indexOf(id+'.y')+1);if(cols.includes(0))throw Error('Missing channel');
     const rows=waveform.rows.map(r=>[r[0],...cols.map(j=>r[j])].join(','));
     fs.writeFileSync(path.join(process.argv[1],name+'-'+level+'.csv'),['time,'+ports.join(','),...rows].join('\n'));
   }
 }
})().catch(e=>{console.error(e);process.exitCode=1;});
"""
def load(folder,name,level):
    return np.loadtxt(folder/f'{name}-{level}.csv',delimiter=',',skiprows=1)
def clarke(abc):
    a,b,c=abc.T
    return (2*a-b-c)/3+1j*(b-c)/np.sqrt(3)
def finite_step(z):
    t=z[:,0]; freq=z[:,-1]
    v=clarke(z[:,4:7]); power=v*clarke(z[:,1:4]).conj()
    before=(t>=.3)&(t<=.47); early=(t>=.55)&(t<=.75); late=(t>=1.65)&(t<=1.95)
    span=lambda a,k:float(np.ptp(a[k]))
    early_freq=span(freq,early); late_freq=span(freq,late)
    escaped=np.flatnonzero((t>.5)&(abs(freq-50)>4))
    return {'pre_frequency_Hz':float(freq[before].mean()),'pre_P_pu':float(power.real[before].mean()),'pre_Q_pu':float(power.imag[before].mean()),'pre_capacitor_V_pu':float(abs(v[before]).mean()),'early_frequency_span_Hz':early_freq,'late_frequency_span_Hz':late_freq,'tail_to_early_ratio':late_freq/early_freq,'first_4_Hz_excursion_s':None if not len(escaped) else float(t[escaped[0]]),'envelope_decays':bool(late_freq<early_freq and not len(escaped))}
def bracket_growth(z):
    t=z[:,0];sel=(t>=.78)&(t<1.62)
    t=t[sel];f=z[sel,1];indices=[]
    for j in range(62,len(f)-63):
        if np.all(f[j]>f[j-62:j]) and np.all(f[j]>=f[j+1:j+63]):indices.append(j)
    amplitude=[(f[j]-min(f[h:j]))/2 for h,j in zip(indices,indices[1:])]
    return float(np.polyfit(t[indices[1:]],np.log(amplitude),1)[0])
def ellipse_avoids_negative_ray(y):
    center=np.trace(y)/2
    a=np.array([(y[0,1]+y[1,0])/2,1j*(y[0,1]-y[1,0])/2,(y[0,0]-y[1,1])/2])
    re,im=a.real,a.imag
    var_i=im@im;var_r=re@re;cov=re@im
    if var_i<1e-20:return abs(center.imag)>1e-10 or center.real>np.sqrt(var_r)
    if abs(center.imag)>np.sqrt(var_i):return True
    xmin=center.real-cov*center.imag/var_i-np.sqrt(max(0,1-center.imag**2/var_i)*max(0,var_r-cov**2/var_i))
    return bool(xmin>0)
def certificate(folder,level):
    impulses=[]
    for axis in 'dq':
        a,b=[load(folder,f'terminal-{axis}-{k}',level) for k in ['positive','negative']]
        t=a[:,0];dq=clarke((a[:,1:]-b[:,1:])/.0002)*np.exp(-2j*np.pi*50*t)
        trace=np.column_stack((dq.real,dq.imag))[t>=.5]
        impulses.append(np.diff(trace,axis=0,prepend=[np.zeros(2)]))
    h=np.array(impulses).transpose(1,2,0);n=262144
    f=np.fft.rfftfreq(n,1/10000);use=(f>0)&(f<=1000)
    f=f[use];Y=-np.fft.rfft(h,n,axis=0)[use]@(np.array([[0.,-1.],[1.,0.]])[None,:,:]+(1j*f/50)[:,None,None]*np.eye(2)[None,:,:])
    gain=np.linalg.svd(Y,compute_uv=False)[:,0]
    bad=np.array([not ellipse_avoids_negative_ray(q) for q in Y])
    fails=np.flatnonzero(bad);bands=np.split(fails,np.flatnonzero(np.diff(fails)>1)+1)
    return {'required_gSCR':float(gain[bad].max()),'failed_phase_intervals_Hz':[[float(f[b[0]]),float(f[b[-1]])] for b in bands],'band_maximum_gain':[float(gain[b].max()) for b in bands],'f_Hz':f,'gain':gain,'phase_failure':bad}
def evaluate(folder):
    result={}
    for level in ['primary','fine']:
        groups={}
        for mode,seg in [('unit_emf','xnet'),('voltage_anchor','vanchor')]:
            steps={x:finite_step(load(folder,seg+'-'+x,level)) for x in ['0p200','0p250','0p295']}
            name=mode.replace('_','-')
            br={}
            for side in ['lower','upper']:
                name_side=name+'-'+side
                rec=json.loads((here/name_side/'receipt.json').read_text())
                br[side]={'x_pu':rec['reactance']['after_pu'],'growth_rate_per_s':bracket_growth(load(folder,name_side,level))}
            assert br['lower']['growth_rate_per_s']<0<br['upper']['growth_rate_per_s']
            groups[mode]={'Fig17':steps,'small_signal_common_bracket':br}
        c=certificate(folder,level);groups['Fig7']={k:v for k,v in c.items() if k not in ['f_Hz','gain','phase_failure']}
        result[level]=groups
    return result
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['node','-e',emitter,tmp],cwd=here,check=True)
        observations=evaluate(Path(tmp))
    expected=json.loads((here/'comparisons.json').read_text())['replay']
    for level,g in observations.items():
        assert abs(g['Fig7']['required_gSCR']-expected[level]['Fig7']['required_gSCR'])<1e-8
        for mode in ['unit_emf','voltage_anchor']:
            for k,s in g[mode]['Fig17'].items():
                assert abs(s['late_frequency_span_Hz']-expected[level][mode]['Fig17'][k]['late_frequency_span_Hz'])<1e-8
                assert s['envelope_decays']==expected[level][mode]['Fig17'][k]['envelope_decays']
            for k,b in g[mode]['small_signal_common_bracket'].items():
                assert abs(b['growth_rate_per_s']-expected[level][mode]['small_signal_common_bracket'][k]['growth_rate_per_s'])<1e-8
    print(json.dumps(observations,indent=2))
