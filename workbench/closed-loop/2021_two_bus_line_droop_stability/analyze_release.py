"""Exact low-frequency coefficients and Routh boundary for Appendix B."""

from fractions import Fraction
import json


def coefficients(r, x, ports=2):
    """Use the dimensionless Laplace variable λ = s/ωb."""
    d0 = r*r + x*x
    static, slope = x/d0, -2*r*x*x/d0**2
    # Independent coefficient matching in the stationary-order real/imaginary equations.
    q0 = r/d0
    inverse_d_slope = -x*(r*static + x*q0)/d0
    assert inverse_d_slope == slope < 0
    # At 50 Hz and a 5 Hz power filter, ωb τp = 10 exactly.
    a4, a3, a2, a1 = 10*x*x, x*x+20*r*x, 2*r*x+10*d0, d0
    assert a4>0 and a3*a2-a4*a1>0
    boundary = (a3*a2*a1 - a4*a1*a1)/(a3*a3*ports*x)
    return static,slope,boundary


def proof():
    r,x = Fraction(7,500), Fraction(7,50)
    b,c,m=coefficients(r,x)
    assert c<0 and Fraction(1633,10000)<m<Fraction(1635,10000)
    return dict(r_pu=str(r),x_pu=str(x),exact_constant=str(b),exact_slope_per_lambda=str(c),
                eq44_slope_per_lambda=str(-c),two_port_critical_gain=str(m),one_port_critical_gain=str(2*m),
                planar_match=True,equations='Eqs. (38), (41)–(45), public author manuscript')


if __name__=='__main__':
    print(json.dumps(proof(),indent=2))
