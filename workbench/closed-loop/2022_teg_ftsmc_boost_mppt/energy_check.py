"""Exact second verification by centered differences of terminal power and completing the square."""
from fractions import Fraction as Q
import json
def run():
    module_match=Q(14,5);cells_series=3;strings=3
    e=2*module_match*cells_series
    r=Q(27,5)*cells_series/strings
    # Both the matched load and stationary point of this symmetric quadratic are known exactly.
    star=e/(2*r);power=lambda i:i*(e-r*i);maximum=power(star)
    p,q=5,3
    rows=[]
    for beta in (Q(4),Q(8),Q(16)):
        for h in (Q(1,13),Q(1,70),Q(1,211)):
            left=power(star-h);mid=power(star);right=power(star+h)
            first=(right-left)/(2*h);second=(right-2*mid+left)/h**2
            assert first==0 and second==-2*r and maximum-left==r*h*h
            # S=0 requires (beta*P')^q=-(P'')^p, because p,q are odd.
            lhs=(beta*first)**q;rhs=-(second**p)
            assert lhs==0<rhs
            rows.append(dict(beta=str(beta),h_A=str(h),first=str(first),second=str(second),residual=str(lhs-rhs)))
    return dict(proof_protocol='teg_mpp_surface',array_voltage_V=str(e),resistance_ohm=str(r),matched_current_A=str(star),maximum_power_W=str(maximum),
                required_positive_rhs=str((2*r)**p),mpp_surface_residual=rows[0]['residual'],exact_difference_cases=rows,
                scope='Linear source with fixed temperature and positive internal resistance. The matched load maximizes power. Printed current derivatives in Eq. (26) cannot yield zero there with finite beta. No code or behavior of the authors’ hardware is assumed.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
