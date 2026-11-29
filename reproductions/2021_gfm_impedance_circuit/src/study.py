"""Evaluate control-shaping identities, exact-delay modes, and Fig. 18/23 cases."""

from dataclasses import replace
from math import pi

import numpy as np
from scipy.optimize import brentq

from model import from_config


def physical_modes(values,fb):
    return [[float(v.real*2*pi*fb),float(v.imag*2*pi*fb)] for v in values]


def winding_count(model,kind,limit_hz,points):
    bound = limit_hz/model.fb
    half = np.geomspace(1e-6,bound,points)
    y = np.r_[-half[::-1],0.,half]
    real = np.linspace(0,bound,points//2)
    contour = np.r_[real-1j*bound,bound+1j*y,real[::-1]+1j*bound,1j*y[::-1]]
    value = sum(model.terms_exact(contour,kind))
    phases = np.angle(value[1:]/value[:-1])
    return round(float(phases.sum()/(2*pi))),float(np.abs(phases).max())


def summarize_modes(model,kind,cfg,verify_counts=False):
    order = cfg["pade_orders"]
    limit = cfg["mode_frequency_limit_hz"]
    roots,errors = model.refine_modes(kind,order[-1],limit)
    approx = model.characteristic_polynomial(kind,order[-1]).roots()
    metric = {"modes_rad_s":physical_modes(roots,model.fb),"unrefined_seed_count":len(errors),
              "pade_order_rightmost_real_rad_s":{}}
    for n in order:
        rp = model.characteristic_polynomial(kind,n).roots()
        metric["pade_order_rightmost_real_rad_s"][str(n)] = float(2*pi*model.fb*max(p.real for p in rp))
    metric["rightmost_refined_rad_s"] = physical_modes(roots[:1],model.fb)[0]
    metric["pade_order5_rhp_root_count"] = int(sum(z.real>1e-8 for z in approx))
    swing = [p for p in roots if .2<=abs(p.imag*model.fb)<=30.]
    if swing:
        metric["rightmost_abs_0p2_to_30hz_rad_s"] = physical_modes(swing[:1],model.fb)[0]
    if verify_counts:
        low,angle = winding_count(model,kind,limit,6000)
        high,angle_refined = winding_count(model,kind,limit,12000)
        metric.update({"rhp_count_rectangular_contour":high,"contour_count_refinement_agrees":low==high,
                       "max_phase_increment_rad":[angle,angle_refined],
                       "rhp_mode_locations_found":int(sum(p.real>1e-8 for p in roots))})
    return metric


def cases_on_grid(base,settings,source,metrics,checks):
    for sample in (0,*settings["assumed_sampling_hz"]):
        tag = str(sample)
        m = replace(base,delay_pu=2*pi*base.fb*1.5/sample if sample else 0.)
        row = metrics[tag] = {"delay_s":1.5/sample if sample else 0.,"ff":{},"connected":{}}
        for gain in source["fig12_equal_ff_gains"]:
            candidate = replace(m,fv=gain,fi=gain)
            case = row["ff"][f"{gain:g}"] = summarize_modes(candidate,"converter_impedance",settings,True)
            case["impedance_zeros_rad_s"] = physical_modes(
                candidate.refine_modes("converter_zero",settings["pade_orders"][-1],settings["mode_frequency_limit_hz"])[0],base.fb)
        for kind,values in (("pf",settings["gain_sweep_pf_factors"]),("kiv",settings["gain_sweep_kiv_factors"])):
            for scale in values:
                key = f"{kind}_{scale:g}"
                candidate = replace(m,mp=base.mp*scale) if kind=="pf" else replace(m,ki_v=base.ki_v*scale)
                row["connected"][key] = summarize_modes(candidate,"connected",settings,scale in (1,10,.1))
        for family in ("ff","connected"):
            for key,record in row[family].items():
                if "rhp_count_rectangular_contour" in record:
                    checks[f"{tag}_{family}_{key}_contour_count_converges"] = (
                        record["contour_count_refinement_agrees"] and record["max_phase_increment_rad"][-1]<2.8)
                    checks[f"{tag}_{family}_{key}_rhp_locations_consistent_with_count"] = (
                        record["rhp_count_rectangular_contour"]==record["rhp_mode_locations_found"])


def threshold(base, settings, parameter, span):
    def evaluate(gain):
        m = replace(base,mp=base.mp*gain) if parameter=="mp" else replace(base,ki_v=base.ki_v*gain)
        roots,_ = m.refine_modes("connected",settings["pade_orders"][-1],settings["mode_frequency_limit_hz"])
        return max(z.real for z in roots if .2<=abs(z.imag*m.fb)<=30)
    lo,hi = span
    return float(brentq(evaluate,lo,hi,xtol=1e-7)) if evaluate(lo)*evaluate(hi)<0 else None


def calculate(cfg,original):
    p,num,source = (cfg[key] for key in ("table_ii","numerics","source_figure_conditions"))
    m = from_config(p)
    assumed_rate = num["assumed_sampling_hz"][1]
    illustrative = replace(m,delay_pu=2*pi*m.fb*1.5/assumed_rate)
    frequencies = np.geomspace(*num["scan_hz"],num["points_per_sign"])
    freq = np.r_[-frequencies[::-1],frequencies]
    x = 1j*freq/m.fb
    traces,checks = {},{}
    metrics = {"table_derived":{"zbase_ohm":m.zbase,"kp_i_pu":m.kp_i,"ki_i_normalized_pu":m.ki_i,
                               "kp_v_pu":m.kp_v,"ki_v_normalized_pu":m.ki_v,
                               "lf_cf_resonance_hz":m.fb/np.sqrt(m.lf*m.cf),
                               "lc_cf_resonance_hz":m.fb/np.sqrt(m.lc*m.cf)},
               "column_labels":{"complex_transfer":["dq_frequency_hz","real","imag"]},
               "delay_cases":{}}

    def record(key,gain):
        traces[key] = np.column_stack((freq,gain.real,gain.imag))

    scalar = np.array([[1.,1j],[1.,-1j]])
    inv = np.linalg.inv(scalar)
    errors = []
    determinant_errors = []
    for v in x[::25]:
        z = illustrative.output_matrix(v,with_pf=False)
        block = scalar@illustrative.direct_dq(v,include_line=True)@inv
        errors.append(np.max(np.abs(z-block))/(1+np.max(np.abs(z))))
        a,b = z[0,0],z[1,1]
        zpf = illustrative.droop_matrix(v)
        zfull = z+zpf
        determinant = a*b+zpf[0,0]*(b-a)
        determinant_errors.append(abs(np.linalg.det(zfull)-determinant)/(1+abs(determinant)))
    metrics["independent_model_error"] = {"dq_nodal_relative":float(max(errors)),
                                          "rank_one_characteristic_relative":float(max(determinant_errors))}
    checks["dq_nodal_matches_sequence_model"] = max(errors)<1e-11
    checks["full_determinant_matches_rank_one"] = max(determinant_errors)<1e-10

    no_ff = replace(illustrative,fi=0.,fv=0.)
    rp = replace(no_ff,ki_i=0.)
    ri = replace(no_ff,kp_i=0.,ki_i=0.,riv=rp.kp_i)
    nbare = replace(no_ff,kp_i=0.,ki_i=0.)
    for label,case in (("open",nbare),("p",rp),("pi",no_ff),("virtual_r",ri)):
        z,gi,_ = case.current_terms(x)
        record(f"fig9_current_z_{label}",z)
        record(f"fig9_current_gain_{label}",gi)
    checks["inner_virtual_resistance_equals_kpi_impedance"] = np.max(np.abs(rp.current_terms(x)[0]-ri.current_terms(x)[0]))<1e-12

    pv = replace(no_ff,ki_v=0.)
    shunt = replace(pv,kp_v=0.,gpv=pv.kp_v)
    literal = replace(pv,kp_v=0.,gpv=1/pv.kp_v)
    no_voltage = replace(pv,kp_v=0.)
    for label,case in (("open",no_voltage),("p",pv),("pi",no_ff),("parallel",shunt),("literal_r",literal)):
        z,gv,*_ = case.inner_parallel(x)
        record(f"fig11_voltage_z_{label}",z)
        record(f"fig11_voltage_gain_{label}",gv)
    checks["parallel_virtual_conductance_equals_kpv_impedance"] = np.max(np.abs(pv.inner_parallel(x)[0]-shunt.inner_parallel(x)[0]))<1e-12
    metrics["parallel_diagnostic"] = {
        "equivalent_resistance_pu":1/pv.kp_v,"label_literal_resistance_pu":pv.kp_v,
        "z_p_at_1hz_pu":abs(pv.inner_parallel(.02j)[0]),"z_if_r_equals_kpv_at_1hz_pu":abs(literal.inner_parallel(.02j)[0])}

    core = replace(illustrative,xov=0.,rov=0.,rline=0.,lline=0.)
    target = replace(core,xov=source["fig14_x_pu"],rov=source["fig14_r_pu"])
    actual = replace(core,lline=source["fig14_x_pu"],rline=source["fig14_r_pu"])
    for label,case in (("without_added_impedance",core),("virtual",target),("physical",actual)):
        record(f"fig14_z_{label}",case.base_output(x,include_line=True))
    ratio = lambda f:float(abs(target.base_output(1j*f/m.fb)-core.base_output(1j*f/m.fb))/abs(actual.zline(1j*f/m.fb)))
    metrics["outer_impedance"] = {"virtual_physical_effect_ratio_at_1hz":ratio(1.),
                                    "virtual_physical_effect_ratio_at_lc_cf":ratio(metrics["table_derived"]["lc_cf_resonance_hz"])}

    z_with = np.stack([illustrative.output_matrix(v) for v in x])
    z_without = np.stack([illustrative.output_matrix(v,with_pf=False) for v in x])
    y_with,y_without = (np.linalg.inv(z) for z in (z_with,z_without))
    for name,mat in (("z_with_pf",z_with),("z_without_pf",z_without),("y_with_pf",y_with),("y_without_pf",y_without)):
        record(f"fig18_{name}_diagonal",mat[:,0,0])
        record(f"fig18_{name}_coupling",mat[:,0,1])
    checks["droop_creates_cross_axis_term"] = np.max(abs(z_without[:,0,1]))==0 and np.max(abs(z_with[:,0,1]))>.01
    swing = (freq>=1)&(freq<=12)
    metrics["fig18_positive_swing_peak_hz"] = float(freq[swing][np.argmax(abs(y_with[swing,0,0]))])

    cases_on_grid(m,num,source,metrics["delay_cases"],checks)
    metrics["illustrative_sampling_hz"] = assumed_rate
    v_bus = p["vbus_pu"]*np.exp(1j*p["vbus_angle_deg"]*pi/180)
    i_ref = m.io*np.exp(1j*m.io_angle)
    v_cap = m.vo*np.exp(1j*m.vo_angle)
    v_kvl = v_bus+(m.rc+m.rline+1j*m.wr*(m.lc+m.lline))*i_ref
    ph_corr = replace(illustrative,vo=abs(v_kvl),vo_angle=np.angle(v_kvl))
    synch = replace(illustrative,mp=m.mp*source["fig24_pf_gain_factor"])
    freq_corr = replace(synch,wr=1-synch.mp*(v_cap*i_ref.conjugate()).real)
    metrics["operating_point_diagnostics"] = {
        "kvl_voltage_residual_pu":float(abs(v_cap-v_kvl)),"capacitor_voltage_from_bus_and_current_pu_deg":[float(abs(v_kvl)),float(np.angle(v_kvl,deg=True))],
        "pf10_with_kvl_voltage":summarize_modes(replace(ph_corr,mp=synch.mp),"connected",num,True),
        "pf10_with_recomputed_frequency":summarize_modes(freq_corr,"connected",num,True),
        "pf10_recomputed_frequency_pu":float(freq_corr.wr)}
    metrics["swing_boundary_illustrative"] = {"pf_gain_factor":threshold(illustrative,num,"mp",(10,30)),
                                              "voltage_ki_factor":threshold(illustrative,num,"kiv",(.1,1))}
    metrics["figure12_readback_horizontal_vertical_rad_s"] = original["fig12_rhp_green_crosses_horizontal_vertical_rad_s"]
    metrics["checks"] = {k:bool(v) for k,v in checks.items()}
    return metrics,traces
