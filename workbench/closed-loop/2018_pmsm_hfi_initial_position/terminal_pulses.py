"""Independent physical winding calculation in stationary alpha-beta coordinates."""
from fractions import Fraction as Q
import json

def pulse(cos2,sin2,volts,t):
    # Rotate the d/q inverse winding inductance into the terminal frame.
    # e is the rotor angle relative to the injected alpha-axis voltage.
    d=1/Q('0.0178');q=1/Q('0.0784')
    aa=(d+q+(d-q)*cos2)/2
    ba=(d-q)*sin2/2
    # Apply a positive interval and an equal negative interval from rest.
    # The sampled second difference is twice the first interval response.
    i=2*volts*t*aa;j=2*volts*t*ba
    # In the frame offset by 45 degrees, (Id-Iq)^2 = 2 I_beta^2.
    normalized=2*j*j/(i*i+j*j)
    return {'voltage_V':str(volts),'pulse_s':str(t),'cos_twice':str(cos2),'sin_twice':str(sin2),
            'alpha_current_difference_A':str(i),'beta_current_difference_A':str(j),'squared_output':str(normalized)}

def run():
    cases=[pulse(Q(0),Q(1),volts,ts) for volts in (Q(8),Q(24),Q(48)) for ts in (Q(1,5000),Q(1,10000),Q(1,20000))]
    ref=cases[0]['squared_output'];assert all(c['squared_output']==ref for c in cases)
    t=Q(1,38);sn=2*t/(1+t*t);cs=(1-t*t)/(1+t*t)
    off=pulse(cs*cs-sn*sn,2*sn*cs,Q(24),Q(1,10000))
    qzero=pulse(Q(-1),Q(0),Q(24),Q(1,10000))
    assert Q(qzero['squared_output'])==0 and Q(qzero['alpha_current_difference_A'])!=0
    return dict(proof_protocol='hfi_pulse_pair_current_norm',physical_45deg_squared=ref,
                nine_terminal_pulses=cases,off_axis_squared=off['squared_output'],q_axis=qzero)
if __name__=='__main__':print(json.dumps(run(),indent=2))
