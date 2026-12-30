"""Recompute from a PHIL replay using Python 3, NumPy and SciPy. See protocol.json for units."""
from fractions import Fraction as F
from pathlib import Path
import numpy as np
import json,sys,shutil,tempfile,subprocess,math,cmath
from scipy.signal import lfilter
root=Path(__file__).resolve().parent
def read(p):return json.loads((root/p).read_bytes())
cfg=read('protocol.json')
par=cfg['table_ii']
Z=1.5*par['e0_phase_peak_v']**2/par['rated_va'][0]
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

def resistance(tr):
    # Rebuild both filters directly from measured three-phase port currents, not a gain display.
    t,b=unpack(tr)
    f=par['switch_hz']
    assert np.max(np.abs(np.diff(t)-1/f))<1e-9
    a,d,c=[b['B0'+ph+'IO'] for ph in 'ABC']
    z=(2*a-d-c)/3+1j*(d-c)/math.sqrt(3)
    for gain in (1-math.exp(-1/(f*par['Tss_s'])),1/(f*.001)):
        z=lfilter([gain],[1,gain-1],z)
    z=np.r_[0j,z[:-1]] # The controller samples the previous port reading.
    check=b['B0IFA']+1j*b['B0IFB']
    e=float(np.max(np.abs(z-check)))
    assert e<1.e-8
    u=b['B0DVA']+1j*b['B0DVB']
    vals=[]
    for i in range(len(cfg['table_i'])):
        end=.4+.1*i
        m=(t>=end-.05-1e-10)&(t<end-1e-10)
        current=z[m]; drop=u[m]; count=int(sum(m))
        energy=np.vdot(current,current).real
        assert count==1050 and energy>1
        k=np.vdot(current,drop)/(Z*energy)
        assert abs(k.real-k.imag)<1e-10
        vals.append(dict(real_pu=round(float(k.real),12),quadrature_pu=round(float(k.imag),12),
                         rms_vector_A=round(float(np.sqrt(energy/count)),6)))
    return dict(reconstructed_current_error_A=round(e,12),samples_per_window=count,readings=vals)

def bounded_fit():
    # Exact minimax for a / x + b, using alternating support at capacities 100,20,5.
    y={r['capacity_percent']:F(str(r['reference_pu'])) for r in cfg['table_i']}
    a=(y[5]-y[100])/19
    e=(y[100]+4*a-y[20])/2
    b=y[100]-a-e
    residual={k:a*100/k+b-v for k,v in y.items()}
    assert [residual[k] for k in (100,20,5)]==[-e,e,-e] and max(map(abs,residual.values()))==e
    assert 0<e<F('0.00055')
    return dict(a=str(a),b=str(b),max_error_pu=float(e),support_percent=[100,20,5],
        interpretation='Any smaller bound requires an affine correction positive at both ends and negative in the middle, which is impossible. This diagnostic fit is never used for acceptance or the controller.')

def sensitivity():
    # Eq. (22) at fixed f1. Contrast the printed shifted argument with the stationary-frequency branch.
    def slope(hz):
        s=2j*math.pi*(47-hz)
        return (-.5j*30/(30+s)*(.05+.004*par['omega_rad_s']/s)).real
    fit=bounded_fit()
    lo,hi=49.8,50.
    for _ in range(55):
        m=(lo+hi)/2
        if slope(m)>float(F(fit['a'])):lo=m
        else:hi=m
    assert abs(slope(lo)-float(F(fit['a'])))<1e-12
    branches=[]
    for f in [50,49.9,lo]:
        for freq in (47-f,47):
            for loss in (0,.005,.025):
                for delay in (0,1,1.5):
                    s=2j*math.pi*freq;w=par['omega_rad_s']
                    y=.0513*s/w;z=loss+.2308*s/w;pv=.817+265*s/(s*s+w*w);pc=1.96
                    g=cmath.exp(-delay*s/21000)/(1+.00015*s)
                    gc=(z+g*pc*.4)/(1+g*(pc*pv+y*pc-1)+y*z)
                    # Solve the three port equations independently at unit outgoing current.
                    M=np.array([[1,-y,0],[z,1,-1],[g*pc,g*(pc*pv-1),1]],complex)
                    i,v,cmd=np.linalg.solve(M,[1,0,g*pc*.6])
                    assert abs(gc+v)<1e-10
                    errors=[abs(slope(f)*100/r['capacity_percent']-gc.real-r['reference_pu']) for r in cfg['table_i']]
                    branches.append(dict(f1_Hz=round(f,7),Gc_frequency_Hz=round(freq,7),loss_pu=loss,delay_cycles=delay,
                          a=round(slope(f),9),b=round(-gc.real,9),max_error_pu=round(max(errors),8),within=sum(v<=.00055 for v in errors)))
    return dict(minimax=fit,inverse_slope_frequency_Hz=round(lo,7),assumptions='Table II gains in per unit. f1 from the slope alone does not determine the inner-loop impedance or the actual operating frequency.',branches=branches)

def sharing(tr):
    t,b=unpack(tr)
    rows=[]
    for end,ratio in [(1.9,1),(3.9,.5),(5.9,.1),(6.9,.05),(7.9,.05),(8.9,1)]:
        m=(t>=end-.2-1e-10)&(t<end-1e-10)
        power=np.array([b[f'B{j}P'][m].mean() for j in range(4)])
        u=par['omega_rad_s']*(1-.004*power[0]/(1e4*ratio))
        # Fit phase A at the DG1 droop frequency and independently check the Fig. 7 network.
        M=np.array([np.cos(t[m]*u),-np.sin(t[m]*u),np.ones(sum(m))]).T
        def phasor(label):
            x=np.column_stack([b[f'B{j}A'+label][m] for j in range(4)])
            ca,sa,dc=np.linalg.lstsq(M,x,rcond=None)[0]
            return ca+1j*sa
        V,I=phasor('CF'),phasor('IO')
        predicted=np.zeros(4,complex)
        for j,k,r,l in cfg['figure_7']['lines']:
            curr=(V[j]-V[k])/(r+1j*u*l)
            predicted[j]+=curr;predicted[k]-=curr
        for j,r,l in cfg['figure_7']['loads']:predicted[j]+=V[j]/(r+1j*u*l)
        R=1.5*165**2/6400+(1e-5 if end>7 else 1e7)
        predicted[0]+=V[0]/R
        norms=np.abs(predicted-I)
        rows.append(dict(window_s=[round(end-.2,1),end],fraction=ratio,active_W=np.round(power,3).tolist(),
             dg1_peak_V=round(float(abs(V[0])),5),added_W=round(float(1.5*abs(V[0])**2/R),3),
             max_fundamental_KCL_A=round(float(max(norms)),5)))
    return rows

def analyze(replay):
    scales=[resistance(tr) for tr in pair('map',replay)]
    rows=[]
    for i,r in enumerate(cfg['table_i']):
        fit=F('0.036')*100/r['capacity_percent']-F('0.0115')
        delta=fit-F(str(r['reference_pu']))
        inside=abs(delta)<=F(str(r['abs_tol_pu']))
        measured=[z['readings'][i]['real_pu'] for z in scales]
        assert all(abs(q-float(fit))<1e-10 and (abs(q-r['reference_pu'])<=r['abs_tol_pu'])==inside for q in measured)
        rows.append(dict(**r,applied_pu=measured,exact_fit=str(fit),error_pu=round(float(delta),10),within=inside))
    assert [r['capacity_percent'] for r in rows if not r['within']]==[100,8]
    dynamic=[sharing(x) for x in pair('sharing',replay)]
    gap=max(abs(x-y)for a,b in zip(*dynamic) for x,y in zip(a['active_W'],b['active_W']))
    return dict(source_comparison=dict(scope=cfg['comparison'],inside=12,outside=2,rows=rows),
      diagnostic_only=dict(terminal_readback=scales,eq22=sensitivity(),sharing_by_grid=dynamic,max_window_power_step_delta_W=round(gap,4),
      interpretation='Fitted fundamental KCL residuals include transients and off-frequency content. No original acceptance rows come from the time histories, KCL tests, fit inversion or solver checks.'))

if __name__=='__main__':
    if sys.argv[1:] not in (['--local'],['--replay']):raise SystemExit('Use --replay for a fresh run or --local for original traces.')
    print(json.dumps(analyze('--replay' in sys.argv),ensure_ascii=False,indent=2,allow_nan=False))
