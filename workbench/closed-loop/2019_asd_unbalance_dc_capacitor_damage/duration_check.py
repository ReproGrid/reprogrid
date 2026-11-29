"""Invert the one-stage forward law at constant stress by exact base-two ratios."""
from fractions import Fraction as Q
import json


def recover(damage, duration_h, q):
    # Positive nth roots are unique. These constructed examples have exact dyadic life ratios.
    forward=lambda life: (Q(duration_h,life))**q
    choices=[(105-10*k,5000*(2**k)) for k in range(5)]
    return next(t for t,life in choices if forward(life)==damage)


def run():
    cases=[]
    for exponent in (1,2,3):
        for duration in (125,250,500):
            cold=(Q(duration,20000))**exponent
            warm=(Q(duration,10000))**exponent
            true_cold=recover(cold,duration,exponent)
            true_warm=recover(warm,duration,exponent)
            # Eq. (10) is a strictly decreasing function of D at fixed L0,V and p2>0.
            # Rearranging Eq. (4) after Eq. (7) shows the inverse must increase with D.
            assert warm>cold and true_cold==85 and true_warm==95
            assert warm/cold==2**exponent
            cases.append(dict(q=exponent,hours=duration,cold_damage=str(cold),warm_damage=str(warm),
                true_change_C=true_warm-true_cold,printed_change_sign=-1))
    same_damage=Q(500,20000)**2
    assert same_damage==Q(250,10000)**2
    assert (recover(same_damage,500,2),recover(same_damage,250,2))==(85,95)
    return dict(proof_protocol='capacitor_damage_temperature_inverse',equal_damage=str(same_damage),
        duration_temperature_pairs=[[500,85],[250,95]],fixed_duration_checks=cases,
        scope='Constant voltage V=V0, T0=105 °C, L0=5000 h, p2=10 °C. Only the inverse as printed in Eq. (10) of the accepted manuscript is tested. Thermal and lifetime measurements are outside this proof.')


if __name__=='__main__':print(json.dumps(run(),indent=2))
