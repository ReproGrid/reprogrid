"""Check the scalar specialization of Eqs. (24), (25) and (36) by exact rational arithmetic."""
from fractions import Fraction as F
import argparse
import json

def case(c, bound, disturbance, initial_s):
    a, b, k = F(-1), F(1), F(0)
    beta, relay = F(13), F(13, 10)
    state = initial_s / c
    sign = (initial_s > 0) - (initial_s < 0)
    nominal = (a - b*k)*state
    voltage = -(c*b*k*state + c*bound)/(c*b) - beta*initial_s - relay*sign
    actual = a*state + b*voltage + disturbance
    surface_rate = c*actual - c*nominal
    assert c*b != 0 and a-b*k < 0 and abs(disturbance) <= bound
    return dict(C=str(c), B=str(b), A=str(a), K=str(k), h='1', D=str(bound),
                f=str(disturbance), initial_current=str(state), initial_surface=str(initial_s),
                command=str(voltage), surface_rate=str(surface_rate),
                s_times_sdot=str(initial_s*surface_rate))

def proof():
    reversed_surface=case(F(-1),F(0),F(0),F(1,10))
    stationary_surface=case(F(1),F(1),F(-1),F(-7,130))
    assert reversed_surface['surface_rate']=='13/5' and reversed_surface['s_times_sdot']=='13/50'
    assert stationary_surface['surface_rate']=='0'
    return dict(proof_protocol='fuzzy_integral_sliding_reachability',source='Public accepted manuscript, Section III-B, Eqs. (24)–(28), (34)–(38), Theorem 2, pp. 5–6.',
                assumptions='One rule with weight one (or identical rules with weights summing to one). A=-1, B=1, K=0; controllable plant, stable A-BK, CB nonsingular, bounded scalar uncertainty. Both reaching gains are positive.',
                negative_CB=reversed_surface,positive_CB=stationary_surface,
                trajectory_negative_CB='For s>0, ds/dt=13s+13/10. Thus s(t)=(s(0)+1/10) exp(13t)-1/10 increases for every t>=0.',
                trajectory_positive_CB='For s<0, ds/dt=-(13s+7/10). The nonzero surface s=-7/130 is invariant and never reaches zero.',
                scope='The two examples disprove the general reaching implication under the printed assumptions. They do not diagnose the particular three-source PSIM case, whose full gains and plant are unavailable.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');p.parse_args()
    print(json.dumps(proof(),indent=2))
