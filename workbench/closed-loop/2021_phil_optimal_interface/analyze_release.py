"""Measure the passive resonance and the two disclosed PHIL comparison loops."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil

import numpy as np


ID = '2021_phil_optimal_interface'
GAP = ('原文图 5 所述的放大器电感与 HUT 滤波电容共振已复跑。图 6–8 的最优闭环尚缺 235/15 阶 '
       '电压控制器、原电流谐波幅相、时间戳与实验录波。NVC 增长仅适用于所述连续方框解释。')


def read(file):
    return json.loads(file.read_bytes())


def save(file,value):
    file.write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+'\n')


def transfer(spec,test,s):
    q, u = spec['table'],spec['source']
    inv = lambda cutoff: 1/(1+s/(2*np.pi*cutoff))
    delay = lambda t: np.exp(-s*t)
    amplifier = inv(q['pa_cutoff_hz'])*delay(q['sample_s']+q['plant_pa_delay_s'])
    voltage_sensor = inv(q['voltage_sensor_cutoff_hz'])*delay(q['sample_s']+q['voltage_sensor_delay_s'])
    current_filter = (inv(q['current_sensor_cutoff_hz'])*inv(u['fb_cutoff_hz'])
                      *delay(q['sample_s']+q['current_sensor_delay_s']))
    impedance = q['pa_r_ohm']+s*q['pa_l_h']
    admittance = s*q['hut_c_f']
    cvi = test['mode']=='cvi'
    kp,ki,wc = u['cvi_pr']
    baseline_kv = 0 if test['mode']=='bypass' else 1
    kv = kp+2*ki*wc*s/(s*s+2*wc*s+(2*np.pi*u['base_frequency_hz'])**2) if cvi else baseline_kv
    ff = u['kff_cvi'] if cvi else 1
    R,L = test['grid']
    coupled = q['voltage_ratio']**2 * test['scale']/q['hardware_mva'] * (R+s*L) * current_filter
    rows = np.array([[1+impedance*admittance,-amplifier*ff,-amplifier],
                     [coupled*admittance,1,0],[kv*voltage_sensor,-kv,1]],complex)
    return rows,current_filter


def independent_mode(spec,test):
    from scipy.optimize import root

    def f(x):
        s = 1000*complex(*x)
        determinant = np.linalg.det(transfer(spec,test,s)[0])
        return np.array([determinant.real,determinant.imag])

    poles = []
    for w in (13,17,20,23,26):
        solution = root(f,[.5,w],tol=1e-10)
        z = complex(*solution.x)*1000
        if np.linalg.norm(f(solution.x))<1e-8 and 10000<z.imag<24000:
            poles.append(z)
    return max(poles,key=lambda z:z.real)


def peaks(time,values,start,end):
    """Interpolate the half-cycle maxima before estimating slope and period."""
    mask = (time[1:-1]>=start)&(time[1:-1]<end)
    k = 1+np.flatnonzero(mask & (values[1:-1]>values[:-2]) & (values[1:-1]>values[2:]))
    left,mid,right = values[k-1],values[k],values[k+1]
    delta = .5*(left-right)/(left-2*mid+right)
    t = time[k]+delta*(time[k+1]-time[k])
    v = mid-.25*(left-right)*delta
    assert len(t)>15 and min(v)>0
    slope = float(np.polyfit(t,np.log(v),1)[0])
    period = float(np.polyfit(np.arange(len(t)),t,1)[0])
    return slope,float(np.pi/period)


def analyze(data,spec,test):
    p, win = spec['table'],spec['windows']
    t = data['time_s']
    limits = int(np.count_nonzero(data['LIMITy']>.5))
    if test['mode']=='passive':
        xs = np.abs(data['PCCy']-data['BRIDGE_VOLTAGEy'])
        alpha,wd = peaks(t,xs,win['passive_event_s']+.0004,win['passive_stop_s']-.001)
        w0 = float(np.hypot(alpha,wd))
        source = spec['original_comparison']
        original = source['original_rad_s']
        tol = original*source['tolerance_relative']
        return dict(clipping_samples=limits,ringdown_damped_rad_s=wd,ringdown_decay_per_s=-alpha,
            measured_resonance_rad_s=w0,independent_lc_rad_s=float(1/np.sqrt(p['pa_l_h']*p['hut_c_f'])),
            original_comparison=dict(source=source['location'],original_rad_s=original,measured_rad_s=w0,
                 tolerance_rad_s=tol,absolute_error_rad_s=abs(w0-original),within=abs(w0-original)<=tol))
    if test['mode'] in ('nvc','bypass'):
        rate,angular = peaks(t,abs(data['PCCy']),.008,.019)
        exact = independent_mode(spec,test)
        return dict(clipping_samples=limits,electrical_growth_per_s=rate,electrical_angular_rad_s=angular,
                    determinant_growth_per_s=exact.real,determinant_angular_rad_s=exact.imag,
                    exact_determinant_residual=float(abs(np.linalg.det(transfer(spec,test,exact)[0]))))
    keep = (t>=win['closed_start_s']-1e-10)&(t<win['closed_end_s']-1e-10)
    assert np.count_nonzero(keep)==round((win['closed_end_s']-win['closed_start_s'])/spec['traceStep'])
    s = 2j*np.pi*np.asarray(spec['tones'])
    rotation = np.exp(-s[:,None]*t[keep])
    at = lambda name: np.mean(rotation*data[name][keep],axis=1)
    assert np.min(abs(at('REQUESTy')))>.005 and np.min(abs(at('PA_CURRENTy')))>1e-5
    measured_v = at('PCCy')/at('REQUESTy')
    i_filter = at('ICOMPy')/at('PA_CURRENTy')
    exact, filt = [], []
    for z in s:
        matrix,h_i = transfer(spec,test,z)
        exact.append(np.linalg.solve(matrix,[0.,1.,0.])[0])
        filt.append(h_i)
    exact = np.asarray(exact)
    filt = np.asarray(filt)
    return dict(clipping_samples=limits,Hertz=spec['tones'],
        voltage_ratio=np.abs(measured_v).tolist(),voltage_phase_deg=np.angle(measured_v,deg=True).tolist(),
        independent_voltage_ratio=np.abs(exact).tolist(),independent_voltage_phase_deg=np.angle(exact,deg=True).tolist(),
        current_feedback_magnitude=np.abs(i_filter).tolist(),current_feedback_phase_deg=np.angle(i_filter,deg=True).tolist(),
        independent_current_feedback_phase_deg=np.angle(filt,deg=True).tolist(),
        max_voltage_transfer_error=float(np.max(abs(measured_v-exact))),
        max_current_phase_error_deg=float(np.max(abs(np.angle(i_filter/filt,deg=True)))))


def internal(row,spec):
    x,checks = row['measurements'],spec['internal']
    mode = row['case']['mode']
    checks_ok = all(not d['clipping_samples'] for d in x.values())
    if mode=='passive':
        values = [d['measured_resonance_rad_s'] for d in x.values()]
        return checks_ok and max(values)-min(values)<=checks['max_paired_resonance_rad_s'] and all(
            abs(d['measured_resonance_rad_s']-d['independent_lc_rad_s'])<checks['passive_frequency_rad_s'] for d in x.values())
    if mode in ('nvc','bypass'):
        return checks_ok and all(
            d['electrical_growth_per_s']*d['determinant_growth_per_s']>0 and
            abs(d['determinant_growth_per_s']-d['electrical_growth_per_s'])<80 and
            abs(d['determinant_angular_rad_s']-d['electrical_angular_rad_s'])<450 for d in x.values())
    for env in ('installed','locked'):
        pair = [np.array(x[env+'/'+grid]['voltage_ratio']) for grid in ('base','half')]
        checks_ok = checks_ok and max(abs(pair[0]-pair[1]))<=checks['max_paired_voltage_error']
    return checks_ok and all(d['max_voltage_transfer_error']<=checks['max_voltage_transfer_error'] and
                             d['max_current_phase_error_deg']<=checks['max_current_phase_error_deg'] for d in x.values())


def gather(work,spec,test):
    measurements, receipts = {}, {}
    for env in ('installed','locked'):
        directory = work/env/test['key']
        receipt = read(directory/'circuit-check.json')
        assert receipt['identical'] and receipt['sha256']==sha256((directory/receipt['project']).read_bytes()).hexdigest()
        receipts[env] = receipt
        for grid,name in [('base','traces.csv'),('half','refined_traces.csv')]:
            raw = np.genfromtxt(directory/name,delimiter=',',names=True)
            measurements[env+'/'+grid] = analyze(raw,spec,test)
    return dict(case=test,measurements=measurements,receipts=receipts)


def figure(work,spec,rows,file):
    import matplotlib.pyplot as plt

    f,ax = plt.subplots(2,2,figsize=(12.2,8.4),layout='constrained')
    f.patch.set_facecolor('#f0f6fa')
    f.suptitle('Measured response of the PHIL amplifier and interface',fontsize=17,
               weight='bold',color='#17384d')
    colors = ['#244b7f','#087f74','#ae593b']
    for axes in ax.flat:
        axes.grid(alpha=.65,color='#cfdce6')
        axes.set_axisbelow(True)
        axes.spines[['top','right']].set_visible(False)
    x = np.genfromtxt(work/'installed/resonance/traces.csv',delimiter=',',names=True)
    t = (x['time_s']-spec['windows']['passive_event_s'])*1000
    ax[0,0].plot(t,x['PCCy'],color=colors[0],lw=1.6,label='HUT capacitor')
    ax[0,0].plot(t,x['BRIDGE_VOLTAGEy'],color='#728396',lw=1.3,ls=':',label='Amplifier step')
    ax[0,0].set(xlim=(-.25,4.5),title='Table IV passive ring-down',xlabel='Time after step (ms)',ylabel='Voltage (V)')
    ax[0,0].legend(fontsize=8)
    for index,key in enumerate(['cvi-near','cvi-remote','cvi-remote-literal-current-gain']):
        row = rows[key]['measurements']['installed/base']
        h = row['Hertz']
        label = ['CVI · near grid','CVI · remote grid','CVI · remote, literal Table IV gain'][index]
        ax[0,1].plot(h,row['voltage_ratio'],color=colors[index],label=label,lw=1.6,marker='.')
        ax[0,1].scatter(h,row['independent_voltage_ratio'],s=24,marker='+',color=colors[index],alpha=.85)
    ax[0,1].set(title='CVI · output voltage and independent node solve',xlabel='Frequency (Hz)',ylabel='PCC / requested voltage')
    ax[0,1].legend(fontsize=8)
    curves = [('nvc-near',colors[0],'NVC unity feedback · near','-'),
              ('nvc-remote',colors[1],'NVC unity feedback · remote','-'),
              ('bypass-near',colors[0],'Voltage feedback bypass · near','--'),
              ('bypass-remote',colors[1],'Voltage feedback bypass · remote','--')]
    for key,color,label,style in curves:
        n = np.genfromtxt(work/'installed'/key/'traces.csv',delimiter=',',names=True)
        def blocks(values):
            count = len(values)//40
            return values[:40*count].reshape(count,40)
        t_ms = blocks(n['time_s']).mean(1)*1000
        envelope = np.max(abs(blocks(n['PCCy'])),axis=1)
        ax[1,0].semilogy(t_ms,np.maximum(envelope,1e-8),color=color,lw=1.6,ls=style,label=label)
    ax[1,0].set(xlim=(2,20),title='NVC and bypass · post-pulse envelope',xlabel='Time (ms)',ylabel='Peak PCC voltage (V)')
    ax[1,0].legend(fontsize=8)
    h = rows['cvi-remote']['measurements']['installed/base']
    ax[1,1].plot(h['Hertz'],h['current_feedback_phase_deg'],lw=2,color=colors[0],label='Workbench')
    ax[1,1].scatter(h['Hertz'],h['independent_current_feedback_phase_deg'],color=colors[2],marker='+',
                   label='Sensor, delays and 800 Hz filter')
    ax[1,1].set(title='CVI · phase of the feedback-current path',xlabel='Frequency (Hz)',ylabel='Phase (°)')
    ax[1,1].legend(fontsize=8)
    f.savefig(file,dpi=175,facecolor=f.get_facecolor())
    plt.close(f)


def main(work):
    spec = read(work/'projects/protocol.json')
    out = Path(__file__).resolve().parent/'diagnostics'/ID
    out.mkdir(parents=True,exist_ok=True)
    rows = {}
    original = []
    verified = []
    for test in spec['cases']:
        key = test['key']
        row = gather(work,spec,test)
        row['internally_verified'] = bool(internal(row,spec))
        rows[key] = row
        core = row['measurements']['installed/base']
        print(key,row['internally_verified'],{k:v for k,v in core.items() if not isinstance(v,list)})
        if test['mode']=='passive':
            original.extend(m['original_comparison']['within'] for m in row['measurements'].values())
        if not row['internally_verified']:
            continue
        verified.append(key)
        r = row['receipts']['installed']
        dest = Path(__file__).resolve().parents[2]/'cases'/ID/key
        dest.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(work/'installed'/key/r['project'],dest/r['project'])
        save(dest/'receipt.json',dict(**r,observations=core,halfStep=row['measurements']['installed/half'],
                                      next_evidence=GAP))
    save(out/'comparisons.json',dict(cases=rows,original_registered_unique=1,original_grid_observations=len(original),
                                     original_grid_passes=sum(original),scope=GAP))
    shutil.copyfile(work/'projects/protocol.json',out/'protocol.json')
    figure(work,spec,rows,out/'native.png')
    save(out/'status.json',dict(doi=spec['doi'],ready=False,full_paper=False,verified=verified,
                                original_test_passed=all(original),next=GAP))


def classify_export(protocol,case,traces):
    spec = read(protocol)
    test = next(c for c in spec['cases'] if c['key']==case)
    results = {}
    for k in ('original','half'):
        rows = read(traces/(k+'.json'))
        names = ['time_s',*(name.replace('.','') for name in rows['names'])]
        trace = np.rec.fromarrays(np.asarray(rows['rows']).T,names=names)
        results[k] = analyze(trace,spec,test)
    print(json.dumps(results,indent=2,allow_nan=False))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path,nargs='?')
    parser.add_argument('--protocol',type=Path,default=Path('protocol.json'))
    parser.add_argument('--case')
    parser.add_argument('--traces',type=Path)
    args = parser.parse_args()
    if args.case and args.traces and not args.work:
        classify_export(args.protocol,args.case,args.traces)
    elif args.work and not (args.case or args.traces):
        main(args.work)
    else:
        parser.error('Use --case KEY --traces DIRECTORY to assess an exported circuit.')
