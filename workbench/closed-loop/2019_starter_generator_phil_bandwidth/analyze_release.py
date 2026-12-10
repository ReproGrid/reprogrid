"""Recover q-axis return ratios from the ISGE workbench traces."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil

import numpy as np


ID = '2019_starter_generator_phil_bandwidth'
GAP = ('原文表 I 的滤波支路和 Fig. 11/§IV 的冻结 q 轴电流环已核对。完整三相开关、'
       '速度与机械耦合、DSP 时序、实际母线与台架录波待补。')


def read(file):
    return json.loads(file.read_bytes())


def save(file, value):
    file.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False)+'\n')


def independent(protocol, case, frequencies):
    """Solve the two physical branch quantities, current and bridge differential voltage."""
    p, spec = protocol['table'], protocol['settings']
    tc, te = protocol['cutPeriod'], protocol['emulatorPeriod']
    tf = spec['current_filter_us']*1e-6
    wc = 2*np.pi*spec['cut_design_bandwidth_hz']
    mode = case['mode']
    values = []
    for s in 2j*np.pi*frequencies:
        z_machine = p['stator_r_ohm']+s*p['ldq_h']
        z_filter = p['interface_r_ohm']+s*p['interface_l_h']
        sense = 1/(1+s*tf)
        cut_forward = np.exp(-s*tc/2)
        cut_feedback = np.exp(-s*tc)*sense
        cut_pi = wc*z_machine/s
        if mode == 'machine':
            values.append(cut_pi*cut_feedback*cut_forward/z_machine)
            continue
        isge_pi = 2*np.pi*case['hz']*z_filter/s
        isge_forward = np.exp(-s*(te/2+case.get('extraDelay',0)))
        isge_feedback = np.exp(-s*te)*sense
        if mode == 'inner':
            values.append(isge_pi*isge_forward*isge_feedback/z_filter)
            continue
        # Apply unit CUT effort to the two bridge commands, then close the emulator's current feedback.
        matrix = [[z_filter,-1], [isge_forward*isge_pi*isge_feedback,1]]
        forcing = [0,cut_forward-isge_forward+isge_forward*isge_pi/z_machine]
        current, _ = np.linalg.solve(matrix,forcing)
        values.append(cut_pi*cut_feedback*current)
    return np.asarray(values)


def crossing(f, ratio):
    logmag = np.log(np.abs(ratio))
    k, = np.flatnonzero((logmag[:-1] >= 0) & (logmag[1:] < 0))
    frac = -logmag[k]/(logmag[k+1]-logmag[k])
    hertz = float(np.exp(np.log(f[k])+frac*np.log(f[k+1]/f[k])))
    degrees = np.rad2deg(np.unwrap(np.angle(ratio)))
    return hertz, float(180+degrees[k]+frac*(degrees[k+1]-degrees[k]))


def capture(data, protocol, case):
    inner = case['mode']=='inner'
    f = np.array(protocol['innerTones' if inner else 'outerTones'])
    t = data['time_s']
    window = data[(t>=protocol['analysisStart']-1e-10)&(t<protocol['stop']-1e-10)]
    expected_samples = round((protocol['stop']-protocol['analysisStart'])/protocol['traceStep'])
    assert len(window)==expected_samples
    wave = np.exp(-2j*np.pi*f[:,None]*window['time_s'])
    port = window['INNER_ERRORy' if inner else 'INJECTED_PORTy']
    response = window['INNER_RETURNy'] if inner else -window['CUT_RETURNy']
    injected = np.mean(wave*port,axis=1)
    assert np.min(np.abs(injected))>1e-6
    ratio = np.mean(wave*response,axis=1)/injected
    exact = independent(protocol,case,f)
    error = ratio/exact
    hertz, margin = crossing(f, ratio)
    analytic_hertz, analytic_margin = crossing(f,exact)
    limits = [name for name in data.dtype.names if name.endswith('LIMITy')]
    n_clipped = sum(int(np.count_nonzero(data[name]>.5)) for name in limits)
    assert limits and np.isfinite(ratio).all()
    return {
        'frequency_Hz': f.tolist(),
        'gain_dB': (20*np.log10(np.abs(ratio))).tolist(),
        'phase_deg': np.rad2deg(np.unwrap(np.angle(ratio))).tolist(),
        'analytic_gain_dB': (20*np.log10(np.abs(exact))).tolist(),
        'analytic_phase_deg': np.rad2deg(np.unwrap(np.angle(exact))).tolist(),
        'crossover_Hz': hertz, 'phase_margin_deg': margin,
        'analytic_crossover_Hz': analytic_hertz, 'analytic_phase_margin_deg': analytic_margin,
        'maximum_error_dB': float(np.max(np.abs(20*np.log10(np.abs(error))))),
        'maximum_phase_error_deg': float(np.max(np.abs(np.angle(error,deg=True)))),
        'clipping_samples': n_clipped, 'max_abs_current_A': float(np.max(np.abs(window['MEASy']))),
    }


def evaluate(case, protocol, replay, reference):
    limit = protocol['originalTolerance']
    key = case['key']
    observed = replay['crossover_Hz']
    expected = protocol['settings']
    if key == 'machine':
        original, tol = expected['cut_design_bandwidth_hz'], limit['machine_Hz']
        location = 'Section IV-A: designed converter-under-test current-loop bandwidth'
    elif key == 'emulator-inner':
        original, tol = expected['hardware_design_emulator_hz'], limit['emulator_inner_Hz']
        location = 'Section IV-A: designed ISGE current-loop bandwidth'
    elif key == 'isge-1100':
        original, tol = reference, reference*limit['fractional_crossover_deviation']
        location = 'Fig. 11 / Section IV-A: registered deviation from the original-machine current loop'
    else:
        return {}
    return dict(source=location, reference_Hz=original, measured_Hz=observed,
                absolute_error_Hz=abs(observed-original), registered_tolerance_Hz=tol,
                within_tolerance=abs(observed-original)<=tol)


def capture_project(work, protocol, case):
    directories = [work/env/case['key'] for env in ('installed','locked')]
    measurements, receipts = {}, {}
    for directory in directories:
        env = directory.parent.name
        record = read(directory/'circuit-check.json')
        assert record['identical'] and record['sha256']==sha256((directory/record['project']).read_bytes()).hexdigest()
        receipts[env] = record
        for grid, filename in [('base','traces.csv'),('half','refined_traces.csv')]:
            data = np.genfromtxt(directory/filename, delimiter=',', names=True)
            measurements[env+'/'+grid] = capture(data,protocol,case)
    return dict(case=case, measurements=measurements, receipts=receipts)


def checks(row, tolerances):
    measured = row['measurements']
    ok = {key: dict(
        magnitude=m['maximum_error_dB']<=tolerances['max_magnitude_error_dB'],
        phase=m['maximum_phase_error_deg']<=tolerances['max_phase_error_deg'],
        not_limited=m['clipping_samples']==0,
    ) for key,m in measured.items()}
    for env in ('installed','locked'):
        first, second = (measured[env+'/'+grid]['crossover_Hz'] for grid in ('base','half'))
        ok[env+'/paired'] = {'crossing':abs(first-second)<=tolerances['max_paired_crossover_Hz']}
    return ok


def figure(work, results, output):
    import matplotlib.pyplot as plt

    styles = {'machine':'#182f44','isge-350':'#a74933','isge-600':'#cd8e35','isge-1100':'#00877c',
              'isge-1100-delay50':'#7261a3'}
    labels = {'machine':'Original machine circuit','isge-350':'ISGE 350 Hz','isge-600':'ISGE 600 Hz',
              'isge-1100':'ISGE 1100 Hz','isge-1100-delay50':'1100 Hz + 50 μs (sensitivity)'}
    fig,axes = plt.subplots(2,2,figsize=(12.5,8.4),layout='constrained')
    fig.patch.set_facecolor('#f0f5f8')
    fig.suptitle('Current-loop bandwidth in the starter–generator emulator',
                 fontsize=17,weight='bold',color='#183247')
    for ax in axes.flat:
        ax.grid(color='#d2dde7',alpha=.75)
        ax.set_axisbelow(True)
        ax.spines[['top','right']].set_visible(False)
    base = lambda key: results[key]['measurements']['installed/base']
    for key,color in styles.items():
        row = base(key)
        for ax,field in zip(axes[0],('gain_dB','phase_deg')):
            ax.semilogx(row['frequency_Hz'],row[field],color=color,lw=2,label=labels[key])
    axes[0,0].axhline(0,color='#536078',ls=':',lw=1)
    axes[0,0].set(title='CUT return ratio · measured gain',ylabel='Magnitude (dB)',xlabel='Frequency (Hz)')
    axes[0,1].set(title='CUT return ratio · measured phase',ylabel='Phase (°)',xlabel='Frequency (Hz)')
    axes[0,1].legend(fontsize=8,loc='lower left')
    designs = [350,400,600,800,1000,1100]
    workbench = [base('isge-'+str(x))['crossover_Hz'] for x in designs]
    analytic = [base('isge-'+str(x))['analytic_crossover_Hz'] for x in designs]
    nominal = base('machine')['crossover_Hz']
    axes[1,0].axhspan(nominal*.95,nominal*1.05,color='#c8e4df',alpha=.65,label='Registered ±5% at 1100 Hz')
    axes[1,0].axhline(nominal,color=styles['machine'],ls=':',label='Measured machine crossover')
    axes[1,0].scatter(designs,workbench,color=styles['isge-1100'],zorder=4,label='Electrical replay')
    axes[1,0].scatter(designs,analytic,marker='+',s=65,color='#172d40',zorder=5,label='Independent node solve')
    axes[1,0].set(title='Changing emulator design bandwidth',xlabel='ISGE design bandwidth (Hz)',ylabel='CUT crossover (Hz)')
    axes[1,0].legend(fontsize=8,loc='lower right')
    for key in ('machine','isge-1100','isge-1100-delay50'):
        z = np.genfromtxt(work/'installed'/key/'traces.csv',delimiter=',',names=True)
        keep = (z['time_s']>=.15)&(z['time_s']<.18)
        axes[1,1].plot((z['time_s'][keep]-.15)*1000,1000*z['MEASy'][keep],
                       color=styles[key],lw=1.6,label=labels[key])
    axes[1,1].set(title='Electrical replay · shared branch current',xlabel='Time within measurement window (ms)',ylabel='Current perturbation (mA)')
    axes[1,1].legend(fontsize=8,loc='upper right')
    fig.savefig(output,dpi=172,facecolor=fig.get_facecolor())
    plt.close(fig)


def run(work):
    protocol = read(work/'projects'/'protocol.json')
    results = {case['key']:capture_project(work,protocol,case) for case in protocol['cases']}
    reference = results['machine']['measurements']
    for key,row in results.items():
        row['internal_checks'] = checks(row,protocol['internal'])
        row['source_comparisons'] = {grid:evaluate(row['case'],protocol,m,reference[grid]['crossover_Hz'])
                                     for grid,m in row['measurements'].items()}
        active = row['measurements']['installed/base']
        print(key,round(active['crossover_Hz'],4),round(active['phase_margin_deg'],4),
              round(active['maximum_error_dB'],4),round(active['maximum_phase_error_deg'],4),
              active['clipping_samples'],row['source_comparisons']['installed/base'].get('within_tolerance'))
    source = [record for v in results.values() for record in v['source_comparisons'].values() if record]
    path = Path(__file__).resolve().parent/'diagnostics'/ID
    path.mkdir(parents=True,exist_ok=True)
    save(path/'comparisons.json',dict(cases=results,registered_original_observations=len(source),
         registered_passed=sum(x['within_tolerance'] for x in source)))
    shutil.copyfile(work/'projects'/'protocol.json',path/'protocol.json')
    figure(work,results,path/'native.png')
    verified = []
    for key,row in results.items():
        if not all(test for g in row['internal_checks'].values() for test in g.values()):
            continue
        record = row['receipts']['installed']
        dest = Path(__file__).resolve().parents[2]/'cases'/ID/key
        dest.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(work/'installed'/key/record['project'],dest/record['project'])
        save(dest/'receipt.json',dict(**record,observations=row['measurements']['installed/base'],
                    halfStep=row['measurements']['installed/half'],original_comparisons=row['source_comparisons'],
                    next_evidence=GAP))
        verified.append(key)
    save(path/'status.json',dict(doi=protocol['doi'],replayed=len(results),internally_verified=verified,
         original_observations_passed=sum(x['within_tolerance'] for x in source),original_observations_total=len(source),
         ready=False,full_paper=False,next=GAP))


def verify_export(protocol, case_key, directory):
    spec = read(protocol)
    case = next(x for x in spec['cases'] if x['key']==case_key)
    rows = {}
    for grid in ('original','half'):
        raw = read(directory/(grid+'.json'))
        names = ['time_s',*(f.replace('.','') for f in raw['names'])]
        data = np.rec.fromarrays(np.asarray(raw['rows']).T,names=names)
        rows[grid] = capture(data,spec,case)
    print(json.dumps(rows,indent=2,allow_nan=False))


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('work',nargs='?',type=Path)
    cli.add_argument('--protocol',type=Path,default=Path('protocol.json'))
    cli.add_argument('--case')
    cli.add_argument('--traces',type=Path)
    args = cli.parse_args()
    if args.case and args.traces and not args.work:
        verify_export(args.protocol,args.case,args.traces)
    elif args.work and not (args.case or args.traces):
        run(args.work)
    else:
        cli.error('Use --case KEY --traces DIRECTORY to analyze an exported circuit.')
