"""Figure 3 series feeder network at the inner voltage tracking limit."""
import numpy as np
from scipy.linalg import expm


def laplacian(n, edges):
    matrix = np.zeros((n, n))
    for a, b in edges:
        matrix[a, a] += 1
        matrix[b, b] += 1
        matrix[a, b] -= 1
        matrix[b, a] -= 1
    return matrix


def equilibrium(p, load, constant_power, secondary):
    nominal = p["bus_v"]
    effective = np.add(p["droop_v_a"], p["line_r_ohm"])
    conductance = np.sum(1/effective)
    if secondary:
        bus = nominal
    elif constant_power:
        bus = (nominal + np.sqrt(nominal**2 - 4*load/conductance))/2
    else:
        bus = nominal*conductance/(conductance + 1/load)
    total = load/bus if constant_power else bus/load
    branch = total/(effective*conductance)
    return bus, branch


def rhs(y, p, load, constant_power, secondary, tau):
    i, x = y[:4], y[4:8]
    graph = laplacian(4, p["edges"])
    bus = load/sum(i) if constant_power else load*sum(i)
    u = x + np.add(p["droop_v_a"], p["line_r_ohm"])*i
    if not secondary:
        u = np.zeros(4)
    command = p["bus_v"] - np.asarray(p["droop_v_a"])*i
    if tau:
        applied_u, port_v = y[8:12], y[12:16]
        filters = np.r_[u-applied_u, command+applied_u-port_v]/tau
    else:
        port_v = command + u
        filters = []
    dx = -p["alpha"]*x - p["beta"]*graph@u if secondary else np.zeros(4)
    di = (port_v - bus - np.asarray(p["line_r_ohm"])*i)/p["line_l_h"]
    return np.r_[di, dx, filters]


def initial(p, load, constant_power, secondary, tau):
    bus, current = equilibrium(p, load, constant_power, secondary)
    if not tau:
        return np.r_[current, np.zeros(4)]
    u = np.add(p["droop_v_a"], p["line_r_ohm"])*current if secondary else np.zeros(4)
    return np.r_[current, np.zeros(4), u, bus + np.asarray(p["line_r_ohm"])*current]


def linear_resistive(p, load, secondary, tau):
    dimension = 16 if tau else 8
    zero = np.zeros(dimension)
    bias = rhs(zero, p, load, False, secondary, tau)
    matrix = np.column_stack([
        rhs(e, p, load, False, secondary, tau)-bias for e in np.eye(dimension)
    ])
    augmented = np.zeros((dimension+1, dimension+1))
    augmented[:-1, :-1] = matrix
    augmented[:-1, -1] = bias
    return augmented


def sample_resistive(p, times, loads, tau, step):
    y = np.r_[initial(p, loads[0], False, False, tau), 1.]
    at = []
    for k, load in enumerate(loads):
        a = linear_resistive(p, load, k > 0, tau)
        advance = expm(a*step)
        local = np.arange(round((times[k+1]-times[k])/step)+1)*step
        rows = [y.copy()]
        for _ in local[1:]:
            y = advance@y
            rows.append(y.copy())
        states = np.asarray(rows)
        at.append(np.column_stack((times[k]+local, load*np.sum(states[:, :4], axis=1), states[:, :-1])))
    return np.vstack(at)
