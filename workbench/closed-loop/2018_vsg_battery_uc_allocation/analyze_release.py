"""Recompute the published storage-allocation comparisons with Node and NumPy.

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
     const ports=['LB','UC','VSET','PLL','FGEN','PGRID','PMECH','CA','CB','CC','LFA','LFB','LFC'];
     const cols=ports.map(id=>waveform.names.indexOf(id+'.y')+1);if(cols.includes(0))throw Error('Missing channel');
     const rows=waveform.rows.map(r=>[r[0],...cols.map(j=>r[j])].join(','));
     fs.writeFileSync(path.join(process.argv[1],name+'-'+level+'.csv'),['time,'+ports.join(','),...rows].join('\n'));
   }
 }
})().catch(e=>{console.error(e);process.exitCode=1;});
"""
def load(folder,name,level):
    return np.loadtxt(folder/f'{name}-{level}.csv',delimiter=',',skiprows=1)

cases=['nominal','constant-dc','dc-slow','dc-fast','one-percent','five-percent','eight-percent','ten-percent','fifteen-percent','res-ramp','res-constant-dc']

def get_powers(a):
    t,ib,v=a[:,0],a[:,1],a[:,2]
    # Centered finite differences over 25 ms, with unfiltered endpoint energy in the balance.
    energy=.5*.00376*v*v
    n=int(round(.0125/(t[1]-t[0])))
    uc=np.gradient(energy,t)*-1
    uc[n:-n]=(energy[:-2*n]-energy[2*n:])/(t[2*n:]-t[:-2*n])
    return 250*ib, uc

def observations(a):
    t,ib,v,pll,p=a[:,0],a[:,1],a[:,2],a[:,4],a[:,6]
    pre=(t>=.75)&(t<.98)
    after=(t>=1)&(t<=23.98)
    bat,cap=get_powers(a)
    bat0=float(np.mean(bat[pre]))
    variational=bat-bat0
    phase_rms=np.sqrt(np.mean(a[pre,8:11]**2))
    assert abs(phase_rms-110)<.8 and abs(np.mean(p[pre])-1000)<5
    assert abs(np.mean(pll[pre])-50)<.01 and abs(np.mean(v[pre])-400)<1
    assert np.isclose(t[-1],24)
    win=[(.05,.17),(1.5,2),(15,16)]
    # Energy at the converter-filter port. AC filter copper and battery reactor
    # copper losses are inside this boundary, the AC capacitors lie at its edge.
    currents=a[:,11:14]
    port=np.sum(a[:,8:11]*currents,axis=1)
    stored=.5*.00376*v**2+.5*.0056*ib**2+.5*.001*np.sum(currents**2,axis=1)
    loss=.025*(ib**2+np.sum(currents**2,axis=1))
    mask=(t>=1)&(t<=23)
    integrated=float(np.trapezoid((bat-loss-port)[mask],t[mask]))
    change=float(stored[mask][-1]-stored[mask][0])
    res=integrated-change
    return {'pre_phase_rms_V':float(phase_rms),'pre_frequency_Hz':float(np.mean(pll[pre])),'pre_output_W':float(np.mean(p[pre])),'pre_rail_V':float(np.mean(v[pre])),'frequency_nadir_Hz':float(np.min(pll[after])),'voltage_nadir_V':float(np.min(v[after])),'frequency_nadir_time_from_step_s':float(t[after][np.argmin(pll[after])]-1),'voltage_nadir_time_from_step_s':float(t[after][np.argmin(v[after])]-1),'battery_power_increments_W':[float(np.mean(variational[(t>=1+lo)&(t<1+hi)])) for lo,hi in win],'ultracap_power_increments_W':[float(np.mean(cap[(t>=1+lo)&(t<1+hi)])-cap[pre].mean()) for lo,hi in win],'battery_sigma_W':float(np.std(bat[after])),'ultracap_sigma_W':float(np.std(cap[after])),'battery_max_abs_200ms_change_W':float(np.max(abs(variational[after][400:]-variational[after][:-400]))),'rail_max_V':float(np.max(v[after])),'energy_balance_residual_J':res,'relative_residual_pct_transferred_energy':float(100*abs(res)/np.trapezoid(bat[mask],t[mask]))}

def evaluate(folder):
    results={}
    p=json.loads((here/'nominal/nominal.peproj.json').read_text())
    c=next(x['params'] for x in p['parts'] if x['id']=='UC')
    hc=.5*c['c']*c['v0']**2/1000
    refs=json.loads((here/'references.json').read_text())
    for level in ('primary','fine'):
        obs={n:observations(load(folder,n,level)) for n in cases}
        registered={}
        for key,tol in zip(['frequency_nadir_Hz','voltage_nadir_V','Hc_s'],refs['tolerances']):
            sim=hc if key=='Hc_s' else obs['nominal'][key]
            registered[key]={'source':refs[key],'native':sim,'tolerance_abs':tol,'within':bool(abs(sim-refs[key])<=tol)}
        results[level]={'projects':obs,'registered':registered}
    return results

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['node','-e',emitter,tmp],cwd=here,check=True)
        result=evaluate(Path(tmp))
    recorded=json.loads((here/'comparisons.json').read_text())['replay']
    for level,rows in result.items():
        assert rows['registered']==recorded[level]['registered']
        for name,obs in rows['projects'].items():
            for key,value in obs.items():
                assert np.allclose(value,recorded[level]['projects'][name][key],rtol=0,atol=1e-8)
    print(json.dumps(result,indent=2))
