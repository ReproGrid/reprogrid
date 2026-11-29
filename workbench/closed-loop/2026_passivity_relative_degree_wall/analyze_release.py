"""Replay physical three-phase projects and independently calculate the source Fig. 2.
Run python analyze_release.py with NumPy, SciPy and REBUILDIEEE_EMT_STUDIO set.
Use --continuous for source-parameter calculations without the native runtime.
"""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from numpy.polynomial import Polynomial as Poly
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

here=Path(__file__).resolve().parent
omega=100*np.pi
lf=.012/omega
cf=.044/omega
rf=.001
rg=.01
def pair(z):
    return (z.real,z.imag)
def point(scr):
    imp=rg+1j/scr
    def current(v):
        return complex(1,v-1)/(1.5*v)
    def gap(v):return abs(v-imp*current(v))-1
    v=brentq(gap,.88,1.10)
    ig=current(v)
    phase=-np.angle(v-imp*ig); jf=ig+1j*omega*cf*v
    return np.array([v,0.,0.,0.,*pair(jf),*pair(rf*jf/7.854),phase,0.,*pair(ig*np.exp(1j*phase))])
def limit(z,hi):
    return complex(min(hi,max(-hi,z.real)),min(hi,max(-hi,z.imag)))
def rhs(x,scr,pref=1):
    v=complex(*x[:2]);xv=complex(*x[2:4]);jf=complex(*x[4:6]);xi=complex(*x[6:8]);theta,dw=x[8:10]
    rot=np.exp(1j*theta);ig=complex(*x[10:12]);io=ig*rot.conjugate()
    power=1.5*v*io.conjugate();ev=1-power.imag-v
    ei=limit(.1*ev+.1*xv+1j*omega*cf*v+io,1.5)-jf
    bridge=limit(.3*ei+7.854*xi+v+1j*omega*lf*jf,1.2)
    dv=(jf-io)/cf-1j*omega*(1+dw)*v
    dj=(bridge-v-rf*jf)/lf-1j*omega*(1+dw)*jf
    di=(v*rot-1-rg*ig)*scr*omega-1j*omega*ig
    return np.array([*pair(dv),*pair(ev),*pair(dj),*pair(ei),omega*dw,(pref-power.real-10*dw)/5,*pair(di)])
def jac(f,x,h=1e-6):
    return np.stack([(f(x+dx)-f(x-dx))/(2*h) for dx in h*np.eye(len(x))],axis=1)
def modes(scr,pref=1):
    x=point(scr);a=jac(lambda x:rhs(x,scr,pref),x);return np.linalg.eigvals(a)
def stats(t,v):
    result={}
    for lo,hi in [(1,2),(2,3),(3,5),(5,7),(8,10)]:
        if t[-1]<hi-1e-6: continue
        mask=(t>=lo-1e-9)&(t<hi-1e-9); y=v[mask]; times=t[mask]
        ix=np.flatnonzero((y[:-1]<=0)&(y[1:]>0))
        crossings=times[ix]-y[ix]*(times[ix+1]-times[ix])/(y[ix+1]-y[ix])
        result[f'{lo}-{hi}']={'peak_pu':float(max(y)),'trough_pu':float(min(y)),'rms_pu':float(np.sqrt(np.mean(y*y))),'median_upcrossing_period_s':float(np.median(np.diff(crossings))) if len(crossings)>1 else None}
    return result
def polar(scr,ww):
    eq=point(scr); xd=eq[:10];p0=-np.array([1.,1.-eq[0]])
    def device(x,u):
        v=complex(*x[:2]);line=np.conj(complex(*(-u))/(1.5*v))*np.exp(1j*x[8])
        return rhs(np.r_[x,*pair(line)],scr)[:10]
    def output(x):return np.array([x[8]+np.angle(complex(*x[:2])),np.hypot(*x[:2])])
    a=jac(lambda x:device(x,p0),xd);b=jac(lambda u:device(xd,u),p0);c=jac(output,xd)
    ig=eq[10:12];term=output(xd); lg=1/(scr*omega)
    def grid(i,u):
        v=u[1]*np.exp(1j*u[0]);curr=complex(*i)
        return np.array(pair((v-1-rg*curr)/lg-1j*omega*curr))
    def power(i,u):return np.array(pair(1.5*u[1]*np.exp(1j*u[0])*complex(*i).conjugate()))
    ag=jac(lambda i:grid(i,term),ig); bg=jac(lambda u:grid(ig,u),term);cg=jac(lambda i:power(i,term),ig);dg=jac(lambda u:power(ig,u),term)
    def evalss(a,b,c,w):
        batch=1j*w[:,None,None]*np.eye(len(a))-a
        return c @ np.linalg.solve(batch,np.broadcast_to(b,(len(w),*b.shape)))
    return evalss(a,b,c,ww) @ (evalss(ag,bg,cg,ww)+dg)
def stages(w):
    s=1j*w
    nv=.1*s+.1;ni=.3*s+7.854
    v=nv/(cf*s**2+nv);i=ni/(lf*s**2+(.3+rf)*s+7.854)
    a=1/(1+.002*s);b=a*v;c=b*i;d=c/(1+.0001*s)
    nv=Poly([.1,.1]);ni=Poly([7.854,.3]);p=Poly([0.,1.])
    num=nv*ni+p*(cf*p*ni+(rf+lf*p)*nv)
    den=(1+.002*p)*(cf*p*p+nv)*(lf*p*p+rf*p+ni)
    delta=(den-num).coef; assert abs(delta[0])<1e-15
    des=Poly(delta[1:]);response=num(s)/des(s)
    # Re(N(jw)/D(jw))*|D(jw)|² is a real polynomial in w².
    poly=(num(1j*p)*des(-1j*p)).coef[::2].real
    return [a,b,c,d],response,poly,des.roots()
def linear_data():
    refs=json.loads((here/'references.json').read_text());ww=np.logspace(-3,10,10000)
    four,corrected,poly,poles=stages(ww)
    witnesses=[{'relative_degree':k+1,'minimum_on_scan':float(a.real.min()),'omega_at_min_rad_s':float(ww[a.real.argmin()]),'ordinary_positive_real':k==0} for k,a in enumerate(four)]
    assert (witnesses[0]['minimum_on_scan']>0 and all(a['minimum_on_scan']<0 for a in witnesses[1:]))
    # The domain is t=w²>=0. Test all nonnegative stationary points as well as t=0.
    poly_pr=Poly(poly); crit=[r.real for r in poly_pr.deriv().roots() if abs(r.imag)<1e-6 and r.real>0]
    min_pr=min([float(poly_pr(0)),*[float(poly_pr(t)) for t in crit]])
    spectral={}
    for sc in (2,3,4,6,8,10):
        eig=modes(sc);p=max(eig[eig.imag>1],key=lambda z:z.real)
        spectral[str(sc)]={'equilibrium_residual':float(max(abs(rhs(point(sc),sc)))),'frequency_mode_per_s':list(pair(p)), 'max_real_eigenvalue':float(eig.real.max()), 'voltage':point(sc)[0],'Q':1-point(sc)[0],'phase_rad':point(sc)[8]}
    bound=brentq(lambda sc:modes(sc).real.max(),3,10)
    checks={}
    for sc in (3,10):
        published=refs['Fig2c_signed_log_real_loop'][str(sc)]
        freqs=np.array(list(published),float); responses=polar(sc,freqs).real
        scores={};items={}
        for i in range(2):
            for j in range(2):
                disp=np.sign(responses[:,i,j])*np.log10(1+abs(responses[:,i,j]))
                key=str(i+1)+str(j+1);scores[key]=float(np.sqrt(np.mean((disp-np.array(list(published.values())))**2)))
                items[key]=dict(zip(published,disp.tolist()))
        indexed=refs['Fig2c_indexed_vertices'][str(sc)]
        iw=np.array([z['omega_rad_s'] for z in indexed.values()]); pe=polar(sc,iw)[:,1,1].real; signed=np.sign(pe)*np.log10(1+abs(pe))
        vi=np.array([z['signed_log'] for z in indexed.values()]); diff=signed-vi
        checks[str(sc)]={'indexed_GH22_max_abs_error':float(np.max(abs(diff))),'indexed_GH22_rms_error':float(np.sqrt(np.mean(diff**2))),'rms_difference_four_channels':scores,'signed_log_native_linearization':items,'source':published}
    rr=refs['Fig2a_curve_extrema']
    contours={str(k+1):{'source':rr[str(k+1)],'computed':{'min_real':float(a.real.min()),'max_abs_imag':float(max(abs(a.imag)))}} for k,a in enumerate(four)}
    extrema={'min_real':float(corrected.real.min()),'max_real':float(corrected.real.max()),'max_abs_imag':float(max(abs(corrected.imag)))}
    return {'Fig2a_contour_extrema':contours,'Fig2b_contour_extrema':{'source':refs['Fig2b_curve_extrema'],'computed':extrema},'ordinary':witnesses,'dynamic_operator':{'real_numerator_coefficients_in_omega_squared':poly.tolist(),'min_polynomial_on_nonnegative_axis':min_pr,'nonnegative_stationary_points':crit,'largest_real_pole':float(max(poles.real)),'real_at_DC':float(stages(np.array([0.]))[1].real[0]),'min_real_on_scan':float(corrected.real.min())},'operating_points':spectral,'critical_SCR':bound,'Fig2c_derived_physical_polar_transfer':checks}
def continuous_cases():
    base=linear_data();t=np.linspace(1,10,18001); traces={};obs={}
    for sc in (2,3,10):
        x=point(sc)
        sol=solve_ivp(lambda t,x:rhs(x,sc,1.05), (1,10),x,t_eval=t,method='Radau',rtol=2e-8,atol=2e-10)
        if not sol.success:raise ValueError(sol.message)
        wave=sol.y[9];obs[str(sc)]=stats(t,wave);traces[str(sc)]=(t,wave)
    base['Fig2d_source_ODE']=obs
    return base,traces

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
     const ports=['P','Q','DF','V','ANG','CA','CB','CC','LGA','LGB','LGC'];
     const cols=ports.map(id=>waveform.names.indexOf(id+'.y')+1);if(cols.includes(0))throw Error('Missing channel');
     const rows=waveform.rows.map(r=>[r[0],...cols.map(j=>r[j])].join(','));
     fs.writeFileSync(path.join(process.argv[1],name+'-'+level+'.csv'),['time,'+ports.join(','),...rows].join('\n'));
   }
 }
})().catch(e=>{console.error(e);process.exitCode=1;});
"""
def native(folder):
    rel=json.loads((here/'release.json').read_text());result={}
    for level in ('primary','fine'):
        obs={}
        for relpath in rel['receipts']:
            name=Path(relpath).parent.name;rec=json.loads((here/relpath).read_text())
            a=np.loadtxt(folder/f'{name}-{level}.csv',delimiter=',',skiprows=1);t=a[:,0]; df=a[:,3]
            pre=(t>.75)&(t<1);post=stats(t,df)
            rms=lambda x:float(np.sqrt(np.mean(x*x)))
            initial=rec['equilibrium']; status='8-10' if '8-10' in post else '3-5'
            obs[name]={'source_SCR':rec['scr'],'event_pref':[1,1.05],'event_time_s':1,'prefault_mean_P':float(np.mean(a[pre,1])),'prefault_mean_Q':float(np.mean(a[pre,2])),'prefault_mean_V':float(np.mean(a[pre,4])),'prefault_rms_frequency_pu':rms(df[pre]),'prefault_mean_P_error':float(np.mean(a[pre,1])-initial['P']),'window_statistics':post,'late_to_early_rms_ratio':post[status]['rms_pu']/post['1-2']['rms_pu'],'final_stability_window':status}
        result[level]=obs
    return result
def compare(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:compare(a[k],b[k])
    elif isinstance(a,list):
        for x,y in zip(a,b,strict=True):compare(x,y)
    elif a is None or isinstance(a,str):assert a==b
    else:assert np.isclose(a,b,rtol=1e-6,atol=1e-8),(a,b)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--continuous',action='store_true');args=parser.parse_args()
    recorded=json.loads((here/'comparisons.json').read_text());continuous,_=continuous_cases()
    compare(continuous,recorded['author_parameter_linearization_and_ODE'])
    if not args.continuous:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(['node','-e',emitter,tmp],cwd=here,check=True)
            observed=native(Path(tmp));compare(observed,recorded['three_phase_native'])
    print(json.dumps({'continuous_Figure2':'verified','native_two_step_full_waveform_hashes_and_metrics':'skipped' if args.continuous else 'verified','critical_SCR':continuous['critical_SCR']},indent=2))
