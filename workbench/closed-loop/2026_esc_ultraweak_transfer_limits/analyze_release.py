"""Recalculate static PCC limits, check the equilibrium condition and measure native circuit waveforms."""
from pathlib import Path
import math, argparse, json, shutil, subprocess, tempfile
from fractions import Fraction as F
import numpy as np
from scipy.optimize import brentq
root=Path(__file__).resolve().parent
def read(f):return json.loads((root/f).read_bytes())
cfg=read('protocol.json');p=cfg['table_I'];b=cfg['implementation'];cases=cfg['cases']
base=p['nominal_peak_v'];ibase=2*p['nominal_va']/(3*base);hz=p['f_hz']
def power(v,delta,scr,rx):
    z=complex(rx,1)/(scr*math.hypot(rx,1));eg=np.exp(-1j*delta)
    i=(v-eg)/z
    return v*i.conjugate(),abs(i)
def endpoint(c,v=None):
    v=c['v'] if v is None else v
    scr=c['scr'];rx=c['rx'];a=c['overload']
    # |I| <= a reduces to |delta| <= d in the principal interval.
    d=math.acos((v*v+1-(a/scr)**2)/(2*v))
    # For these Fig. 3 cases both extrema occur at the ends.
    assert d<math.atan2(1,rx)
    delta=c['direction']*d
    s,i=power(v,delta,scr,rx)
    assert abs(i-a)<1e-10
    return dict(angle_rad=delta,P=s.real,Q=s.imag,I=i)
def check_bound():
    # Literal steady-state Eq. (23), synchronized positive sequence, Vg=1, Qref=0.
    # For each normalization beta=-kg-1/kv obeys 0 < beta <= 1/25.
    kg=F(-12,100);imax=F(3,2);rx=F(1,10)
    kvs=[F(25,2),F(p['kv_var_per_v']*base,p['nominal_va'])]
    betas=[-kg-1/kv for kv in kvs]
    assert min(betas)>0 and max(betas)<=F(1,25)
    vhi=1/(1-imax*max(betas))
    # P >= V^2/sqrt(101) - V > .099 V^2 - V, V>0.
    rlo=F(99,1000)
    assert rlo*rlo<rx**2/(1+rx**2) and 2*rlo*vhi<1
    low=rlo*vhi*vhi-vhi
    assert low>F(-952,1000)
    # Recover the compensation required at the current boundary for P=-1.
    r=1/math.sqrt(101);x=10*r
    v0=(1-math.sqrt(1-4*r))/(2*r)
    def q(v,side):return x*v*v+side*math.sqrt(max(0.,v*v-(1+r*v*v)**2))
    def current(v,side):return math.hypot(q(v,side),1)/v
    v1=brentq(lambda v:current(v,1)-1.5,v0,1.2,xtol=1.e-14)
    def kg_at(v,side):return -.08-(v-1)/q(v,side)
    pos=[]
    for kg_test in [-.19,-.20,-.21]:
        v=brentq(lambda v:kg_at(v,-1)-kg_test,v0,1.4)
        val=q(v,-1);i=complex(-1,-val)/v;eg=v-complex(r,x)*i
        assert abs(abs(eg)-1)<1e-12 and abs(i)<1.5
        s,ip=power(v,-float(np.angle(eg)),1,.1)
        assert abs(s.real+1)+abs(v-1+(.08+kg_test)*s.imag)<1e-10
        pos.append(dict(kg=kg_test,V=v,I=ip,Q=s.imag,P=s.real,delta=-float(np.angle(eg))))
    return dict(kv=[float(v) for v in kvs],beta=[float(v)for v in betas],V_max=str(vhi),P_strictly_above=str(low),
                P_conservative_lower=float(low),P_minus_one_requires_V_at_least=v0,
                upper_Q_branch_at_I_limit=dict(V=v1,Q=q(v1,1),kg=kg_at(v1,1)),alternative_equilibria=pos,
                scope='Synchronous equilibrium only. Eq. (23) uses signed injected Q, zero Qref, rated voltage and the displayed per-unit gain. No limit bypass or alternate scaling.')
def sweep(kv,kg,scr,rx,cap=1.5):
    # Independent angle search on the low-voltage branch, Eqs. (22)-(23), Z_v=0.
    gain=kg+1/kv;d=np.linspace(-math.pi,math.pi,200001)
    z=complex(rx,1)/(scr*math.hypot(rx,1));y=1/z.conjugate()
    # Q=V^2 Im(Y*)-V Im(Y* exp(j delta)); V=1-gain Q.
    a=gain*y.imag;g=1-gain*np.imag(y*np.exp(1j*d))
    discr=g*g+4*a;assert min(discr)>0
    v=2/(g+np.sqrt(discr));s,i=power(v,d,scr,rx)
    assert max(abs(v-1+gain*s.imag))<1e-12
    if a<0:
        other=(-g-np.sqrt(discr))/(2*a)
        assert min(other)>1+cap/scr
    ok=i<=cap
    return dict(kg=kg,scr=scr,rx=rx,kv=kv,imax=cap,grid_min_P=min(s.real[ok]),grid_max_P=max(s.real[ok]))
def reference():
    solutions={n:endpoint(c)for n,c in cases.items()if c['test']=='static'}
    inverse={}
    for row,key in zip(cfg['archived'],('discharge','charge')):
        inverse[key]=brentq(lambda v:endpoint(cases[key],v)['P']-row['source_value'],.95,1.05)
    sweep_cfg=[(12.5,k,1,.1,1.5) for k in (0,-.08,-.10,-.12,-.16,-.17,-.18,-.19,-.2)]
    sweep_cfg+=[(12.5,-.12,scr,.1,1.5) for scr in (1.05,1.1,1.2,2)]
    sweep_cfg+=[(12.5,-.12,1,rx,1.5) for rx in (0,.05,.15,.2)]
    sweep_cfg+=[(12.5,-.12,1,.1,a) for a in (1,1.2,1.7,2)]
    sweep_cfg+=[(p['kv_var_per_v']*base/p['nominal_va'],-.12,1,.1,1.5)]
    return dict(independent_static=solutions,voltage_for_exact_printed_value=inverse,steady_state_bound=check_bound(),
                sensitivity=[sweep(*c)for c in sweep_cfg])
def pair(key,replay):
    if not replay:return [read('traces/'+key+'_'+str(step)+'.json') for step in (1,2)]
    with tempfile.TemporaryDirectory() as folder:
        dest=Path(folder);manifest=read('release.json');idx=manifest['project_files'].index(key+'.peproj.json')
        for field in ('project_files','receipts'):
            name=manifest[field][idx];assert name==key+('.peproj.json' if field=='project_files' else '.receipt.json')
            manifest[field]=[name];shutil.copyfile(root/name,dest/name)
        fine=key+'.half.peproj.json';shutil.copyfile(root/fine,dest/fine)
        (dest/'release.json').write_text(json.dumps(manifest))
        helper=root/'replay.cjs';helper=helper if helper.is_file() else root.parents[1]/'closed_loop/replay.cjs'
        shutil.copyfile(helper,dest/'replay.cjs')
        subprocess.run(['node','replay.cjs','--trace-project',key+'.peproj.json','--trace-out',folder],cwd=dest,check=True,stdout=subprocess.DEVNULL)
        return [read(dest/name)for name in ['original.json','half.json']]
def wave(tr):
    names=tr['names'];d=np.asarray(tr['rows']);t=d[:,0]
    assert np.isfinite(d).all()
    def space(key,scale):
        a,b,c=[d[:,1+names.index(key+j+'.y')]/scale for j in 'ABC']
        return (2*a-b-c)/3+1j*(b-c)/math.sqrt(3)
    assert names[-5:]==[s+'.y'for s in ['DELTA','E','LATCH','IREF','SPAN']]
    return t,space('VP',base),space('CH',ibase),d[:,-5:]
def measure(tr,c):
    t,v,i,u=wave(tr)
    dt=t[1]-t[0];n=round(b['terminal_window_s']/dt)
    assert abs(t[-1]-c['stop'])<1e-9 and abs(n*dt*hz-5)<1e-12
    def first(cond):
        return float(t[np.argmax(cond)]) if cond.any() else None
    a=slice(-n,None);demod=np.exp(-2j*np.pi*hz*t[a])
    voltage=np.mean(v[a]*demod);current=np.mean(i[a]*demod)
    S=voltage*current.conjugate();s=v[a]*i[a].conjugate()
    dt_e=dt/b['log_stride'];period=b['control_s']/(2 if c.get('fast') else 1)
    phase=np.rint(t[a]/dt_e).astype(int)%round(period/dt_e)
    assert len(np.unique(phase))==round(period/dt_e)
    mean_by_phase=[float(np.mean(s.real[phase==k])) for k in np.unique(phase)]
    return dict(terminal_fundamental=dict(P=S.real,Q=S.imag,V=abs(voltage),I=abs(current),angle_rad=float(np.angle(voltage))),
                terminal_time_avg_P=np.mean(s.real),terminal_P_by_sample_phase=mean_by_phase,
                terminal_instantaneous_I_max=max(abs(i[a])),peak_I=max(abs(i)),peak_V=max(abs(v)),
                peak_duty_span=max(u[:,-1]),peak_requested_I_over_cap=max(u[:,-2]),
                latch_flag_first_s=first(u[:,2]>.5),current_reference_limited_first_s=first(u[:,3]>1),
                measured_I_above_1p5_first_s=first(abs(i)>1.5),record_interval_s=dt)
def analyze(replay=False):
    ref=reference();measurements={}
    for key,c in cases.items():
        pairdata=pair(key,replay)
        vals=[measure(tr,c)for tr in pairdata]
        if c['test']=='static':
            for r in vals:
                q=r['terminal_fundamental'];assert abs(q['V']-c['v'])<.0005 and abs(q['I']-c['overload'])<.0005
                assert abs(q['P']-ref['independent_static'][key]['P'])<.0006
                assert r['current_reference_limited_first_s'] is None
        measurements[key]=vals
    rows=[]
    for key,t in zip(('discharge','charge'),cfg['archived']):
        assert t['tolerance_abs']==.01 and t['criterion_origin']=='archived_threshold'
        values=[r['terminal_fundamental']['P']for r in measurements[key]];error=[x-t['source_value'] for x in values]
        rows.append(dict(case=key,row_id=t['row_id'],source='Fig. 3, accepted PDF p. 6',reported=t['source_value'],
                         estimated=values,independent=ref['independent_static'][key]['P'],errors=error,
                         tolerance_abs=t['tolerance_abs'],passed=[bool(abs(x)<t['tolerance_abs'])for x in error]))
    return dict(reference=ref,measurements=measurements,source_comparisons=rows,
        counts='Two unique static power comparisons. Other cases are sensitivity tests or diagnostics. The latch, limit activation and dynamic response do not count as accepted source comparisons.')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    g=ap.add_mutually_exclusive_group();g.add_argument('--local',action='store_true');g.add_argument('--replay',action='store_true')
    args=ap.parse_args()
    print(json.dumps(analyze(args.replay) if args.local or args.replay else reference(),indent=2,allow_nan=False))
