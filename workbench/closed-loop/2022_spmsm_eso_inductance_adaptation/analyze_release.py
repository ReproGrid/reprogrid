"""Use Python 3 with NumPy and SciPy. --replay runs the serialized projects using PHIL."""
from pathlib import Path
import argparse,json,math,shutil,subprocess,tempfile,sys
import numpy as np
from scipy.optimize import brentq
root=Path(__file__).resolve().parent
def read(p):return json.loads((root/p).read_bytes())
cfg=read('protocol.json')
p=cfg['table_ii']
T=p['sample_us']*1e-6
q=cfg['targets']
R=p['stator_r_ohm']+p['switch_slope_r_ohm']
pi=math.pi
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

def bandwidth():
    # Freeze the reciprocal estimate. Use the error system in (19), which has the scalar form of (14).
    f=cfg['fb_Hz'];a=2*math.sqrt(2)*pi*f;b=2*pi*f*f
    def gain(s,b=b):return b/(s*s+a*s+b)
    def bw(fn):
        return brentq(lambda w: abs(fn(w))-1/math.sqrt(2),0,500)
    h=bw(lambda hz:gain(2j*pi*hz))
    sampled=bw(lambda hz:gain(np.expm1(2j*pi*hz*T)/T))
    positive=bw(lambda hz:gain(2j*pi*hz,(2*pi*f)**2))
    # Solve the two-state system rather than substituting the transfer function.
    A=np.array([[-a,1],[-b,0]],float)
    for hz in [0,h,sampled,100,200]:
        for s in (2j*pi*hz,np.expm1(2j*pi*hz*T)/T):
            y=np.linalg.solve(s*np.eye(2)-A,[-1,0])[1]
            assert abs(y-gain(s))<1e-10
    coeff=a*a-2*b
    root_hz=math.sqrt((-coeff+math.hypot(coeff,2*b))/2)/(2*pi)
    assert abs(root_hz-h)<1e-8 and abs(positive-100)<1e-8 and abs(h-q[1]['target'])>q[1]['abs_tol']
    # The exact coefficient restoring the half-power crossing at 100 Hz is b = omega^2 for the stated first gain.
    # Eq. (23) is first order. Its use as a reduction does not identify the firmware implementation.
    return dict(**q[1],continuous_half_power_Hz=round(h,9),sampled_half_power_Hz=round(sampled,9),
        gain_at_target_dB=round(20*math.log10(abs(gain(2j*pi*f))),6),within=False,
        independent_positive_control_Hz=round(positive,7),needed_beta2_factor=round(2*pi,9),
        required_input_fb_for_100_Hz=round(f*f/h,6),eq23_first_order_Hz=round(math.sqrt(2)*f/(2*pi),7),
        scope='Only the disturbance tracking channel of the frozen-parameter observer. The first gain is unchanged in the positive control. No claim about the physical drive bandwidth or test-rig gains.')

def machine(c,b,step):
    # Stationary voltage from the actuated duties, then solve the complex winding recurrence at n right endpoints.
    n=c['div']*step;h=T/n
    w=c['rpm']*p['pole_pairs']*2*pi/60
    abc=(2*b['Ia']-b['Ib']-b['Ic'])/3+1j*(b['Ib']-b['Ic'])/math.sqrt(3)
    i=abc*np.exp(-1j*b['ANGLE'])
    assert max(abs(b['Ia']+b['Ib']+b['Ic']))<1e-5
    e=max(abs(i[:-1]-b['ID'][1:]-1j*b['IQ'][1:]))
    assert e<1e-4
    out={'current_readback_max_error_A':round(float(e),8)}
    if c['speedLoop']:return out
    duty=(2*b['DA']-b['DB']-b['DCY'])/3+1j*(b['DB']-b['DCY'])/math.sqrt(3)
    u=c['dc_V']*duty[1:]*np.exp(-1j*b['ANGLE'][:-1])
    def predict(L):
        z=1/(1+h*R/L+1j*w*h)
        phi=sum(z**(n+1-k)*np.exp(-1j*w*h*k) for k in range(1,n+1))
        offset=sum(z**(n+1-k)for k in range(1,n+1))*(-1j*w*p['flux_wb'])
        return z**n*i[:-1]+h/L*(u*phi+offset)
    residual=float(max(abs(predict(p['ld_h'])[3:]-i[4:])))
    assert residual<1e-6
    # Identify an independent L from the first 20 ms of terminal-voltage and current samples.
    def rms(L):return np.mean(abs(predict(L)[3:200]-i[4:201])**2)
    a,d=.001,.02
    for it in range(62):
        x=(2*a+d)/3;y=(a+2*d)/3
        if rms(x)<rms(y):d=y
        else:a=x
    fitted=2/(a+d)
    assert abs(fitted-1/p['ld_h'])<1e-4
    return dict(**out,incremental_winding_error_A=round(residual,8),terminal_fit_per_H=round(fitted,4))

def measure(key,step,tr):
    c=cfg['cases'][key];t,b=unpack(tr)
    assert len(t)>200 and abs(t[-1]-c['stop'])<1e-8
    out=machine(c,b,step)
    windows=[]
    for lo,hi in ([[.32,.42],[.52,.62]] if c['profile']=='fig78' else cfg['windows_s']):
        if hi>c['stop']:continue
        mask=(t>=lo-1e-10)&(t<hi-1e-10)
        assert mask.sum()==1000
        def mean(x):return round(float(np.mean(x[mask])),6)
        x=b['INV']
        windows.append(dict(window_s=[lo,hi],estimate_per_H=mean(x),estimate_std_per_H=round(float(x[mask].std()),6),
            id_A=mean(b['ID']),iq_A=mean(b['IQ']),speed_rpm=mean(b['SPEED']*30/pi),ud_V=mean(b['UD']),fd_A_s=mean(b['FD'])))
    out['windows']=windows
    start=t<.32
    out['startup_peak_current_vector_A']=round(float(max(np.hypot(b['ID'][start],b['IQ'][start]))),5)
    out['startup_estimate_range']=np.round([min(b['INV'][start]),max(b['INV'][start])],5).tolist()
    tr=(t>.45+1e-10)&(t<.47)
    if tr.any():out['iq_range_after_edge_A']=np.round([b['IQ'][tr].min(),b['IQ'][tr].max()],5).tolist()
    if c['speedLoop']:
        m=(t>.3)
        out['speed_range_after_start_rpm']=np.round([b['SPEED'][m].min()*30/pi,b['SPEED'][m].max()*30/pi],4).tolist()
    return out
def analyze(replay):
    results={}
    for k in cfg['cases']:
        x,y=[measure(k,j+1,tr) for j,tr in enumerate(pair(k,replay))]
        delta=max(abs(a['estimate_per_H']-b['estimate_per_H'])for a,b in zip(x['windows'],y['windows']))
        results[k]=dict(main=x,half=y,max_window_difference_per_H=round(delta,7))
    ids=['rpm'+str(r)+'_large'for r in (400,1000,1500)]
    a={k:{grid:[w['estimate_per_H']for w in results[k][grid]['windows']]for grid in ['main','half']}for k in ids}
    values=[x for z in a.values()for row in z.values()for x in row]
    assert len(values)==18 and max(abs(x-q[0]['target'])for x in values)<=q[0]['abs_tol']
    return dict(rechecked_targets=[dict(**q[0],within=True,conditions='Fig. 6 speeds. Conditional operating points and time windows in protocol.json. The 18 window means count as a single archived comparison.',estimates=a,range_per_H=[min(values),max(values)]),bandwidth()],
      inside=1,outside=1,internal_checks=results,full_paper=False,hardware=False)
if __name__=='__main__':
    if sys.argv[1:]not in (['--local'],['--replay']):raise SystemExit('Use --replay with a compatible PHIL installation, or --local for the audit traces.')
    print(json.dumps(analyze('--replay' in sys.argv),ensure_ascii=False,indent=2,allow_nan=False))
