"""Use Python 3 with NumPy and SciPy. --replay runs the serialized projects using PHIL."""
from pathlib import Path
import argparse,json,math,shutil,subprocess,tempfile,sys
import numpy as np
from scipy.optimize import brentq
root=Path(__file__).resolve().parent
def read(p):return json.loads((root/p).read_bytes())
cfg=read('protocol.json')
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
    a=np.array(tr['rows']);assert np.isfinite(a).all()
    return a[:,0],{s.split('.')[0]:a[:,i+1]for i,s in enumerate(tr['names'])}
from fractions import Fraction as Q
from scipy.signal import find_peaks,residue

# Coefficients in ascending powers of s. All labels L2, Lt and L2e in Eq. (12) coincide here.
def eq12(l1=Q(12,10000),r=Q(8)):
    le=lt=Q(12,10000);c=Q(6,10**6);h=Q(15,10**5);b=Q(2,100);a=4
    n=[r*b*a+r+a,b*a*lt+r*b*le+r*a*c+le+lt,b*le*lt+a*c*lt+r*c*le,c*le*lt]
    d=[n[0],r*b*le+r*a*c+b*a*lt+l1+lt,r*c*le+a*c*lt+le*b*lt+h*(l1+lt),c*l1*lt,h*c*l1*lt]
    return n,d

def routh(L,r=Q(8)):
    _,d=eq12(L,r)
    b=(d[3]*d[2]-d[4]*d[1])/d[3];c=d[1]-d[3]*d[0]/b
    first=[d[4],d[3],b,c,d[0]]
    signs=[int(x>0)-int(x<0) for x in first]
    return dict(first_column=[str(x) for x in first],rhp=sum(m*n<0 for m,n in zip(signs,signs[1:])),c=c)

def witness(r):
    # Exact exponential tail bound for normalized time t/100 us. Fifth state holds unit input.
    n,d=eq12(r=r);num=[x*10000**i for i,x in enumerate(n)];den=[x*10000**i for i,x in enumerate(d)]
    theta=Q(487,100);c=[v/den[4]for v in num]
    B=[-d/den[4]for d in den[:4]]
    # Fifth state has coefficient one in companion row four.
    M=theta*(1+sum(map(abs,B)))
    v=[Q(0)]*4+[Q(1)];y=Q(0);bound=Q(1)
    for k in range(1,800):
        v=[theta*u/k for u in [v[1],v[2],v[3],sum(p*q for p,q in zip(B,v))+v[4],Q(0)]]
        y+=sum(p*q for p,q in zip(c,v))
        bound*=M/k
        if k>M and sum(map(abs,c))*bound*M/(k+1)/(1-M/(k+2))<Q(1,10**11):
            lo=Q(math.floor(y*10**9)-1,10**9);hi=Q(math.ceil(y*10**9)+1,10**9)
            assert lo<y-Q(1,10**11)<y+Q(1,10**11)<hi
            return dict(time_us=487,amplitude_interval=[float(lo),float(hi)],terms=k,norm_upper=str(M),remainder_below='1e-11')
    raise ArithmeticError('Taylor order too small')

def pole(L,R=0):
    # Build a physical state model without using Eq. (12).
    g=0.0012;C=6e-6
    A=np.array([[-R/L,-1/L,0],[1/C,0,-1/C],[0,1/g,-R/g]])
    F=np.eye(3)*4+g*A;G=.02*np.eye(3)+C*A
    K=8*(np.eye(3)+F@G)[2]+.02*F[1]+np.array([4,0,0])
    J=np.zeros((4,4));J[:3,:3]=A;J[0,-1]=1/L;J[3,:]=np.r_[-K,-1]/.00015
    return np.linalg.eigvals(J)

def curve(num,den,t):
    a,p,k=residue([float(x)for x in num[::-1]],[float(x)for x in den[::-1]]+[0])
    return np.real(np.sum(a[:,None]*np.exp(p[:,None]*np.atleast_1d(t)),axis=0))

def settling(t,y):
    j=np.flatnonzero(abs(y-1)>.02)[-1]
    return float(t[j+1]*1000) if j+1<len(t) else None

def theory():
    L=Q(12,10000);high=Q(16,10000)
    cases=[]
    for v in [L,high]:
        check=routh(v);check.pop('c')
        s=np.roots(np.array(eq12(v)[1][::-1],float))
        diff=np.max(np.abs(np.sort_complex(pole(float(v)))-np.sort_complex(s)))
        assert diff<1e-6 and check['rhp']==sum(s.real>0)
        cases.append(dict(L1_mH=float(1000*v),routh=check,rightmost_per_s=max(s.real),with_point_one_ohm=max(pole(float(v),.1).real),max_pole_error=diff))
    assert cases[0]['routh']['rhp']==0 and cases[1]['routh']['rhp']==2
    cert=witness(Q(8));assert cert['amplitude_interval'][0]>1.3
    cutoff=brentq(lambda l:max(pole(l).real),.0012,.0016)
    small_R=brentq(lambda r:max(pole(.0016,r).real),0,.1)
    crit=brentq(lambda r:float(routh(L,Q(r))['c']),7,12)
    t=np.arange(0,.008,.25e-6);l=.0012;h=.00015;c=6e-6
    y3=curve([4,l],[4,l,h*l],t)
    y2=curve([1.08,4*c+.02*l,l*c],[1.08,h+4*c+.02*l,l*c,h*l*c],t)
    y1=curve(*eq12(),t)
    sweep=lambda r:float(np.max(curve(*eq12(r=Q(r)),t)))-1.3
    lower=brentq(sweep,2,8)
    return dict(inner_2percent_ms=settling(t,y3),inner_peak_pct=100*(max(y3)-1),middle_2percent_ms=settling(t,y2),
       nominal_frequency_Hz=math.sqrt(2/(l*c))/(2*math.pi),unit_step_certificate=cert,outer_max_pct=100*(max(y1)-1),outer_30pct_gain_sampled=lower,
       eq12_routh=cases,L1_crossing_mH=cutoff*1000,common_R_crossing_ohm=small_R,r1_crossing=crit)

def calculate(k,t,x):
    case=cfg['cases'][k];n=case['loop']
    if n=='abc':
        a={}
        for tag,t0 in [('high',.055),('low',.115)]:
            sel=(t>=t0-1e-7)&(t<t0+.02-1e-7)
            z=x['AG'][sel]
            amp=2*abs(np.mean(z*np.exp(2j*math.pi*50*t[sel])))
            a[tag]=dict(phase_A_fundamental_peak=amp,id_mean=float(np.mean(x['D'][sel])),iq_mean=float(np.mean(x['Q'][sel])),id_ripple_pp=float(np.ptp(x['D'][sel])),limiter_fraction=float(np.mean(x['LIMIT'][sel]<.999999)))
        a['max_grid_A']=float(max(abs(x['AG'])))
        return a
    a={'max_drive_V':max(x['UMAX'])};assert a['max_drive_V']<175
    if n==0:
        z=x['VC'];ix=np.where((z[1:]>0)&(z[:-1]<=0)&(t[1:]>.0002)&(t[1:]<.0039))[0]
        crossings=t[ix]-z[ix]*np.diff(t)[ix]/np.diff(z)[ix]
        return dict(**a,Hz=float(1/np.mean(np.diff(crossings))),cycles=len(ix)-1)
    z=x[{3:'IC',2:'VC',1:'IG'}[n]]/case['amp'];t=t-.0001
    a.update(overshoot_pct=float(100*(max(z)-1)),settling_ms=settling(t,z),time_of_peak_ms=1000*t[np.argmax(z)])
    if case['stop']>.02:
        ix=find_peaks(z)[0];ix=ix[(t[ix]>.008)&(t[ix]<.039)]
        extent=[z[j]-min(z[j:l]) for j,l in zip(ix,ix[1:])]
        a['growth_per_s']=float(np.polyfit(t[ix[:-1]],np.log(extent),1)[0])
    return a

def run(replay):
    q=theory()
    d={k:[calculate(k,*unpack(raw))for raw in pair(k,replay)]for k in cfg['cases']}
    target=[]
    for item,(key,name,ref) in zip(cfg['targets'],[('gc3','settling_ms','inner_2percent_ms'),('gc3','overshoot_pct','inner_peak_pct'),('gc2','settling_ms','middle_2percent_ms'),('ring','Hz','nominal_frequency_Hz')]):
        v=[x[name] for x in d[key]]
        assert all(y is not None for y in v)
        error=[x-item['original']for x in v]
        target.append(dict(**item,grids=v,independent=q[ref],signed_error=error,refinement_shift=v[1]-v[0],inside=bool(max(abs(x)for x in error)<=item['tolerance'])))
    inside=sum(x['inside']for x in target)
    return dict(source_rows=target,inside=inside,outside=len(target)-inside,theory=q,native=d)
if __name__=='__main__':
    assert sys.argv[1:] in [['--local'],['--replay']]
    print(json.dumps(run('--replay'in sys.argv),indent=2,ensure_ascii=False,allow_nan=False))
