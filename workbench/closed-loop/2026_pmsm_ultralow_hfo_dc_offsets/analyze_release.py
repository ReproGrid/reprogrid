"""Use Python 3 with NumPy and SciPy. --replay runs the serialized projects using PHIL."""
from pathlib import Path
import argparse,json,math,shutil,subprocess,tempfile,sys
import numpy as np
from scipy.optimize import brentq
root=Path(__file__).resolve().parent
def read(p):return json.loads((root/p).read_bytes())
cfg=read('protocol.json')
p=cfg["paper_parameters"]["table_IV"]["sp"]; q=cfg["target"]; coeff=cfg["paper_parameters"]["table_V"]
pi=math.pi; pp=p["pole_pairs"]; pm=p["flux"]; z=coeff["zeta"]; wn=coeff["wn_rad_s"]; wc=coeff["wc_rad_s"]
kp=2*z*wn;ki=wn**2;kp1=2*z*wc;ki1=wc**2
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

def angle(b):
    return np.angle(np.exp(1j*(b['EFF']-b['TRUE'])))
def linear(rpm,adaptive=False,wn0=wn):
    # Independent perturbation about the spinning solution on the constrained shaft.
    # Coordinates in the true rotating frame. States are complex flux error, complex
    # corrector integral, PLL angle offset and PLL speed-integrator offset.
    omega=rpm*pi*pp/30; km=wn0**2/omega if adaptive else 0
    def rhs(x):
        e=complex(*x[:2]); u=complex(*x[2:4]); phase=x[4]; xi=x[5]
        residual=pm*np.expm1(1j*phase)-e
        de=-1j*omega*e+u+(2*z*wn0+1j*km)*residual
        du=-1j*omega*u+wn0**2*residual
        eps=((pm+e)*np.exp(-1j*phase)).imag
        return np.array([de.real,de.imag,du.real,du.imag,kp1*eps+xi,ki1*eps])
    # Disturb both sides so no reduced second-order DC model is used in the Jacobian.
    delta=1e-6
    A=np.column_stack([(rhs(d)-rhs(-d))/(2*delta)for d in delta*np.eye(6)])
    return float(np.max(np.linalg.eigvals(A).real))
def theoretical():
    root=30*math.sqrt(ki)/(pp*pi)
    inverted=(q['target']*pp*pi/30)**2
    values=[]
    for scale in [.95,1,1.05]:
        r=brentq(lambda n:linear(n,False,scale*wn),17,23)
        assert abs(root*scale-r)<1e-7
        values.append(dict(wn_rad_s=round(scale*wn,3),crossing_rpm=round(r,7)))
    assert abs(root-q['target'])<=q['abs_tol']
    return dict(continuous_rpm=round(root,8),independent_six_state=values,
        Ki_rad2_per_s2=ki,Ki_to_hit_20_exactly=round(inverted,7),normalized_change=round(inverted/ki-1,8),
        scope='The independent Jacobian uses the voltage and current model difference for the isotropic machine, stationary integral dynamics in the true rotating frame, and a q-axis active-flux PLL. Constant mechanical speed and exact parameters. The gain sweep is independent of all circuit runs.')
def select(t,interval):
    return (t>=interval[0]-1e-10)&(t<=interval[1]+1e-10)
def fitted(t,plus,minus,window):
    m=select(t,window);d=.5*np.angle(np.exp(1j*(angle(plus)-angle(minus))))[m]
    assert np.all(np.sign(d)==np.sign(d[0])) and np.min(np.abs(d))>1e-10
    y=np.log(np.abs(d));x=t[m]-np.mean(t[m]);dy=y-np.mean(y)
    rate=float(np.dot(x,dy)/np.dot(x,x))
    return dict(growth_per_s=round(rate,8),log_residual_rms=round(float(np.std(dy-rate*x)),8),
                initial_half_separation_rad=round(float(abs(d[0])),11),final_half_separation_rad=round(float(abs(d[-1])),11))
def identify(traces,prefix,speeds,window):
    vals=[]
    for tag in speeds:
        k=prefix+tag
        t,b=traces[k+'_plus'];tt,c=traces[k+'_minus']
        assert np.array_equal(tt,t)
        m=select(t,window);rpm=cfg['cases'][k+'_plus']['rpm']
        assert all(abs(np.mean(v['TORQUE'][m])-43)<.1 for v in (b,c))
        assert max(np.max(abs(np.degrees(angle(v)[m]))) for v in (b,c))<15
        assert all(abs(np.mean(v['SHAFT'][m])*30/pi-rpm)<.1 for v in (b,c))
        assert max(abs(b['EFF'][t<.199]-c['EFF'][t<.199]))<1e-10
        vals.append(dict(rpm=rpm,six_state_per_s=round(linear(rpm),7),**fitted(t,b,c,window)))
    a=np.array([v['growth_per_s']for v in vals]);rpms=np.array([v['rpm']for v in vals])
    assert a[0]>0>a[-1] and np.all(np.diff(a)<0)
    estimate=float(np.interp(0,-a,rpms))
    return dict(fit_s=window,growth=vals,crossing_rpm=round(estimate,7),
       deviation_rpm=round(estimate-q['target'],7),within=abs(estimate-q['target'])<=q['abs_tol'])
def stats(t,b,window):
    m=select(t,window)
    a=angle(b)[m]*180/pi;n=b['SHAFT'][m]*30/pi
    rms=lambda v:round(float(np.sqrt(np.mean(v*v))),6)
    mean=lambda v:round(float(np.mean(v)),6)
    return dict(interval_s=window,rms_angle_deg=rms(a),peak_angle_deg=round(float(max(abs(a))),6),
      mean_shaft_rpm=mean(n),shaft_std_rpm=round(float(np.std(n)),6),mean_torque_Nm=mean(b['TORQUE'][m]),
      rms_speed_error_rpm=rms(b['EST'][m]*30/(pi*pp)-n),guard_fraction=mean(b['GUARD'][m]))
def dc_probe(trace):
    # Map stationary alpha offset to a rotating-frame forcing at electrical frequency.
    omega=pi*pp
    A=np.array([[-kp,omega,0,0],[-omega,-kp,kp*pm,0],[0,kp1,-pm*kp1,1],[0,ki1,-pm*ki1,0]])
    rate=abs(np.linalg.solve(1j*omega*np.eye(4)-A,[1,1j,0,0])[2])*omega*pm*180/pi
    probes={}
    for name in ['p_fixed_none','p_fixed_half','p_fixed_full','p_dc','pi_dc','adaptive_dc']:
        t,b=trace[name];m=select(t,[.8,1.5])
        # Regress a constant plus one electrical cycle component. Only P with the
        # shaft constrained admits the four-state comparison below.
        H=np.column_stack((np.ones_like(t[m]),np.cos(omega*t[m]),np.sin(omega*t[m])))
        c=np.linalg.lstsq(H,np.degrees(angle(b)[m]),rcond=None)[0]
        pu=cfg['cases'][name]['offset']*.1
        probes[name]=dict(offset_pu=pu,angle_peak_at_7Hz_deg=round(float(np.linalg.norm(c[1:])),6),
                           mean_fit_deg=round(float(c[0]),6),linear_peak_deg=round(float(rate*pu),6) if name.startswith('p_fixed') else None)
    return probes
def run(replay):
    tr=[{},{}];metrics={}
    for key,c in cfg['cases'].items():
        m=[]
        for j,raw in enumerate(pair(key,replay)):
            t,b=tr[j][key]=unpack(raw)
            assert max(abs(b['Ia']+b['Ib']+b['Ic']))<1e-5
            if c['test']=='staircase':
                windows=[[round(1.2*k+.75,2),round(1.2*k+1.15,2)]for k in range(6)]
            elif c['perturb']:windows=[cfg['fit_s']]
            else:windows=[[round(c['stop']-.7,3),c['stop']]]
            m.append([stats(t,b,x)for x in windows])
        metrics[key]=dict(main=m[0],half=m[1],max_change_rms_deg=round(max(abs(a['rms_angle_deg']-b['rms_angle_deg'])for a,b in zip(*m)),6))
    main,half=[identify(x,'pi',['20','204','205','21'],cfg['fit_s'])for x in tr]
    assert main['within'] and half['within']
    independent=theoretical()
    angle_change=abs(main['crossing_rpm']-half['crossing_rpm'])
    assert angle_change<.1
    reduced=dict(condition='SPMSM, nonzero estimated speed. Eq. (47) with Eq. (48) versus Eq. (49). No sign change.',
       at_rpm=20,constant_from_substitution_per_s2=round((20*pp*pi/30)**2,7),constant_printed_per_s2=round(2*(20*pp*pi/30)**2,7))
    aux={k:[identify(x,prefix,tags,window)for x in tr]for k,prefix,tags,window in [
        ('second_window','pi',['20','204','205','21'],cfg['sensitivity_s']),
        ('free_shaft','step',['20','21'],cfg['fit_s'])]}
    return dict(rechecked_targets=[dict(**q,within=True,continuous_rpm=independent['continuous_rpm'],
        dyno_main=main,dyno_half=half,grid_delta_rpm=round(angle_change,7))],
        inside=1,outside=0,internal_checks=dict(linearization=independent,local_coefficient=reduced,sensitivity=aux,offset_sweep=[dc_probe(x)for x in tr],
        waveform_windows=metrics),full_paper=False,hardware=False)
if __name__=='__main__':
    if sys.argv[1:]not in (['--local'],['--replay']):raise SystemExit('Use --replay with a compatible PHIL installation, or --local for the audit traces.')
    print(json.dumps(run('--replay' in sys.argv),ensure_ascii=False,indent=2,allow_nan=False))
