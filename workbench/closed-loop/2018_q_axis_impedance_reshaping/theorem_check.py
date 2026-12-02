"""Exact real-axis checks for Eqs. (13), (16), (17), and (20) with Table I."""
import json
from fractions import Fraction as F

TS=F(1,10000)
LC=F(1,500)
LG=F(1,100)
VD=F(100)
ID=F(4)
KP=F(15)
KI=F(300)
SOURCE_FF=F(-1,10)


def closed_terms(z, ff, pll_kp=F(15), lg=LG):
    integrator=TS*(z+1)/(2*(z-1))
    current_pi=KP+KI*integrator
    pll=(pll_kp+KI*integrator)*integrator
    pll_closed=pll/(1+VD*pll)
    plant=TS/(LC*(z-1))
    delay=1/z
    current_denom=1+current_pi*plant*delay
    y=(plant*delay*(current_pi*(ff+ID*pll_closed)+VD*pll_closed)-plant)/current_denom
    return y,1-lg*(z-1)*y/TS


def polynomial(z, ff, pll_kp=F(15), lg=LG):
    """Denominator obtained by eliminating converter, PLL angle and PCC voltage."""
    d=z-1
    k=TS*(z+1)/2
    c=KP*d+KI*k
    phi=(pll_kp*d+KI*k)*k
    pll=d*d+VD*phi
    source=(LC*z*d*d+TS*c)*pll
    network=lg*d*(phi*(VD*d+c*ID)+pll*(c*ff-z*d))
    return source-network


def schur_tests(poly):
    """Schur reduction with ascending rational coefficients and no numerical roots."""
    margins=[]
    while len(poly)>1:
        leading,constant=poly[-1],poly[0]
        margin=1-abs(constant/leading)
        assert margin>0
        margins.append(str(margin))
        poly=[leading*x-constant*y for x,y in zip(poly[1:],poly[-2::-1])]
    return margins


def prove():
    edge=F(-1)
    low,high=F(-11845,10000),F(-11844,10000)
    logic=[closed_terms(z,SOURCE_FF)[1] for z in (low,high,edge)]
    assert logic[0]>0>logic[1]
    for z,value in zip((low,high,edge),logic):
        assert polynomial(z,SOURCE_FF)==value*(LC*z*(z-1)**2+TS*(KP*(z-1)+KI*TS*(z+1)/2))*(
              (z-1)**2+VD*(F(15)*(z-1)+KI*TS*(z+1)/2)*TS*(z+1)/2)
    boundary=-(1+(1+TS*KP/(2*LC))*LC/LG)/KP
    assert boundary==F(-17,200)
    assert closed_terms(edge,boundary)[1]==0
    assert closed_terms(edge,F(0))[1]>0
    ylo=closed_terms(low,SOURCE_FF)[0]
    yhi=closed_terms(high,SOURCE_FF)[0]
    assert ylo<0 and yhi<0
    grid_limit=1+LG/LC
    assert logic[2]<0<grid_limit
    b=TS/2
    current=[TS*(-KP+KI*b),LC+TS*(KP+KI*b),-2*LC,LC]
    pll=[1+VD*b*(-KP+KI*b),-2+2*VD*KI*b*b,1+VD*b*(KP+KI*b)]
    assert closed_terms(edge,SOURCE_FF)[0]==F(-1,110)
    return dict(doi="10.1109/tpel.2017.2777972",
                proof_protocol="q_axis_negative_real_pole",
                conditions=dict(Ts_s=str(TS),Lc_H=str(LC),Lg_H=str(LG),
                                Vd_V=str(VD),Id_A=str(ID),Kcp=str(KP),Kci=str(KI),
                                Kpll_p="15",Kpll_i=str(KI),Kqf_A_per_V=str(SOURCE_FF)),
                negative_real_pole_interval=[str(low),str(high)],
                closed_factor_at_z_minus_one=str(logic[2]),limit_as_z_to_negative_infinity=str(grid_limit),
                impedance_ratio_at_z_minus_one=str(logic[2]-1),
                open_converter_schur_margins=dict(current=schur_tests(current),pll=schur_tests(pll)),
                exact_boundary_gain_A_per_V=str(boundary),
                nominal_witness_positive_and_negative=[float(logic[0]),float(logic[1])],
                notice="For real z<-1 the Tustin integrator is positive, the plant and unit delay are negative, and both the converter and PLL denominators are positive. The closed factor therefore has a real zero in the bracket. At Nyquist the grid-to-converter impedance ratio is negative and its magnitude exceeds one. The Schur checks cover the uncoupled converter poles.",
                unmodified_factor_at_minus_one=str(closed_terms(edge,F(0))[1]))


if __name__=="__main__":
    print(json.dumps(prove(),indent=2))
