"""Verify the two-LLC branch-root criterion on the published frequency-control port model."""
from fractions import Fraction as F
from math import isqrt
import json
from pathlib import Path
import sys

# All operations enclose a true real value on a fixed rational grid.
SCALE = 10**110


def ceildiv(n, d):
    return -(-n // d)


class I:
    def __init__(self, lo, hi=None):
        if hi is None:
            v = F(lo)
            self.lo = v.numerator * SCALE // v.denominator
            self.hi = ceildiv(v.numerator * SCALE, v.denominator)
        else:
            self.lo, self.hi = lo, hi
        assert self.lo <= self.hi

    def __add__(self, other):
        v = box(other)
        return I(self.lo + v.lo, self.hi + v.hi)

    __radd__ = __add__

    def __neg__(self):
        return I(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + -box(other)

    def __rsub__(self, other):
        return box(other) + -self

    def __mul__(self, other):
        v = box(other)
        products = [a*b for a in (self.lo, self.hi) for b in (v.lo, v.hi)]
        return I(min(products)//SCALE, ceildiv(max(products), SCALE))

    __rmul__ = __mul__

    def __truediv__(self, other):
        v = box(other)
        assert v.lo > 0 or v.hi < 0, 'division interval contains zero'
        return self * I(SCALE**2//v.hi, ceildiv(SCALE**2, v.lo))

    def __rtruediv__(self, other):
        return box(other) / self

    def sqrt(self):
        assert self.lo >= 0
        a, b = self.lo*SCALE, self.hi*SCALE
        return I(isqrt(a), isqrt(b) + (isqrt(b)**2 != b))

    def sign(self):
        if self.lo > 0:
            return 1
        if self.hi < 0:
            return -1
        raise ArithmeticError('ambiguous interval sign')

    def bounds(self, places=15):
        mag = 10**places
        return [str(F(self.lo*mag//SCALE, mag)), str(F(ceildiv(self.hi*mag, SCALE), mag))]


def box(x):
    return x if isinstance(x, I) else I(x)


def pi_enclosure():
    def atan(x):
        n = 90
        terms = sum((-1)**k*x**(2*k+1)/(2*k+1) for k in range(n))
        following = (-1)**n*x**(2*n+1)/(2*n+1)
        return I(min(I(terms).lo, I(terms+following).lo), max(I(terms).hi, I(terms+following).hi))
    return 16*atan(F(1,5)) - 4*atan(F(1,239))


def add(*polys):
    return [sum((p[i] for p in polys if i < len(p)), I(0)) for i in range(max(map(len,polys)))]


def mul(*polys):
    out = [I(1)]
    for p in polys:
        result = [I(0) for _ in range(len(out)+len(p)-1)]
        for i, a in enumerate(out):
            for j, b in enumerate(p):
                result[i+j] += a*b
        out = result
    return out


def routh(p):
    # Coefficients are ascending in x = s/1e5. No all-zero row or zero pivot
    # occurs in this example; the assertion enforces this before counting.
    descending = p[::-1]
    column_count = (len(descending)+1)//2
    first = descending[::2]
    second = descending[1::2] + [I(0)]*(column_count-len(descending[1::2]))
    pivots = [first[0],second[0]]
    for _ in range(len(descending)-2):
        nextrow = [first[j+1]-first[0]*second[j+1]/second[0] for j in range(column_count-1)]+[I(0)]
        pivots.append(nextrow[0])
        first,second = second,nextrow
    signs = [v.sign() for v in pivots]
    return dict(degree=len(p)-1, first_column_signs=signs,
                rhp_roots=sum(a!=b for a,b in zip(signs,signs[1:])),
                first_column_bounds=[v.bounds(50) for v in pivots])


def port(j, pi, ku=2):
    # The constant-current load draws half the sum of the two nameplate
    # currents. Eq. (17) at DC gives the unique pre-event sharing.
    lr = [I('0.0000229'), I('0.0000231')][j]
    lm = [I('0.0001058'), I('0.0001057')][j]
    cr = [I('0.0000000259'), I('0.0000000274')][j]
    r = [I('0.010'),I('0.012')][j]
    l = [I('0.0000012'),I('0.0000014')][j]
    cf, rd, n, vin, wscale = I('0.00006'), I('0.5'), 5, 270, 100000
    load = F(125,7)
    bus = 56 - load/(1/F('.51')+1/F('.512'))
    i = (56-bus)/(rd+r)
    vo = 56-rd*i
    resistance = vo/i
    gamma = lr/lm
    q = pi*pi/(8*n*n*resistance)*(lr/cr).sqrt()
    target = vin/(n*vo)
    def lhs(x):
        a = 1+gamma-gamma/(x*x)
        b = x-1/x
        return a*a+q*q*b*b-target*target
    lo,hi = F(1),F(2)
    assert lhs(I(lo)).sign()<0 and lhs(I(hi)).sign()>0
    # Monotone on x>=1: A=1+gamma-gamma/x², B=x-1/x and both derivatives are positive.
    for _ in range(125):
        mid=(lo+hi)/2
        if lhs(I(mid)).sign()<0:
            lo=mid
        else:
            hi=mid
    x = I(I(lo).lo,I(hi).hi)
    a,b = 1+gamma-gamma/(x*x), x-1/x
    ap,bp = 2*gamma/(x*x*x), 1+1/(x*x)
    f0 = 1/(2*pi*(lr*cr).sqrt())
    # Differentiate Eq. (1) at fixed R_L, matching Eq. (2) at s=0.
    gain = -vo*(a*ap+q*q*b*bp)/((a*a+q*q*b*b)*f0)
    factor = pi*pi/(8*n*n)
    plant_d = [I(1),factor*lr*wscale/resistance,factor*lr*cf*wscale*wscale]
    zun_n,zun_d = [I(0),factor*lr*wscale],[I(1),I(0),factor*lr*cf*wscale*wscale]
    cn = mul([-ku],[I(75),I(105),I(547)])
    cd = [I(0),I(1),I('.23'),I('.026')]
    an,ad = mul(cn,[gain]),mul(cd,plant_d)
    hden = mul([1,I(wscale)/157000],[1,I(wscale)/93000])
    rden = mul([1,I(wscale)/113000],[1,I(wscale)/31000])
    tden = add(mul(ad,hden),an)
    zd = mul(tden,zun_d,rden)
    zn = add(mul(zun_n,ad,hden,rden),mul(an,[rd],hden,zun_d),mul([r,l*wscale],zd))
    wp = dict(terminal_V=vo.bounds(), current_A=i.bounds(), common_bus_V=str(bus), operating_frequency_Hz=(f0*x).bounds(),
              Komega_V_per_Hz=(gain*2*n/(pi*pi)).bounds(), dVo_df_V_per_Hz=gain.bounds())
    return zn,zd,tden,wp


def proof():
    pi = pi_enclosure()
    a, d, ta, wa = port(0,pi)
    b, e, tb, wb = port(1,pi)
    # N1/D1 + N2/D2. Every current/reference transfer in Eq. (20) reduces
    # to +/-Tj*D1*D2/(N1*D2+N2*D1); stable cancellations cannot add a RHP pole.
    common=add(mul(a,e),mul(b,d))
    results = {name:routh(p) for name,p in [('Z1_plus_cable',a),('Z2_plus_cable',b),
                                           ('interconnection',common),('T1_denominator',ta),('T2_denominator',tb)]}
    assert [r['rhp_roots'] for r in results.values()] == [2,2,0,0,0]
    return dict(proof_protocol='llc_local_impedance_roots', source_doi='10.1109/TPEL.2020.3040621',
                claim_scope='Author manuscript Sec. IV-B, the inference after Eq. (20) for unequal ports; model Eqs. (1)–(4), (15)–(24).',
                operating_point=dict(reference_V=56, total_load_A='125/7', gain_kv=2, port_1=wa,port_2=wb),
                model_choices=dict(Le='Lr', dc_frequency_gain='derivative of Eq. (1) at fixed load', source='Eq. (2) static normalization',
                                   port_model='Eqs. (2), (4), as printed; capacitor ESR is absent from the port formula',
                                   arithmetic='outward rational interval (grid 1e-110), pi by bounded alternating Machin sums'),
                routh=results, method_verified=True, registered_pass=False, full_paper=False)


if __name__ == '__main__':
    certificate=proof()
    if len(sys.argv)>1 and sys.argv[1]=='--check':
        reference=json.loads(Path(__file__).with_name('proof.json').read_text())
        assert certificate==reference
        print('Verified both individual 2-RHP root counts and the three strict 0-RHP tests.')
    else:
        print(json.dumps(certificate,indent=2,ensure_ascii=False))
