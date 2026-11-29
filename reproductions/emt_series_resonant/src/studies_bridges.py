import numpy as np

from scipy.linalg import expm

def linear_event_trace(edges, matrices, initial, rate, values, subdivisions=32):
    state = np.r_[initial, 1.]
    rows = [[edges[0]/rate, *values(state[:-1], 0)]]
    for i, (start, stop) in enumerate(zip(edges[:-1], edges[1:])):
        update = expm(matrices[i]*(stop-start)/(rate*subdivisions))
        for step in range(1, subdivisions+1):
            state = update @ state
            t = start+(stop-start)*step/subdivisions
            rows.append([t/rate, *values(state[:-1], i)])
    return np.asarray(rows)
