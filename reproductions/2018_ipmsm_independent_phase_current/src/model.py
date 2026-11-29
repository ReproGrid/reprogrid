"""Fig. 6 active-vector synthesis and branch current observations."""

import numpy as np


STATES = np.array([[1,0,0],[1,1,0],[0,1,0],[0,1,1],[0,0,1],[1,0,1]], dtype=int)
VECTORS = np.exp(1j * np.arange(6) * np.pi / 3)
OBSERVATION = ((0,1),(2,-1),(1,1),(0,-1),(2,1),(1,-1))
ORDERS = ((3,5,1),(3,5,0,1),(0,5,3,1),(0,5,1))
MEASURED = ((3,5,1),(3,5,1),(0,5,1),(0,5,1))


def sector(reference):
    index = int(np.floor(np.angle(reference) / (np.pi/3) + 0.5)) % 6
    return index, reference * VECTORS[index].conjugate()


def part(x, mu):
    return int(np.searchsorted([0.5-1.5*mu, 0.5-mu, 0.5+0.5*mu], x))


def literal(local, mu):
    x, y = local.real, local.imag
    s = y / np.sqrt(3)
    selection = part(x, mu)
    if selection == 0:
        t = [(1-2*x)/3,(1+x)/3-s,(1+x)/3+s]
    elif selection == 1:
        t = [(1+mu-2*x)/3,(1-2*mu+x)/3-s,mu,(1-2*mu+x)/3+s]
    elif selection == 2:
        t = [-1+3*mu+2*x,1-2*mu-x-s,mu,1-2*mu-x+s]
    else:
        t = [-1+2*x,1-x-s,1-x+s]
    return selection, np.array(t)


def direct_solution(local, mu, membership):
    """Independent constrained space-vector volt-second solution."""
    vector = VECTORS[list(ORDERS[membership])]
    matrix = np.vstack([np.ones(vector.size), vector.real, vector.imag])
    rhs = [1.0, local.real, local.imag]
    if vector.size == 4:
        matrix = np.vstack([matrix,[0,0,1,0]])
        rhs.append(mu)
    return np.linalg.solve(matrix,rhs)


def design(reference, mu):
    k, local = sector(reference)
    membership, t = literal(local, mu)
    indices = (np.array(ORDERS[membership]) + k) % 6
    return indices, t, membership, k


def sample_timestamps(duty, order, membership, k, offset):
    starts = np.r_[0, np.cumsum(duty[:-1])]
    times = starts + offset * duty
    sample = dict(zip(order.tolist(),times.tolist()))
    return {(i+k)%6: sample[(i+k)%6] for i in MEASURED[membership]}


def cyclic_commutations(states):
    return int(np.count_nonzero(states != np.roll(states,1,axis=0)))


def balanced_current(time_s, amplitude, hertz, phase=0.0):
    t = np.asarray(time_s)
    return amplitude * np.cos(2*np.pi*hertz*t[...,None]+phase-np.arange(3)*2*np.pi/3)


def reconstruct(samples, ts, f_hz, amplitude, phase):
    decoded = np.empty(3)
    independent_error = 0
    for state, frac in samples.items():
        currents = balanced_current(frac*ts,amplitude,f_hz,phase)
        idc = STATES[state] @ currents
        index, sign = OBSERVATION[state]
        decoded[index] = sign * idc
        independent_error = max(independent_error, float(abs(decoded[index]-currents[index])))
    two_phase = decoded.copy()
    two_phase[2] = -decoded[0]-decoded[1]
    common = balanced_current(ts/2,amplitude,f_hz,phase)
    return independent_error, decoded, two_phase, common
