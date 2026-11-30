"""Local boundary from measured terminal-network parameters, including four distinct R-L branches."""
from math import sqrt
import json

def threshold(U,R,L,C):
    eq=1/sum(1/r for r in R)
    def susceptance_ratio(w):return sum(l/(r*r+(w*l)**2) for r,l in zip(R,L))
    fold=U*U/(4*eq)
    if susceptance_ratio(0)<=C:return dict(P_W=fold,mode='fold',omega_rad_s=0)
    lo,hi=0.,1000.
    while susceptance_ratio(hi)>C:hi*=2
    for _ in range(85):
        mid=(lo+hi)/2
        if susceptance_ratio(mid)>C:lo=mid
        else:hi=mid
    g=sum(r/(r*r+(hi*l)**2) for r,l in zip(R,L))
    u=U/(1+eq*g)
    return dict(P_W=u*u*g,mode='oscillatory',omega_rad_s=hi,bus_V=u)
def main():
    single={str(c):dict(**threshold(200,[.048],[.00005],c),rq_ohm=sqrt(.00005/c)/3) for c in [.025,.006]}
    network={str(c):threshold(100,[2,2,4,4],[.0022,.0023,.0022,.002],c) for c in [.0005,.0025]}
    return dict(single=single,four_converter=network,method='At a nonzero imaginary root the port admittance requires C=sum(Lj/(Rj²+(ωLj)²)). Then g=P/u²=sum(Rj/(Rj²+(ωLj)²)) and u=U/(1+Req*g). The zero-frequency branch is the high/low equilibrium fold.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
