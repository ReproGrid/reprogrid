"""Outward rational bounds for the full seventh-order characteristic and both Eq. (8) inequalities."""
from fractions import Fraction as Q
from math import floor,ceil
import json

ND=10**27
class B:
    def __init__(self,lo=0,hi=None):
        self.lo=Q(lo);self.hi=self.lo if hi is None else Q(hi)
    @classmethod
    def outer(cls,lo,hi):return cls(Q(floor(lo*ND),ND),Q(ceil(hi*ND),ND))
    def __add__(self,x):
        x=asb(x);return B.outer(self.lo+x.lo,self.hi+x.hi)
    __radd__=__add__
    def __neg__(self):return B(-self.hi,-self.lo)
    def __sub__(self,x):return self+-asb(x)
    def __rsub__(self,x):return asb(x)+-self
    def __mul__(self,x):
        x=asb(x);out=[a*b for a in (self.lo,self.hi) for b in (x.lo,x.hi)];return B.outer(min(out),max(out))
    __rmul__=__mul__
    def __truediv__(self,x):
        x=asb(x);assert x.lo>0 or x.hi<0;return self*B.outer(1/x.hi,1/x.lo)
    def sign(self):
        if self.lo>0:return 1
        if self.hi<0:return -1
        raise ValueError('Enclosure includes zero')
    def endpoints(self):return [str(self.lo),str(self.hi)]
def asb(x):return x if isinstance(x,B) else B(x)
def atan(x):
    a=sum((-1)**j*x**(2*j+1)/(2*j+1) for j in range(20))
    return B.outer(a,a+x**41/41)
def convolve(a,b):
    out=[B(0)]*(len(a)+len(b)-1)
    for j,x in enumerate(a):
        for k,y in enumerate(b):out[j+k]=out[j+k]+x*y
    return out
def routh(coeff):
    desc=coeff[::-1];a=desc[::2];b=desc[1::2]
    width=len(a);b=b+[B(0)]*(width-len(b));column=[a[0],b[0]]
    for _ in range(len(desc)-2):
        c=[(b[0]*a[j+1]-a[0]*b[j+1])/b[0] for j in range(width-1)]+[B(0)]
        column.append(c[0]);a,b=b,c
    return column
def one(M,D,rv='0',both=True):
    omega=(16*atan(Q(1,5))-4*atan(Q(1,239)))*100
    R,L,C,ti,kp,ki=map(B,['.0124','.1','.000029','.0005','.02','4.36'])
    R=R+B(rv)
    X=omega*L;line=[R*R+X*X,2*R*L,L*L]
    K=B(3)*B(8165)*B(8165)*X/2
    H=K/line[0]
    g=[ki,kp,C,C*ti];char=convolve(convolve([B(0),B(D),B(M)],g),line)
    char[0]=char[0]+K*ki;char[1]=char[1]+K*kp
    col=routh(char);sg=[x.sign() for x in col];count=sum(a!=b for a,b in zip(sg,sg[1:]))
    margins=[]
    for u in (omega/10,B(D)/M):
        u2=u*u;margin=u2*(B(D)*D+B(M)*M*u2)-H*H
        margins.append(margin.endpoints())
        if both:assert margin.lo>0
    lo,hi=B(0),B(64)
    # Print a separate rational range for the reduced crossover.
    def gap(u):
        return u*u*(B(D)*D+B(M)*M*u*u)-H*H
    for _ in range(33):
        mid=(lo+hi)/2;v=gap(mid)
        if v.hi<0:lo=mid
        elif v.lo>0:hi=mid
        else:break
    # -3 dB crossing is above 100 Hz and the converter denominator is Hurwitz.
    f=2*omega;f2=f*f
    numer2=ki*ki+kp*kp*f2;den2=(ki-C*f2)*(ki-C*f2)+f2*(kp-C*ti*f2)*(kp-C*ti*f2)
    assert (2*numer2-den2).lo>0 and (C*kp-C*ti*ki).lo>0
    quart=C*C-2*kp*C*ti
    assert quart.lo>0
    bracket=kp*kp+2*ki*C-quart*f2-C*ti*C*ti*f2*f2
    assert bracket.lo>0
    return dict(M=M,D=D,virtual_resistance_ohm=rv,omega_interval=omega.endpoints(),crossover_rad_s=[float(lo.lo),float(hi.hi)],
        reduced_gain_W_rad=H.endpoints(),reduced_discriminant=(B(D)*D-4*M*H).endpoints(),
        squared_inequality_margins=margins,characteristic_ascending=[x.endpoints() for x in char],
        routh_first_column=[c.endpoints() for c in col],routh_signs=sg,full_open_RHP_count=count,
        converter_magnitude_squared_at_100Hz=(numer2/den2).endpoints(),
        positive_gain_polynomial_bracket_through_100Hz=bracket.endpoints())
def run():
    a=one(2600,1591500);b=one(100,159150);control=one(2600,159150)
    assert a['full_open_RHP_count']==b['full_open_RHP_count']==2 and control['full_open_RHP_count']==0
    case3=one(2600,15915,'10',False)
    assert Q(case3['reduced_gain_W_rad'][0])>0 and Q(case3['reduced_discriminant'][1])<0 and case3['full_open_RHP_count']==0
    return dict(proof_protocol='vsg_reduced_crossover_sufficiency',table_inertia_witness=a,
        lower_inertia_witness=b,stable_control=control,published_case3=case3,case3_reduced_pole_real_per_s=str(-Q(15915,5200)),
        line=['0.0124 ohm','0.1 H'],virtual_R_and_L_in_witnesses=[0,0],
        scope='The two reduced crossover inequalities in Eq. (8) both hold while the paper’s Eqs. (1)–(5) have two right-half-plane closed-loop poles. All three factors are retained. These are operating cases of the model and do not reconstruct the original laboratory or the published Case 2.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
