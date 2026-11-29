"""Independent certificate from the terminal volt-seconds of a series resistor and inductor."""
from fractions import Fraction as Q
import json

def run():
    # The flux state plus resistive volt-seconds equals its initial value plus the
    # applied terminal volt-seconds. With L=R=1, that quantity is i + integral(i).
    s=Q(-7,130)
    voltage=-1-13*s+Q(13,10)
    dist=Q(-1)
    assert voltage==1 and voltage+dist==0
    factors=[Q(1),Q(3,4),Q(1,2),Q(1,3),Q(1,10)]
    checks=[]
    for decay in factors:
        current=s*decay
        resistive_volt_seconds=s*(1-decay)
        assert current+resistive_volt_seconds==s
        checks.append(dict(exp_minus_time=str(decay),current_A=str(current),
                           resistive_volt_seconds=str(resistive_volt_seconds),surface=str(s)))
    # For the opposite orientation the integral quantity grows when Vterm < 0.
    # These exact derivatives can also be recovered by differentiating
    # s(t)=(1/5)*exp(13t)-1/10 for the 0.1-A initial surface.
    rates=[]
    for exponential in [Q(1),Q(2),Q(3),Q(5)]:
        surface=Q(1,5)*exponential-Q(1,10)
        terminal_voltage=-13*surface-Q(13,10)
        analytic_derivative=Q(13,5)*exponential
        assert -terminal_voltage==analytic_derivative>0
        rates.append(dict(exp_13t=str(exponential),surface=str(surface),terminal_voltage=str(terminal_voltage),
                          derivative_from_terminal=str(-terminal_voltage)))
    return dict(proof_protocol='fuzzy_integral_sliding_reachability',component_values={'L_H':1,'R_ohm':1},
                positive_orientation_terminal_voltage=str(voltage+dist),nonzero_surface=str(s),
                free_decay_checks=checks,opposite_orientation_checks=rates)
if __name__=='__main__':print(json.dumps(run(),indent=2))
