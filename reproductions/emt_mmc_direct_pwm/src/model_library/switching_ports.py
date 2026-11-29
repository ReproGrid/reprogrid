import numpy as np

def triangle(cycles):
    return 1 - 4*np.abs(np.remainder(cycles,1.)-.5)
