"""Compare the native traces, a separate continuous R–L model, and the original claims."""

import argparse
from hashlib import sha256
import json
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp


SCOPE = ("Balanced voltage sag, physical R–L line, outer VSG swing and Q–V loops and conditional active-power "
         "derating. Figure 15 is a qualitative comparison only during the held sag. No fault-clearance "
         "timing, PWM, inner-loop electronics, or laboratory replay is claimed.")
GAP = ("补查图 10 工况 5 的原始相图、功率降额增益的实际单位和量测滤波，再做图 11 稳定边界及图 15 清除故障后的验证。")


def write(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def check_frozen_prefix(full, frozen, check, frozen_check):
    # The frozen validator's two-million-step limit caps the 1 µs run at 2 seconds.
    # Compare that shared interval at both integration steps, including its prefault operating point.
    for key, filename in (("samples", "traces.csv"), ("half_samples", "refined_traces.csv")):
        older = (frozen / filename).read_bytes().splitlines()
        current = (full / filename).read_bytes().splitlines()[:len(older)]
        if older != current or len(older) != 1 + frozen_check[key] or frozen_check[key] >= check[key]:
            return False
    return frozen_check['identical'] and check['signals'] == frozen_check['signals']


def summarize(t, angle, speed, config, case):
    # Ignore pre-fault sampling ripple and require an actual forward-first swing before tracking its turn.
    start = int(np.searchsorted(t, 0.05))
    slip = np.flatnonzero(np.abs(angle - case["initial_angle_rad"]) >= 2 * pi)
    slip_index = int(slip[0]) if len(slip) else None
    end = len(t) if slip_index is None else slip_index + 1
    peak = float(max(speed[:end]))
    turn = np.flatnonzero((speed[start:end-1] > 0.0) & (speed[start+1:end] <= 0.0)) + start
    useful = [k for k in turn if angle[k] > case["initial_angle_rad"] + .01]
    angle_at_turn = None
    if useful:
        k = useful[0]
        fraction = speed[k] / (speed[k] - speed[k+1])
        angle_at_turn = float(angle[k] + fraction * (angle[k+1] - angle[k]))
    root = case["post_sag_phasor_equilibria_rad"]
    tail = t >= t[-1] - 1.0
    tail_speed = float(np.max(np.abs(speed[tail])))
    distance = float(np.max(np.abs(angle[tail] - root[0]))) if root else None
    criteria = config["criteria"]
    settled = (bool(root) and tail_speed <= criteria["settle_speed_rad_s"] and
               distance <= criteria["settle_angle_rad"])
    state = "phase_slip" if slip_index is not None else "settles" if settled else "unresolved"
    slip_time = None
    if slip_index is not None:
        a = np.abs(angle[slip_index-1:slip_index+1] - case["initial_angle_rad"])
        slip_time = float(np.interp(2*pi, a, t[slip_index-1:slip_index+1]))
    return dict(outcome=state, first_turn_rad=angle_at_turn, peak_rad_s=peak,
                time_to_slip_s=slip_time, tail_max_speed_rad_s=tail_speed, tail_max_angle_error_rad=distance)


def native(file, config, case):
    with file.open() as stream:
        names = stream.readline().strip().split(",")
        waveform = dict(zip(names, np.loadtxt(stream, delimiter=",").T))
    t = waveform["time_s"] - config["presag_s"]
    pre = (t >= -.045) & (t < -.003)
    post = t >= -1e-10
    measurements = summarize(t[post], waveform["ANGLE.y"][post], waveform["SPEED.y"][post], config, case)
    power = waveform["P_ACTUAL.y"]
    angle = waveform["ANGLE.y"]
    limits = config["criteria"]
    measurements.update(prefault_p_w=float(np.mean(power[pre])),
                        prefault_angle_rad=float(np.mean(angle[pre])),
                        original_workpoint_within=bool(np.max(abs(power[pre] - config["table"]["power_base_w"])) <= limits["prefault_p_w"] and
                                                       np.max(abs(angle[pre] - case["initial_angle_rad"])) <= limits["prefault_angle_rad"]))
    return measurements, waveform


def continuous(config, case, reactance_h=None, alternate_gain=None):
    """Eliminate Q–V droop algebraically and integrate physical line current in grid-rotating coordinates."""
    p = config["table"]
    omega, base, voltage = (p[name] for name in ("omega_0_rad_s", "power_base_w", "voltage_phase_peak_v"))
    inductance = p["l_grid_h"] if reactance_h is None else reactance_h
    j, dp = p["j_coeff"] * base / omega, p["dp_coeff"] * base / omega
    dq = p["dq_pu"] * voltage / base
    rv, rg = case["virtual_r_ohm"], p["r_grid_ohm"]
    gain = case["gain_w_per_v"] if alternate_gain is None else alternate_gain
    initial = [case["initial_angle_rad"], 0.0, *case["initial_current_dq_a"]]
    if reactance_h is not None:
        from scipy.optimize import brentq

        def nominal(angle):
            z = complex(rg + rv, omega * inductance)
            unit = complex(cos(angle), sin(angle))
            def at_voltage(amplitude):
                current = (amplitude * unit - voltage) / z
                return 1.5 * (amplitude * unit - rv * current) * current.conjugate(), current
            amplitude = brentq(lambda e: e - voltage + dq * at_voltage(e)[0].imag, 0, 2*voltage)
            return at_voltage(amplitude)

        initial[0] = brentq(lambda a: nominal(a)[0].real - base, 0, pi/2)
        current = nominal(initial[0])[1]
        initial[2:] = current.real, current.imag

    def derivatives(_, state, grid):
        angle, speed, current_d, current_q = state
        c, s = cos(angle), sin(angle)
        e = (voltage + dq * p["q_ref_pu"] * base) / (1 + 1.5 * dq * (s * current_d - c * current_q))
        terminal_d, terminal_q = e * c - rv * current_d, e * s - rv * current_q
        exported = 1.5 * (terminal_d * current_d + terminal_q * current_q)
        power_ref = p["p_ref_pu"] * base
        if e <= config["detector_pu"] * voltage:
            power_ref -= gain * (voltage - e)
        return speed, (power_ref - exported - dp * speed) / j, \
            (terminal_d - grid - rg * current_d) / inductance + omega * current_q, \
            (terminal_q - rg * current_q) / inductance - omega * current_d

    assert max(abs(y) for y in derivatives(0, initial, voltage)) < 1e-6
    times = np.linspace(0, config["fault_observation_s"], 10001)
    sol = solve_ivp(derivatives, (0, times[-1]), initial, args=(case["grid_pu"] * voltage,),
                    method="DOP853", rtol=1e-10, atol=1e-11, t_eval=times, max_step=.01)
    if not sol.success:
        raise RuntimeError(sol.message)
    return summarize(sol.t, sol.y[0], sol.y[1], config, case), sol.t, sol.y


def numerical_agreement(a, b, tolerances):
    if a["outcome"] != b["outcome"]:
        return False
    pairings = (("first_turn_rad", "angle_rad"), ("peak_rad_s", "speed_rad_s"), ("time_to_slip_s", "slip_s"))
    return all((a[key] is None and b[key] is None) or
               (a[key] is not None and b[key] is not None and abs(a[key] - b[key]) <= tolerances[limit])
               for key, limit in pairings)


def compare_original(config, records):
    rows = []
    for claim in config["comparisons"]:
        metric = claim["item"]
        if metric.startswith("图 15"):
            key = "fig15-k20" if "K=20" in metric else "fig15-k50"
        elif metric.startswith("图 10 工况 "):
            key = "fig10-" + metric.removeprefix("图 10 工况 ")[0]
        else:
            assert metric.startswith("图 10：工况 5")
            key = "fig10-5-relative"
        measured = records.get(key)
        if measured is None:
            assert key == "fig10-5-relative"
            value = records["fig10-5"]["peak_rad_s"] < .9 * records["fig10-1"]["peak_rad_s"]
        elif claim["kind"] == "classification":
            outcome = measured["outcome"]
            value = None if outcome == "unresolved" else outcome == "settles"
        else:
            value = measured["first_turn_rad" if "功角" in metric else "peak_rad_s"]
        error = None if claim["kind"] == "classification" or value is None else abs(value - claim["paper"])
        agree = value is not None and (value == claim["paper"] if error is None else error <= claim["tolerance"])
        rows.append(dict(case=key, original=claim["paper"], native=value, error=error, pass_original=agree,
                         source=metric, tolerance=claim["tolerance"]))
    return rows


def figure(config, traces, results, destination):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = dict(zip(['fig10-1', 'fig10-2', 'fig10-3', 'fig10-4', 'fig10-5', 'fig15-k20', 'fig15-k50'],
                      ['#1c8193', '#db7356', '#eeac62', '#4b63ab', '#885b9e', '#cb5c53', '#148894']))
    plt.rcParams.update({'font.size': 11, 'axes.labelcolor': '#1e3447', 'text.color': '#16283d',
                         'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'font.family': 'DejaVu Sans'})
    fig, axes = plt.subplots(2, 2, figsize=(12.5, 7.6), facecolor='#f1f5f8', layout='constrained')
    fig.suptitle('Virtual synchronous generator under grid voltage sag', fontsize=21, weight='bold', x=.029, ha='left')
    for axis in axes.flat:
        axis.set_facecolor('#fbfdff')
        axis.grid(color='#dae4ec', linewidth=.65)
        axis.spines[['top', 'right']].set_visible(False)
        axis.spines[['bottom', 'left']].set_color('#9bb0bf')
    for case in config["cases"]:
        key = case['key']
        trace = traces[key]
        t = trace['time_s'] - config['presag_s']
        color = colors[key]
        peak = results[key]['observations']['time_to_slip_s']
        stop = min(4.5, peak if peak is not None else 4.5)
        mask = (t >= -.001) & (t < stop)
        label = f"K={case['gain_w_per_v']:g} W/V"
        if key.startswith('fig10-'):
            a, b = axes[0]
            label = 'Case ' + key.removeprefix('fig10-') + ' · ' + label
            a.plot(trace['ANGLE.y'][mask], trace['SPEED.y'][mask], color=color, label=label, lw=2.0)
            b.plot(t[mask], trace['P_ACTUAL.y'][mask] / 1000, color=color, lw=1.8)
        else:
            a, b = axes[1]
            a.plot(t[mask], trace['ANGLE.y'][mask], color=color, label=label, lw=2.2)
            b.plot(t[mask], trace['P_ACTUAL.y'][mask] / 1000, color=color, lw=2)
            b.plot(t[mask], trace['P_REF.y'][mask] / 1000, color=color, lw=1.3, ls='--')
    settings = [('Fig. 10 · 0.60 pu phase portrait', 'Power angle δ (rad)', 'Speed deviation (rad/s)'),
                ('Fig. 10 · Measured power', 'Time after sag (s)', 'PCC active power (kW)'),
                ('Fig. 15 · 0.40 pu held sag', 'Time after sag (s)', 'Unwrapped angle δ (rad)'),
                ('Fig. 15 · Solid measured, dashed reference', 'Time after sag (s)', 'Active power (kW)')]
    for axis, (title, xlabel, ylabel) in zip(axes.flat, settings):
        axis.set(title=title, xlabel=xlabel, ylabel=ylabel)
    axes[0, 0].legend(loc='upper left', fontsize=8, frameon=True, facecolor='#fbfdff', edgecolor='#dae4ec')
    axes[1, 0].legend(loc='upper left', fontsize=9, frameon=True, facecolor='#fbfdff', edgecolor='#dae4ec')
    fig.savefig(destination, dpi=165, metadata={'Title': 'VSG voltage sag, native workbench traces'})
    plt.close(fig)


def main(args):
    config = json.loads(args.protocol.read_text())
    if args.independent_only:
        for case in config['cases']:
            metrics, _, _ = continuous(config, case)
            print(json.dumps(dict(case=case['key'], **metrics)))
        return
    if not (args.trace_root and args.frozen_root and args.output):
        raise ValueError('Supply the full replay directory, frozen prefix directory and output directory.')
    outputs, traces, receipts = {}, {}, {}
    limits = config["criteria"]
    half_tol = {name: limits['half_' + name] for name in ('angle_rad', 'speed_rad_s', 'slip_s')}
    for case in config["cases"]:
        key = case["key"]
        folder = args.trace_root / key
        check = json.loads((folder / "circuit-check.json").read_text())
        frozen_dir = args.frozen_root / key
        frozen = json.loads((frozen_dir / "circuit-check.json").read_text())
        frozen_match = check_frozen_prefix(folder, frozen_dir, check, frozen)
        coarse, trace = native(folder / "traces.csv", config, case)
        half, _ = native(folder / "refined_traces.csv", config, case)
        independent, _, _ = continuous(config, case)
        half_agrees = numerical_agreement(coarse, half, half_tol)
        independent_agrees = numerical_agreement(coarse, independent, config["continuous_rl_check"])
        verified = all([coarse['original_workpoint_within'], half['original_workpoint_within'],
                        frozen_match, check['identical'], half_agrees, independent_agrees])
        traces[key] = trace
        outputs[key] = dict(observations=coarse, half_step=half, independent_continuous_rl=independent,
                            prior_quasi_steady=case["prior_quasi_steady"], internally_verified=verified,
                            frozen_prefix_match=frozen_match, refined_metrics_match=half_agrees,
                            independent_metrics_match=independent_agrees)
        receipts[key] = dict(check, observations=coarse, halfStep=half, frozen_kernel=frozen['kernel'],
                             frozen_prefix_match=frozen_match, frozen_prefix_samples=frozen['samples'],
                             independent_continuous_rl=independent,
                             next_evidence=GAP)
    comparisons = compare_original(config, {key: row['observations'] for key, row in outputs.items()})
    report = dict(doi=config['doi'], scope=SCOPE, cases=outputs, original_comparisons=comparisons,
                  original_total=len(comparisons), original_passes=sum(row['pass_original'] for row in comparisons))
    case5 = next((case for case in config['cases'] if case['key'] == 'fig10-5'), None)
    if case5 is not None:
        zbase = 1.5 * config['table']['voltage_phase_peak_v']**2 / config['table']['power_base_w']
        sensitivity = [('printed_0.5pu_reactance', .5*zbase/config['table']['omega_0_rad_s'], None),
                       ('literal_50pu_power_per_pu_voltage', None, 50*config['table']['power_base_w']/config['table']['voltage_phase_peak_v']),
                       *[(f'gain_{gain}_W_per_V', None, gain) for gain in (10, 20, 30)]]
        report['fig10_case5_sensitivity'] = {tag: continuous(config, case5, reactance_h=h, alternate_gain=alt)[0]
                                              for tag, h, alt in sensitivity}
    write(args.output / 'comparisons.json', report)
    figure(config, traces, outputs, args.output / 'native.png')
    if args.corpus:
        for key, row in outputs.items():
            if not row['internally_verified']:
                continue
            folder = args.corpus / key
            name = receipts[key]['project']
            source = args.trace_root / key / name
            assert sha256(source.read_bytes()).hexdigest() == receipts[key]['sha256']
            folder.mkdir(parents=True, exist_ok=True)
            (folder / name).write_bytes(source.read_bytes())
            write(folder / 'receipt.json', receipts[key])
            trace = traces[key]
            signal_names = [x for x in trace if x != 'time_s']
            sampled = np.column_stack([trace['time_s'], *[trace[x] for x in signal_names]])[::12]
            write(folder / 'plot-trace.json', dict(signals=signal_names, rows=sampled.tolist()))
    print(json.dumps(dict(checks={key: row['internally_verified'] for key, row in outputs.items()},
                          original_passes=report['original_passes'], original_total=report['original_total'])))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('protocol', type=Path)
    parser.add_argument('trace_root', type=Path, nargs='?')
    parser.add_argument('frozen_root', type=Path, nargs='?')
    parser.add_argument('output', type=Path, nargs='?')
    parser.add_argument('--independent-only', action='store_true')
    parser.add_argument('--corpus', type=Path)
    main(parser.parse_args())
