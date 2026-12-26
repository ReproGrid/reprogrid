"""Equilibrium analysis from independent PHIL terminal probes and an analytic reference."""
from pathlib import Path
import numpy as np
import math, json, argparse, subprocess, tempfile, shutil
from scipy.optimize import root

ROOT=Path(__file__).resolve().parent
def read(x):return json.loads((ROOT/x).read_bytes())
cfg=read('protocol.json');p=cfg['table_iii'];q=cfg['table_iv'];c=cfg['implementation']
def network(f,scale=1,fs=1):
    # Phasor reduction of the three sequence networks, all impedances referred to the grid base.
    g=scale*complex(*p['grid_z_pu']);t=3*complex(*p['l2_z_pu'])+complex(*p['t2'])
    z0=(1/(3*g)+1/t)**-1
    zf=fs*p['zf_ohm']*p['base_mva']/p['base_voltage_kv']**2
    path=sum(complex(*p[k])for k in ['t1','t2','l1_z_pu','l2_z_pu'])
    if f=='SLG':
        h=np.eye(2)-g/(2*g+z0+3*zf)
    elif f=='DLG':
        h=np.ones((2,2))/(2+g/(z0+3*zf))
    elif f=='LL':
        h=np.eye(2)-g*np.array([[1,-1],[-1,1]])/(2*g+zf)
    return h[:,0]*p['voltage_kv']/p['base_voltage_kv'],h*g+np.eye(2)*path

def task(f,j):
    i=q['faults'].index(f)
    amps=np.array([q['held_positive_a'],q['held_negative_a'][i]])
    angles=[q['held_positive_angle_deg'],q['held_negative_angle_deg']]
    angles[j//2]=q['ip_angle_types_deg'][j%2]
    return amps,angles
def point(xi,f,j,e,z):
    r=np.exp(1j*xi[:2]);amps,angles=task(f,j);amps[j//2]=xi[2]
    i=r*amps*np.exp(1j*np.radians(angles))
    u=(e+z@i)/r
    J=(z*i[None,:]/r[:,None]-np.diag(u)).real
    return u,J
def threshold(f,j,e,z):
    # Continue from zero swept current. The active endpoint is a fold or a constraint.
    ds=np.angle(e);m=j//2
    def test(d,a):return point(np.r_[d,a],f,j,e,z)
    def solve(d,a):
        r=root(lambda t:test(t,a)[0].imag,d,jac=lambda t:test(t,a)[1],tol=1e-11)
        v,L=test(r.x,a)
        return r.x,max(abs(v.imag))<5e-9 and min(v.real)>0 and max(np.diag(L))<0
    for a in np.arange(0,q['limit_max_pu'],q['initial_scan_step_pu']):
        v,ok=solve(ds,a)
        if not ok:break
        ds=v
    else:raise RuntimeError('No bracket')
    lo=a-q['initial_scan_step_pu'];hi=a
    for k in range(22):
        b=(lo+hi)/2
        v,ok=solve(ds,b)
        if ok:ds=v;lo=b
        else:hi=b
    u,J=test(ds,lo)
    label=['fold','d voltage','own slope']
    def margins(u,J):return [np.linalg.det(J),u.real[m],-J[m,m]]
    which=int(np.argmin(margins(u,J)))
    def fun(x):
        u,J=point(x,f,j,e,z)
        return np.r_[u.imag,margins(u,J)[which]]
    crit=root(fun,np.r_[ds,lo],tol=1e-12)
    u,J=point(crit.x,f,j,e,z)
    assert max(abs(fun(crit.x)))<1e-8 and abs(crit.x[2]-lo)<1.e-6
    assert min(u.real)>-1e-8 and max(np.diag(J))<1e-8
    return dict(boundary_pu=crit.x[2],active=label[which],angles_rad=crit.x[:2].tolist(),d_pu=u.real.tolist(),
        q_abs_max=max(abs(u.imag)),dq_dangle=J.tolist(),inside=lo)
def resolve(f,e,z):return [threshold(f,j,e,z)for j in range(4)]
def arr(x):return np.stack((x.real,x.imag),axis=-1).tolist()
def phasors(tr):
    d=np.array(tr['rows'])
    assert np.isfinite(d).all()
    names=tr['names']
    n=round(c['window_s']/(d[1,0]-d[0,0]))
    d=d[-n:]
    t=d[:,0]
    def pair(k):
        abc=d[:,[1+names.index(k+ph+'.y') for ph in 'ABC']]
        an=np.exp(2j*np.pi/3)
        v=2*np.mean(abc*np.exp(-2j*np.pi*p['frequency_hz']*t[:,None]),axis=0)
        b=np.array([1,an,an*an])
        return np.array([b@v,b.conj()@v])/3
    I=pair('CH');V=pair('VP')
    return I,V,dict(I=arr(I),V=arr(V),current_abs=abs(I).tolist(),voltage_abs=abs(V).tolist(),
              peak_offset_rad_s=np.max(abs(d[:,-3:-1]),axis=0).tolist(),peak_voltage_command_pu=max(d[:,-1]))
def identify(f,data):
    X=[];Y=[];results={}
    for key,v in cfg['cases'].items():
        if v['fault']!=f:continue
        I,V,s=data[key];results[key]=s
        if v['fit']:
            X.append([1,*I]);Y.append(V)
        else:check=I,V
    mat=np.linalg.solve(X,Y).T
    e,z=mat[:,0],mat[:,1:];ref_e,ref_z=network(f)
    xx=resolve(f,e,z)
    return dict(limits=xx,probes=results,condition=np.linalg.cond(X),e=arr(e),z=arr(z),
        holdout_error_pu=max(abs(check[1]-e-z@check[0])),z_error_pu=np.max(abs(z-ref_z)),e_error_pu=max(abs(e-ref_e)))
def get_pair(name,replay):
    r=read(name+'.receipt.json')
    assert r['project']==name+'.peproj.json' and r['half_project']==name+'.half.peproj.json'
    if replay:
        with tempfile.TemporaryDirectory()as folder:
            target=Path(folder)
            for item in ['replay.cjs',r['project'],r['half_project'],name+'.receipt.json']:
                shutil.copyfile(ROOT/item,target/item)
            plan={'doi':cfg['doi'],'project_files':[r['project']],'receipts':[name+'.receipt.json']}
            (target/'release.json').write_text(json.dumps(plan))
            subprocess.run(['node','replay.cjs','--trace-project',r['project'],'--trace-out',folder],cwd=folder,check=True,stdout=subprocess.DEVNULL)
            return [phasors(read(target/(file+'.json'))) for file in ('original','half')]
    return [phasors(read('traces/'+name+'_'+str(k)+'.json'))for k in (1,2)]

def independent():
    result={}
    for i,f in enumerate(q['faults']):
        ref=resolve(f,*network(f))
        sensitivity={str(s):threshold(f,0,*network(f,s))['boundary_pu'] for s in [.8,1.,1.2]}
        inv=[]
        for j,r in enumerate(ref):
            # Infer the grid impedance change required by each rounded value separately.
            x=q['theoretical_current_limits_pu'][i][j]
            def fun(z):
                v,J=point(np.r_[z[:2],x],f,j,*network(f,z[2]))
                return np.r_[v.imag,np.linalg.det(J) if j%2==0 else v.real[j//2]]
            sol=root(fun,[*r['angles_rad'],1],tol=1e-11)
            assert max(abs(fun(sol.x)))<1e-8
            inv.append(sol.x[2])
        result[f]=dict(reference=ref,grid_sensitivity_positive_type1_pu=sensitivity,
            diagnostic_grid_impedance_multiplier_for_each_source_value=inv)
    return result
def analyze(replay):
    ref=independent()
    pairs={key:get_pair(key,replay) for key in cfg['cases']}
    rows=[];maps={}
    for i,f in enumerate(q['faults']):
        maps[f]=[identify(f,{k:pair[t] for k,pair in pairs.items() if cfg['cases'][k]['fault']==f}) for t in [0,1]]
        for j,y in enumerate(q['theoretical_current_limits_pu'][i]):
            archive=cfg['thresholds'][i*4+j]
            assert archive['source_value']==y and archive['tolerance_abs']==.01
            vals=[m['limits'][j]['boundary_pu']for m in maps[f]]
            refval=ref[f]['reference'][j]
            assert all(m['limits'][j]['active']==refval['active'] for m in maps[f])
            rows.append(dict(row=archive['row_id'],fault=f,swept='positive' if j<2 else 'negative',angles_deg=task(f,j)[1],
                 held_pu=task(f,j)[0][1-j//2],table_IV_equilibrium_pu=y,archived_absolute_limit=archive['tolerance_abs'],calculated_pu=vals,
                 active=refval['active'],signed_errors_pu=[x-y for x in vals],step_change_pu=abs(vals[1]-vals[0]),
                 both_pass=bool(max(abs(x-y) for x in vals)<=archive['tolerance_abs'])))
    metrics=dict(max_absolute_error_per_grid=[max(abs(row['signed_errors_pu'][k])for row in rows)for k in (0,1)],
             max_step_change=max(r['step_change_pu']for r in rows),
             max_holdout_voltage_error=max(y['holdout_error_pu'] for group in maps.values() for y in group),
             max_affine_condition=max(y['condition']for group in maps.values()for y in group),
             max_boundary_error_vs_independent=max(abs(y['limits'][j]['boundary_pu']-ref[f]['reference'][j]['boundary_pu'])for f,group in maps.items()for y in group for j in range(4)),
             max_last_window_offset_rad_s=max(max(d['peak_offset_rad_s']) for group in maps.values() for y in group for d in y['probes'].values()),
             matching_rows_both_grids=sum(r['both_pass'] for r in rows))
    return dict(description='Only the equilibrium analysis column of Table IV. Measured voltage and current phasors identify a linear port before solving the PLL equilibrium. No direct measurement of dynamic stability at the thresholds. Arrays use [20 us, 10 us]. Each complex scalar uses [real, imaginary].',
                summary=metrics,comparisons=rows,terminal_maps=maps,independent=ref)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    g=a.add_mutually_exclusive_group()
    g.add_argument('--local',action='store_true',help='Use development traces')
    g.add_argument('--replay',action='store_true',help='Reopen the packaged circuits with PHIL and measure both grids')
    args=a.parse_args()
    print(json.dumps(analyze(args.replay) if args.replay or args.local else independent(),indent=2,allow_nan=False))
