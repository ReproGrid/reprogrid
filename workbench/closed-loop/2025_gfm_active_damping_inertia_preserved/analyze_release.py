"""Recompute the published power and finite-window inertial comparisons with Node and NumPy.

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
     const ports=['OMEGA','POWER','CA','CB','CC','FA','FB','FC','GA','GB','GC'];
     const cols=ports.map(id=>waveform.names.indexOf(id+'.y')+1);if(cols.includes(0))throw Error('Missing channel');
     const rows=waveform.rows.map(r=>[r[0],...cols.map(j=>r[j])].join(','));
     fs.writeFileSync(path.join(process.argv[1],name+'-'+level+'.csv'),['time,'+ports.join(','),...rows].join('\n'));
   }
 }
})().catch(e=>{console.error(e);process.exitCode=1;});
"""
def load(folder,name,level):
    return np.loadtxt(folder/f'{name}-{level}.csv',delimiter=',',skiprows=1)
def observations(a,mode):
    t,omega,p=a[:,0],a[:,1],a[:,2]
    ca,cb,cc=a[:,3:6].T
    v=abs((2*ca-cb-cc)/3+1j*(cb-cc)/np.sqrt(3))
    pre=(t>=.14)&(t<.2)
    pre_p=float(p[pre].mean())
    pp=1.5*(220*np.sqrt(2/3))**2*(115+.5)/((115+.5)**2+(314*.0043)**2) if mode=='load' else 0.
    out={'pre_voltage_amplitude_V':float(v[pre].mean()),'pre_scheme_power_W':pre_p,'predicted_quiescent_power_W':pp,'quiescent_power_max_error_W':float(np.max(np.abs(p[pre]-pp))),'pre_frequency_offset_rad_s':float(omega[pre].mean())}
    assert out['quiescent_power_max_error_W']<.005*2200
    assert np.max(abs(v[pre]-220*np.sqrt(2/3)))<.005*220*np.sqrt(2/3)
    if mode=='load':
        before=np.interp(.1998,t,omega)
        out['RoCoF_rad_s2']=[float(abs(np.interp(.2+win,t,omega)-before)/win) for win in [.05,.1,.2]]
        hold=(t>=1.55)&(t<=1.75);restore=(t>=2.15)&(t<=2.29)
        out['steady_added_load_W']=float(p[hold].mean()-pre_p)
        out['removed_power_recovery_error_W']=float(p[restore].mean()-pre_p)
        out['steady_frequency_offset_rad_s']=float(omega[hold].mean())
    else:
        post=t>=.2
        out['peak_power_rise_W']=float(p[post].max()-pre_p)
        out['late_power_rise_W']=float(p[(t>=2.5)&(t<3)].mean()-pre_p)
        out['reached_63_percent_after_s']=None
        if mode=='reference':
            crossing=np.flatnonzero(post&(p>=pre_p+250*(1-np.exp(-1))))
            if len(crossing):out['reached_63_percent_after_s']=float(t[crossing[0]]-.2)
    return out
def evaluate(folder):
    ref=json.loads((here/'references.json').read_text())['printed_rad_s2']
    results={}
    for level in ['primary','fine']:
        rows={}
        for event in ['load','reference','grid','load-sensitivity']:
            for kind in ['swing','hp','bp']:
                name=f'{kind}-{event}'
                rows[name]=observations(load(folder,name,level),event.split('-')[0])
        comparison={}
        for form in ['hp','bp']:
            measured=np.array(rows[form+'-load']['RoCoF_rad_s2'])/rows['swing-load']['RoCoF_rad_s2']
            source=np.array(ref[form])/ref['swing']
            comparison[form]={'source_ratio':source.tolist(),'measured_ratio':measured.tolist(),'absolute_tolerance':.06,'within':(np.abs(measured-source)<=.06).tolist()}
        results[level]={'projects':rows,'registrations':comparison}
    return results
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['node','-e',emitter,tmp],cwd=here,check=True)
        result=evaluate(Path(tmp))
    saved=json.loads((here/'comparisons.json').read_text())['replay']
    for level,data in result.items():
        for kind,g in data['registrations'].items():
            assert g['within']==saved[level]['registrations'][kind]['within']
            assert np.allclose(g['measured_ratio'],saved[level]['registrations'][kind]['measured_ratio'],atol=1e-8,rtol=0)
        for name,obs in data['projects'].items():
            for field,v in obs.items():
                if v is not None:assert np.allclose(v,saved[level]['projects'][name][field],atol=1e-8,rtol=0)
    print(json.dumps(result,indent=2))
