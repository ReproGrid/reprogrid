"""Verify the printed voltage/current polygons in a two-step PMSM current QP."""

import json
from itertools import combinations
from math import cos, pi, sqrt

import numpy as np
from scipy.linalg import expm
from scipy.optimize import LinearConstraint, minimize


SAMPLE_TIME = 100e-6
R = 0.5
L = 655.5e-6
FLUX = 0.006616
POLE_PAIRS = 8
BUS_VOLTAGE = 48.0
CURRENT_LIMIT = 5.0
WY = 10.0
WU = 1.0


def polygon(count):
    angles = np.arange(count) * 2 * pi / count
    return np.column_stack((np.sin(angles), np.cos(angles)))


def vertices(matrix, bounds):
    output = []
    for i, j in combinations(range(len(bounds)), 2):
        pair = matrix[[i, j]]
        if abs(np.linalg.det(pair)) < 1e-12:
            continue
        point = np.linalg.solve(pair, bounds[[i, j]])
        if np.max(matrix @ point - bounds) < 1e-9:
            output.append(point)
    return np.array(output)


def discrete_plant(rpm):
    speed = rpm * 2 * pi / 60 * POLE_PAIRS
    continuous = np.array([[-R / L, speed], [-speed, -R / L]])
    # Augment the voltage input and the constant electrical-speed disturbance.
    augmented = np.zeros((5, 5))
    augmented[:2, :2] = continuous
    augmented[:2, 2:4] = np.eye(2) / L
    augmented[1, 4] = -FLUX * speed / L
    transition = expm(augmented * SAMPLE_TIME)
    return transition[:2, :2], transition[:2, 2:4], transition[:2, 4]


def enumerate_qp(hessian, gradient, matrix, bounds):
    candidates = []
    free = np.linalg.solve(hessian, -gradient)
    if np.max(matrix @ free - bounds) <= 1e-9:
        candidates.append(free)
    for i in range(len(bounds)):
        normal = matrix[i]
        correction = np.linalg.solve(hessian, normal)
        multiplier = (normal @ free - bounds[i]) / (normal @ correction)
        point = free - multiplier * correction
        if multiplier >= -1e-9 and np.max(matrix @ point - bounds) <= 1e-9:
            candidates.append(point)
    candidates.extend(vertices(matrix, bounds))
    assert candidates, "The chosen horizon has no feasible point"
    return min(candidates, key=lambda u: .5 * u @ hessian @ u + gradient @ u)


def run(include_cases=False):
    voltage_normal = polygon(6)
    current_normal = polygon(8)
    voltage_radius = BUS_VOLTAGE / sqrt(3)
    voltage_bound = np.full(6, voltage_radius * cos(pi / 6))
    current_bound = np.full(8, CURRENT_LIMIT * cos(pi / 8))
    geometry = {}
    for name, normals, bounds, radius in (
        ("voltage", voltage_normal, voltage_bound, voltage_radius),
        ("current", current_normal, current_bound, CURRENT_LIMIT),
    ):
        corners = vertices(normals, bounds)
        assert len(corners) == len(bounds)
        assert np.max(abs(np.linalg.norm(corners, axis=1) - radius)) < 1e-12
        assert np.max(np.linalg.norm(corners, axis=1)) <= radius + 1e-12
        geometry[name] = {"corners": len(corners), "circumradius": radius,
                          "inradius": float(bounds[0]), "area_fraction_of_circle": len(bounds) * np.sin(2*pi/len(bounds)) / (2*pi)}

    initial = [np.zeros(2)] + [4.25 * np.array([np.cos(a), np.sin(a)])
                              for a in np.arange(8) * pi / 4]
    rows = []
    for rpm in (-1000, 0, 1000):
        a, b, disturbance = discrete_plant(rpm)
        for x in initial:
            assert np.max(current_normal @ x - current_bound) < 0
            for q_reference in (-8, -5, 0, 5, 8):
                target = np.array([0., q_reference])
                # Nu=1 holds the voltage fixed across the two prediction steps.
                predictions = [b, (a + np.eye(2)) @ b]
                offsets = [a @ x + disturbance,
                           a @ a @ x + (a + np.eye(2)) @ disturbance]
                hessian = 2 * (WU*np.eye(2) + WY*sum(p.T @ p for p in predictions))
                gradient = 2*WY*sum(p.T @ (s - target) for p, s in zip(predictions, offsets, strict=True))
                constraints = np.vstack([voltage_normal, *(current_normal @ p for p in predictions)])
                bounds = np.r_[voltage_bound, *(current_bound - current_normal @ s for s in offsets)]
                chosen = enumerate_qp(hessian, gradient, constraints, bounds)

                def cost(u):
                    return WY * sum(np.dot(p @ u + s - target, p @ u + s - target)
                                    for p, s in zip(predictions, offsets, strict=True)) + WU * (u @ u)

                solved = minimize(cost, np.zeros(2), jac=lambda u: hessian @ u + gradient,
                                  constraints=LinearConstraint(constraints, -np.inf, bounds),
                                  method="SLSQP", options={"ftol": 1e-10, "maxiter": 200})
                assert solved.success, solved.message
                mismatch = float(np.max(abs(chosen - solved.x)))
                violation = float(max(0, np.max(constraints @ chosen - bounds)))
                assert mismatch < 2e-5 and violation < 1e-9
                next_current = [p @ chosen + s for p, s in zip(predictions, offsets, strict=True)]
                assert np.linalg.norm(chosen) <= voltage_radius + 1e-9
                assert max(np.linalg.norm(point) for point in next_current) <= CURRENT_LIMIT + 1e-9
                active = np.flatnonzero(abs(constraints @ chosen - bounds) < 1e-7).tolist()
                rows.append({"speed_rpm": rpm, "initial_current_a": x.tolist(), "iq_reference_a": q_reference,
                             "voltage_v": chosen.tolist(), "predicted_current_a": [p.tolist() for p in next_current],
                             "active_constraints": active, "solver_voltage_max_error_v": mismatch,
                             "constraint_max_violation": violation})
    print(json.dumps({
        "doi": "10.1109/TPEL.2022.3225626",
        "scope": "Nominal frozen-speed model, Np=2, Nu=1, previous voltage zero, no observer or measurement delay.",
        "geometry": geometry, "cases": len(rows),
        "maximum_solver_voltage_error_v": max(r["solver_voltage_max_error_v"] for r in rows),
        "maximum_constraint_violation": max(r["constraint_max_violation"] for r in rows),
        "cases_with_active_constraints": sum(bool(r["active_constraints"]) for r in rows),
        "representative_cases": [r for r in rows if np.allclose(r["initial_current_a"], 0)],
        **({"operating_points": rows} if include_cases else {}),
    }, indent=2))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--all-cases", action="store_true")
    run(parser.parse_args().all_cases)
