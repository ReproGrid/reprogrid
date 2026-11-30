"""Exact positive-equilibrium island example for Proposition 2 as printed in arXiv:1809.06795v1."""
from fractions import Fraction as Q
import json
def test(e):
    # One active power terminal, isolated voltage master and a passive cable plus shunt.
    # Normalized island sees 2e shunt conductance, 2e droop, -e nominal injection.
    y=2*e; c=2*e; p=-e; vn=Q(1);start=Q(1);delta=Q(1,10)
    B=p+c*vn
    mismatch=lambda v:B/v-c-y*v
    jac=lambda v:-B/v**2-y
    gamma=abs(y+B);xi=abs(p-c*(1-vn)-y);alpha=abs(B)
    assert abs(p)/y<1 and jac(start)!=0
    step=mismatch(start)/jac(start)
    assert start-step==0
    assert xi*gamma<=delta<1 and xi*gamma**2*alpha/(1-xi*gamma)**3<Q(1,2)
    inverse=1/gamma
    assert xi*inverse==1
    return dict(scale=str(e),P=str(p),droop=str(c),effective_admittance=str(y),gamma_printed=str(gamma),inverse_norm=str(inverse),
      Eq9_lhs=str(xi*gamma),delta=str(delta),Eq10_lhs=str(xi*gamma**2*alpha/(1-xi*gamma)**3),Eq9_inverse_lhs=str(xi*inverse),
      initial_F=str(mismatch(start)),initial_DF=str(jac(start)),newton_first_voltage=str(start-step),singular_next_evaluation=True)
def certificate():
    runs=[test(Q(1,n)) for n in (10,20,50,100,200,500,1000)]
    # The positive voltage solves 2v²+2v−1=0 regardless of e.
    poly=lambda v:2*v*v+2*v-1
    assert poly(Q(366,1000))<0<poly(Q(367,1000))
    return dict(proof_protocol='island_newton_gamma',cases=runs,positive_equilibrium_interval=['0.366','0.367'],
      manuscript='arXiv:1809.06795v1, Proposition 2, equations (2), (3), (9)–(13). The author example uses an inverse norm. The statement tested here is the displayed non-inverted Eq. (12).')
if __name__=='__main__':print(json.dumps(certificate(),indent=2))
