"""Solve the switched LCL network independently and locate peaks from the reopened circuits."""
from pathlib import Path
import argparse,json,shutil,tempfile,subprocess
import numpy as np
from scipy.linalg import expm
root=Path(__file__).resolve().parent
def read(f):return json.loads((root/f).read_bytes())
cfg=read('protocol.json');cases=cfg['cases'];S=cfg['settings'];P=cfg['published']
E=P['phase_v_rms']*np.sqrt(2);dc=P['dc_v'];ts=1/P['sample_hz']
w=2*np.pi*P['fundamental_hz'];frame=np.exp(2j*np.pi*np.arange(3)/3)
L=P['l1_h'];C=P['c_f'];G=P['lg_h'];interval=S['observation_s']
legs=2*dc*frame/3
def propagator(l2,r):
    # State order: converter current, capacitor voltage, line current.
    a=np.array([[-r/L,-1/L,0],[1/C,0,-1/C],[0,1/l2,-r/l2]])
    b=np.array([1/L,0,0]);grid=np.array([0,0,-E/l2]);step=expm(a*ts)
    node,vec=np.linalg.eig(a)
    scale=vec*np.linalg.solve(vec,b)
    den=node.copy();den[np.abs(node)<1e-7]=1.
    def integrated(dt):
        vals=np.expm1(node[:,None]*dt)/den[:,None]
        vals[np.abs(node)<1e-7,:]=dt
        return (scale@vals).real
    response=np.linalg.solve(1j*w*np.eye(3)-a,grid)
    feed=response*np.exp(1j*w*ts)-step@response
    return step,integrated,feed
def ideal_switched(c):
    # Exact state propagation over a half carrier. No PHIL data enters this solver.
    l2=P['l2_h'];r=c['r'];g0,k0,forcing=propagator(l2+2*G,r);g1,k1,_=propagator(l2,r)
    common=np.array([0,E,0],complex);diff=common*0
    n0=round(S['settle_s']/ts);count=round(interval/ts)
    times=np.empty((count,6));changes=np.empty_like(times,dtype=complex)
    command=np.array([E,E],complex)
    signs=np.repeat([1.,1. if c['phase']==0 else -1.],3)
    limit=0
    for n in range(n0+count):
        t=n*ts;carrier=signs*(-1)**n
        duty=.5+(command[:,None]*frame.conjugate()).real.ravel()/dc
        limit=max(limit,float(np.max(np.abs(duty-.5))))
        assert 0<min(duty) and max(duty)<1
        dt=ts*(.5+carrier*(duty-.5))
        edge=np.tile(legs,2)*carrier
        if n>=n0:
            times[n-n0]=(n-n0+1)*ts-dt
            changes[n-n0]=edge
        v=E*np.exp(1j*w*t)
        cmd=v+c['kp']*(1j*w*C*v-common[0])+c['gv']*(common[1]-v)
        cmd+=.5*dc*c['probe']*np.exp(2j*np.pi*c['hz']*t)
        delta=-c['kp']*diff[0]+c['gv']*diff[1]
        command=np.array([cmd+delta,cmd-delta])
        common=g0@common+forcing*np.exp(1j*w*t)+k0(dt)@edge*.5
        diff=g1@diff+k1(dt)@(edge*np.repeat([.5,-.5],3))
    if not c['hz']:return dict(max_duty_excursion=limit)
    # Exact line spectrum from switching times and the LCL network transfer.
    def lines(f):
        s=2j*np.pi*f
        u=(changes*np.exp(-s*times)).sum(axis=0).reshape(2,3).sum(axis=1)/(s*interval)
        def transfer(ell):
            z1=s*L+r;z2=s*ell+r
            return 1/(z1+z2+s*C*z1*z2)
        cm=transfer(l2+2*G)*(u[0]+u[1])/2
        dm=transfer(l2)*(u[0]-u[1])/2
        return dict(common_A=abs(cm),differential_A=abs(dm))
    side=c['hz']+P['fundamental_hz']+P['carrier_hz']
    return dict(side_hz=side,injection=lines(c['hz']),sideband=lines(-side),max_duty_excursion=limit)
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
def wave(tr):
    assert tr['names']==[f'{prefix}{j}{k}.y'for j in (1,2)for k in 'ABC' for prefix in ('L','OUT','SW')]
    a=np.asarray(tr['rows']);rate=round(1/(a[1,0]-a[0,0]))
    assert rate==144000 and len(a)==40321 and np.isfinite(a).all()
    n=round(rate*interval);a=a[-n:]
    assert np.max(abs(np.diff(a[:,0])*rate-1))<1e-9
    abc=a[:,1:].reshape(n,2,3,3)
    assert np.all(np.min(abc[:,:,:,2],axis=0)<1) and np.all(np.max(abc[:,:,:,2],axis=0)>599)
    return a[:,0],abc,np.einsum('tkpx,p->tkx',abc,frame)*2/3
def spectrum(z):
    return np.fft.fft(z,axis=0)/len(z)
bins=np.arange(-round(P['sample_hz']/2*interval)+1,0)
df=round(1/interval);assert df==5
def peak(arr):
    j=np.argsort(abs(arr[bins]))
    return int(bins[j[-1]])*df
def bridge(f,r):
    s=2j*np.pi*np.fft.fftfreq(len(f),1/144000)
    return (s*L+r)*f[:,0]+(s*P['l2_h']+r)*f[:,1]
def inspect(tr,c,off):
    t,x,z=wave(tr)
    cm=spectrum(z.mean(axis=1));dm=spectrum((z[:,0]-z[:,1])/2)
    out=dict(i1_peak_A=np.max(abs(x[:,:,:,0])),fundamental_A=abs(cm[10,1]),max_negative_differential_A=max(abs(dm[bins,1])))
    if not c['hz']:return out,dm
    # Blind peak search across the entire negative sequence inside Nyquist.
    # Do not use the formula, supplied probe or archived answers to choose these frequencies.
    carrier_counts=np.sum(np.diff(x[:,:,:,2],axis=0)>300,axis=0)
    assert np.all(carrier_counts==round(P['carrier_hz']*interval))
    common_probe=peak(cm[:,0])
    top=peak(dm[:,1])
    v=bridge(dm-off,c['r'])
    vtop=peak(v)
    detected=-top if c['phase']==180 else P['carrier_hz']+P['fundamental_hz']+c['hz']
    row=-detected//df
    out.update(measured_probe_hz=common_probe,
        sideband_index_hz=detected if c['phase']==180 else None,
        differential_signed_hz=top if c['phase']==180 else None,
        bridge_difference_signed_hz=vtop if c['phase']==180 else None,
        carrier_counts=carrier_counts.tolist(),
        injection_common_A=abs(cm[c['hz']//df,1]),sideband_differential_A=abs(dm[row,1]),
        sideband_common_A=abs(cm[row,1]),background_A=abs(off[row,1]),
        terminal_difference_V=abs(v[row]))
    return out,dm
def reference():
    return {k:ideal_switched(c) for k,c in cases.items()}
def analyze(replay=False):
    data={};background={}
    def base(c):return c['phase'],c['kp'],c['gv'],c['r']
    for k in ('same0','anti0','damping0'):
        background[base(cases[k])]=[];data[k]=[]
        for tr in pair(k,replay):
            q,b=inspect(tr,cases[k],None);data[k].append(q);background[base(cases[k])].append(b)
    ref=reference()
    for k,c in cases.items():
        if not c['hz']:continue
        data[k]=[inspect(tr,c,b)[0] for tr,b in zip(pair(k,replay),background[base(c)])]
        for q in data[k]:
            assert q['measured_probe_hz']==c['hz']
    results=[]
    for row,k in zip(cfg['archived'],['anti3400','anti2700']):
        archived=row['source_value'];tol=row['tolerance_abs'];assert tol==0
        readings=[x['sideband_index_hz']for x in data[k]]
        errors=[v-archived for v in readings]
        assert all(-x['bridge_difference_signed_hz']==x['sideband_index_hz'] for x in data[k])
        results.append(dict(row_id=row['row_id'],case=k,source='Eq. (4) and Fig. 3(c), p. 4, using probes from discussion of Fig. 10(b)',
            reported=archived,tolerance_abs=tol,independent=ref[k]['side_hz'],estimated=readings,errors=errors,passed=[e==0 for e in errors]))
    return dict(reference=ref,measurements=data,source_comparisons=results,record_rate_hz=144000,bin_spacing_hz=df,
        untested='Fig. 10(b) eigenvalue crossings, sideband instability and hardware. The probe frequencies are inputs, not measured crossings. No continuous-frequency precision is inferred from a grid match.',
        scope='The two reported values are derived line indices, not two independent measured frequencies in the paper. The terminal voltage estimate uses differential KVL after removing the no-probe spectrum. Recorded gate values alone alias at this cadence. Each subtraction uses a matching zero-injection control.')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    g=ap.add_mutually_exclusive_group();g.add_argument('--local',action='store_true');g.add_argument('--replay',action='store_true')
    args=ap.parse_args()
    print(json.dumps(analyze(args.replay) if args.local or args.replay else reference(),indent=2,allow_nan=False))
