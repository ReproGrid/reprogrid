"""Read the circuit waveforms, with an independent state matrix and polynomial check."""
import math, json, subprocess, argparse, tempfile, shutil
from pathlib import Path
import numpy as np
from scipy.optimize import brentq,linear_sum_assignment,minimize_scalar
from numpy.polynomial import Polynomial as Poly

root=Path(__file__).resolve().parent
def read(f):return json.loads((root/f).read_bytes())
cfg=read('protocol.json')
p=cfg['model'];cases=cfg['cases']
w=2*math.pi*p['f_hz'];wc=2*math.pi*p['measurement_cutoff_hz']
B=-np.diff(np.eye(4),axis=0).T
xb=np.array(p['distances_km'])*p['x_ohm_per_km']/(p['vbase_peak']**2/p['sbase_phase'])
def state(opt):
    # Build from branch voltages, not a Kron-reduced network. All states are SI-time perturbations.
    D=B; x=xb; rho=np.array(opt['rho'])
    m=opt['m_pu'];n=m/opt['k']
    if opt['load_scale']:
        D=np.c_[B,np.eye(4)]
        zr,zx=np.array(p['loads_r_x_ohm']).T
        x=np.r_[x,zx*np.array(opt['load_scale'])/(p['vbase_peak']**2/p['sbase_phase'])]
        rho=np.r_[rho,zr/zx]
    A=np.zeros((12+2*len(x),)*2)
    th,om,vo,di,qi=np.split(np.arange(len(A)),[4,8,12,12+len(x)])
    A[th,om]=1.
    A[om,om]=-wc;A[vo,vo]=-wc
    A[np.ix_(om,di)]=-m*w*wc*D
    A[np.ix_(vo,qi)]=n*wc*D
    A[np.ix_(di,vo)]=A[np.ix_(qi,th)]=(w*D/x).T
    A[di,di]=A[qi,qi]=-w*rho
    A[di,qi]=w;A[qi,di]=-w
    return A
def scalar(mu,k=.3,r=1.3):
    # z = s / omega0. Linear LP filters retain omega0 / omega_c.
    z=Poly([0.,1.]);g=1+w/wc*z
    return w*(k*z*g*g*((r+z)**2+1)+mu*g*(k+z)+mu**2).roots()
def rate(mu,k=.3,r=1.3):
    return max(scalar(mu,k,r).real)
def limit(r=1.3,k=.3):
    return brentq(lambda mu:rate(mu,k,r),.05,9,xtol=1e-13)
def modes(opt):
    return np.linalg.eigh((B/xb)@B.T*opt['m_pu'])
def reference():
    crit=limit()
    q=minimize_scalar(lambda r:limit(r),bounds=(.4,2.5),method='bounded',options={'xatol':1e-9})
    results={};diagnostics={}
    for name,opt in cases.items():
        vals=np.linalg.eigvals(state(opt))
        relevant=[v for v in vals if abs(v)>1e-8]
        out=dict(max_nonzero_real_per_s=float(max(z.real for z in relevant)))
        if not opt['load_scale'] and len(set(opt['rho']))==1:
            mu=modes(opt)[0][1:]
            roots=np.concatenate([scalar(y,opt['k'],opt['rho'][0]) for y in mu]+[np.array([0.,-wc,-wc])])
            cost=abs(roots[:,None]-vals[None,:])
            worst=cost[linear_sum_assignment(cost)].max()
            assert worst<1e-7
            out.update(mu=mu.tolist(),branch_vs_polynomial_error_per_s=worst)
        results[name]=out
    # Independent repeat of the impedance-range experiment, using our own seed.
    rng=np.random.default_rng(3121629)
    pts=[]
    for load in rng.uniform(.5,2,(100,4)):
        z=np.linalg.eigvals(state(dict(cases['nominal'],load_scale=load.tolist())))
        pts.append(max(v.real for v in z if v.imag>10 and v.imag<100))
    diagnostics.update(samples=100,seed=3121629,impedance_scale=[.5,2],rightmost_oscillatory_real_range_10_100_rad_s=[min(pts),max(pts)])
    return dict(critical_mu=crit,reported=.826,absolute_error=abs(crit-.826),criterion=.001,conditional_minimum_at_k_03=dict(rho=q.x,critical_mu=q.fun),
        external_label_values=cfg['measured_targets']['fig2_modes_mu_approx'],cases=results,load_diagnostic=diagnostics)
def pair(key,replay):
    if not replay:return [read('traces/'+key+'_'+str(step)+'.json') for step in (1,2)]
    with tempfile.TemporaryDirectory() as folder:
        dest=Path(folder);manifest=read('release.json');idx=manifest['project_files'].index(key+'.peproj.json')
        for field in ('project_files','receipts'):
            name=manifest[field][idx];assert name==key+('.peproj.json' if field=='project_files' else '.receipt.json')
            manifest[field]=[name];shutil.copyfile(root/name,dest/name)
        (dest/'release.json').write_text(json.dumps(manifest));shutil.copyfile(root/'replay.cjs',dest/'replay.cjs')
        subprocess.run(['node','replay.cjs','--trace-project',key+'.peproj.json','--trace-out',folder],cwd=dest,check=True,stdout=subprocess.DEVNULL)
        return [read(dest/name)for name in ['original.json','half.json']]
def array(tr):
    assert tr['names']==[k+str(j)+'.y' for j in range(1,5)for k in ('Angle','Speed','Volt','Id','Iq')]
    a=np.asarray(tr['rows']);assert np.isfinite(a).all() and len(a)==2001
    return a[:,0],a[:,1:].reshape(-1,4,5)
def identify(z,dt,rho):
    # The current leaving a prefix of nodes equals the one branch current at its boundary.
    # Integrate both dq voltage balances across paired time intervals using Simpson weights.
    y=(z[2:]-z[:-2])/(2*dt*w)
    a=(z[2:]+4*z[1:-1]+z[:-2])/6
    b=[];errors=[]
    for j,r in enumerate(rho):
        diff=y[:,:j+1,:].sum(1);u=a[:,:j+1,:].sum(1)
        i=np.r_[diff[:,3]+r*u[:,3]-u[:,4],diff[:,4]+u[:,3]+r*u[:,4]]
        v=np.r_[a[:,j,2]-a[:,j+1,2],a[:,j,0]-a[:,j+1,0]]
        coeff=v@i/(v@v)
        b.append(coeff);errors.append(np.linalg.norm(i-coeff*v)/np.linalg.norm(i))
    return np.array(b),errors
def measure(tr,opt):
    t,z=array(tr);dt=t[1]-t[0]
    assert np.max(abs(t-np.arange(len(t))*dt))<1e-12
    out=dict(max_voltage_pu=float(abs(z[:,:,2]).max()),max_angle_rad=float(abs(z[:,:,0]).max()),
        peak_current_pu=float(np.hypot(z[:,:,3],z[:,:,4]).max()),peak_speed_rad_s=float(abs(z[:,:,1]).max()))
    if opt['load_scale']:
        return out
    b,err=identify(z[60:],dt,opt['rho'])
    mu,U=np.linalg.eigh((B*b)@B.T*opt['m_pu'])
    out.update(fitted_inverse_X_pu=b.tolist(),mu=mu[1:].tolist(),branch_balance_relative_error=err)
    if len(set(opt['rho']))!=1:return out
    modes_fit=[]
    for j in [1,2,3]:
        sig=U[:,j]@z
        X=sig/np.std(sig,axis=0)
        shift=np.linalg.lstsq(X[3:-1],X[4:],rcond=1e-11)[0]
        rates=np.log(np.linalg.eigvals(shift).astype(complex))/dt
        slow=max(rates,key=lambda x:x.real)
        modes_fit.append(dict(real_per_s=slow.real,imag_rad_s=abs(slow.imag),
            fit_residual=np.linalg.norm(X[3:-1]@shift-X[4:])/np.linalg.norm(X[4:])))
    out['dominant']=modes_fit
    return out
def analyze(replay=False):
    ref=reference()
    curves={name:[measure(z,opt) for z in pair(name,replay)] for name,opt in cases.items()}
    readings=cfg['archived'];targets=[row['source_value']for row in readings]
    assert targets==[.826,.01,.34,.67] and [row['tolerance_abs']for row in readings]==[.001,.008,.008,.008]
    def bracket(lo,hi):
        x=[]
        for step in (0,1):
            a=curves[lo][step];b=curves[hi][step]
            y0=a['dominant'][2]['real_per_s'];y1=b['dominant'][2]['real_per_s']
            assert y0<0<y1
            x.append(dict(lower=a['mu'][2],upper=b['mu'][2],growth_per_s=[y0,y1],zero=a['mu'][2]-y0/(y1-y0)*(b['mu'][2]-a['mu'][2])))
        return x
    main=bracket('lower_edge','upper_edge');fast=bracket('lower_clock','upper_clock')
    rows=[]
    for i,r in enumerate(readings):
        measures=[q['zero'] for q in main] if not i else [q['mu'][i-1]for q in curves['nominal']]
        direct=ref['critical_mu'] if not i else ref['cases']['nominal']['mu'][i-1]
        errors=[v-targets[i] for v in measures]
        rows.append(dict(row_id=r['row_id'],source='Fig. 3, p. 5' if not i else 'Fig. 2, p. 4',
                 cases=['lower_edge','upper_edge'] if not i else ['nominal'],reported=targets[i],independent=direct,estimated=measures,
                 tolerance_abs=r['tolerance_abs'],errors=errors,passed=[bool(abs(x)<r['tolerance_abs']) for x in errors]))
    return dict(reference=ref,measurements=curves,critical_bracket=main,faster_clock=fast,source_comparisons=rows,
        counts='Four unique numerical comparisons. The control-clock repeat, sensitivity tests, network fit and numerical root checks do not add source comparisons.')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    g=ap.add_mutually_exclusive_group();g.add_argument('--local',action='store_true');g.add_argument('--replay',action='store_true')
    args=ap.parse_args()
    print(json.dumps(analyze(args.replay) if args.local or args.replay else reference(),indent=2,allow_nan=False))
