"""Six-inertia thruster. Run --certificate with Python 3, --local or --replay with NumPy and SciPy."""
from fractions import Fraction as F
import sys, math, json, argparse, tempfile, shutil, subprocess, hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
def read(p):return json.loads((root/p).read_bytes())
cfg=read('protocol.json')
cases=cfg['cases']
p=cfg['table']

def certificate():
    # Ascending powers of s. Expand the tridiagonal matrix of angular dynamic stiffness.
    J=list(map(lambda v:F(str(v)),p['inertia_kg_m2']))
    Z=[[F(k),F(d)] for k,d in zip(p['stiffness_Nm_rad'],p['shaft_damping_Nms_rad'])]
    K=F(str(p['gain_K']))
    def add(*args):
        r=[F(0)]*max(map(len,args))
        for a in args:
            for i,x in enumerate(a):r[i]+=x
        return r
    def mul(*args):
        a=[F(1)]
        for b in args:
            t=[F(0)]*(len(a)+len(b)-1)
            for i,x in enumerate(a):
                for j,y in enumerate(b):t[i+j]+=x*y
            a=t
        return a
    def eval_i(f,x):
        return tuple(sum(z*(-1)**(i//2)*x**i for i,z in enumerate(f)if i%2==k)for k in [0,1])
    det={6:[F(1)]}
    for i in range(5,-1,-1):
        row=add([0,0,J[i]],Z[i-1]if i else [0],Z[i]if i<5 else [0])
        det[i]=mul(row,det[i+1])
        if i<5:det[i]=add(det[i],mul([-1],Z[i],Z[i],det[i+2]))
    # Cofactors (2,1) and (3,1). Cancel the unused rigid double integrator.
    n=mul(Z[0],add(det[2],mul([-1],Z[1],det[3])))
    assert n[:2]==det[0][:2]==[0,0]
    n,d=n[2:],det[0][2:]
    def routh(poly):
        a,b=poly[::-2]+[0],poly[-2::-2]+[0]
        b+=[0]*(len(a)-len(b))
        signs=[]
        for i in range(len(poly)):
            assert a[0]!=0
            signs.append('+'if a[0]>0 else '-')
            if i==len(poly)-1:break
            assert b[0]!=0
            a,b=b,[x-a[0]*y/b[0]for x,y in zip(a[1:],b[1:])]+[0]
        return ''.join(signs)
    assert set(routh(d))=={'+'}
    out=[]
    for x,c in [(258,100),(258,120),(314,220)]:
        r1,i1=eval_i(n,x);r2,i2=eval_i(d,x)
        r=(r1*r2+i1*i2)/(r2*r2+i2*i2);v=(i1*r2-r1*i2)/(r2*r2+i2*i2)
        assert r<0
        u=x*x-x*c*v/r
        den=mul(d,[u,c,1]);num=mul(n,[0,K*u])
        R,I=eval_i(num,x);S,T=eval_i(den,x)
        assert I*S-R*T==0 and R*S+I*T<0
        cross=(R*S+I*T)/(S*S+T*T)
        # Local 3 dB test via 10^3 < 2^10. 9.42 Hz < 60 rad/s, tan(10 deg) > 0.17.
        assert 2*cross**2<1 and u>60**2 and 60*c/(u-60**2)<F(17,100)
        assert 60<x<635 and u<635**2
        def imag_at(f):
            q,w=eval_i(num,f);e,t=eval_i(den,f)
            return w*e-q*t
        if c==100:assert imag_at(x-F(1,100))<0<imag_at(x+F(1,100))
        signs=routh(add(den,num))
        count=sum(a!=b for a,b in zip(signs,signs[1:]))
        assert count==(2 if c==100 else 0)
        out.append(dict(x_rad_s=x,c_rad_s=c,w_squared=str(u),L_real=str(cross),phase_deficit_bound_tan=str(60*c/(u-3600)),
                        routh_first_column=signs,right_half_plane=count,coefficients_ascending_monic=[float(y/den[-1])for y in add(den,num)]))
    return out

def plant(scale=1.,k=None,load_row=5):
    m=np.array(p['inertia_kg_m2'])
    k=np.array(p['stiffness_Nm_rad'] if k is None else k,dtype=float);k[1]*=scale
    U=np.eye(6)[:,:5]-np.eye(6)[:,1:]
    A=np.zeros((11,11));A[:6,:6]=-((U*p['shaft_damping_Nms_rad']) @ U.T)/m[:,None]
    A[:6,6:]=-U*k/m[:,None];A[6:,:6]=U.T
    B=np.zeros((11,2));B[0,0]=1/m[0];B[load_row,1]=-1/m[-1]
    C=np.eye(11)[7]
    return A,B,C
def gain(s,plant):
    A,B,C=plant
    return C @ np.linalg.solve(np.eye(11)*s-A,B[:,0])
def modes(k):
    U=np.eye(6)[:,:5]-np.eye(6)[:,1:]
    a=1/np.sqrt(p['inertia_kg_m2'])
    return (np.sqrt(np.linalg.eigvalsh((U*k) @ U.T*a[:,None]*a[None,:])[1:])/(2*np.pi)).tolist()
def design(pl):
    x=2*np.pi*50;m=2*np.pi*9.42;v=np.tan(np.pi/18)
    h=gain(1j*x,pl);r=-x*h.imag/h.real
    lo=x*x/(10**(-3/20)/abs(18131.7*h.real)-r);hi=v*(x*x-m*m)/(m-r*v)
    return [(x*x+c*r,c)for c in (lo,hi)]
def roots(pl,u,c,derivative=False):
    a,b,h=pl;M=np.zeros((13,13));M[:11,:11]=a;M[11,12]=1;M[12,:11]=h
    M[12,11:]=[-u,-c];M[:11,12]=-18131.7*u*b[:,0]
    if derivative:M=a-18131.7*np.outer(b[:,0],h @ a)
    eig=np.linalg.eigvals(M)
    assert sum(abs(eig)<1e-6)==1
    return eig[abs(eig)>1e-6]
def loop(f,pl,u,c):
    s=1j*f
    return 18131.7*gain(s,pl)*(u*s)/(s*s+c*s+u)
def audit(pl,x,u,c,cert=None):
    from scipy.optimize import brentq
    eig=roots(pl,u,c);dominant=max(eig,key=lambda z:(z.real,z.imag))
    if cert:
        assert np.allclose(np.poly(eig),cert['coefficients_ascending_monic'][::-1],rtol=1e-8)
        assert int(sum(eig.real>0))==cert['right_half_plane']
    f=lambda z:loop(z,pl,u,c)
    # This sweep locates crossings for display. Stability follows from the full polynomial.
    grid=np.unique(np.r_[np.geomspace(1,1e5,1300),np.linspace(180,360,1201)])
    y=np.array([f(w).imag for w in grid])
    crossings=[]
    for i in np.flatnonzero(y[:-1]*y[1:]<0):
        a=brentq(lambda z:f(z).imag,grid[i],grid[i+1])
        if f(a).real<0:crossings.append([a/(2*np.pi),-20*np.log10(abs(f(a)))])
    m=2*np.pi*9.42
    return dict(x=x,omega=math.sqrt(u),omega_c=c,local_margin_dB=-20*np.log10(abs(f(x))),
        phase_deficit_deg=np.rad2deg(np.arctan2(c*m,u-m*m)),negative_real_crossings_Hz_dB=crossings,
        dominant_relative_pole=[dominant.real,abs(dominant.imag)],unstable_roots=int(sum(eig.real>0)))
def independent():
    pl=plant();lo,hi=design(pl);certs=certificate();x=2*np.pi*50
    d={'low':audit(pl,x,*lo),'high':audit(pl,x,*hi)}
    for name,z in zip(('test','repair','rational_control'),certs):
        d[name]=audit(pl,z['x_rad_s'],float(F(z['w_squared'])),z['c_rad_s'],z)
    for name,(u,c) in cfg['design_w_squared_and_c'].items():assert np.allclose([u,c],[d[name]['omega']**2,d[name]['omega_c']],rtol=1e-12)
    k2_scan=[dict(factor=s,result=audit(plant(s),x,*lo))for s in (.7,.85,1,1.15,1.3)]
    ev=roots(pl,0,0,True)
    z=max(ev,key=lambda v:(v.real,v.imag))
    # Unit load step. B issue affects the load path alone.
    from scipy.linalg import expm
    paths=[]
    for row in (4,5):
        a,b,h=plant(load_row=row);J=np.array(p['inertia_kg_m2'])
        M=np.zeros((12,12));M[:11,:11]=a;M[:11,11]=b[:,1]
        paths.append(dict(load_mass=row+1,initial_momentum_rate=float(J @ b[:6,1]),second_elastic_torque_at_20ms=178929*(h @ expm(M*.02)[:11,11])))
    return dict(modes_Hz=modes(p['stiffness_Nm_rad']),GI=d,derivative_dominant=[z.real,z.imag],shaft_2_sensitivity=k2_scan,
                rational_checks=certs,unit_load_torque_check=paths)
def pair(key,replay):
    if not replay:return [read('traces/'+key+str(step)+'.json') for step in (1,2)]
    with tempfile.TemporaryDirectory() as folder:
        dest=Path(folder);manifest=read('release.json');idx=manifest['project_files'].index(key+'.peproj.json')
        for field in ('project_files','receipts'):
            name=manifest[field][idx];assert name==key+('.peproj.json' if field=='project_files' else '.receipt.json')
            manifest[field]=[name];shutil.copyfile(root/name,dest/name)
        fine=key+'.half.peproj.json'
        if (root/fine).is_file():shutil.copyfile(root/fine,dest/fine)
        (dest/'release.json').write_text(json.dumps(manifest))
        helper=root/'replay.cjs';helper=helper if helper.is_file() else root.parents[1]/'closed_loop/replay.cjs'
        shutil.copyfile(helper,dest/'replay.cjs')
        subprocess.run(['node','replay.cjs','--trace-project',key+'.peproj.json','--trace-out',folder],cwd=dest,check=True,stdout=subprocess.DEVNULL)
        return [read(dest/name)for name in ['original.json','half.json']]
def unpack(tr):
    data=np.asarray(tr['rows']);assert np.isfinite(data).all()
    return data[:,0],{key.split('.')[0]:data[:,j+1] for j,key in enumerate(tr['names'])}
def measure(tr,o):
    t,b=unpack(tr)
    if o['identification']:
        # BE samples at every electrical step, separate viscous and elastic torque.
        ks=[];errs=[]
        for i in range(1,6):
            v=b['W'+str(i)]-b['W'+str(i+1)]
            y=np.diff(b['T'+str(i)]-725*v)/np.diff(t)
            k=y @ v[1:]/(v[1:] @ v[1:])
            ks.append(k);errs.append(np.linalg.norm(y-k*v[1:])/np.linalg.norm(y))
        pl=plant(k=ks)
        hi=design(plant())[1]
        return dict(stiffness=ks,relative_residuals=errs,undamped_Hz=modes(ks),high_GM_dB=-20*np.log10(abs(loop(2*np.pi*50,pl,*hi))))
    points=[]
    for ev in ([10,15,20] if o['full']else [o['event']]):
        a=(t>=ev-.1)&(t<ev-1e-6);e=(t>=ev)&(t<ev+.4);r=(t>ev+.12)&(t<ev+.38)
        rms_3ph=np.sqrt(np.mean(sum(b['I'+k][a]**2 for k in 'ABC')/3))
        rel=b['W2']-b['W3']
        points.append(dict(event_s=ev,pre_rpm=b['W1'][a].mean()*30/np.pi,pre_TE_Nm=b['TE'][a].mean(),
            pre_phase_A_rms=rms_3ph,pre_load_Nm=-b['TL'][a].mean(),peak_TE_Nm=np.max(abs(b['TE'][e])),
            peak_request_Nm=np.max(abs(b['REF'][e])),voltage_limit_fraction=float(np.mean(b['VM'][e]<.99999)),
            T2_min_Nm=b['T2'][e].min(),T2_max_Nm=b['T2'][e].max(),shaft2_relative_speed_RMS=np.mean(rel[r]**2)**.5,
            peak_relative_speed=np.max(abs(rel[e]))))
    return points
def analyze(replay=False):
    ref=independent()
    data={key:[measure(tr,o)for tr in pair(key,replay)]for key,o in cases.items()}
    rows=[]
    for j,r in enumerate(cfg['targets']):
        f=(lambda x:x['undamped_Hz'][j*2])if j<2 else lambda x:x['high_GM_dB']
        vals=list(map(f,data['probe']))
        independent_value=ref['modes_Hz'][j*2]if j<2 else ref['GI']['high']['local_margin_dB']
        err=[v-r['source_value'] for v in vals]
        rows.append(dict(**r,location='Accepted manuscript p. 6, Sec. III'if j<2 else 'Fig. 13 and Sec. IV, pp. 7–8',readings=vals,independent=independent_value,
            errors=err,passed=[bool(abs(v)<=r['tolerance_abs'])for v in err]))
    return dict(source_comparisons=rows,reference=ref,measurements=data,scope='Only the two undamped modes and upper GI design margin are source comparisons. Nonlinear drives and alternate crossover tests are independent.')
if __name__=='__main__':
    ap=argparse.ArgumentParser();opt=ap.add_mutually_exclusive_group()
    for name in ('certificate','local','replay'):opt.add_argument('--'+name,action='store_true')
    a=ap.parse_args()
    if a.certificate:result=certificate()
    else:
        import numpy as np
        result=analyze(a.replay) if a.local or a.replay else independent()
    print(json.dumps(result,indent=2,allow_nan=False))
