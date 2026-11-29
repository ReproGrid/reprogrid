"""Reconstruct gain borders, grid feedforward cases and open-loop Jury tests."""

import numpy as np

from model import Z,independent_sampled,jury_cubic,p_only_limit,polynomial,resonance,transfer_data


def rho(roots):
    return float(np.max(np.abs(roots)))


def calculate(cfg,original):
    analytical = cfg["analysis"]
    assumptions = cfg["assumptions"]
    grid = np.linspace(*analytical["grid_inductance_sweep_h"],161)
    p = assumptions["example_proportional_gain_ohm"]
    curves, cases = {}, {}
    maxerr = 0
    jury_matches = []
    for f in cfg["table_vi"]:
        scenario = f["label"]
        cases[scenario] = {"estimated_resonance_hz":float(resonance(f,f["lg_h"])/(2*np.pi))}
        for branch,lg in (("stiff",0),("weak",f["lg_h"])):
            entry = cases[scenario][branch] = {"rho":{},"assumed_gain_sensitivity":{},"freq_ratio":float(resonance(f,lg)/(2*np.pi*f["sampling_hz"]))}
            for ff in analytical["pcc_feedforward_gain"]:
                entry["rho"][str(ff)] = rho(polynomial(f,lg,p,ff).roots())
                entry["assumed_gain_sensitivity"][str(ff)] = {
                    f"{ff}_{g}_{resonant}_{d}":rho(polynomial(f,lg,g,ff,d,resonant).roots())
                    for g in assumptions["gain_sweep_ohm"] for resonant in assumptions["pr_resonant_gain_sweep_ohm_per_s"]
                    for d in assumptions["extra_computational_delay_sweep"]}
        for ff in analytical["pcc_feedforward_gain"]:
            values = []
            roots_list = []
            for lg in grid:
                closed = polynomial(f,lg,p,ff)
                state = independent_sampled(f,lg,p,ff)
                eig = np.linalg.eigvals(state)
                roots = closed.roots()
                maxerr = max(maxerr,float(np.max(np.abs(np.poly(state)[::-1]-closed.coef))),
                             max(float(np.min(np.abs(eig-z))) for z in roots))
                values.append(rho(roots))
                roots_list.append(roots)
                if ff == 1 and lg > 0:
                    _, gv, pair = transfer_data(f,lg)
                    cubic = Z*pair-gv
                    roots_open = cubic.roots()
                    if abs(rho(roots_open)-1)>1e-7:
                        jury_matches.append(jury_cubic(cubic) == (rho(roots_open)<1))
            curves[f"{scenario}_rho_{ff}"] = np.asarray(values)
            curves[f"{scenario}_roots_{ff}"] = np.asarray(roots_list)
    gamma = np.linspace(0.07,0.49,211)
    f = cfg["table_vi"][1]
    l1,l2 = f["l1_h"],f["l2_h"]
    def target_plant(ratio):
        r = 2*np.pi*f["sampling_hz"]*ratio
        return {**f,"c_f":(l1+l2)/(l1*l2*r*r)}
    limit = [p_only_limit(target_plant(r),0) for r in gamma]
    z = np.exp(1j*np.pi/3)
    crossing_residue = max(abs(polynomial(target_plant(x),0,p_only_limit(target_plant(x),0),0)(z))
                           for x in analytical["figure_5_resonance_ratios"])
    fig5 = {}
    for x in analytical["figure_5_resonance_ratios"]:
        fx = target_plant(x)
        g = p_only_limit(fx,0)
        fig5[str(x)] = {"gain_limit_ohm":float(g),"positive_example_gain_rho":rho(polynomial(fx,0,p,0).roots())}
        if g>0:
            fig5[str(x)]["half_limit_rho"] = rho(polynomial(fx,0,g/2,0).roots())
            fig5[str(x)]["over_limit_rho"] = rho(polynomial(fx,0,1.1*g,0).roots())
    metrics = {
        "checks":{
            "table_vi_resonant_frequencies":all(abs(cases[f["label"]]["estimated_resonance_hz"]-
                                                    original["table_vi_resonance_hz"][i])<10 for i,f in enumerate(cfg["table_vi"])),
            "exact_zoh_circuit_matches_printed_poly":maxerr<1e-10,
            "cubic_open_loop_jury_matches_roots":bool(jury_matches) and all(jury_matches),
            "critical_characteristic_angle":bool(crossing_residue<1e-13),
            "signed_gain_limit_switches_at_one_sixth":all(p_only_limit(target_plant(r),0)*sign>0
                                                        for r,sign in [(0.165,-1),(0.168,1)]),
            "fig_5_root_classes":fig5["0.15"]["positive_example_gain_rho"]>1 and
                    all(fig5[str(x)]["half_limit_rho"]<1<fig5[str(x)]["over_limit_rho"] for x in (0.24,0.36)),
            "filter_i_stiff_stable_weak_needs_damping":cases["I"]["stiff"]["rho"]["0"]<1<
                    cases["I"]["weak"]["rho"]["0"] and cases["I"]["weak"]["rho"]["1"]<1,
            "filter_iii_ff_destabilizes_at_test_gain":cases["III"]["weak"]["rho"]["0"]<1<cases["III"]["weak"]["rho"]["1"],
        },
        "filters":cases,"figure_5_gain_limit":fig5,"max_sampled_model_mismatch":maxerr,"jury_comparison_count":len(jury_matches),
    }
    curves.update({"grid_inductance_h":grid,"resonance_ratio":gamma,"p_gain_limit_ohm":np.asarray(limit)})
    return metrics,curves
