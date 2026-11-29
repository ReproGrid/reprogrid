"""Verify limiter Fourier coefficients, then solve Figs. 12–13 and 19–20."""

import numpy as np

from model import (circular_small_angle_gains,consistent_point,exact_circular,independent_torus_pwm,
                   paths,two_tone_gains)


def calculate(cfg,source):
    t=cfg["table_i"]
    f=cfg["original_figures"]
    a=cfg["assumptions"]
    phase=np.linspace(0,2*np.pi,a["quadrature_points"],endpoint=False)
    independent=np.linspace(0,2*np.pi,a["independent_phases_n"],endpoint=False)
    cos=np.cos(phase)
    phase_set=(
        ("pwm",f["pwm_ratios"],lambda A,b:two_tone_gains(A,b,cos),False),
        ("printed",f["pwm_ratios"][1:],lambda A,b:two_tone_gains(A,b,cos),True),
        ("circle",f["circle_ratios"],circular_small_angle_gains,False),
        ("circle_exact",f["circle_ratios"],lambda A,b:exact_circular(A,b,phase),False),
    )
    direct=max(abs(x-y) for A,b in ((.7,.2),(.7,.6),(1.0,.66),(.2,1.3))
               for x,y in zip(two_tone_gains(A,b,cos),independent_torus_pwm(A,b,independent)))
    frequency=np.geomspace(*f["analysis_frequency_hz"],a["impedance_frequency_points"])
    traces={"freq_hz":frequency}
    summary={}
    nominal={}
    for form,ratios,fun,printed in phase_set:
        for ratio in ratios:
            rows=[consistent_point(paths(h,t),ratio*t["pcc_phase_peak_v"],form,fun,printed) for h in frequency]
            nominal[f"{form}_{ratio}"]={str(h):consistent_point(paths(h,t),ratio*t["pcc_phase_peak_v"],form,fun,printed)
                                       for h in a["gain_probe_hz"]}
            data=np.asarray(rows)
            traces[f"{form}_{ratio}"]=data
            i800=np.argmin(abs(frequency-800))
            summary[f"{form}_{ratio}"]={"max_fundamental_residual_modulation":float(np.max(abs(data[:,5]))),
                "min_perturbation_gain":float(np.min(data[:,4].real)),
                "approx_800_hz_phase_deg":float(np.angle(data[i800,0],deg=True))}
    differences={}
    for label,x in nominal.items():
        differences[label]={f:{"impedance_db_ohm":float(20*np.log10(abs(row[0]))),
                                 "impedance_phase_deg":float(np.angle(row[0],deg=True)),
                                 "fundamental_error_pu":row[5],
                                 "m1":row[1],"mp":row[2],"gain_1":row[3],"gain_p":row[4]}
                             for f,row in x.items()}
    delta={}
    for d in a["pole_delay_sweep_us"]:
        delay_response=consistent_point(paths(800,t,d),0.7*t["pcc_phase_peak_v"],"pwm",phase_set[0][2],False)
        delta[str(d)]=float(np.angle(delay_response[0],deg=True))
    branch=paths(frequency[-1],t)
    high_f_current_control_fraction=float(abs(branch[3]*branch[1]*traces["pwm_0.7"][-1,4]/branch[0]))
    report={
        "checks":{
            "source_parameters":t["vdc_v"]==source["dc_voltage_v"] and t["delay_us"]==source["delay_us"],
            "two_tone_limiting_symmetry_linear_region":two_tone_gains(.7,.2,cos)==(1,1),
            "two_tone_harmonic_method_matches_waveform":direct<3e-5,
            "fundamental_voltage_balance_with_own_gain":all(x["max_fundamental_residual_modulation"]<1e-8 for k,x in summary.items() if not k.startswith("printed")),
            "literal_subscript_affects_fundamental_residual":summary["printed_0.7"]["max_fundamental_residual_modulation"]>0.005,
            "large_input_clips_pwm":summary["pwm_0.7"]["min_perturbation_gain"]<0.95,
            "reactor_dominates_current_control_term_at_4khz":high_f_current_control_fraction<0.25,
        },
        "max_two_tone_projection_error":direct,"curve_metrics":summary,"selected_frequency_metrics":differences,
        "delay_sensitivity_at_800_hz_phase_deg":delta,"high_f_current_control_to_reactor":high_f_current_control_fraction,
    }
    return report,traces
