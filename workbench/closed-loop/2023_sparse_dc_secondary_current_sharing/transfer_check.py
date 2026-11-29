"""Independent scalar characteristic equation of the common mode for four identical bucks."""
from fractions import Fraction as F
from functools import reduce
import json
from math import gcd,lcm

def add(*polys):
    return [sum((p[i] if i<len(p) else F(0)) for p in polys) for i in range(max(map(len,polys)))]
def mult(p,q):
    r=[F(0)]*(len(p)+len(q)-1)
    for i,x in enumerate(p):
        for j,y in enumerate(q):r[i+j]+=F(x)*F(y)
    return r
def product(*polys):return reduce(mult,polys)
def test(y=F(1,100),r=F(1,20),k3=F(5,2)):
    # s is the derivative. v/i = 1/(Cs+Y); theta/i = 1/(1+tau_theta s).
    # z/i = -Kp tau_theta s/(1+tau_theta s); phi = (-beta*v+z)/(tau_phi*s).
    K1,K2,Kp,beta=F(-1),F(-3),F(5,2),F(20)
    L,C,tt,tp=F(33,12500),F(11,10000),F(1,10),F(1,200)
    thermal=[y,C];filter_=[1,tt];integ=[0,tp];gain=[0,Kp*tt]
    coeff=add(product([r-K2,L],thermal,filter_,integ),product([1-K1],filter_,integ),
        product([k3*beta],filter_),product([k3],gain,thermal),product([(1-K1)/beta],gain,thermal,integ))
    scale=lcm(*(v.denominator for v in coeff));exact=[int(v*scale) for v in reversed(coeff)]
    common=gcd(*exact);exact=[v//common for v in exact]
    a,b,c,d,e=map(F,exact)
    row3=(b*c-a*d)/b;row4=(row3*d-b*e)/row3
    signs=[1 if z>0 else -1 for z in (a,b,row3,row4,e)]
    count=sum(i!=j for i,j in zip(signs,signs[1:]))
    upper=tt*(r-K2)*(1-K1)/(beta*L)
    assert 0<k3<upper
    return {'conductance_S':str(y),'inductor_resistance_ohm':str(r),'printed_upper':str(upper),'K3':str(k3),'descending_integer_characteristic':exact,'routh_first_signs':signs,'right_half_plane_poles':count}
if __name__=='__main__':
    primary=test()
    assert primary['descending_integer_characteristic']==[363,460680,430226750,1254100625000,12500000000000]
    assert primary['right_half_plane_poles']==2
    trials=[test(Y,R) for Y in [F(1,200),F(1,100),F(1,80)] for R in [F(1,50),F(1,20),F(1,10)]]
    assert all(row['right_half_plane_poles']==2 for row in trials)
    print(json.dumps({'method':'eliminate the three feedback states, clear the scalar closed-loop equation, then apply exact Routh arithmetic','primary':primary,'sensitivity':trials},indent=2,allow_nan=False))
