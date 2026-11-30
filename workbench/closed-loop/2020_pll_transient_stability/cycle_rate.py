"""Independent calibration through phase accumulation in cycles and an RC energy balance."""
from fractions import Fraction as Q
import json
def run():
    kp=Q(92);R=Q(1,50);edge=Q(1,100);lag=Q(1,5)
    # A proportional angular-speed change over a linear edge adds triangular
    # phase area = kp*R*edge/2 radians. Counting complete turns divides by 2π.
    area=kp*R*edge/2
    pi_lo,pi_hi=Q(333,106),Q(355,113)
    slope=(area/(pi_hi*edge**2),area/(pi_lo*edge**2))
    # Passive first order RC driven by this constant slope for 10 ms. Euler
    # backward and forward give lower and upper enclosures on charge rise.
    steps=200;h=edge/(lag*steps)
    low=slope[0]*(1-(1+h)**(-steps))
    high=slope[1]*(1-(1-h)**steps)
    assert Q('1.42')<low<high<Q('1.44')
    return dict(proof_protocol='pll_rocof_frequency_units',phase_triangle_rad=str(area),
                raw_frequency_slope_Hz_s=list(map(str,slope)),RC_Hz_s_bounds=list(map(str,[low,high])),
                increasing_below_source_minimum=high<Q('2.5'),below_selected_trigger=high<5)
if __name__=='__main__':print(json.dumps(run(),indent=2))
