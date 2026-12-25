"""Measure PHIL fault clearing against Table I, with an independent continuous PLL."""
from pathlib import Path
import argparse, json, math, subprocess, tempfile, shutil
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
import numpy as np

ROOT=Path(__file__).resolve().parent
def load(name):
    return json.loads((ROOT/name).read_bytes())
P=load('protocol.json')
p=P['paper']
b=P['implementation']
F=p['durations_ms']
Kp,Ki=p['kp_normalized_per_s'],p['ki_normalized_per_s2']
m=p['grid_reactance_pu']*p['active_current_pu']
s=math.asin(m)
L=m/(2*math.pi*b['grid_Hz'])
g=Kp/math.sqrt(Ki)
h=math.sqrt(Ki)*L
c=1-g*h
vf=p['fault_grid_voltage_pu']
def potential(d):
    return c*(m*(s-d)+np.cos(s)-np.cos(d))
def level(d,xi):
    return .5*(xi/math.sqrt(Ki)-h*(d-s))**2+potential(d)
def g2(d):
    return g*(m-math.sin(d))+h*(d-s)
right=brentq(g2,s+1e-5,math.pi-s)
left=brentq(g2,-math.pi-s,s-1e-5)
vcrit=float(potential(right))
assert 0<h<g*math.cos(s) and potential(left)>vcrit
assert abs(vcrit-P['criteria']['Vcr'])<P['criteria']['Vcr_strict_absolute_error']

# Directly close the continuous q-axis algebraic loop. This path uses no bridge measurements.
def advance(z,duration,voltage):
    def rhs(_,y):
        u=(m-voltage*math.sin(y[0])+L*y[1])/(1-Kp*L)
        return [Kp*u+y[1],Ki*u]
    r=solve_ivp(rhs,(0,duration),z,method='DOP853',rtol=1e-11,atol=1e-13)
    assert r.success
    return r.y
def clear(ms,v=vf):
    return advance([s,0],ms/1000,v)[:,-1]
def terminal(d,x):
    if np.max(abs(d-s))>=2*math.pi: return False
    if abs(d[-1]-s)<.001 and abs(x[-1])<.01:return True
    return None
def independent(ms,v=vf):
    z=clear(ms,v)
    d,x=advance(z,2.,1.)
    return dict(delta_rad=z[0],integral_rad_s=z[1],V=float(level(*z)),returned=terminal(d,x))
def measure(tr,opt):
    names=tr['names'];data=np.array(tr['rows']);t=data[:,0]
    def col(name):return data[:,1+names.index(name+'.y')]
    d=col('Delta');xi=col('Xint');freq=col('Slip')
    a=int(np.argmin(abs(t-b['start_s'])));k=int(np.argmin(abs(t-b['start_s']-opt['ms']/1000)))
    assert abs(t[k]-b['start_s']-opt['ms']/1000)<1e-10 and abs(t[a]-.5)<1e-10
    assert np.all(np.diff(t)>0) and np.isfinite(data).all()
    assert abs(t[-1]-(1.2 if opt['pwm'] else t[k]+2))<1e-9
    pre=slice(a-400,a)
    v=float(level(d[k],xi[k]))
    slip=np.flatnonzero(abs(d[k:]-s)>=2*math.pi)
    before=dict(delta_mean_rad=d[pre].mean(),id_mean_pu=col('Id')[pre].mean(),iq_mean_pu=col('Iq')[pre].mean(),
             freq_peak_offset_rad_s=max(abs(freq[pre])))
    return dict(prefault=before,delta_rad=d[k],integral_rad_s=xi[k],V=v,below_level=bool(v<=vcrit),
      one_turn_after_clear_ms=(t[k+slip[0]]-t[k])*1000 if len(slip) else None,
      last_angle_rad=d[-1],last_integral_rad_s=xi[-1],peak_abc_current_pu=float(max(abs(col('LF'+j)).max() for j in 'ABC')),
      returned=terminal(d[k:],xi[k:]) if not opt['pwm'] else None)
def get_pair(key,replay):
    if replay:
        with tempfile.TemporaryDirectory() as t:
            # Select one entry so the common replay utility does not repeat the whole batch.
            dest=Path(t)
            manifest=load('release.json')
            ix=manifest['project_files'].index(key+'.peproj.json')
            for field in ('project_files','receipts'):
                name=manifest[field][ix]
                assert name==key+('.peproj.json' if field=='project_files' else '.receipt.json')
                manifest[field]=[name]
                shutil.copyfile(ROOT/name,dest/name)
            (dest/'release.json').write_text(json.dumps(manifest))
            shutil.copyfile(ROOT/'replay.cjs',dest/'replay.cjs')
            subprocess.run(['node','replay.cjs','--trace-project',key+'.peproj.json','--trace-out',t],
                check=True,cwd=t,stdout=subprocess.DEVNULL)
            return [load(Path(t)/(n+'.json')) for n in ['original','half']]
    return [load(Path('traces')/(key+'_'+str(k)+'.json')) for k in (1,2)]
def baseline():
    out={}
    for i,ms in enumerate(F):
        vrow,srow=P['reported_table'][2*i:2*i+2]
        val=vrow['source_value']
        ref=independent(ms)
        assert ref['returned'] is srow['source_value'] and vrow['tolerance_abs']==.01
        match=brentq(lambda v:level(*clear(ms,v))-val,0.15,.25)
        out[str(ms)]=dict(paper_V=val,paper_synchronized=srow['source_value'],paper_LF_certifies=i<2,
            archived_absolute_tolerance=vrow['tolerance_abs'],continuous=ref,
            implied_residual_for_V_diagnostic=match)
    return dict(delta_s_rad=s,gamma=g,h=h,dissipation_interval_rad=[left,right],Vcr=vcrit,
            paper_Vcr=.6624,criterion='Strict absolute error below 0.0001 for Vcr',rows=out)
def analyze(replay=False):
    reference=baseline()
    results={};comparisons=[]
    for key,opt in P['cases'].items():
        case=reference['rows'][str(opt['ms'])]
        grids=[measure(z,opt) for z in get_pair(key,replay)]
        stress='residual' in opt
        ref=independent(opt['ms'],opt['residual']) if stress else case['continuous']
        results[key]=dict(coarse=grids[0],fine=grids[1],V_step_change=abs(grids[0]['V']-grids[1]['V']),
             fine_minus_continuous_V=grids[1]['V']-ref['V'],same_slip_flag=(grids[0]['one_turn_after_clear_ms'] is None)==(grids[1]['one_turn_after_clear_ms'] is None))
        if stress:results[key].update(continuous=ref)
        if key.startswith('fast'):
            errors=[z['V']-case['paper_V'] for z in grids]
            matches=[abs(e)<=case['archived_absolute_tolerance'] for e in errors]
            classifications=[z['returned'] is case['paper_synchronized'] for z in grids]
            lf=[z['below_level'] is case['paper_LF_certifies'] for z in grids]
            comparisons.append(dict(case=key,ms=opt['ms'],table_I_V=case['paper_V'],absolute_tolerance=case['archived_absolute_tolerance'],
              calculated=[z['V'] for z in grids],signed_errors=errors,meets_tolerance=matches,
              table_I_return=case['paper_synchronized'],returned=[z['returned'] for z in grids],class_matches=classifications,
              table_I_LF=case['paper_LF_certifies'],LF_matches=lf))
            assert all(matches+classifications+lf)
    assert len(comparisons)==4
    return dict(reference=reference,comparisons=comparisons,measurements=results,
      counting='Four Table I energy readings and four synchronization outcomes. LF decisions derive from these values and are not counted again. Other clocks, PWM, residual sweeps and numerical replay are diagnostic only.')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    group=ap.add_mutually_exclusive_group()
    group.add_argument('--replay',action='store_true',help='Run both PHIL grids for every packaged circuit')
    group.add_argument('--local',action='store_true',help='Read development traces')
    args=ap.parse_args()
    print(json.dumps(analyze(args.replay) if args.replay or args.local else baseline(),indent=2,allow_nan=False))
