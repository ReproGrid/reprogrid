"""Compare continuous designs, exact sampled coefficients, and PMSM signal cases."""

from dataclasses import replace
from math import pi

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import linear_sum_assignment
from scipy.signal import bilinear

from model import METHODS, operating_signals, setup


def db(value):
    return 20*np.log10(np.abs(value))


def angular_error(x):
    return np.angle(np.exp(1j*x))


def settling(case,method,t,band):
    a,b,c = case.physical_state(method)
    x_ss = np.linalg.solve(1j*case.w*np.eye(len(a))-a,b[:,0]*1j*case.w)
    p,v = np.linalg.eig(a)
    weights = np.linalg.solve(v,x_ss)
    natural = (c@v).ravel()[:,None]*weights[:,None]*np.exp(p[:,None]*t)
    error = np.abs(np.sum(natural,axis=0))
    exceeds = np.flatnonzero(error>band)
    settle = t[exceeds[-1]+1] if exceeds.size else 0.
    def rhs(t1,x):
        return a@x+b[:,0]*1j*case.w*np.exp(1j*case.w*t1)
    independent = solve_ivp(rhs,(0,t[-1]),np.zeros(len(a),complex),method="DOP853",
                            t_eval=t,rtol=2e-11,atol=1e-12,max_step=.0005)
    actual = abs(np.exp(1j*case.w*t)-(c@independent.y)[0])
    return {"poles_rad_s":[[float(z.real),float(z.imag)] for z in sorted(p,key=lambda z:z.real)],
            "four_over_slowest_decay_s":float(4/-p.real.max()),
            "enter_and_stay_band_s":float(settle),
            "continuous_independent_max_error":float(np.max(abs(error-actual)))},error


def discrete_coefficients(case):
    h = case.w
    den = [1.,case.k2*h,(2+case.k1*case.k2)*h*h,case.k2*h**3,h**4]
    product = case.k1*case.k2
    composition = {}
    for name,numerator in (("flux",[product*h*h,0.]),("d",[product*h*h,0.,0.])):
        b,a = case.second_order_coefficients(name)
        bi,ai = bilinear(numerator,den,fs=1/case.ts)
        composition[name] = {"max_num_error":float(np.max(abs(b-bi))),"max_den_error":float(np.max(abs(a-ai)))}
    return composition


def flux_measure(out,flux,t,w,sample_count,orders):
    segment = slice(-sample_count,None)
    y,expected,seconds = out[segment],flux[segment],t[segment]
    dc = y.mean()
    main = np.mean(y*np.exp(-1j*w*seconds))
    phase = np.angle(y*expected.conjugate())
    return {"dc_vector_wb":[float(dc.real),float(dc.imag)],"dc_magnitude_wb":float(abs(dc)),
            "fundamental_amplitude_wb":float(abs(main)),"fundamental_phase_error_rad":float(np.angle(main)),
            "angle_rms_rad":float(np.sqrt(np.mean(phase*phase))),
            "harmonic_amplitude_wb":{str(n):float(abs(np.mean(y*np.exp(-1j*n*w*seconds)))) for n in orders}}


def calculate(cfg,original):
    p,source,num,extra = (cfg[k] for k in ("table_ii","source_conditions","numerics","assumption_values"))
    observer = setup(source,source["fig5_omega_rad_s"])
    frequencies = np.geomspace(*num["bode_rad_s"],num["bode_points"])
    traces,checks = {},{}
    metrics = {"fig5":{},"settling":{},"tustin":{},"fixed_speed":{},"frequency_mismatch":{},"precision":{}}
    print("Original observer transfer functions and digitization",flush=True)
    for method in METHODS:
        response = observer.continuous_transfer(1j*frequencies,method)
        angle = np.unwrap(np.angle(response))*180/pi
        traces[f"bode_{method}"] = np.column_stack((frequencies,db(response),angle))
        pdf_convention_offset = 20*np.log10(observer.w) if method in ("soifo","second_order") else 0.
        if original:
            wmag,mag_read = np.array(original["fig5_magnitude"][method]).T
            wphase,phase_read = np.array(original["fig5_phase"][method]).T
            mag_error = db(observer.continuous_transfer(1j*wmag,method))-mag_read
            pdf_convention_error = mag_error+pdf_convention_offset
            phase_error = angular_error(np.angle(observer.continuous_transfer(1j*wphase,method))-phase_read*pi/180)*180/pi
        center = 1j*observer.w*observer.continuous_transfer(1j*observer.w,method)
        gain_dc = None if method=="integrator" else float(observer.continuous_transfer(0.,method))
        metrics["fig5"][method] = {"expected_offset_if_plotting_normalized_q_db":float(pdf_convention_offset),
                                  "matched_frequency_gain_relative_to_ideal_integrator":float(abs(center)),
                                  "phase_relative_to_ideal_integrator_rad":float(np.angle(center)),
                                  "dc_gain_wb_per_v":gain_dc,
                                  "harmonic_response_wb_per_1v":{str(order):float(abs(observer.continuous_transfer(1j*order*observer.w,method)))
                                                               for order,_ in extra["harmonic_order_relative_emf"]}}
        if original:
            metrics["fig5"][method].update({
                "mag_rmse_db":float(np.sqrt(np.mean(mag_error**2))),
                "signed_pdf_minus_flux_formula_db":float(-mag_error.mean()),
                "rmse_with_pdf_gain_convention_db":float(np.sqrt(np.mean(pdf_convention_error**2))),
                "phase_rmse_deg":float(np.sqrt(np.mean(phase_error**2))),
            })
        a,b,c = observer.physical_state(method)
        err = max(abs((c@np.linalg.solve(1j*w*np.eye(len(a))-a,b)).item()-observer.continuous_transfer(1j*w,method))
                  for w in frequencies[::10])
        checks[f"{method}_physical_state_agrees_with_closed_form"] = err<1e-11
        if original:
            checks[f"{method}_fig5_gain_convention_and_phase_readback"] = (
                metrics["fig5"][method]["rmse_with_pdf_gain_convention_db"]<.08 and
                metrics["fig5"][method]["phase_rmse_deg"]<.08)
    for method in ("soifo","second_order"):
        t = np.linspace(0,.15,3001)
        rec,err = settling(observer,method,t,num["settling_band_fraction"])
        metrics["settling"][method] = rec
        traces[f"settling_{method}"] = np.column_stack((t,err))
        checks[f"{method}_settling_independent_ode"] = rec["continuous_independent_max_error"]<1e-8

    metrics["tustin"] = discrete_coefficients(observer)
    for channel,row in metrics["tustin"].items():
        checks[f"printed_{channel}_coefficients_match_symbolic_tustin"] = max(row.values())<1e-12

    harmonic_orders = [int(order) for order,_ in extra["harmonic_order_relative_emf"]]
    for rpm in source["steady_speed_rpm"]:
        metrics["fixed_speed"][str(rpm)] = {}
        for case,load in (("clean",0.),("offset_harmonic_and_resistance",p["rated_torque_nm"]),
                          ("difference_derivative",p["rated_torque_nm"])):
            w,t,flux,emf = operating_signals(cfg,rpm,load,case)
            model = replace(observer,w=w)
            samples = round(num["tail_cycles"]*2*pi/(w*model.ts))
            outputs = tuple(model.sampled(emf,method) for method in METHODS)
            records = {k:flux_measure(y,flux,t,w,samples,harmonic_orders) for k,y in zip(METHODS,outputs)}
            signals = [t,flux.real,flux.imag,emf.real,emf.imag]
            for y in outputs:
                signals.extend((y.real,y.imag))
            traces[f"pmsm_{rpm}_{case}"] = np.column_stack(signals)
            separation = float(np.max(abs(model.direct_sampled(emf)-outputs[-1])))
            checks[f"{rpm}_{case}_table_recursion_matches_scaled_states"] = separation<5e-8
            metrics["fixed_speed"][str(rpm)][case] = {"omega_e_rad_s":w,"torque_nm":load,"observers":records,
                                                       "direct_vs_state_abs_max_wb":separation}
        for ratio in extra["center_frequency_ratio"]:
            m = replace(observer,w=w*ratio)
            warped = (2/m.ts)*np.tan(w*m.ts/2)
            result = metrics["frequency_mismatch"][f"{rpm}_{ratio:g}"] = {}
            for name in ("soifo","second_order"):
                relative = 1j*w*m.continuous_transfer(1j*warped,name)
                result[name] = {"relative_gain":float(abs(relative)),"phase_error_rad":float(np.angle(relative))}
    metrics["waveform_columns"] = ["t_s","truth_alpha_wb","truth_beta_wb","emf_alpha_v","emf_beta_v",
                                   *[f"{name}_{axis}_wb" for name in METHODS for axis in ("alpha","beta")]]

    for rpm in extra["coefficient_precision_rpm"]:
        w,t,flux,emf = operating_signals(cfg,rpm,0.,"clean")
        m = replace(observer,w=w)
        a,b,c = m.physical_state("second_order")
        poles = np.linalg.eigvals(a)
        mapped = (1+poles*m.ts/2)/(1-poles*m.ts/2)
        direct = np.roots(m.second_order_coefficients()[1])
        quantized = np.roots(m.second_order_coefficients()[1].astype(np.float32).astype(float))
        cost = np.abs(direct[:,None]-mapped[None,:])
        row,col = linear_sum_assignment(cost)
        checks[f"{rpm}_direct_float64_poles_agree_with_tustin_map"] = cost[row,col].max()<3e-6
        metrics["precision"][str(rpm)] = {"direct_float64_radius":float(abs(direct).max()),
                                           "coefficient_float32_radius":float(abs(quantized).max()),
                                           "scaled_state_analytic_radius":float(abs(mapped).max())}
        if rpm==min(source["steady_speed_rpm"]):
            n = round(.15/m.ts)
            single = m.direct_sampled(emf[:n],np.float32)
            states = m.sampled(emf[:n],"second_order",np.float32)
            reference = m.sampled(emf[:n],"second_order")
            traces["precision_400rpm"] = np.column_stack((t[:n],abs(single),abs(states),abs(reference)))
            metrics["precision"][str(rpm)].update({"direct_float32_max_flux_on_first_150ms_wb":float(abs(single).max()),
                   "scaled_float32_vs_float64_max_flux_error_wb":float(abs(states-reference).max())})
    metrics["checks"] = {name:bool(value) for name,value in checks.items()}
    return metrics,traces
