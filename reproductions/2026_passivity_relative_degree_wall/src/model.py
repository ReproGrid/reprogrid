"""Frequency-domain passivity of the article's cascaded small inverter model."""
import numpy as np
from scipy.signal import TransferFunction


def factors(p, s):
    reference = p["DV"]/(1+p["tau"]*s)
    vp = p["kvp"]*s+p["kvi"]
    cp = p["kip"]*s+p["kii"]
    v = vp/(p["Cf"]*s*s+vp)
    c = cp/(p["Lf"]*s*s+p["Rf"]*s+cp)
    return reference, v, c, 1/(1+p["Td"]*s)


def dynamic_index(p, s):
    v = p["Cf"]*s*s/(p["kvp"]*s+p["kvi"])
    c = (p["Lf"]*s*s+p["Rf"]*s)/(p["kip"]*s+p["kii"])
    return 1+v+c


def normalized(open_orders, s):
    return np.array([(1+s)**(-n) for n in open_orders])


def feedback_model(n, gain, tau):
    den = (np.poly1d([tau,1])**n).c.copy()
    den[-1] += gain
    return TransferFunction([gain],den)
