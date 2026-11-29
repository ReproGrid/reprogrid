"""Audit continuous frequency responses and capped mechanical servo replays."""

from math import pi

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from model import CONTROLLERS,config_controller


def radians(speed):
    return speed*pi/30


def row_of_poles(model):
    return [[float(z.real),float(z.imag)] for z in model.poles()]


def steady_sine(model,amplitude_rpm,frequency_hz,inertia,kt):
    s = 2j*pi*frequency_hz
    a,b = model.state_matrices()
    inputs = np.array([radians(amplitude_rpm),s*radians(amplitude_rpm),0.,0.])
    harmonic = np.linalg.solve(s*np.eye(len(a))-a,b@inputs)
    _,(_,_,_,_,a_request)=model.rates(harmonic,inputs)
    return {"error_amplitude_rad_s":float(abs(harmonic[0]-inputs[0])),
            "speed_gain":float(abs(harmonic[0]/inputs[0])),"phase_error_deg":float(np.angle(harmonic[0]/inputs[0],deg=True)),
            "uncapped_iq_amplitude_a":float(inertia*abs(a_request)/kt),
            "rightmost_pole_real_rad_s":row_of_poles(model)[0][0]}


def simulate(model,reference,disturbance,duration,dt,base_speed_rpm,inertia,kt,i_cap,solver="DOP853"):
    time = np.linspace(0,duration,round(duration/dt)+1)
    accel_limit = kt*i_cap/inertia

    def inputs(t):
        return (reference,0.,disturbance(t),0.)

    def rhs(t,state):
        return model.rates(state,inputs(t),accel_limit)[0]

    sol = solve_ivp(rhs,(0.,duration),np.zeros(model.state_count),method=solver,t_eval=time,
                    rtol=2e-10,atol=2e-11,max_step=.0005)
    if not sol.success:
        raise RuntimeError(sol.message)
    records = np.array([model.rates(state,inputs(t),accel_limit)[1] for state,t in zip(sol.y.T,time)])
    return np.column_stack((time,base_speed_rpm+sol.y[0]/radians(1),
                            base_speed_rpm+records[:,0]/radians(1),
                            records[:,2]*inertia/kt,records[:,3]*inertia/kt,
                            records[:,4]*inertia/kt,np.array([-d*inertia for d in map(disturbance,time)])))


def summarize_step(waveform,initial,final,band_fraction):
    t,rpm,_,i,*_ = waveform.T
    span = final-initial
    first90 = np.flatnonzero(rpm>=initial+.9*span)
    outside = np.flatnonzero(abs(rpm-final)>band_fraction*span)
    last_outside = outside[-1] if len(outside) else 0
    return {"rise_90_s":float(t[first90[0]]) if len(first90) else None,
            "settle_2pct_s":float(t[last_outside+1]) if last_outside<len(t)-1 else None,
            "overshoot_rpm":float(max(0.,rpm.max()-final)),"peak_capped_iq_a":float(abs(i).max()),
            "initial_uncapped_iq_a":float(waveform[0,5])}


def analytical_frequency(source,numerics,traces,checks):
    freq = np.geomspace(*numerics["freq_rad_s"],numerics["freq_points"])
    curves={}
    filter_values = [1/t if t else 0. for t in source["fig2_fig4_filter_taus_s"]]
    for method in CONTROLLERS:
        fs = filter_values if method in ("conventional","modified") else source["fig7_fig9_general_filter_omega_rad_s"]
        wo = source["wo2_rad_s"] if method in ("conventional","modified") else source["fig7_fig9_wo3_rad_s"]
        variants = curves[method] = {}
        for wf in fs:
            model = config_controller(method,source,wf,observer_bandwidth=wo)
            case = f"{method}_{wf:g}"
            response = np.array([model.calculated_transfer(1j*w) for w in freq])
            errors = [np.max(abs(model.state_transfer(1j*w)-model.calculated_transfer(1j*w))) for w in freq[::25]]
            checks[f"{case}_block_elimination_agrees_with_state_space"] = max(errors)<4e-10
            traces[f"freq_{case}"] = np.column_stack((freq,response.real,response.imag))
            variants[f"{wf:g}"] = {"observer_gains":list(model.gains),"poles_rad_s":row_of_poles(model),
                                     "transfer_crosscheck_max_abs":float(max(errors))}
            variants[f"{wf:g}"]["disturbance_low_decade_db"] = float(20*np.log10(abs(
                model.calculated_transfer(10j)[2]/model.calculated_transfer(1j)[2])))
            variants[f"{wf:g}"]["noise_last_decade_db"] = float(20*np.log10(abs(response[-1,3]/
                model.calculated_transfer(1e4j)[3])))
            variants[f"{wf:g}"]["max_smooth_tracking_gain"] = float(abs(response[:,1]).max())
    invariance = max(np.max(np.abs(traces["freq_eso_0"][:,1:]-traces[f"freq_eso_{wf:g}"][:,1:]))
                     for wf in source["fig7_fig9_general_filter_omega_rad_s"])
    checks["proposed_eso_transfer_invariant_to_filter_bandwidth"] = invariance<1e-12
    return curves,float(invariance)


def root_locus(source,original,traces,checks):
    wo = source["fig5_wo2_rad_s"]
    tc = 2/wo
    taus = np.geomspace(.0002,.015,451)
    points=[]
    for tau in taus:
        w = 1/tau
        for z in np.roots([1.,w,2*wo*w,wo**2*w]):
            points.append([tau,z.real,z.imag])
    traces["fig5_modified_root_locus"] = np.array(points)
    compare = []
    for multiplier in (.9,1,1.1):
        model = config_controller("modified",source,1/(multiplier*tc),observer_bandwidth=wo)
        compare.append({"tau_s":multiplier*tc,"poles_rad_s":row_of_poles(model)})
    at_cross = [z for z in compare[1]["poles_rad_s"] if abs(z[1])>wo/2]
    source_points = original["fig5_axis_crossings_rad_s"]
    error = float(np.max(abs(np.array(sorted(at_cross,key=lambda p:p[1]))-
                             np.array(sorted(source_points,key=lambda p:p[1])))))
    checks["fig5_raster_matches_analytic_hurwitz_crossing"] = error<9
    checks["modified_crosses_from_left_to_right"] = (
        compare[0]["poles_rad_s"][0][0]<0 and compare[2]["poles_rad_s"][0][0]>0)
    return {"tau_critical_s":tc,"wf_critical_rad_s":1/tc,"settings":compare,
            "paper_crossings_rad_s":source_points,"readback_max_abs_error":error,
            "tau_critical_for_800_rad_s_s":2/source["wo2_rad_s"]}


def calculate(cfg,original):
    src,p,num = (cfg[k] for k in ("source_conditions","table_ii","numerics"))
    traces,checks = {},{}
    metrics = {}
    metrics["continuous_frequency"],metrics["eso_filter_invariance_max_abs"] = analytical_frequency(src,num,traces,checks)
    metrics["fig5"] = root_locus(src,original,traces,checks)
    critical_wf = src["wo2_rad_s"]/2
    def modified_pole(wf,finite):
        return float(config_controller("modified",src,wf,finite_current=finite).poles()[0].real)
    finite_critical_wf = brentq(lambda wf:modified_pole(wf,True),critical_wf,2*critical_wf)
    metrics["modified_bandwidth_sensitivity"] = {
        "ideal_critical_filter_rad_s":critical_wf,"finite_critical_filter_rad_s":finite_critical_wf,
        "modeled_actuator_bandwidth_rad_s":src["bench_current_bw_rad_s"]}
    filter_axis = np.linspace(.8*critical_wf,2*critical_wf,241)
    traces["modified_stability_boundary"] = np.array(
        [[wf,modified_pole(wf,False),modified_pole(wf,True)] for wf in filter_axis])
    checks["finite_current_actuator_crosses_at_computed_filter_boundary"] = (
        modified_pole(.999*finite_critical_wf,True)>0>modified_pole(1.001*finite_critical_wf,True))
    bench = {}
    J,Kt = p["system_inertia_kg_m2"],p["torque_constant_nm_per_a"]
    zero = lambda t:0.
    i_cap = src["iq_reference_limit_a"]
    initial,final = src["bench_step_rpm"]
    brief = lambda b:simulate(b,radians(final-initial),zero,num["step_end_s"],num["trace_dt_s"],initial,J,Kt,i_cap)

    for wf in src["bench_filter_bw_rad_s"]:
        for kind in CONTROLLERS:
            options = [None]
            if kind=="eso":
                options = [src["bench_eso_text_wo3_rad_s"],src["bench_eso_fig13_header_wo3_rad_s"]]
            for wo in options:
                for finite in (False,True):
                    m = config_controller(kind,src,wf,observer_bandwidth=wo,finite_current=finite)
                    label = f"{kind}_wo{m.wo:g}_wf{wf:g}_{'finite' if finite else 'ideal'}"
                    a = brief(m)
                    traces[f"reversal_{label}"] = a
                    summary = bench[label] = {"poles_rad_s":row_of_poles(m),"current_limit_a":i_cap,
                                             **summarize_step(a,initial,final,num["post_band_fraction"])}
                    checks[f"{label}_uses_printed_iq_limit"] = summary["peak_capped_iq_a"]<=i_cap+1e-10
    metrics["reversals"] = bench
    m = config_controller("eso",src,500,finite_current=True)
    a = brief(m)
    b = simulate(m,radians(final-initial),zero,num["step_end_s"],num["trace_dt_s"],initial,J,Kt,i_cap,"RK45")
    delta = np.max(abs(a[:,1]-b[:,1]))
    metrics["reversal_independent_solver_max_rpm_difference"] = float(delta)
    checks["capped_reversal_agrees_with_independent_solver"] = delta<1e-4

    t_on,t_ramp,t_off,tf = num["diagnostic_load_timing_s"]
    torque = p["rated_torque_nm"]
    def disturb(time):
        if time<t_on or time>=t_off:
            return 0.
        return -torque/J*(1. if time<t_ramp else (t_off-time)/(t_off-t_ramp))
    metrics["load_diagnostic"] = {}
    metrics["sine_tests"] = {}
    metrics["fig10"] = {}
    freq = np.geomspace(*num["freq_rad_s"],num["freq_points"])
    for method in CONTROLLERS:
        bench_wf = src["bench_filter_bw_rad_s"][0] if method in ("conventional","modified") else 0
        a = config_controller(method,src,bench_wf)
        response = np.array([a.calculated_transfer(1j*w) for w in freq])
        traces[f"fig10_{method}"] = np.column_stack((freq,response.real,response.imag))
        transfer_error = max(np.max(abs(a.state_transfer(1j*w)-a.calculated_transfer(1j*w))) for w in freq[::25])
        metrics["fig10"][method] = {"filter_bandwidth_rad_s":bench_wf,"observer_bandwidth_rad_s":a.wo,
                                   "observer_gains":list(a.gains),"max_transfer_form_error":float(transfer_error)}
        checks[f"fig10_{method}_block_elimination_agrees_with_state_space"] = transfer_error<4e-10
        step = simulate(a,0.,disturb,tf,num["trace_dt_s"],final,J,Kt,i_cap)
        traces[f"load_{method}"] = step
        during_ramp = (step[:,0]>.43)&(step[:,0]<.48)
        metrics["load_diagnostic"][method] = {
            "peak_drop_rpm":float(final-step[:,1].min()),
            "mean_speed_error_late_ramp_rpm":float(np.mean(step[during_ramp,1]-final))}
        metrics["sine_tests"][method] = {}
        for amp,w in src["bench_sine"]:
            ideal = steady_sine(a,amp,w,J,Kt)
            finite = steady_sine(config_controller(method,src,bench_wf,finite_current=True),amp,w,J,Kt)
            metrics["sine_tests"][method][str(w)] = {"reference_rpm":amp,"ideal":ideal,"finite_current_assumption":finite}
    metrics["fig10_readback"] = []
    transfer_index = {"tracking":1,"disturbance":2,"noise":3}
    for row in original["fig10_gain_spots"]:
        setting = metrics["fig10"][row["method"]]
        model = config_controller(row["method"],src,setting["filter_bandwidth_rad_s"])
        gain = model.calculated_transfer(1j*row["frequency_rad_s"])[transfer_index[row["panel"]]]
        db = float(20*np.log10(abs(gain)))
        metrics["fig10_readback"].append({**row,"calculated_db":db,"paper_minus_calculated_db":row["magnitude_db"]-db})
    checks["fig10_raster_gains_agree_with_transfer_functions"] = max(
        abs(row["paper_minus_calculated_db"]) for row in metrics["fig10_readback"])<1.2
    metrics["published_bench_annotations"] = {k:v for k,v in original.items() if k!="pdf_sha256"}
    metrics["response_columns"] = ["omega_rad_s","step_real","sine_real","disturbance_real","noise_real",
                                   "step_imag","sine_imag","disturbance_imag","noise_imag"]
    metrics["trace_columns"] = ["time_s","speed_rpm","observed_speed_rpm","capped_iq_command_a",
                                "actuator_iq_a","uncapped_iq_command_a","load_nm"]
    metrics["checks"] = {k:bool(v) for k,v in checks.items()}
    return metrics,traces
