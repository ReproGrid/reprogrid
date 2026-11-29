"""Audit original sequence Bode plots, grid variation and closed-loop roots."""

from math import pi

import numpy as np
from scipy.optimize import brentq

from model import Converter, SCALE, count_rhp


def bode_audit(converter,cfg,original,traces,checks):
    freq = np.unique(np.r_[np.geomspace(*cfg["figures"]["bode_hz"],1100),
                          np.linspace(43,57,2001)])
    s = 2j*pi*freq
    gnd,gd = converter.grid(converter.p["Lg_h"],1)
    zg = gnd(s/SCALE)/gd(s/SCALE)
    traces["tab_i_grid"] = np.column_stack((freq,zg.real,zg.imag))
    rows = {}
    for kind in ("vsg","tgci"):
        method = getattr(converter,kind)
        direct = getattr(converter,kind+"_direct")
        for seq,label in ((1,"positive"),(-1,"negative")):
            model = method(seq)
            z = model.value(s)
            traces[f"bode_{kind}_{label}"] = np.column_stack((freq,z.real,z.imag))
            test = 2j*pi*np.array([20,40,49,51,80,150,400,1000,3000])
            checks[f"{kind}_{label}_cleared_formula_agrees_with_direct_formula"] = np.max(
                abs(model.value(test)-direct(test,seq))/(1+abs(model.value(test))))<2e-12
        checks[f"{kind}_signed_frequency_conjugacy"] = np.max(
            abs(method(-1).value(s)-method(1).value(-s).conjugate()))<2e-10
        readings = []
        for unit in ("db","deg"):
            for f,measured in original["points"][f"{kind}_{unit}"]:
                z = method(1).value(2j*pi*f)
                actual = float(20*np.log10(abs(z))) if unit=="db" else float(np.angle(z,deg=True))
                diff = actual-measured
                if unit=="deg":
                    diff = (diff+180)%360-180
                readings.append({"unit":unit,"hz":f,"paper":measured,"calculated":actual,"difference":diff})
        rows[kind] = readings
        checks[f"{kind}_paper_magnitude_at_digitized_points"] = max(
            abs(row["difference"]) for row in readings if row["unit"]=="db")<.6
        checks[f"{kind}_paper_phase_at_digitized_points"] = max(
            abs(row["difference"]) for row in readings if row["unit"]=="deg")<5.
    alternate = converter.vsg(1,kvl=True).value(s)
    traces["bode_vsg_kvl"] = np.column_stack((freq,alternate.real,alternate.imag))
    return rows


def root_record(poly,numerics,case,checks):
    extents = numerics["contour_hz"]
    by_extent = [[count_rhp(poly,size,upper=True),count_rhp(poly,size,upper=False)] for size in extents]
    by_order = {}
    representative = None
    for order in numerics["pade_orders"]:
        poles = poly.rational_roots(order)
        unstable = poles[poles.real>1e-5]
        by_order[str(order)] = [int(np.sum(unstable.imag>0)),int(np.sum(unstable.imag<0))]
        if order==6:
            representative = max(poles,key=lambda s:s.real)
    count = by_extent[-1]
    checks[case+"_exact_contours_and_pade_agree"] = all(count==c for c in [*by_extent,*by_order.values()])
    outside = poly.outside_bound(2*pi*extents[-1]/SCALE)
    checks[case+"_outside_contour_root_exclusion"] = outside<1
    return {"rhp_positive_frequency":count[0],"rhp_negative_frequency":count[1],"rhp_total":sum(count),
            "exact_counts_by_extent_hz":dict(zip(map(str,extents),by_extent)),
            "outside_bound":outside,"pade_counts":by_order,
            "pade6_rightmost_rad_s":[float(representative.real),float(representative.imag)]}


def case_row(converter,kind,lg,count,numerics,label,checks,traces,pll=20,periods=1.5,kvl=False):
    grid = converter.grid(lg,count)
    options = {"kvl":kvl} if kind=="vsg" else {"label_hz":pll,"delay_periods":periods}
    method = getattr(converter,kind)
    seqp = method(1,**options)
    characteristic = seqp.output_characteristic(grid)
    result = root_record(characteristic,numerics,label,checks)
    frequencies = np.unique(np.r_[np.geomspace(5,10000,1200),np.linspace(43,57,1701)])
    s = 2j*pi*frequencies
    net = grid[0](s/SCALE)/grid[1](s/SCALE)
    pos,neg = (method(seq,**options).value(s) for seq in (1,-1))
    if kind=="vsg":
        p,n = pos/net,neg/net
    else:
        p,n = net/pos,net/neg
    traces[f"nyquist_{label}"] = np.column_stack((frequencies,p.real,p.imag,n.real,n.imag))
    probes = 2j*pi*np.array([20.,45.,55.,400.,2000.])
    z_ports = grid[0](probes/SCALE)/grid[1](probes/SCALE)
    checks[label+"_common_mode_grid_agrees_with_nodal"] = np.max(
        abs(z_ports-np.array([converter.grid_nodal(z,lg,count) for z in probes]))/(1+abs(z_ports)))<2e-12
    return {"lg_h":lg,"count":count,"pll_label_hz":pll if kind=="tgci" else None,**result}


def threshold(converter,base_pll,numerics,checks):
    plant = converter.tgci(1,label_hz=base_pll)
    def pole_real(scr):
        polynomial = plant.output_characteristic(converter.grid(converter.grid_lg(scr),1))
        return float(max(polynomial.rational_roots(8).real))
    crossing = float(brentq(pole_real,1.,11.,xtol=1e-9))
    sample_counts = []
    for scr in (crossing-.05,crossing+.05):
        polynomial = plant.output_characteristic(converter.grid(converter.grid_lg(scr),1))
        sample_counts.append([count_rhp(polynomial,numerics["contour_hz"][0],upper=b) for b in (True,False)])
    checks["pade_scr_crossing_bracket_confirmed_by_exact_delay"] = sum(sample_counts[0])>0 and sum(sample_counts[1])==0
    return {"pade8_crossing":crossing,"bracket_scr":[crossing-.05,crossing+.05],
            "exact_counts_positive_negative_frequency":sample_counts}


def calculate(cfg,original):
    traces,checks = {},{}
    f,t,n = (cfg[k] for k in ("figures","table_i","numerics"))
    converter = Converter(t,cfg["table_ii"])
    m = {"fig2_fig3":bode_audit(converter,cfg,original,traces,checks),
         "nominal_phase_voltage_peak_v":converter.v,"nominal_phase_current_peak_a":converter.i,
         "literal_power_angle_rad":converter.power_angle(False),"kvl_power_angle_rad":converter.power_angle(True),
         "pll_actual_baseline_bandwidth_hz":converter.pll_actual_bandwidth(20),
         "derived_table_i_scr":float(3*t["v_phase_rms_v"]**2/(t["rated_va"]*abs(
             t["Rg_ohm"]+1j*converter.omega*t["Lg_h"]))),
         "open_loop":{},"scr":{},"parallel":{},"pll_sensitivity":{},"delay_sensitivity":{}}
    for kind in ("vsg","tgci"):
        method = getattr(converter,kind)
        seqp = method(1)
        opened = seqp.denominator if kind=="vsg" else seqp.numerator
        m["open_loop"][kind] = root_record(opened,n,kind+"_open",checks)
        m["scr"][kind] = {}
        for scr in f["scr"]:
            m["scr"][kind][str(scr)] = case_row(converter,kind,converter.grid_lg(scr),1,n,
                                                 f"{kind}_scr{scr}",checks,traces)
        m["parallel"][kind] = {}
        for baseline,lg in (("table_i",t["Lg_h"]),("scr4",converter.grid_lg(4))):
            m["parallel"][kind][baseline] = {
                str(number):case_row(converter,kind,lg,number,n,f"{kind}_{baseline}_n{number}",checks,traces)
                for number in f["n_"+kind]}
    m["tgci_critical_scr"] = threshold(converter,20,n,checks)
    scr_axis = np.linspace(min(f["scr"]),max(f["scr"]),121)
    for kind in ("vsg","tgci"):
        plant = getattr(converter,kind)(1)
        modes = [max(plant.output_characteristic(converter.grid(converter.grid_lg(scr),1)).rational_roots(6).real)
                 for scr in scr_axis]
        traces[f"scr_sweep_{kind}"] = np.column_stack((scr_axis,modes))
    for pll in f["pll_label_hz"]:
        m["pll_sensitivity"][str(pll)] = {
            **case_row(converter,"tgci",t["Lg_h"],1,n,f"tgci_pll_{pll}",checks,traces,pll=pll),
            "actual_3db_bandwidth_hz":converter.pll_actual_bandwidth(pll),
            "gains":list(converter.pll_gains(pll))}
    for delay in (1.,2.):
        m["delay_sensitivity"][f"{delay:g}_Ts"] = {
            str(scr):case_row(converter,"tgci",converter.grid_lg(scr),1,n,
                              f"tgci_delay{delay:g}_scr{scr}",checks,traces,periods=delay) for scr in (4,11)}
    m["vsg_kvl_sensitivity"] = {str(scr):case_row(converter,"vsg",converter.grid_lg(scr),1,n,
                                                     f"vsg_kvl_scr{scr}",checks,traces,kvl=True) for scr in (1,4)}
    m["checks"] = {k:bool(v) for k,v in checks.items()}
    m["array_columns"] = {"bode":["frequency_hz","real_z","imag_z"],
                          "nyquist":["frequency_hz","real_positive_ratio","imag_positive_ratio",
                                     "real_negative_ratio","imag_negative_ratio"]}
    return m,traces
