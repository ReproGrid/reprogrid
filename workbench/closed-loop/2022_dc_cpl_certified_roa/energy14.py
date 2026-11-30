"""Exact enclosure and incremental-energy certificate for the 14-bus fixed dispatch."""
from fractions import Fraction as Q
import json
EDGES=[[1,2],[1,5],[2,3],[2,4],[2,5],[3,4],[4,5],[4,7],[4,9],[5,6],[6,11],[6,12],[6,13],[7,8],[7,9],[9,10],[9,14],[10,11],[12,13],[13,14]]
def inverse(A):
    n=len(A);m=[[Q(v) for v in row]+[Q(i==j) for j in range(n)] for i,row in enumerate(A)]
    for j in range(n):
        pivot=next(k for k in range(j,n) if m[k][j])
        m[j],m[pivot]=m[pivot],m[j];den=m[j][j]
        m[j]=[a/den for a in m[j]]
        for k in range(n):
            if k!=j:
                den=m[k][j];m[k]=[a-den*b for a,b in zip(m[k],m[j])]
    return [row[n:] for row in m]
def certificate(source_volts=None):
    n=14
    sources=list(zip([1,8,2,3,6],map(Q,source_volts or [535,530,530,525,550])))
    loads=[2,3,4,5,6,9,10,11,12,13,14]
    P=[Q(0)]*n;b=[Q(0)]*n;A=[[Q(0)]*n for j in range(n)]
    for left,right in EDGES:
        i,j=left-1,right-1
        A[i][i]+=10;A[j][j]+=10;A[i][j]-=10;A[j][i]-=10
    for k,u in sources:A[k-1][k-1]+=10;b[k-1]+=10*u
    for k in loads:A[k-1][k-1]+=Q(1,5);P[k-1]=5000 if k in (2,3,6) else 10000
    inv=inverse(A);assert all(x>=0 for row in inv for x in row)
    def mapping(v):
        rhs=[bb-p/vv for bb,p,vv in zip(b,P,v)]
        return [sum(w*z for w,z in zip(row,rhs)) for row in inv]
    lower=Q(470 if source_volts is None else 440)
    lo=[lower]*n;hi=[Q(550)]*n;fl=mapping(lo);fu=mapping(hi)
    contraction=max(sum(w*p/lower**2 for w,p in zip(row,P)) for row in inv)
    assert min(fl)>=lower and max(fu)<=550 and contraction<1
    # The fixed point is unique within this invariant positive box. Outward
    # rounding controls rational sizes during refinement.
    scale=10**8
    for _ in range(9):
        lo=[Q(x*scale//1,scale) for x in mapping(lo)]
        hi=[Q(-((-x*scale)//1),scale) for x in mapping(hi)]
    assert max(h-l for h,l in zip(hi,lo))<Q(1,1000000)
    powers=[]
    for k,u in sources:
        powers.append([Q(u)*(u-hi[k-1])*10,Q(u)*(u-lo[k-1])*10])
    if source_volts is None:
        assert min(x[0] for x in powers)>0 and max(x[1] for x in powers)<300000
    twice_energy=20*Q(8,10000)*30**2+14*Q(1,1000)*90**2
    radius2=twice_energy/Q(1,1000)
    assert radius2<358**2
    # Along the ellipsoid v >= v*−358. Each load shunt conductance exceeds
    # its CPL's adverse incremental conductance at every reachable state.
    damping=[Q(1,5)-Q(P[k-1],1)/(lo[k-1]*(lo[k-1]-358)) for k in loads]
    if source_volts is None:
        assert min(damping)>0
    return dict(source_order=[1,8,2,3,6],source_voltage_V=[str(u) for _,u in sources],minimum_voltage_fixed_point_lower_V=str(min(lo)),
                bus_equilibrium_lower_V=[str(val) for val in lo],bus_equilibrium_upper_V=[str(val) for val in hi],
                bus13_equilibrium_interval_V=[str(lo[12]),str(hi[12])],line_23_current_interval_A=[str(10*(lo[1]-hi[2])),str(10*(hi[1]-lo[2]))],
                generator_power_interval_W=[[str(x),str(y)] for x,y in powers],map_contraction_upper=str(contraction),
                twice_initial_energy_max_J=str(twice_energy),maximum_voltage_excursion_squared=str(radius2),
                minimum_incremental_load_damping_S=str(min(damping)),
                state_count=34,box_corner_count=2**34,capacitance_convention='One composite 1 mF capacitor per physical bus including unoccupied bus 7.',
                invariance='All line-current deviations dissipate in positive line resistance. All loaded buses have strictly positive incremental shunt damping on the invariant ellipsoid. All source buses have strictly positive droop damping. On the set of zero energy derivative only unoccupied bus 7 can have a nonzero voltage deviation. Keeping each incident line-current derivative zero forces that voltage deviation to zero as well. LaSalle invariance gives convergence for the ideal continuous circuit with a positive load voltage.')
if __name__=='__main__':print(json.dumps(certificate(),indent=2))
