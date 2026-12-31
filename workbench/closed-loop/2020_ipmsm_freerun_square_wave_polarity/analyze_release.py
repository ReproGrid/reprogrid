"""Recompute all measurements in a PHIL package with Python, NumPy and Node.js."""
from pathlib import Path
import numpy as np
import json,sys,shutil,tempfile,subprocess,math
root=Path(__file__).resolve().parent
def read(p):return json.loads((root/p).read_bytes())
cfg=read('protocol.json')
p=cfg['table']
T=1/p['sampling_Hz'];Kp=p['pll_kp'];Ki=p['pll_ki']
Ld=cfg['points'][10][1];Lq=p['Lq_H'];V=p['HF_V']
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

def numerical(x):return round(float(x),8)
def analytic():
    # Imaginary part of a closed-loop unit detector equals minus the real part at the crossing.
    def cross(a):
        w=2*math.pi*a
        return Kp*w**3-(Kp**2-Ki)*w**2-Ki**2
    lo,hi=1.,100.
    for _ in range(65):
        mid=(hi+lo)/2
        if cross(mid)<0:lo=mid
        else:hi=mid
    z=2j*math.pi*lo
    assert abs(np.angle((Ki+Kp*z)/(z*z+Kp*z+Ki),deg=True)+45)<1e-9
    return dict(continuous_Hz=numerical(lo),bilinear_Hz=numerical(math.atan(math.pi*lo*T)/(math.pi*T)))
def extract(tr,c):
    t,b=unpack(tr)
    n=np.arange(t.size)
    assert max(abs(t-T*n))<1e-9
    measured=(2*b['Ia']-b['Ib']-b['Ic'])/3+1j*(b['Ib']-b['Ic'])/np.sqrt(3)
    # The first logged command is the initial state. Use the exact sample times of the workbench.
    y=b['EST'];angle=np.r_[np.deg2rad(c['start']),y[:-1]]
    z=np.r_[0j,measured[:-1]];pol=(-1.)**n
    rotate=np.exp(-1j*angle)
    avg=lambda x:.5*(x+np.r_[0,x[:-1]])
    current=avg(z)*rotate
    assert max(abs(current.real-b['IFILT'])[2:])<1e-8
    if c['f']:
        # Build the normalized detector port from winding currents. No rotor feedback enters this calculation.
        dq=np.diff((z*rotate).imag,prepend=0)*pol
        detector=angle+np.clip(avg(dq)/(V*T*(1/Ld-1/Lq)),-.7,.7)
        err=max(abs(detector-b['INPUT'])[2:]);assert err<1e-9
        # Identify the two gains independently by summing the measured error and fitting the angle increments.
        error=detector-y
        pi=np.r_[0.,np.cumsum((error[1:]+error[:-1])*T/2)]
        M=np.column_stack([(error[1:]+error[:-1])/2,(pi[1:]+pi[:-1])/2])
        gain=np.linalg.lstsq(M,np.diff(y)/T,rcond=None)[0]
        assert max(abs(gain-np.array([Kp,Ki])))<1e-5,gain
        f=c['f'];m=(t>=.2-1e-10)&(t<.8-1e-10);w=2*np.pi*f
        def ph(v):
            M=np.column_stack([np.cos(w*t[m]),np.sin(w*t[m]),np.ones(sum(m)),t[m]])
            a,d,dc,slope=np.linalg.lstsq(M,v[m],rcond=None)[0]
            return a-1j*d
        shaft=ph(b['TRUE']);inp=ph(detector);out=ph(y)
        assert abs(abs(shaft)-.0015)<.000001
        h=out/shaft;g=h/(1-h)
        return dict(Hz=f,observer_deg=numerical(np.angle(out/inp,deg=True)),shaft_deg=numerical(np.angle(h,deg=True)),
            observer_gain=numerical(abs(out/inp)),shaft_gain=numerical(abs(h)),shaft_rad=numerical(abs(shaft)),
            input_rad=numerical(abs(inp)),recovered_gains=[numerical(a)for a in gain],
            inferred_scalar_for_minus45=numerical(-(g.real+g.imag)/abs(g)**2))
    # Independent reconstruction of both accumulation windows from 3 phase-current measurements.
    di=(np.diff(z,prepend=0)*rotate).real*pol
    amp=abs(avg(di));assert max(abs(amp-b['HFMAG'])[2:])<1e-8
    places=np.ceil(np.arange(1,21)*125/20).astype(int) if c['decimate'] else np.arange(1,126)
    s1=np.sum(amp[125+places]);s2=np.sum(amp[250+places])
    assert abs(s1-b['POS'][-1])+abs(s2-b['NEG'][-1])<1e-7
    correction=abs(y[376]-y[375])>math.pi/2
    assert bool(correction)==bool(s2>s1)
    err=np.angle(np.exp(1j*(y-b['TRUE'])),deg=True)
    data=dict(rotor_rpm=c['rpm'],initial_speed=c['init'],samples_each=len(places),positive_A=numerical(s1),negative_A=numerical(s2),
        turned=bool(correction),signed_DUR=numerical((s1-s2)/min(s1,s2)),error_after_decision_deg=numerical(err[376]),
        error_at_180ms_deg=numerical(err[-1]),post_90ms_rms_deg=numerical(np.sqrt(np.mean(err[450:]**2))),
        peak_bias_A=numerical(max(abs(current[126:376].real))))
    if c['init']=='fit':
        # Terminal-only speed initialization. Remove the isotropic current component before double-angle demodulation.
        v=avg(np.diff(z,prepend=0)*pol*rotate-.5*V*T*(1/Ld+1/Lq))*np.exp(2j*angle)
        u=v/np.maximum(abs(v),.001)
        theta=np.r_[0,np.cumsum(.5*(u[1:]*np.conj(u[:-1])).imag)]
        slope=np.polyfit(t[21:121],theta[21:121],1)[0]
        data['estimated_seed_rpm']=numerical(slope*30/math.pi/p['pole_pairs'])
    return data

def summarize(replay=False):
    results={k:[extract(tr,c)for tr in pair(k,replay)]for k,c in cfg['cases'].items()}
    ref=cfg['reference'];obs=analytic()
    for name,col in [('observer','observer_deg'),('shaft','shaft_deg')]:
        crossed=[]
        for j in (0,1):
            q=sorted((r[j]['Hz'],r[j][col])for r in results.values() if 'Hz' in r[j])
            assert all(y>b for (x,y),(a,b) in zip(q,q[1:])) and q[0][1]>-45>q[-1][1]
            crossed.append(numerical(np.interp(45,[-v for x,v in q],[x for x,v in q])))
        obs[name+'_Hz']=crossed
        obs[name+'_inside_band']=[abs(v-ref['Hz'])<=ref['absolute_Hz'] for v in crossed]
        obs[name+'_signed_error_Hz']=[numerical(v-ref['Hz']) for v in crossed]
    obs['reference']=ref
    obs['scope']='One normalized PLL bandwidth comparison. The complete drive is a separate detector and machine sensitivity check. No firmware or hardware equivalence.'
    assert all(abs(v-obs['bilinear_Hz'])<.01 for v in obs['observer_Hz'])
    assert all(r['turned'] for r in results['south']) and not any(r['turned'] for r in results['still'])
    return dict(comparison=obs,
        diagnostics=dict(perturbation='1.5 mrad sinusoidal electrical shaft displacement, 0.2–0.8 s analysis. The scalar estimate assumes loop shape unchanged and is not applied.',
            polarity='Signed sums and wrapped errors in electrical degrees, decision logged at 75.2 ms for the 75 ms event. No extra source comparisons.',grid_order=['nominal','half']),
        measurements=results)
if __name__=='__main__':
    if sys.argv[1:] not in (['--local'],['--replay']):raise SystemExit('Use --replay for a fresh PHIL run or --local for the original traces.')
    print(json.dumps(summarize('--replay' in sys.argv),indent=2,ensure_ascii=False,allow_nan=False))
