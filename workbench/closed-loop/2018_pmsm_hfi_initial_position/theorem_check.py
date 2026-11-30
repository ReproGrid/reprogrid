"""Exact current norm, analytic expression and threshold in Eqs. (14)–(17)."""
from fractions import Fraction as Q
import json
ld=Q(178,10000);lq=Q(784,10000)
l0=(ld+lq)/2;l1=(ld-lq)/2

def formula(c,s):
    assert c*c+s*s==1
    a=l0-l1*c;b=l1*s
    d,q=a-b,a+b
    measured=(d-q)**2/(d*d+q*q)
    printed=(lq-ld)**2*s*s/(l0*l0+l1*l1-2*l0*l1*c)
    assert printed==2*measured
    return dict(cos_twice=str(c),sin_twice=str(s),definition_squared=str(measured),right_side_squared=str(printed))

def run():
    pairs=[(Q(0),Q(1)),(Q(-1),Q(0)),(Q(1),Q(0))]
    for t in [Q(1,12),Q(1,3),Q(1,2),Q(2),Q(-3),Q(4,7)]:
        pairs.append(((1-t*t)/(1+t*t),2*t/(1+t*t)))
    cases=[formula(c,s) for c,s in pairs]
    # Choose a rational sine and cosine of the actual error e=2 atan(1/38).
    t=Q(1,38);cs=(1-t*t)/(1+t*t);sn=2*t/(1+t*t)
    r=formula(cs*cs-sn*sn,2*cs*sn)
    pi_min=Q(333,106);pi_max=Q(355,113)
    assert 2*(t-t**3/3)>Q(5,2)*pi_max/180 and 2*t<Q(31,10)*pi_min/180
    x=5*pi_min/180
    lower=(1-ld/lq)*(x-x**3/6)
    assert Q(r['definition_squared'])<lower**2
    return dict(proof_protocol='hfi_pulse_pair_current_norm',source_table_ld_H=str(ld),source_table_lq_H=str(lq),
                cases=cases,off_axis_witness=dict(tan_half_error=str(t),strict_true_angle_interval_deg=[2.5,3.1],
                   measured_residual_squared=r['definition_squared'],lower_bound_on_threshold_squared=str(lower**2)),
                relation='The right-hand expression squared equals twice the measured normalized current difference squared. Except at its zeros, its magnitude is sqrt(2) times the left-hand side.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
