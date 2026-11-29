"""Replay native PHIL measurements and recompute spectral checks.

With NumPy and Node installed, set REBUILDIEEE_EMT_STUDIO to the workbench folder
and run python analyze_release.py from the extracted study.
"""
import json,subprocess,tempfile
from pathlib import Path
import numpy as np

here=Path(__file__).resolve().parent
emitter=r"""
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),{createHash}=require('node:crypto');
const sha=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
(async()=>{
const studio=process.env.REBUILDIEEE_EMT_STUDIO;if(!studio)throw Error('Set REBUILDIEEE_EMT_STUDIO.');
const {ctx}=await require(path.join(path.resolve(studio),'src/topologies/check_phil_ripple.cjs')).load();
const val=vm.runInContext('validateProject',ctx),solve=vm.runInContext('compute',ctx);
const report=JSON.parse(fs.readFileSync('release.json'));
for(const [j,file] of report.project_files.entries()){
  const name=path.dirname(file),rec=JSON.parse(fs.readFileSync(report.receipts[j]));
  for(const [lev,k] of [['primary',1],['fine',2]]){
    const p=JSON.parse(fs.readFileSync(file));p.solver.dt/=k;p.solver.stride*=k;const r=solve(val(p)).time;
    if(sha(r.rows)!==(k===1?rec.trace_sha256:rec.half_trace_sha256))throw Error('Trace mismatch '+file);
    const noms=['S0','S1','X0','X1','X2','X3','IA','IB','IC','VA','VB','VC'],sel=name==='orthogonal'?[...noms.slice(0,6),'M0','M1','M2','M3']:noms;
    const cols=sel.map(n=>r.names.indexOf(n+'.y')+1);
    let out=r.rows.map(row=>[row[0],...cols.map(c=>row[c])].join(','));
    if(name==='orthogonal'){
      const delay=sel.map((n,k)=>r.names.indexOf('D'+k+'.y')+1);
      const sample=(row,c)=>{const z=c.map(i=>row[i]);return [...z.slice(0,8),-z[6]-z[7],z[8],z[9],-z[8]-z[9]];};
      out=r.rows.flatMap((row,i)=>[...(i?[[row[0]-.00005,...sample(row,delay)].join(',')]:[]),[row[0],...sample(row,cols)].join(',')]);
    }
    fs.writeFileSync(path.join(process.argv[1],name+'-'+lev+'.csv'),['time_s,'+noms.join(','),...out].join('\n'));
  }
}
})().catch(e=>{console.error(e);process.exitCode=1;});
"""
def load(folder,name,lev):
    return np.loadtxt(folder/f'{name}-{lev}.csv',delimiter=',',skiprows=1)
def within(value,target,tol):
    return {'measured':float(value),'source':target,'absolute_tolerance':tol,'within':bool(abs(value-target)<=tol)}
def measure_loop(f,ratio):
    phase=np.unwrap(np.angle(ratio),axis=1)
    phase+=2*np.pi*np.rint((phase[0,0]-phase[:,0])/(2*np.pi))[:,None]
    h=np.exp(np.mean(np.log(abs(ratio))+1j*phase,axis=0));dB=20*np.log10(abs(h));deg=np.rad2deg(np.unwrap(np.angle(h)))
    i=np.flatnonzero((dB[:-1]>=0)&(dB[1:]<0))[0]
    s=-dB[i]/(dB[i+1]-dB[i]);cross=np.exp(np.log(f[i])+s*np.log(f[i+1]/f[i]));margin=180+deg[i]+s*(deg[i+1]-deg[i])
    principal=np.prod(ratio,axis=0)**(1/len(ratio));err=np.angle(principal/h,deg=True)
    return h,principal,{'crossover_Hz':float(cross),'phase_margin_deg':float(margin),'principal_median_abs_phase_difference_deg':float(np.median(abs(err))),'principal_max_abs_phase_difference_deg':float(abs(err).max()),'phase_below_crossover_deg':float(deg[i]),'principal_phase_below_crossover_deg':float(np.angle(principal[i],deg=True)),'below_crossover_Hz':float(f[i])}
def spectral(folder,name,level):
    a=load(folder,name,level)
    chips={'pll':2047,'mlbs':2047,'ternary':2042,'orthogonal':8190}[name]
    # First emitted sequence sample follows .1 s; the acquisition ends on the last chip of cycle 5.
    b=a[2001:,:].reshape(5,chips*4,13);freq=np.fft.rfftfreq(chips*4,1/20000)
    clock=float(1/np.median(np.diff(b[0,:,0])))
    response={'period_chips':chips,'measured_period_s':float(b[1,0,0]-b[0,0,0]),'duration_s':float(b[-1,-1,0]-b[0,0,0]+1/20000),'sample_rate_Hz':clock,'full_bin_spacing_Hz':float(freq[1]),'injected_levels':np.unique(b[:,:,1]).tolist(),'period_repeat_max_abs':float(np.max(abs(b[1:,:,1:3]-b[:-1,:,1:3])))}
    assert response['period_repeat_max_abs']==0
    ff=np.fft.rfft(b,axis=1)
    i0=a[:,0];pre=(i0>.07)&(i0<.095)
    def clarke(abc):
        return (2*abc[:,0]-abc[:,1]-abc[:,2])/3+1j*(abc[:,1]-abc[:,2])/np.sqrt(3)
    phase=np.exp(-2j*np.pi*50*i0);current=clarke(a[:,7:10])*phase;v=clarke(a[:,10:13])*phase
    response['pre_native_state']={'V_phase_peak':float(abs(v[pre]).mean()),'i_d_A':float(current[pre].real.mean()),'i_q_A':float(current[pre].imag.mean()),'assumed_current_order_A':5.,'assumed_phase_peak_V':100.}
    special={}
    if name=='pll':
        keep=(freq>2)&(freq<1500)
        f=freq[keep];ratios=-ff[:,keep,3]/ff[:,keep,4]
        h,principal,stats=measure_loop(f,ratios)
        response.update(stats);response['registrations']={'crossover_Hz':within(stats['crossover_Hz'],20,.5),'margin_deg':within(stats['phase_margin_deg'],65,.5),'bin_Hz':within(freq[1],4.9,.1),'duration_s':within(response['duration_s'],2,.1)}
        special.update(f=f,h=h,principal=principal)
    elif name in ['mlbs','ternary']:
        keep=(freq>=5)&(freq<=2000)
        if name=='ternary':
            keep&=(np.arange(len(freq))%2==1)
            u=ff[0,:,1]
            response['forbidden_even_to_excited_odd_SNR_ratio']=float(np.linalg.norm(u[2::2])/np.linalg.norm(u[1::2]))
            response['inverse_repeat_max']=float(abs(b[:,:chips*2,1]+b[:,chips*2:,1]).max())
            response['registrations']={'bin_Hz':within(freq[1],2.4,.1)}
        # Instantaneous current and voltage are transformed with the nominal lab angle,
        # independent of the tested PLL. The sign corresponds to injected terminal current.
        xi=np.fft.rfft(current.imag[2001:].reshape(5,-1),axis=1)[:,keep]
        xv=np.fft.rfft(v.imag[2001:].reshape(5,-1),axis=1)[:,keep]
        z=-xv/xi;f=freq[keep]
        phases=np.unwrap(np.angle(z),axis=1);phases+=2*np.pi*np.rint((phases[0,0]-phases[:,0])/(2*np.pi))[:,None]
        measured=np.exp(np.mean(np.log(abs(z))+1j*phases,axis=0))
        response['q_terminal_impedance']=[{'f_Hz':float(f[j]),'abs_ohm':float(abs(measured[j]))} for j in [np.argmin(abs(f-v)) for v in [25,100,500,1000]]]
        special.update(f=f,z=measured)
    else:
        indices=np.arange(len(freq)); response['registrations']={'duration_s':within(response['duration_s'],8,.25)}
        for channel,parity,top,bottom in [('d',0,3,4),('q',1,5,6)]:
            u=ff[0,:,1 if channel=='d' else 2]
            valid=(indices>0)&(indices%2==parity)
            response[channel+'_forbidden_to_excited_rms_ratio']=float(np.linalg.norm(u[(indices>0)&~valid])/np.linalg.norm(u[valid]))
            keep=valid&(freq>=5)&(freq<=2500)
            f=freq[keep];h,_,s=measure_loop(f,-ff[:,keep,top]/ff[:,keep,bottom]);response[channel+'_current_loop']=s
            special[channel]=(f,h)
        response['comparison_scope']='Current PI coefficients, actuator delay and the two gain sets used before/after loop shaping are not published. These effective return ratios are conditional tests of the original dual injection pattern.'
    return response,special
def evaluate(folder):
    return {lev:{name:spectral(folder,name,lev)[0] for name in ['pll','mlbs','ternary','orthogonal']} for lev in ['primary','fine']}
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['node','-e',emitter,tmp],cwd=here,check=True)
        obs=evaluate(Path(tmp))
    saved=json.loads((here/'comparisons.json').read_text())['replay']
    for lev,data in obs.items():
        for name,x in data.items():
            for key,g in x.get('registrations',{}).items():
                assert g['within']==saved[lev][name]['registrations'][key]['within']
                assert abs(g['measured']-saved[lev][name]['registrations'][key]['measured'])<1e-8
    print(json.dumps(obs,indent=2))
