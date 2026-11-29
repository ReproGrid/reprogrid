"""Recompute the published three-inverter load and feeder-switch comparisons with Node and NumPy.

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
     const ports=[1,2,3].flatMap(k=>['F','P','Q','V','PCC'].map(n=>n+k));
     const cols=ports.map(id=>waveform.names.indexOf(id+'.y')+1);if(cols.includes(0))throw Error('Missing channel');
     const rows=waveform.rows.map(r=>[r[0],...cols.map(j=>r[j])].join(','));
     fs.writeFileSync(path.join(process.argv[1],name+'-'+level+'.csv'),['time,'+ports.join(','),...rows].join('\n'));
   }
 }
})().catch(e=>{console.error(e);process.exitCode=1;});
"""
def load(folder,name,level):
    return np.loadtxt(folder/f'{name}-{level}.csv',delimiter=',',skiprows=1)
def measure(a,receipt):
    t=a[:,0];grid=a[:,1:].reshape(len(a),3,5)
    freq,p,q,vc,vp=grid.transpose(2,0,1)
    pre=(t>=.85)&(t<=.97);before=freq[pre].mean(axis=0)
    feeder=receipt.get('event')=='feeder split/reconnection'
    t2=3 if feeder or receipt['control']=='simple' else 2
    stages=[[.85,.97],[t2-.15,t2-.03],[t[-1]-.15,t[-1]-.03]]
    out={'pre_capacitor_V':np.mean(vc[pre],axis=0).tolist(),'pre_PCC_V':np.mean(vp[pre],axis=0).tolist(),'pre_frequency_offset_Hz':before.tolist(),'pre_pcc_difference_from_Table_I_V':(np.mean(vp[pre],axis=0)-322.79).tolist(),'stages_s':stages}
    averaged=[]
    for lo,hi in stages:
        select=(t>=lo)&(t<=hi)
        averaged.append({'physical_average_power_by_DG_W':(p[select].mean(axis=0)*1.5/receipt['dq_power_multiplier']).tolist(),'physical_average_Q_by_DG_var':(q[select].mean(axis=0)*1.5/receipt['dq_power_multiplier']).tolist(),'frequency_offset_by_DG_Hz':freq[select].mean(axis=0).tolist(),'frequency_std_by_DG_Hz':freq[select].std(axis=0).tolist(),'PCC_voltage_amplitude_V':vp[select].mean(axis=0).tolist()})
    out['stages']=averaged
    out['settled_site_mean_frequency_drops_Hz']=[float(-np.mean(np.array(r['frequency_offset_by_DG_Hz'])-before)) for r in averaged[1:]]
    out['max_frequency_offset_at_4s_Hz']=float(np.max(abs(freq[np.argmin(abs(t-4))])))
    out['post_event_max_abs_frequency_excursion_Hz']=float(np.max(abs(freq[t>1])))
    return out
def evaluate(folder):
    report=json.loads((here/'release.json').read_text())
    out={}
    for level in ['primary','fine']:
        cases={}
        for receipt in report['receipts']:
            name=Path(receipt).parent.name
            r=json.loads((here/receipt).read_text())
            cases[name]=measure(load(folder,name,level),r)
        a,b=[load(folder,n,level) for n in ['generalized','secondary']]
        diff=np.abs(a[:,1:]-b[:,1:]).reshape(len(a),3,5).max(axis=(0,1))
        drops=np.array(cases['droop']['settled_site_mean_frequency_drops_Hz'])
        gates={'Fig7_droop_Hz':{'value':drops.tolist(),'source':[.14,.24],'tolerance_abs':.015,'within':(abs(drops-[.14,.24])<=.015).tolist()},'Fig11_restoration_Hz':{'value':cases['simple']['max_frequency_offset_at_4s_Hz'],'source':0,'tolerance_abs':.01,'within':cases['simple']['max_frequency_offset_at_4s_Hz']<=.01}}
        out[level]={'cases':cases,'registrations':gates,'equivalence':{'max_frequency_difference_Hz':float(diff[0]),'max_physical_active_power_difference_W':float(diff[1]*1.5),'max_cap_voltage_difference_V':float(diff[3]),'conditions':'Equal gains, instantaneous feedback at each local site, Fig. 13 unequal loads tested with independently discretized secondary PI and generalized washout states.'}}
    return out
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['node','-e',emitter,tmp],cwd=here,check=True)
        data=evaluate(Path(tmp))
    saved=json.loads((here/'comparisons.json').read_text())['replay']
    for level,v in data.items():
        for case,c in v['cases'].items():
            assert np.allclose(c['settled_site_mean_frequency_drops_Hz'],saved[level]['cases'][case]['settled_site_mean_frequency_drops_Hz'],atol=1e-8,rtol=0)
        assert v['registrations']['Fig11_restoration_Hz']['within']==saved[level]['registrations']['Fig11_restoration_Hz']['within']
    print(json.dumps(data,indent=2))
