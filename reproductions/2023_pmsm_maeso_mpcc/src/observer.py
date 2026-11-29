"""Check frozen-speed MAESO observer poles for the two printed gain formulas."""

import json
from math import pi, sqrt

import numpy as np


SAMPLE_TIME_S = 1e-4
NOMINAL_RESISTANCE_OHM = 0.5
NOMINAL_INDUCTANCE_H = 655.5e-6
POLE_PAIRS = 8
PARAMETER_FACTORS = {"C1": (1.0, 1.0), "C2": (0.1, 0.5), "C3": (5.0, 2.0)}


def error_matrix(bandwidth, speed, ratio, omit_resistance):
    # Scale the disturbance error by bandwidth so both state blocks have units of A.
    identity = np.eye(2)
    current_model = np.array([[-ratio, speed], [-speed, -ratio]])
    current_injection = np.diag([2 * bandwidth + speed, 2 * bandwidth - speed])
    if not omit_resistance:
        current_injection -= ratio * identity
    return np.block([
        [current_model - current_injection, bandwidth * identity],
        [-bandwidth * identity, np.zeros((2, 2))],
    ])


def analytic_discrete_radius(bandwidth, residual_ratio):
    damping = 2 * bandwidth + residual_ratio
    discriminant_sqrt = sqrt(residual_ratio * (4 * bandwidth + residual_ratio))
    poles = [(-damping - discriminant_sqrt) / 2,
             -2 * bandwidth**2 / (damping + discriminant_sqrt)]
    return max(abs(1 + SAMPLE_TIME_S * pole) for pole in poles)


def cross_check(ratio, omit_resistance):
    residual_ratio = ratio if omit_resistance else 0
    boundary = 2 / SAMPLE_TIME_S - sqrt(2 * residual_ratio / SAMPLE_TIME_S)
    family = []
    max_polynomial_error = 0.0
    for relative in (0.05, 0.25, 0.75, 0.98, 1.0, 1.02, 1.1):
        bandwidth = relative * boundary
        analytic_radius = analytic_discrete_radius(bandwidth, residual_ratio)
        # Determinants and eigenvalues come directly from the printed matrix.
        numerical = []
        for rpm in (-1000, -500, 0, 500, 1000):
            electrical_speed = rpm * (2 * pi / 60) * POLE_PAIRS
            matrix = error_matrix(bandwidth, electrical_speed, ratio, omit_resistance)
            # Normalize s by bandwidth to compare polynomial coefficients in a similar range.
            factor = [1, 2 + residual_ratio / bandwidth, 1]
            expected = np.polymul(factor, factor)
            measured = np.poly(matrix / bandwidth)
            error = float(np.max(np.abs(expected - measured) / np.maximum(1, np.abs(expected))))
            max_polynomial_error = max(max_polynomial_error, error)
            numeric_radius = float(np.max(abs(np.linalg.eigvals(np.eye(4) + SAMPLE_TIME_S * matrix))))
            # Nearly defective repeated poles perturb an eigensolver's computed radius.
            assert abs(numeric_radius - analytic_radius) < 1e-3
            if relative != 1.0:
                assert (numeric_radius < 1) == (relative < 1)
            numerical.append(numeric_radius)
        family.append({
            "fraction_of_limit": relative,
            "bandwidth_rad_s": bandwidth,
            "analytic_discrete_spectral_radius": analytic_radius,
            "numerical_range_over_rpm": [min(numerical), max(numerical)],
        })
    assert max_polynomial_error < 1e-12
    assert abs(analytic_discrete_radius(boundary, residual_ratio) - 1) < 1e-12
    return {"strict_upper_limit_rad_s": boundary, "strict_upper_limit_hz": boundary / (2 * pi),
            "max_scaled_coefficient_error": max_polynomial_error, "points": family}


def main():
    models = {}
    for case, (r_factor, l_factor) in PARAMETER_FACTORS.items():
        ratio = NOMINAL_RESISTANCE_OHM * r_factor / (NOMINAL_INDUCTANCE_H * l_factor)
        models[case] = {
            "resistance_over_inductance_per_s": ratio,
            "equation_27_full_gain": cross_check(ratio, False),
            "equation_28_simplified_gain": cross_check(ratio, True),
        }
    print(json.dumps({
        "doi": "10.1109/TPEL.2022.3225626",
        "sampling_s": SAMPLE_TIME_S,
        "frozen_mechanical_speeds_rpm": [-1000, -500, 0, 500, 1000],
        "assumption": "Frozen-speed observer error with identical model in the reference and observer and constant disturbance. Case factors are applied consistently to both the observer model and gains.",
        "results": models,
    }, indent=2))


if __name__ == "__main__":
    main()
