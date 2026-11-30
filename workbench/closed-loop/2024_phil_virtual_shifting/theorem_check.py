"""Rational disk certificate for a finite-frequency zero of the printed PHIL characteristic."""
from fractions import Fraction as Q
import json
from math import factorial

def pair(x,y=0): return Q(x),Q(y)
def add(z,w): return z[0]+w[0],z[1]+w[1]
def mul(z,w): return z[0]*w[0]-z[1]*w[1],z[0]*w[1]+z[1]*w[0]
def scale(z,k): return z[0]*k,z[1]*k
def upper(z): return abs(z[0])+abs(z[1])

def approx_exp(z):
    # |z|_1 < 8. The scalar exponential remainder in this submultiplicative
    # norm is bounded by e^8 * 8^81/81!, with e < 3.
    assert upper(z)<8
    power=pair(1); total=power
    for k in range(1,81):
        power=scale(mul(power,z),Q(1,k));total=add(total,power)
    return total,Q(3**8*8**81,factorial(81))

def atan_bounds(x):
    s=sum((-1)**k*x**(2*k+1)/(2*k+1) for k in range(19))
    return s-x**39/39,s

def certificate():
    a=Q(9,10); r=Q('0.0628')/Q('0.3124'); h1=Q(13,100000);h2=Q(20,100000)
    lo,hi=atan_bounds(Q(1,5)); l2,hp=atan_bounds(Q(1,239))
    pl,ph=16*lo-4*hp,16*hi-4*l2
    pi=(pl+ph)/2; e_pi=(ph-pl)/2
    k1=Q(80)/Q('.3124'); k2=Q(16)/Q('.0628')
    c=pair('11504.597','23783.268')
    b=pair(0); db=pair(0); b_err=db_err=Q(0)
    for t,weight in [(h1,a),(h2,1-a)]:
        e,err=approx_exp(scale(c,-t))
        b=add(b,scale(e,weight));db=add(db,scale(e,-weight*t))
        b_err+=weight*err;db_err+=weight*t*err
    c1=add(c,pair(k1*pi)); c2=add(c,pair(k2*pi))
    val=add(scale(c2,r),mul(c1,b))
    err=r*k2*e_pi+upper(c1)*b_err+k1*e_pi*(upper(b)+b_err)
    deriv=add(add(pair(r),b),mul(c1,db))
    de=b_err+upper(c1)*db_err+k1*e_pi*(upper(db)+db_err)
    radius=Q(1)
    # On the disk Re(s)>0: each delay has modulus <=1; use Euclidean
    # modulus here, upper-bounded by the one-norm at the center.
    m2=2*(a*h1+(1-a)*h2)+(upper(c1)+k1*e_pi+radius)*(a*h1*h1+(1-a)*h2*h2)
    residual=upper(val)+err
    slope=max(map(abs,deriv))-de
    assert residual+radius**2*m2/2<radius*slope
    assert c[0]>radius and c[1]+radius<20000*pl
    # D(s)=Z2+a Z1 exp(-sTd0) is the denominator that was cleared.
    # If it vanishes at a zero of the full determinant, the nonzero
    # residual outer term forces Z1=0. That root is strictly negative real.
    return dict(proof_protocol='phil_virtual_shift_characteristic',center_per_s=list(map(float,c)),radius_per_s=1,
      modulus_residual_upper=float(residual),derivative_modulus_lower=float(slope),second_derivative_upper=float(m2),
      roots_in_disk_counting_multiplicity=1,frequency_interval_Hz=[float((c[1]-radius)/(2*ph)),float((c[1]+radius)/(2*pl))],
      statement='A conjugate pair of zeros of the unity-PA, full shifted-impedance equation lies inside the displayed 10 Hz–10 kHz band. The certificate does not apply the derivative-free local feedback law.')
if __name__=='__main__':print(json.dumps(certificate(),indent=2))
