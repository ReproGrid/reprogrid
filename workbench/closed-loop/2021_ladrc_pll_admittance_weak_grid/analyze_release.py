"""Recompute the published weak-grid PLL stability and dynamic comparisons with Node and NumPy.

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
     const ports=['DC','OMEGA','VQ','ID','IQ','VA','VB','VC','LFA','LFB','LFC','LGA','LGB','LGC'];
     const cols=ports.map(id=>waveform.names.indexOf(id+'.y')+1);if(cols.includes(0))throw Error('Missing channel');
     const rows=waveform.rows.map(r=>[r[0],...cols.map(j=>r[j])].join(','));
     fs.writeFileSync(path.join(process.argv[1],name+'-'+level+'.csv'),['time,'+ports.join(','),...rows].join('\n'));
   }
 }
})().catch(e=>{console.error(e);process.exitCode=1;});
"""

port_emitter=r"""
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),{createHash}=require('node:crypto');
const hash=rows=>createHash('sha256').update(JSON.stringify(rows)).digest('hex');
const frequencies=[10,12,15,18,22,27,33,40,45,48,50,52,56,62,68,75,83,90,95,100,110,125,140,160,180,210,250,300,360,450,550,650,800,1000];
async function run(studio,d,kind,first,last){
 const {ctx}=await require(path.join(path.resolve(studio),'src/topologies/check_phil_ripple.cjs')).load();
 const compute=vm.runInContext('compute',ctx),validate=vm.runInContext('validateProject',ctx),r={};
 const file=path.join(d,kind+'-3',kind+'-3.peproj.json'),template=JSON.parse(fs.readFileSync(file));
 function project(hz,angle,amp,scale){
  const p=JSON.parse(JSON.stringify(template));p.parts.find(i=>i.id==='EVENT').code='out[0]=1;out[1]=1;';
  p.solver.dt/=scale;p.solver.stride*=scale;
  for(const [k,tag] of [...'ABC'].entries()){
   const ph=[0,-120,120][k],c=p.parts.find(v=>v.id==='DIST'+tag);
   if(hz===0){c.kind='dc';c.model='dc@1.0.0';c.params={v:amp*Math.cos((angle+ph)*Math.PI/180)};}
   else c.params={amp,f:Math.abs(hz),phase:90+Math.sign(hz)*(angle+ph)};
  }
  return compute(validate(p)).time;
 }
 for(const [level,scale] of [['primary',1],['fine',2]]){
  const b=project(10,0,0,scale),cols=['VA','VB','VC','LFA','LFB','LFC'].map(v=>b.names.indexOf(v+'.y')+1),base=b.rows;
  if(cols.includes(0))throw Error('Port channels missing');
  r[level]={};
  for(const f of frequencies.filter(x=>first<=x&&x<=last)){
   const g=100-f,probes={};
   for(const [name,hz,angle] of [['upper',f,0],['mirror',g,f===50?90:0]]){
    const y=project(hz,angle,.5,scale),channels=[];const N=10000;
    for(const probe of [f,g]){
     const phasors=[];
     for(const j of [0,3]){
      let re=0,im=0;
      for(let k=y.rows.length-1-N;k<y.rows.length-1;k++){
       const t=y.rows[k][0],aa=y.rows[k][cols[j]]-base[k][cols[j]],bb=y.rows[k][cols[j+1]]-base[k][cols[j+1]],cc=y.rows[k][cols[j+2]]-base[k][cols[j+2]];
       const alpha=(2*aa-bb-cc)/3,beta=(bb-cc)/Math.sqrt(3),angle=2*Math.PI*probe*t;
       re+=alpha*Math.cos(angle)+beta*Math.sin(angle);im+=beta*Math.cos(angle)-alpha*Math.sin(angle);
      }
      phasors.push([re/N,im/N]);
     }
     channels.push(phasors);
    }
    probes[name]={sha256:hash(y.rows),channels};
   }
   r[level][f]=probes;
  }
 }
 return r;
}

run(process.env.REBUILDIEEE_EMT_STUDIO,process.cwd(),process.argv[1],+process.argv[2],+process.argv[3]).then(x=>console.log(JSON.stringify(x))).catch(e=>{console.error(e);process.exitCode=1;});
"""
def load(folder,n,level):return np.loadtxt(folder/f'{n}-{level}.csv',delimiter=',',skiprows=1)

def summarize(a,event):
    t,vdc,omega=a[:,0],a[:,1],a[:,2];vc=a[:,6:9];ic=a[:,9:12]
    v=np.sqrt(2*np.sum(vc**2,axis=1)/3);p=np.sum(vc*ic,axis=1)
    onset=4 if event in ['phase','sag','pcc-sag'] else (.4 if event=='ramp' else .2)
    pre=(t>onset-.045)&(t<onset-.005);tpost=t>=onset
    obs={'pre_pcc_peak_V':float(np.median(v[pre])),'pre_DC_V':float(np.median(vdc[pre])),'pre_converter_W':float(np.median(p[pre])),'pre_id_A':float(np.median(a[pre,4])),'pre_iq_A':float(np.median(a[pre,5]))}
    # Do not interpret continued ideal-source behavior after leaving a useful operating envelope.
    out_of_envelope=np.flatnonzero((t>=onset)&((vdc<.8*1300)|(vdc>1.2*1300)|(np.sqrt(2/3*np.sum(ic**2,axis=1))>2.5*1775.2)))
    end=t[out_of_envelope[0]] if len(out_of_envelope) else float(t[-1])+1e-6
    valid=tpost&(t<end)
    obs['first_outside_measurement_range_s']=float(end-onset) if len(out_of_envelope) else None
    obs['lowest_DC_V_in_analysis']=float(min(vdc[valid])) if np.any(valid) else None
    obs['highest_DC_V_in_analysis']=float(max(vdc[valid])) if np.any(valid) else None
    obs['peak_abs_frequency_offset_rad_s']=float(max(abs(omega[valid]))) if np.any(valid) else None
    if event=='small':
        # Same two free-response observation intervals for every PLL and grid strength.
        vals=[]
        for lo,hi in [(.23,.34),(.57,.68)]:
            k=(t>=lo)&(t<hi);vals.append(float(np.sqrt(np.mean(omega[k]**2))))
        obs['free_frequency_rms_rad_s']=vals;obs['decays']=bool(vals[1]<vals[0])
    if event in ['phase','sag','pcc-sag']:
        post=(t>=onset)&(t<=onset+.16)&valid
        obs['first_160ms_DC_extrema_V_relative_to_pre']=[float(a[post,1].min()-obs['pre_DC_V']),float(a[post,1].max()-obs['pre_DC_V'])]
        outside=np.flatnonzero(tpost&(abs(vdc-1300)>2))
        obs['settling_to_2V_s']=None if not np.any(valid) or len(out_of_envelope) or (len(outside) and outside[-1]>=len(t)-10) else float(t[outside[-1]]-onset) if len(outside) else 0.
    return obs

def evaluate(folder):
    release=json.loads((here/'release.json').read_text());ref=json.loads((here/'references.json').read_text());res={}
    for level in ['primary','fine']:
        obs={}
        for recfile in release['receipts']:
            r=json.loads((here/recfile).read_text());n=Path(recfile).parent.name
            a=load(folder,n,level);o=summarize(a,r['settings'].get('event','small'))
            obs[n]=o
            if n in [kind+'-'+str(x) for kind in ['LADRC','PI'] for x in ref['SCR']]:
                z=r['operating_point']
                assert abs(o['pre_pcc_peak_V']-z['v'])<2 and abs(o['pre_DC_V']-1300)<2 and abs(o['pre_id_A']-z['i'])<8
        gates={}
        for k in ['LADRC','PI']:
            for scr,expected in zip(ref['SCR'],ref['Table_II_expected'][k]):
                n=k+'-'+str(scr);got=obs[n]['decays'];gates[n]={'source_stable':expected,'native_stable':got,'within':expected==got}
        res[level]={'projects':obs,'Table_II':gates}
    return res

def port_matrices(src):
    result={}
    for key,row in sorted(src.items(),key=lambda x:int(x[0])):
        vectors=[]
        for name in ['upper','mirror']:
            z=np.array(row[name]['channels']);m=z[:,:,0]+1j*z[:,:,1];m[1]=m[1].conj();vectors.append(m)
        v=np.array([x[:,0] for x in vectors]).T;i=np.array([x[:,1] for x in vectors]).T
        y=i @ np.linalg.inv(v)
        result[key]={'voltage_condition':float(np.linalg.cond(v)),'admittance_real_S':y.real.tolist(),'admittance_imag_S':y.imag.tolist(),'magnitude_dBS':(20*np.log10(abs(y))).tolist()}
    return result

def compare(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:compare(a[k],b[k])
    elif a is None or isinstance(a,str):assert a==b
    else:assert np.allclose(a,b,rtol=2e-8,atol=1e-8)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--ports',nargs=3,metavar=('PLL','FIRST_HZ','LAST_HZ'),help='Regenerate raw physical port trials in this frequency interval.')
    arg=p.parse_args();saved=json.loads((here/'comparisons.json').read_text())
    if arg.ports:
        k,lo,hi=arg.ports
        assert k in ['PI','LADRC'] and 10<=int(lo)<=int(hi)<=1000
        actual=json.loads(subprocess.check_output(['node','-e',port_emitter,k,lo,hi],cwd=here))
        for lev,rows in actual.items():
            for freq,probes in rows.items():
                for n,x in probes.items():
                    s=saved['port_phasors'][lev][k][freq][n];assert x['sha256']==s['sha256'];compare(x['channels'],s['channels'])
        print(json.dumps({'verified':arg.ports}))
    else:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(['node','-e',emitter,tmp],cwd=here,check=True)
            result=evaluate(Path(tmp))
        compare(result,saved['replay'])
        for lev,g in saved['port_phasors'].items():
            for k,ff in g.items():compare(port_matrices(ff),saved['port_Y'][lev][k])
        print(json.dumps(result,indent=2))
