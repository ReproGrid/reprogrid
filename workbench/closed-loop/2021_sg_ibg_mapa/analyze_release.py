"""Independent phase-plane boundary and measured PHIL first-swing tests."""
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
import math, argparse, json, subprocess, shutil, tempfile
root=Path(__file__).resolve().parent
def read(f):return json.loads((root/f).read_bytes())
cfg=read('protocol.json');w=2*math.pi*cfg['appendix']['frequency_hz']
t0=cfg['inception_s'];cases=cfg['cases']
def reference(v):
    # Closed-form Eq. 8. No network measurements or PHIL event times are inputs.
    x=v['x1']+v['x2'];k=v['x1']/x;j=v['x3']+k*v['x2']
    e,ii,pm,D,Tj=[v[s]for s in ('Eg','I','pm','D','Tj')]
    def P(a,fault):
        U=v['sag']if fault else 1.
        y=k*e*math.sin(a);z=k*e*math.cos(a)+(1-k)*U
        th=math.atan2(y,z)
        if not fault:th+=math.asin(min(1.,j*ii/math.hypot(z,y)))
        return U*e*math.sin(a)/x-k*e*ii*math.cos(a-th+(math.pi/2 if fault else 0.))
    ma=brentq(lambda d:abs(k*e*np.exp(1j*d)+1-k)-j*ii,0,np.pi)
    f=lambda a:P(a,False)-pm
    a0=brentq(f,0,ma/2)
    end=ma if f(ma)>0 else brentq(f,ma/2,ma)
    assert abs(v['limit']-end)<1e-10 and abs(v['theta0']-a0)<1e-10
    # Integrate squared slip backward in angle on the critical return orbit.
    def orbit(d,q):
        return [2*(pm-P(d,False)-D*math.sqrt(max(0,q[0])))/(w*Tj)]
    sep=solve_ivp(orbit,(end,a0),[0.],method='DOP853',dense_output=True,atol=1e-15,rtol=1e-11,max_step=.01)
    assert sep.success and min(sep.y[0])>=-1e-14
    def hit(t,s):return s[1]**2-sep.sol(s[0])[0]
    hit.terminal=True
    fault=solve_ivp(lambda t,s:[w*s[1],(pm-P(s[0],True)-D*s[1])/Tj],(0,1.),[a0,0],method='DOP853',events=hit,rtol=1e-11,atol=1e-13,max_step=.002)
    assert fault.status==1 and a0<fault.y[0,-1]<end
    return dict(cct_s=float(fault.t[-1]),delta0=a0,clearing_angle_rad=float(fault.y[0,-1]),mapa_rad=ma,limit_rad=end,mechanism='MAPA' if ma==end else 'UEP')
def pair(key,replay):
    if not replay:return [read('traces/'+key+'_'+str(step)+'.json') for step in (1,2)]
    with tempfile.TemporaryDirectory() as folder:
        dest=Path(folder);f=key+'.peproj.json';r=key+'.receipt.json'
        manifest=read('release.json');idx=manifest['project_files'].index(f)
        assert manifest['receipts'][idx]==r
        manifest.update(project_files=[f],receipts=[r])
        names=[f,r,'replay.cjs'];receipt=read(r)
        if receipt.get('half_project'):names.append(receipt['half_project'])
        for name in names:shutil.copyfile(root/name,dest/name)
        (dest/'release.json').write_text(json.dumps(manifest))
        subprocess.run(['node','replay.cjs','--trace-project',f,'--trace-out',folder],cwd=dest,check=True,stdout=subprocess.DEVNULL)
        return [read(dest/name)for name in ['original.json','half.json']]
def arrays(tr,v):
    assert tr['names']==['IGR.y','VR.y','IGJ.y','VJ.y','Delta.y','Slip.y','Exit.y']
    t,ir,vr,ij,vj,d,u,out=np.asarray(tr['rows']).T
    n=int(np.argmax(out>.5)) if np.any(out>.5) else len(t)
    t,d,u=t[:n],d[:n],u[:n]
    h=t[1]-t[0];assert np.max(abs(t-h*np.arange(n)))<1e-11
    ig=ir[:n]+1j*ij[:n];vp=vr[:n]+1j*vj[:n]
    # PHIL stores the output held over the preceding interval at the right endpoint.
    t=t-h;fault=(t>=t0-h/2)&(t<t0+v['duration_s']-h/2)
    e=v['Eg']*np.exp(1j*(d+h*w*u/2));g=np.where(fault,v['sag'],1.)
    bus=e-1j*v['x2']*ig;ibg=(bus-g)/(1j*v['x1'])-ig
    pll=ibg*np.where(fault,1j,1)/v['I']
    p=(e*np.conj(ig)).real
    errors=dict(max_abs_current_error=float(max(abs(abs(ibg)-v['I']))),terminal_kvl=float(max(abs(vp-bus-1j*v['x3']*ibg))),pll_q=float(max(abs((vp*np.conj(pll)).imag))),initial_balance=float(max(abs(p[t<t0]-v['pm']))))
    assert max(errors.values())<1e-8,errors
    return t,d,u,p,fault,pll,errors,n<len(out)
def measure(tr,v):
    t,d,u,p,fault,pll,errors,crossed=arrays(tr,v)
    post=t>t0+v['duration_s']
    hit=np.flatnonzero(post&(u<0))
    assert bool(len(hit))!=crossed and abs(fault.sum()*(t[1]-t[0])-v['duration_s'])<1e-10
    i=-1 if crossed else hit[0]
    return dict(crossed=crossed,event='boundary' if crossed else 'turn',event_time_s=float(t[i]+((t[1]-t[0]) if crossed else 0)),duration_s=v['duration_s'],last_or_turn_angle_rad=float(d[i]),last_or_turn_slip=float(u[i]),clock_us=float((t[1]-t[0])*1e6),checks=errors)
def emt_metrics(tr,v):
    assert tr['names']==['XsgA.y','XibgA.y','VpA.y','XsgB.y','XibgB.y','VpB.y','Delta.y','Slip.y','Power.y','Phi.y','Imag.y','PLLdw.y','Cmd.y']
    t,igA,iiA,vA,igB,iiB,vB,d,s,p,phi,current,dw,cmd=np.asarray(tr['rows']).T
    pre=(t>.45)&(t<.5)
    assert abs(np.mean(p[pre])-v['pm'])<.01
    assert abs(np.mean(current[pre])-v['I'])<.002
    return dict(initial_p_pu=float(np.mean(p[pre])),initial_i_pu=float(np.mean(current[pre])),
        peak_sg_rad=float(max(d)),peak_abs_pll_rad=float(max(abs(phi))),peak_current=float(max(current)),peak_command=float(max(cmd)),
        sampled_pll_slip=bool(any(abs(phi-phi[0])>=2*np.pi)),sampled_sg_slip=bool(any(abs(d-d[0])>=2*np.pi)))
def analyze(replay=False):
    ref={k:reference(v)for k,v in cfg['variants'].items()}
    data={k:[measure(tr,v)for tr in pair(k,replay)] for k,v in cases.items() if not v.get('emt')}
    emt={k:[emt_metrics(tr,v)for tr in pair(k,replay)] for k,v in cases.items() if v.get('emt')}
    rows=[];brackets={}
    for tag,r in ref.items():
        ids=[k for k in data if cases[k]['series']==tag]
        bounds=[]
        for step in range(2):
            q=[data[k][step]for k in ids]
            lo=max(m['duration_s']for m in q if not m['crossed'])
            hi=min(m['duration_s']for m in q if m['crossed'])
            assert lo<r['cct_s']<hi and hi-lo<.000101,(tag,r,lo,hi)
            bounds.append([lo,hi])
        brackets[tag]=bounds
        if len(tag)>1:continue
        a=cfg['archived']['ABC'.index(tag)]
        err=[max(abs(x-a['source_value']) for x in b)for b in bounds]
        rows.append(dict(**a,source='Fig. 2, p. 3',case=tag,independent_s=r['cct_s'],bounds_s=bounds,absolute_error_bound_s=err,passed=[x<a['tolerance_abs']for x in err]))
    return dict(reference=ref,measured=data,independent_emt=emt,brackets_s=brackets,source_comparisons=rows)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    g=p.add_mutually_exclusive_group();g.add_argument('--local',action='store_true');g.add_argument('--replay',action='store_true')
    a=p.parse_args()
    print(json.dumps(analyze(a.replay) if a.local or a.replay else {k:reference(v)for k,v in cfg['variants'].items()},indent=2,allow_nan=False))
