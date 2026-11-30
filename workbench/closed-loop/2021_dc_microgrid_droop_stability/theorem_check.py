"""Differentiate the printed Lyapunov candidate exactly along the rational circuit vector field."""
from fractions import Fraction as Q
import json
U,r,L,C=map(Q,['200','.048','.00005','.025'])

class Jet:
    """Value and derivative of a scalar along the circuit trajectory."""
    def __init__(self,v,d=0):self.v=Q(v);self.d=Q(d)
    def __add__(self,b):
        b=lift(b);return Jet(self.v+b.v,self.d+b.d)
    __radd__=__add__
    def __neg__(self):return Jet(-self.v,-self.d)
    def __sub__(self,b):return self+-lift(b)
    def __rsub__(self,b):return lift(b)+-self
    def __mul__(self,b):
        b=lift(b);return Jet(self.v*b.v,self.v*b.d+self.d*b.v)
    __rmul__=__mul__
    def __truediv__(self,b):
        b=lift(b);return Jet(self.v/b.v,(self.d*b.v-self.v*b.d)/b.v**2)
    def __rtruediv__(self,b):return lift(b)/self

def lift(x):return x if isinstance(x,Jet) else Jet(x)
def phi(i,u,p):return (U-r*i-u)/L,(i-p/u)/C
def h(u,p):
    a,b,c,d=-r/L,-1/L,1/C,p/(C*u*u)
    det=a*d-b*c;scale=-2*(a+d)
    return (1+(c*c+d*d)/det)/scale,-(a*c+b*d)/det/scale,(1+(a*a+b*b)/det)/scale
def witness(p,i,u,frozen=None):
    x,y=phi(i,u,p);i0,u0=Jet(i,x),Jet(u,y)
    dx,dy=phi(i0,u0,p);A,B,D=h(u0 if frozen is None else Jet(frozen),p)
    v=A*dx*dx+2*B*dx*dy+D*dy*dy
    assert A.v>0 and A.v*D.v-B.v**2>0 and v.v>0
    assert r*p<u*u and L*p<C*r*u*u
    assert v.d>0
    return dict(P_W=str(p),u_V=str(u),i_A=str(i),matrix_evaluated_at='state' if frozen is None else str(frozen),
      phi=[str(x),str(y)],V=str(v.v),actual_dV_dt=str(v.d),actual_dV_dt_decimal=float(v.d),
      negative_norm2=str(-x*x-y*y),instantaneous_vdot_V_s=str(y),H_positive_definite=True,eq23_at_start=True)
def certificate():
    frozen_u=Q(190);p=frozen_u*(U-frozen_u)/r
    variable=witness(Q(65000),Q(0),Q(200));fixed=witness(p,Q(375),Q(182),frozen_u)
    assert phi((U-frozen_u)/r,frozen_u,p)==(0,0)
    return dict(proof_protocol='dc_large_signal_lyapunov_derivative',statewise_H=variable,equilibrium_H=fixed,
      scope='Both starting bus voltages and the two high equilibrium voltages are inside the published 180–220 V interval. The constructed V increases for the specified version of H. This does not imply that these two trajectories diverge.')
if __name__=='__main__':print(json.dumps(certificate(),indent=2))
