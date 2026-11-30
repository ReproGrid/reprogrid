"""Rational enclosure of the SI-frequency threshold bound in Eqs. (19)–(20)."""
from fractions import Fraction as Q
from math import factorial
import json

def bound(line,edge,lag,settling):
    x=edge/lag
    assert 0<x<=1
    terms=[(-x)**j/factorial(j) for j in range(10)]
    exp_lo=sum(terms);exp_hi=sum(terms[:9])
    angular_gain=Q(92,10)*line/(settling*edge)
    lo,hi=angular_gain*(1-exp_hi),angular_gain*(1-exp_lo)
    # 333/106 < pi < 355/113. Angles in the PI equations are radians.
    fl,fh=lo/(2*Q(355,113)),hi/(2*Q(333,106))
    return dict(line_R_pu=str(line),edge_s=str(edge),LPF_s=str(lag),settling_s=str(settling),
                angular_rate_rad_s2=[str(lo),str(hi)],frequency_rate_Hz_per_s=[str(fl),str(fh)])
def run():
    key=bound(Q('.02'),Q('.01'),Q('.2'),Q('.1'))
    lo,hi=map(Q,key['frequency_rate_Hz_per_s'])
    assert Q('1.42')<lo<hi<Q('1.44')<Q('2.5')<5
    cases=[bound(r,dt,Q('.2'),Q('.1')) for r in [Q('.02'),Q('.05'),Q('.10')] for dt in [Q('.002'),Q('.005'),Q('.010')]]
    return dict(proof_protocol='pll_rocof_frequency_units',original_example=key,cases=cases,
                source_grid_rate_lower_Hz_s='2.5',selected_threshold_Hz_s='5',
                conclusion='Interpreted in cycles/s, the guaranteed threshold upper bound of the stated low-resistance example is below its requested 2.5 Hz/s lower bound. The angle-domain calculation is in rad/s². Actual fault trajectories may still trip the relay.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
