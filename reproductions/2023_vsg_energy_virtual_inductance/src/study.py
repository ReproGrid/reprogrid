"""Parameter-controlled reproduction of Figs. 3, 6, 8 and 9."""

import numpy as np

from model import critical_ratio, linear_system, return_ratio


def calculate(cfg, source):
    artwork = cfg["figures"]
    assumptions = cfg["assumptions"]
    table = cfg["table_I"]
    cutoff = assumptions["nominal_filter_rad_s"]
    hold_lg, hold_rg = artwork["fig6a_lg_h"], assumptions["nominal_fig8_rg_ohm"]
    w = np.geomspace(1, 5000, 3500)
    plots = {"omega_rad_s": w}
    summary = {}
    residuals = []
    exercises = {"fig3": [(r,hold_lg,0) for r in artwork["fig3_rg_ohm"]],
                 "fig6a": [(r,hold_lg,0) for r in np.linspace(*artwork["fig6_rg_range_ohm"],41)],
                 "fig6b": [(artwork["fig6b_rg_ohm"],g,0) for g in np.linspace(*artwork["fig6_lg_range_h"],41)],
                 "fig8": [(hold_rg,hold_lg,l) for l in np.linspace(*artwork["fig8_lv_range_h"],41)],
                 "fig9": [(hold_rg,hold_lg,l) for l in artwork["fig9_lv_h"]]}
    for name, cases in exercises.items():
        rows, all_poles = [], []
        for j, (r,g,l) in enumerate(cases):
            A, op, eq, err = linear_system(cfg,r,g,l,cutoff)
            e = np.linalg.eigvals(A)
            all_poles.append(e)
            residuals.append([eq,err])
            if name in ("fig3","fig9"):
                rr = return_ratio(A,table,w)
                plots[f"{name}_{j}"] = rr
                dom = e[np.argmax(e.real)]
                rows.append({"rg_ohm":r,"lg_h":g,"lv_h":l,"pole":[float(dom.real),float(abs(dom.imag))],
                             "crossings":critical_ratio(w,rr,[60,160]),"operating_phase_deg":float(np.rad2deg(op[4])),
                             "operating_phase_peak_v":float(op[6])})
        plots[f"{name}_poles"] = np.array(all_poles)
        if rows:
            summary[name] = rows

    sensitivity = []
    for lp in assumptions["filter_sweep_rad_s"]:
        row = {"cutoff_rad_s":lp}
        for name in ("fig3","fig9"):
            row[name] = []
            for r,g,l in exercises[name]:
                A, *_ = linear_system(cfg,r,g,l,lp)
                eig = np.linalg.eigvals(A)
                row[name].append(float(eig.real.max()))
        sensitivity.append(row)
    residuals = np.max(residuals, axis=0)
    checks = {"equilibrium_and_finite_difference":residuals[0]<1e-6 and residuals[1]<1e-8,
              "fig3_original_resistance_cases":artwork["fig3_rg_ohm"]==source["fig3_rg_ohm"],
              "fig9_original_virtual_inductances":artwork["fig9_lv_h"]==source["fig9_lv_h"],
              "closed_loop_sweeps_complete":all(np.isfinite(plots[n+"_poles"]).all() for n in exercises)}
    return {"checks": {k:bool(v) for k,v in checks.items()}, "cases": summary, "filter_sensitivity":sensitivity,
            "max_equilibrium_power_w": float(residuals[0]),"max_relative_jacobian_error":float(residuals[1])}, plots
