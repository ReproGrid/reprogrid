from math import pi, sqrt

import numpy as np

CASES = ("A_export", "B_swap")

def operating_point(p, case):
    """RMS cosine phasors. Delta currents follow ab, bc, ca in Fig. 2."""
    incidence = np.array([[1., 0., -1.], [-1., 1., 0.], [0., -1., 1.]])
    w = 2*pi*p["f_Hz"]
    Zs = p["Rphase_ohm"] + 1j*w*p["Lphase_H"]
    Za = p["Rarm_ohm"] + 1j*w*p["Larm_H"]
    E = p["Vll_RMS_V"]/sqrt(3)*np.exp(-2j*pi*np.arange(3)/3)
    Ibase = p["Sb_VA"]/(sqrt(3)*p["Vll_RMS_V"])
    if case == "A_export":
        Is = p["active_export_W"] / p["Sb_VA"] * Ibase * E/abs(E)
        Ic = 0j
    elif case == "B_swap":
        Is = np.zeros(3,complex)
        v = incidence.T @ E
        rows = np.array([v[0]-v[1], v[0]-v[2]])
        # The arm reactor drop is common to all branches when Is=0, so it
        # cancels in the power differences defined by Eq. (36).
        rhs = p["Sb_VA"] * np.array([p["transfer_AB_BC_pu"],p["transfer_AB_CA_pu"]])
        a,b = np.linalg.solve(np.column_stack((rows.real,rows.imag)),rhs)
        Ic = complex(a,b)
    else:
        raise ValueError(case)
    Iarm = -incidence.T @ Is / 3 + Ic
    Upcc = E+Zs*Is
    Uarm = incidence.T @ Upcc-Za*Iarm
    assert np.max(abs(Is+incidence@Iarm)) < 1e-8
    P = (Uarm*Iarm.conj()).real
    transfer = np.array([P[0]-P[1], P[0]-P[2]])/p["Sb_VA"]
    return E, Is, Uarm, Iarm, Ic, P, transfer

def energy_nominal_J(p, multiplier):
    vsm = multiplier*sqrt(2)*p["Vll_RMS_V"]/p["N"]*p["assumed_sm_Vref_ratio_to_vll_peak_per_module"]
    return .5*p["N"]*p["Csm_F"]*vsm*vsm

def energy_wave(p,U,I,t):
    w = 2*pi*p["f_Hz"]
    wave = np.exp(2j*w*np.asarray(t))
    return (wave[...,None]*(U*I)[None,:]).imag/(2*w)

def delta_statcom_study(q):
    p, inputs, results, sensitivity, traces = q["frozen_inputs"], {}, {}, {}, {}
    t = np.arange(round(p["duration_s"]/p["step_s"])+1)*p["step_s"]
    c = np.exp(2j*pi*p["f_Hz"]*t)
    cpeak = lambda ph: (sqrt(2)*c[:,None]*np.atleast_1d(ph)[None,:]).real
    Ibase=p["Sb_VA"]/(sqrt(3)*p["Vll_RMS_V"])
    for name in CASES:
        E, Is, Uarm, Iarm, Ic, P, transfer = operating_point(p,name)
        energy_delta = energy_wave(p,Uarm,Iarm,t)
        cap_pu = np.sqrt(1+energy_delta/energy_nominal_J(p,1.))
        traces[name] = np.column_stack([t,cpeak(Is),cpeak(Iarm),cpeak(Ic),cap_pu])
        inputs[name] = {
            "phase_grid_rms_current_A":abs(Is), "delta_rms_current_A":abs(Iarm),
            "circulating_rms_A":abs(Ic), "arm_p_mean_W":P,
            "mean_power_transfer_pu":transfer,
            "net_ac_power_export_W":float((E*Is.conj()).real.sum()),
            "physical_arm_E_absorption_W":float(P.sum()),
            "phase_and_arm_R_loss_W":float(p["Rphase_ohm"]*sum(abs(Is)**2)+p["Rarm_ohm"]*sum(abs(Iarm)**2)),
        }
        sensitivity[name] = {
            str(mult): np.ptp(np.sqrt(1+energy_delta/energy_nominal_J(p,mult)),axis=0)
            for mult in p["cap_base_sensitivity"]
        }
        if name == "A_export":
            results.update({"A_active_current_pu":abs(Is[0])/Ibase,"A_circulating_rms_pu":abs(Ic)/Ibase})
        else:
            results.update({"B_grid_rms_max_pu":max(abs(Is))/Ibase,"B_transfer_pu":transfer.tolist()})
    inputs["AB_CA_differential_RL"] = [
        p["Rarm_ohm"]+3*p["Rphase_ohm"],p["Larm_H"]+3*p["Lphase_H"]]
    return results, inputs, sensitivity, {}, traces
