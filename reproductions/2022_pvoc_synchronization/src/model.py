"""Fig. 5 network and the reduced Eqs. (31)-(33)."""

import numpy as np


def network(settings, case, capacitance=0.0):
    table = settings["table_i"]
    base_z = 1.5 * table["voltage_peak_v"] ** 2 / table["power_w"]
    omega = 2 * np.pi * table["frequency_hz"]
    x_out = omega * table["output_l_h"] / base_z
    line = omega * table["line_l_h"] / base_z
    short = omega * settings["section_iv"]["short_branch_h"] / base_z
    branches = {"healthy": ((line, 1), (line, 1)),
                "open": ((line, 1),), "short": ((line, 1), (short, 0))}[case]
    b = omega * capacitance * base_z
    branch_sum = sum(1 / x for x, _ in branches)
    source_term = sum(e / x for x, e in branches)
    denominator = 1 / x_out + branch_sum - b
    cross = source_term / (x_out * denominator)
    self_q = 1 / x_out - 1 / (x_out ** 2 * denominator)
    return cross, self_q, x_out, branches, b


def powers(delta, u, net):
    p_cross, q_self = net[:2]
    return p_cross * u * np.sin(delta), q_self * u ** 2 - p_cross * u * np.cos(delta)


def independent_powers(delta, u, net):
    _, _, out, branches, b = net
    bridge = u * np.exp(1j * delta)
    matrix = 1 / (1j * out) + 1j * b
    source = bridge / (1j * out)
    for x, end in branches:
        matrix += 1 / (1j * x)
        source += end / (1j * x)
    poc = source / matrix
    s = bridge * np.conjugate((bridge - poc) / (1j * out))
    return s.real, s.imag


def gains(settings, speed, interpretation):
    table = settings["table_i"]
    p = table["power_gain"]
    radial = table["radial_gain"][speed]
    if interpretation == "SI":
        voltage_squared = table["voltage_peak_v"] ** 2
        p *= table["power_w"] / voltage_squared
        radial *= voltage_squared
    return p, radial


def rhs(state, net, command, gain, method):
    delta, u = state
    p, q = powers(delta, u, net)
    p_ref, q_ref = command
    gain_p, beta = gain
    radial = beta * (1 - u ** 2) * u
    if method == "dVOC1":
        return gain_p * (p_ref - p) / u ** 2, radial + gain_p * (q_ref - q) / u
    q_error = q_ref - q / u ** 2
    if method == "PVOC":
        q_error = -np.sign(u ** 2 - 1) * abs(q_error)
    return gain_p * (p_ref - p / u ** 2), radial + gain_p * q_error * u
