"""Recalculate GFM pole readouts. Python 3 + NumPy. Use --sources for optional PNG calibration (Pillow).
Use --replay for direct PHIL traces, hash verification and the angle sensitivity experiment.
The solver outputs, analytic equations and source markers are three separate data paths.
"""
import json, subprocess, argparse, hashlib
from pathlib import Path
import numpy as np
from numpy.polynomial import Polynomial as Poly

ROOT=Path(__file__).resolve().parent
def load(f):
    return json.loads((ROOT/f).read_text())
P=load('protocol.json')
G=P['paper']['acceptance']
tau=2*np.pi
# Reread each serialized project without using the reference markers.
NODE=r'''
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert/strict');
const read=f=>JSON.parse(fs.readFileSync(f));
const hash=b=>require('crypto').createHash('sha256').update(b).digest('hex');
(async()=>{
 const {ctx}=await require(path.join(path.resolve(process.env.REBUILDIEEE_EMT_STUDIO),'src/topologies/check_phil_ripple.cjs')).load();
 const open=vm.runInContext('validateProject',ctx),run=vm.runInContext('compute',ctx);
 const data={};
 for(const key of Object.keys(read('protocol.json').projects)){
  let r=read(key+'.receipt.json');assert.equal(hash(fs.readFileSync(r.project)),r.sha256);
  for(const step of [1,2])for(const amp of (key==='GFM_Z_6'?[10,0,5,20]:[10])){
   let p=read(r.project);p.solver.dt/=step;p.solver.stride*=step;
   if(amp!==10){
    let block=p.parts.find(c=>c.id==='DROOP');
    assert(block.code.includes('t==0?0.00001:'));
    block.code=block.code.replace('t==0?0.00001:','t==0?'+(amp*1e-6)+':');
   }
   let tr=run(open(p)).time;
   if(amp===10)assert.equal(hash(JSON.stringify(tr.rows)),step===1?r.trace_sha256:r.half_trace_sha256);
   assert(tr.rows.every(x=>x.every(Number.isFinite)));
   data[key+'_'+step+'_'+amp]={names:tr.names,rows:tr.rows};
  }
 }
 process.stdout.write(JSON.stringify(data));
})().catch(e=>{console.error(e.message);process.exitCode=1;});
'''
def mode(y):
    # Delay-coordinate shift invariance, two conjugate pairs, no fitted parameters from the paper.
    hankel=np.lib.stride_tricks.sliding_window_view(y,82).T
    basis=np.linalg.svd(hankel,full_matrices=False)[0][:,:4]
    shift=np.linalg.lstsq(basis[:-1],basis[1:],rcond=None)[0]
    modes=np.log(np.linalg.eigvals(shift).astype(complex))/(tau*.001)
    return max((z for z in modes if z.imag>0),key=lambda z:z.real)
def continuous(params):
    # Continuous per-unit circuit, in the droop frame. V0=1, Ig0=0. Line sees +j delta.
    # Complex order IF, VC, IG, integrated current error, integrated voltage error.
    pa=P['paper'];f=pa['base_frequency_hz'];x=params['grid_x_pu'];m=params['droop_pu']
    l=pa['filter_l_pu'];c=pa['filter_c_pu'];r=pa['gfm']['filter_r_analytic_pu']
    a=pa['gfm']['current_index_hz']/f;b=params['voltage_index_hz']/f;h=pa['gfm']['droop_lpf_hz']/f
    kp=a*l;ki=a*a*l/4;kv=b*c;iv=b*b*c*pa['gfm']['voltage_ki_multiplier']/4
    def rhs(z):
        i,v,g,zi,zv=z[:10].copy().view(complex)
        pf,d=z[-2:];e=zv-kv*v-i
        ac=np.array([(zi+kp*e-r*i-v)/l-1j*i,(i-g)/c-1j*v,(v+1j*d)/x-(.2+1j)*g,ki*e,-iv*v])
        return np.r_[ac.view(float),h*(g.real-pf),-m*pf]
    roots=np.linalg.eigvals(np.column_stack([rhs(z) for z in np.eye(12)]))
    # Separately eliminate filter and control states using the two sequence impedances.
    s=Poly([0,1])
    def impedances(j):
        series=(r+(s+j)*l+kp)*s+ki
        den=s*s+(s+j)*c*s*series+(kp*s+ki)*(kv*s+iv)
        return den,x*(s+.2+j)*den+s*series
    d1,t1=impedances(1j);d2,t2=impedances(-1j)
    coeff=(s*(1+s/h)*t1*t2+.5j*m*(d1*t2-d2*t1)).coef
    assert np.max(abs(coeff.imag))<1.e-12
    alt=Poly(coeff.real).roots()
    err=tau*f*max(min(abs(z-alt)) for z in roots)
    residual=max(abs(Poly(coeff.real)(z))/Poly(abs(coeff.real))(abs(z)) for z in roots)
    assert err<G['gfm_cross_path_max_rad_s'] and residual<G['polynomial_matrix_normalized_residual']
    lead=max((z for z in roots if z.imag>0),key=lambda z:z.real)*f
    return lead,dict(mode_set_error_rad_s=err,max_normalized_residual=residual)
def markers(folder):
    from PIL import Image
    colors=[(0,114,189),(217,83,25),(237,177,32),(126,47,142),(119,172,48),(77,190,238),(162,20,47)]
    def axis(a):
        v,count=np.unique(a,return_counts=True)
        include=count>=.6*max(count)
        return np.average(v[include],weights=count[include])
    for name in set(x['file'] for x in P['references']):
        file=folder/name
        assert hashlib.sha256(file.read_bytes()).hexdigest()==P['source_hashes'][name]
        pixels=np.asarray(Image.open(file).convert('RGB'))
        assert pixels.shape==(1281,1359,3)
        for r in (z for z in P['references'] if z['file']==name):
            y,x=np.where((pixels[760:882,650:1100]==colors[r['index']]).all(axis=2))
            assert len(x)>40
            a=axis(x+y);b=axis(x-y)
            xx=(a+b)/2+650;yy=(a-b)/2+760
            assert abs(-20+30*(xx-281)/948-r['real_hz'])<1e-9
            assert abs(40-80*(yy-749)/314-r['imag_hz'])<1e-9
def vector(z):
    return [float(z.real),float(z.imag)]
def analyze(data):
    def column(tr,name):
        return np.asarray(tr['rows'])[:,1+tr['names'].index(name+'.y')]
    rows=[];checks={};sensitivity=[]
    for key,pars in P['projects'].items():
        lead,aux=continuous(pars);bench=[]
        for k in [1,2]:
            tr=data[f'{key}_{k}_10']
            assert np.max(abs(np.array(tr['rows'])[:,0]-np.arange(1201)*.0002))<1e-9
            angle=column(tr,'Delta');drive=column(tr,'Drive');assert max(drive)<1 and max(abs(angle))<1
            unbalance=max(max(abs(sum(column(tr,t+p)for p in 'ABC')))for t in ('IF','VC','IG'))
            assert unbalance<1.e-8
            z=mode(angle[200::5]);assert lead.real*z.real>0
            bench.append(dict(step_us=4/k,measured_hz=vector(z),minus_continuous_hz=vector(z-lead),max_abs_abc_sum=unbalance,
                        peak_drive_pu=float(max(drive)),peak_delta_rad=float(max(abs(angle)))))
            if key=='GFM_Z_6':
                for amp in [0,5,10,20]:
                    a=column(data[f'{key}_{k}_{amp}'],'Delta')
                    residual=max(abs(a-angle*(amp/10)))
                    sensitivity.append(dict(step_us=4/k,initial_urad=amp,peak_angle_rad=max(abs(a)),linear_scale_residual_rad=residual,
                                      measured_hz=vector(mode(a[200::5])) if amp else None))
        checks[key]=dict(continuous_hz=vector(lead),crosscheck=aux,grids=bench)
    for r in P['references']:
        test=checks[r['case']]
        ref=np.array([r['real_hz'],r['imag_hz']]);tol=np.array([G['plot_real_hz'],G['plot_imag_hz']])
        trial=np.array([g['measured_hz']for g in test['grids']])
        passed=bool((abs(trial-ref)<tol).all())
        assert passed and (abs(test['continuous_hz']-ref)<tol).all()
        rows.append(dict(panel=r['panel'],case=r['case'],marker_hz=ref.tolist(),circuit_hz=trial.tolist(),
                         errors_hz=(trial-ref).tolist(),strict_bounds_hz=tol.tolist(),both_grids_pass=passed))
    errors=np.abs([r['errors_hz']for r in rows]);paired=np.diff(np.array([r['circuit_hz'] for r in rows]),axis=1)
    return dict(order='[real, imaginary] in Hz. Rows within a pair use 4 and 2 microsecond steps.',
      source_measurements=rows,summary=dict(compared_markers=len(rows),unique_settings=len(checks),
      both_grids_pass=sum(r['both_grids_pass']for r in rows),max_abs_error_hz=errors.max(axis=(0,1)).tolist(),
      max_step_change_hz=np.abs(paired).max(axis=(0,1)).tolist()),internal_checks=checks,
      sensitivity_at_x_0_1=sensitivity)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--sources',type=Path,help='Folder with the three original Case2_GFM PNGs')
    parser.add_argument('--replay',action='store_true')
    parser.add_argument('--out',type=Path)
    arg=parser.parse_args()
    if arg.sources:markers(arg.sources)
    if arg.replay:
        result=analyze(json.loads(subprocess.check_output(['node','-e',NODE],cwd=ROOT)))
        if arg.out:arg.out.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
        else:
            old=load('comparisons.json')
            for a,b in zip(result['source_measurements'],old['source_measurements'],strict=True):
                np.testing.assert_allclose(a['circuit_hz'],b['circuit_hz'],rtol=0,atol=1e-7)
        print(json.dumps(result['summary']))
    else:
        ref=load('comparisons.json')
        for name,q in P['projects'].items():
            z,aux=continuous(q)
            np.testing.assert_allclose(vector(z),ref['internal_checks'][name]['continuous_hz'],rtol=0,atol=1e-8)
        print('Independent 12-mode and characteristic checks completed for 19 settings. Use --replay for waveform analysis.')
