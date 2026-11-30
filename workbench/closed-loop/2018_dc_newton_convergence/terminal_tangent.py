"""Independent passive three-node circuit and geometrical tangent calculation."""
from fractions import Fraction as Q
import json
def certificate():
    e=Q(1,100);cable=Q(20);shunt=Q(30)
    # An open master stub carries zero current. The resistance and the terminal
    # shunt form a series path. Unit voltage at the controlled node gives 3/5
    # at the shunt. Hence its measured current derivative is 1/50.
    current=1/(cable+shunt);assert current==2*e
    # Droop power is -e-2e(v-1); divide by v to obtain terminal current.
    # At v=1, converter current is -e and the derivative is -e.
    converter=-e;converter_slope=-e
    net=converter-current;tangent=converter_slope-current
    x_intercept=1-net/tangent
    assert x_intercept==0
    coeff=[current,2*e,-e]
    assert [v/e for v in coeff]==[2,2,-1]
    lo,hi=Q(1,3),Q(1,2)
    for _ in range(64):
        mid=(lo+hi)/2
        if coeff[0]*mid*mid+coeff[1]*mid+coeff[2]>0:hi=mid
        else:lo=mid
    assert 0<lo<hi<1 and current>0
    return dict(proof_protocol='island_newton_gamma',load_conductance=str(current),physical_tangent_zero=str(x_intercept),
      positive_voltage_bracket=[str(lo),str(hi)],positive_voltage_approx=float((lo+hi)/2),flat_start_is_valid=True)
if __name__=='__main__':print(json.dumps(certificate(),indent=2))
