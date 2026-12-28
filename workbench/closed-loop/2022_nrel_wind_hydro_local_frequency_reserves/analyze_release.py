"""Independent rotor calculation and waveform identification for the 5 MW variable-speed turbine."""
from pathlib import Path
import json,math,tempfile,shutil,subprocess,argparse
import numpy as np
from scipy.optimize import brentq
root=Path(__file__).resolve().parent
def read(f):return json.loads((root/f).read_bytes())
cfg=read('protocol.json');cases=cfg['cases'];M=cfg['tables'];B=cfg['implementation']
def linear(c):
    # Continuous low-speed shaft. Differentiate power balance at the limiting coefficient point.
    J=M['rotor_J']+M['N']**2*M['generator_J']
    v=c['v'];w=v*M['lambda_opt']/M['radius_m']
    wind=.5*c['rho']*math.pi*M['radius_m']**2*v**3
    scale=wind/(J*w*w*M['x0'])
    z=scale*M['cp_slope'];p=scale*c['k']*c['feedback_scale']-z
    return dict(z=z,p=p,wind_W=wind,inertia=J,omega=w)
def reference():
    return {k:linear(c)for k,c in cases.items() if c['mode']=='bound' and c['actuator_s']==0}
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
def data(tr,c):
    labels=['WLFA','WVPA','WLFB','WVPB','WLFC','WVPC','WPOWER','WDX','WREF','WID','WDUTY']
    local=c['mode']=='hydro'
    if local:labels+=['HLFA','HLFB','HLFC','HPOWER','HDX','HREF','HID','HDUTY']
    assert tr['names']==[k+'.y'for k in labels]
    a=np.array(tr['rows']);assert np.isfinite(a).all() and len(a)==10001
    t=a[:,0];assert max(abs(np.diff(t)-.01))<1e-10
    # Always reconstruct power from raw electrical probes. No feedback-state signal in the pole or zero fit.
    v=a[:,2:7:2];i=a[:,1:6:2]
    s=M['pbase_mw'][str(c['v'])]*(4 if local else 1)
    wind=(v*i).sum(axis=1)/1e6
    hydro=(v*a[:,12:15]).sum(axis=1)/1e6 if local else wind*0
    return a,t,s,wind,hydro
def regress(t,y,lo,hi,spacing):
    # Transition between equally spaced samples. Its offset gives the asymptote.
    ix=np.arange(round(lo*100),round(hi*100)+1,round(100*spacing))
    x=y[ix[:-1]];b=y[ix[1:]];xx=x-x.mean()
    factor=(xx*(b-b.mean())).sum()/(xx**2).sum()
    assert 0<factor<1
    residual=b-b.mean()-factor*xx
    return -math.log(factor)/spacing,(b.mean()-factor*x.mean())/(1-factor),float(max(abs(residual)))
def pole_zero(t,power,delta):
    # Use only the step and measured AC power. Find the positive real zero via a Laplace-weighted signed area.
    y=(power-power[(t>4)&(t<4.9)].mean())/delta
    p,asym,err=regress(t,y,7,99,2)
    alt,_,_=regress(t,y,10,80,1)
    post=t[500:]-M['event_s']
    def area(s):
        f=np.exp(-s*post)*y[500:]
        # The unmeasured tail continues the late exponential. No target zero or coefficient enters the fit.
        tail=math.exp(-s*post[-1])*(asym/s+(y[-1]-asym)/(p+s))
        return (f[:-1]+f[1:]).sum()*.005+tail
    z=brentq(area,.001,.3,xtol=1e-13)
    return dict(p=p,z=z,dc_ratio=asym,z_unit_feedthrough=-p*asym,transition_residual=err,alt_p=alt,
        sign_reversal_s=float(post[100+np.flatnonzero(y[600:]<0)[0]]))
def measure(tr,c):
    a,t,s,w,h=data(tr,c)
    assert max(a[:,11])<.5
    step=t>=5
    out=dict(pre_power_MW=float(w[(t>4)&(t<4.9)].mean()),wind_peak_MW=max(w[step]),wind_final_MW=w[-1],
        wind_half_duty_span=max(a[:,11]),power_sensor_delta_pu=max(abs(w[t>7]/s-a[t>7,7])))
    if c['mode']=='bound':
        assert abs(out['pre_power_MW']-s)<1e-6
        out.update(pole_zero(t,w,s*c['step']))
    elif c['mode']=='rotor':
        assert min(a[:,8]+1)>.6 and max(a[:,8]+1)<1.1
        out.update(min_speed_pu=min(1+a[:,8]),min_power_MW=min(w[step]))
    else:
        assert max(a[:,19])<.5
        time=t[step]-5
        # Step response of Eq. (29) by partial fractions, independent of the split controller.
        # (1+6.5s)/(1+2s)/(1+17s) = .3/(1+2s)+.7/(1+17s)
        target=10*(1-.3*np.exp(-time/2)-.7*np.exp(-time/17))
        net=w[step]-s+h[step]-80
        out.update(net_final_MW=net[-1],wind_increment_peak_MW=max(w[step]-s),wind_increment_min_MW=min(w[step]-s),
            peak_target_residual_MW=max(abs(target-net)),rms_target_residual_MW=float(np.sqrt(np.mean((target-net)**2))),
            hydro_half_duty_span=max(a[:,19]))
    return out
def analyze(replay=False):
    ref=reference();measured={n:[measure(t,c)for t in pair(n,replay)]for n,c in cases.items()}
    rows=[]
    for r,(key,q,target) in zip(cfg['archived'],[('base','z',.048),('base','p',.048),('strong','p',.096)]):
        reported=r['source_value'];tol=r['tolerance_abs'];assert tol==.001 and target==reported
        values=[u[q] for u in measured[key]]
        rows.append(dict(row_id=r['row_id'],case=key,k=cases[key]['k'],quantity='positive real zero' if q=='z' else 'stable pole magnitude',
           source='Table III, PDF p. 6, v = 8 m/s',reported=reported,estimated=values,independent=ref[key][q],tolerance_abs=tol,
           errors=[v-reported for v in values],passed=[bool(abs(v-reported)<tol) for v in values]))
    return dict(source_comparisons=rows,reference=ref,measurements=measured,counts='Three archived checks only. Hydro, aerodynamic and sensitivity cases do not add source comparisons.')
if __name__=='__main__':
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group()
    g.add_argument('--local',action='store_true');g.add_argument('--replay',action='store_true')
    a=p.parse_args();print(json.dumps(analyze(a.replay) if a.local or a.replay else reference(),ensure_ascii=False,indent=2,allow_nan=False))
