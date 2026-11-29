"""Validate the local period law and replay the sampled three-phase bridge."""

from math import pi
import numpy as np

from model import Drive, band_for_period, switch_decoupling, theoretical_period


def predicted_edge(sigma,feq,voltage,band,u,offset,dt):
    has_edge=np.isfinite(offset)
    before=np.where(has_edge,offset,dt)
    after=u*np.where(has_edge,-1,1)
    predicted=sigma+(feq-voltage*u)*before+(feq-voltage*after)*(dt-before)
    rate=feq-voltage*after
    threshold=-after*band
    with np.errstate(divide="ignore",invalid="ignore"):
        edge=(threshold-predicted)/rate
    due=np.where((edge<=dt)&(rate*after<0),np.maximum(edge,0),np.inf)
    return due


def sample_drive(config,method,omega,ts_us=5,age_us=0,inductance=None,ke="KT"):
    table=config["published_table_i"]
    clocks=config["published_switching"]
    assumptions=config["sensitivity"]
    drive=Drive(table,omega,inductance,ke)
    dt=ts_us*1e-6
    phase_current=np.zeros(3)
    integral=0.
    u=np.array([1,-1,-1])
    pending=np.full(3,np.inf)
    last_rise=[None]*3
    period_records=[]
    rows=[]
    fixed=clocks["printed_band_scaled"]/clocks["surface_scalar"]
    target=clocks["target_period_us"]*1e-6
    band=np.full(3,fixed)
    n_history=round(age_us/ts_us)
    estimations=[]
    update_ticks=max(1,round(clocks["band_update_us"]/ts_us))
    period_tol=1e-12
    for tick in range(round(assumptions["duration_s"]/dt)):
        t=tick*dt
        flip=1 if t<assumptions["reversal_s"]-period_tol else -1
        reference,reference_dot,emf=drive.reference(t,flip)
        sigma=drive.l_hat*(reference-phase_current)+integral
        # The band generator has an ideal averaged equivalent-control input.
        # Its age is an independent sensitivity to the unreported LT measurement.
        estimate=drive.l_hat*reference_dot+drive.r*phase_current+emf
        estimations.append(estimate)
        measured=estimations[max(0,tick-n_history)]
        if method!="fixed" and tick%update_ticks==0:
            band=np.maximum(band_for_period(target,drive.v,measured),
                            assumptions["minimum_band_volt_s"])
        if method=="predicted":
            following=predicted_edge(sigma,measured,drive.v,band,u,pending,dt)
        else:
            next_u=u*np.where(np.isfinite(pending),-1,1)
            due=(sigma*next_u < -band)
            following=np.where(due,0.,np.inf)

        left=t
        for phase in np.argsort(pending):
            edge=pending[phase]
            if not np.isfinite(edge):
                break
            now=t+edge
            delta=now-left
            phase_current=drive.integrate(left,delta,phase_current,u)
            # Firmware estimates the neutral voltage assuming equal inductances.
            integral-=drive.v*np.mean(u)*delta
            u[phase]*=-1
            if u[phase]>0:
                past=last_rise[phase]
                if past is not None and past>0.002 and abs(now-assumptions["reversal_s"])>0.001 and abs(past-assumptions["reversal_s"])>0.001:
                    period_records.append((now,phase,(now-past)*1e6))
                last_rise[phase]=now
            left=now
        delta=t+dt-left
        phase_current=drive.integrate(left,delta,phase_current,u)
        integral-=drive.v*np.mean(u)*delta
        pending=following
        torque=table["torque_constant_nm_per_a"]*2/3*np.dot(phase_current,np.cos(drive.w*(t+dt)-drive.offset))
        rows.append((t+dt,*phase_current,torque,abs(sum(phase_current)),*band,*estimate))
    records=np.asarray(period_records).reshape(-1,3)
    pdata=records[:,2]
    data=np.asarray(rows)
    if not len(pdata):
        raise RuntimeError("No switching periods were measured")
    return {
        "mean_period_us":float(np.mean(pdata)),
        "rms_period_error_us":float(np.sqrt(np.mean((pdata-clocks["target_period_us"])**2))),
        "period_p05_p95_us":[float(x) for x in np.quantile(pdata,[.05,.95])],
        "positive_torque_mean_nm":float(np.mean(data[(data[:,0]>.004)&(data[:,0]<.014),4])),
        "negative_torque_mean_nm":float(np.mean(data[data[:,0]>.02,4])),
        "max_neutral_kcl_error_a":float(max(data[:,5])),
        "max_equivalent_fraction":float(np.max(np.abs(data[:,9:12]))/drive.v),
        "records":len(records),
    }, data,records


def calculate(config,published):
    p=config["published_table_i"]
    sw=config["published_switching"]
    a=config["sensitivity"]
    target=sw["target_period_us"]
    base=config["published_simulation_electrical_speed_rad_s"]
    vb=p["bus_half_voltage_v"]
    profiles={}
    traces={}
    for method in ("fixed","sampled","predicted"):
        d,trajectory,edges=sample_drive(config,method,base)
        profiles[method]=d
        traces[f"trajectory_{method}"]=trajectory
        traces[f"periods_{method}"]=edges
    sense={}
    for n in a["sample_us"]:
        d,_,_=sample_drive(config,"predicted",base,ts_us=n)
        sense[f"sample_{n:g}_us"]=d
    for n in a["feedback_age_us"]:
        d,_,_=sample_drive(config,"predicted",base,age_us=n)
        sense[f"measurement_{n:g}_us"]=d
    for n in a["electrical_speed_rad_s"]:
        d,_,_=sample_drive(config,"predicted",n)
        sense[f"electrical_speed_{n:g}"]=d
    d,_,_=sample_drive(config,"predicted",base,ke="Ke")
    sense["Ke_phase_peak"]=d
    l0=p["phase_inductance_h"]; dle=p["phase_inductance_tolerance_h"]
    inductance=np.array([l0-dle,l0,l0+dle])
    d,_,_=sample_drive(config,"predicted",base,inductance=inductance)
    sense["inductance_mismatch"]=d

    cap=sw["printed_band_scaled"]/sw["surface_scalar"]
    x=np.linspace(0,.95,501)*vb
    f1=theoretical_period(cap,vb,x)
    f2=theoretical_period(band_for_period(target*1e-6,vb,x),vb,x)
    traces["ideal_switched_period"]=np.column_stack((x/vb,1e6*f1,1e6*f2))

    # Direct integration of the two fixed local slopes has the same crossings.
    analytic=1e6*theoretical_period(cap,vb,np.array([0,sw["normalized_equivalent_max"]*vb]))
    slope=sw["normalized_equivalent_max"]*vb
    exact_edge=1e6*(2*cap/(vb-slope)+2*cap/(vb+slope))
    coupled,gain,lt=switch_decoupling(inductance)
    product=gain@coupled/lt
    decoupling=float(np.max(np.abs(product-np.eye(3))))
    eq=abs(p["torque_constant_nm_per_a"]/(1.5*p["pole_pairs"])*a["electrical_speed_rad_s"][-1])
    checks={
        "decoupling_matrix_matches_original_unequal_phases":decoupling<1e-12,
        "variable_band_exact_for_frozen_slopes":float(np.max(np.abs(f2-target*1e-6)))<1e-16,
        "fixed_band_matches_piecewise_travel_time":abs(exact_edge-analytic[1])<1e-11,
        "fixed_fig9_period_agrees_with_printed_rounded_calculation":max(abs(analytic-published["fixed_band_fig9"]["printed_theory_period_min_max_us"]))<1.0,
        "physical_KCL_all_sampled_examples":max(d["max_neutral_kcl_error_a"] for d in profiles.values())<1e-9,
        "torque_step_sign_is_correct_in_all_cases":all(
            d["positive_torque_mean_nm"]>0 and d["negative_torque_mean_nm"]<0 for d in profiles.values()),
        "predicted_edge_tracks_both_torque_references":max(
            abs(profiles["predicted"]["positive_torque_mean_nm"]-p["rated_torque_nm"]),
            abs(profiles["predicted"]["negative_torque_mean_nm"]+p["rated_torque_nm"]))<.1,
        "predictive_edge_improves_sampled_band":profiles["predicted"]["rms_period_error_us"]<profiles["sampled"]["rms_period_error_us"],
        "original_normalized_voltage_condition_can_be_violated_at_higher_speed":eq>vb,
    }
    return {"methods":profiles,"sensitivity":sense,"static_period_prediction_us":[float(t) for t in analytic],
            "unequal_L_matrix_identity_error":decoupling,"back_emf_at_900_rad_s":eq,
            "checks":{k:bool(v) for k,v in checks.items()}},traces
