"""Exact rational Lyapunov test of the displayed line coefficient in the Fig. 2 model."""
from fractions import Fraction as Q
from itertools import permutations
import json

def det(a):
    n=len(a);out=Q(0)
    for p in permutations(range(n)):
        sign=(-1)**sum(p[i]>p[j] for i in range(n) for j in range(i+1,n))
        v=Q(sign)
        for i in range(n):v*=a[i][p[i]]
        out+=v
    return out
def solve(mat,rhs):
    n=len(rhs);a=[[Q(x) for x in row]+[Q(b)] for row,b in zip(mat,rhs)]
    for k in range(n):
        pivot=next(i for i in range(k,n) if a[i][k])
        a[k],a[pivot]=a[pivot],a[k]
        factor=a[k][k];a[k]=[x/factor for x in a[k]]
        for i in range(n):
            if i!=k:
                factor=a[i][k];a[i]=[v-factor*w for v,w in zip(a[i],a[k])]
    return [row[-1] for row in a]
def lyapunov(A):
    pairs=[(i,j) for i in range(4) for j in range(i,4)]
    mat=[];rhs=[]
    for i,j in pairs:
        row=[Q(0)]*len(pairs)
        for k in range(4):
            row[pairs.index(tuple(sorted((k,j))))]+=A[k][i]
            row[pairs.index(tuple(sorted((i,k))))]+=A[k][j]
        mat.append(row);rhs.append(-int(i==j))
    x=solve(mat,rhs);P=[[x[pairs.index(tuple(sorted((i,j))))] for j in range(4)] for i in range(4)]
    for i in range(4):
        for j in range(4):
            assert sum(A[k][i]*P[k][j]+P[i][k]*A[k][j] for k in range(4))==-int(i==j)
    minors=[det([row[:k] for row in P[:k]]) for k in range(1,5)]
    assert min(minors)>0
    return P,minors,max(sum(abs(t) for t in row) for row in P)
def mode(lam,physical):
    L=Q(9,10000);cb=Q(75,100000);cl=Q(7,10000);rs=Q(1,4);rl=Q(1,20)
    delta=Q(19250)/(cl*385**2)
    return [[-rs/L,0,-1/L,0],[0,-rl/L,1/L,-1/L],[1/cb,-1/cb,-Q(lam)/(cb if physical else 1),0],[0,1/cl,0,delta]]
def charpoly(A):
    # Evaluate det(xI-A) at five distinct integers and reconstruct all coefficients.
    xs=[Q(i) for i in range(5)]
    ys=[det([[int(i==j)*x-A[i][j] for j in range(4)] for i in range(4)]) for x in xs]
    return solve([[x**j for j in range(5)] for x in xs],ys)[::-1]
def routh(co):
    a,b,c,d,e=co;u=(b*c-a*d)/b;v=(u*d-b*e)/u
    first=[a,b,u,v,e]
    return first,sum(x*y<0 for x,y in zip(first,first[1:]))
def certificate():
    assert Q(400)-Q(1,4)*50==Q(775,2) and Q(775,2)-Q(1,20)*50==385 and 385*50==19250
    modes={};bounds=[]
    for lam in (0,1,10):
        literal=mode(lam,False);physical=mode(lam,True)
        P,minors,norm=lyapunov(literal);bounds.append(norm)
        pc=charpoly(physical);lc=charpoly(literal)
        rf,nr=routh(pc);_,nl=routh(lc)
        assert nl==0 and nr==(2 if lam==10 else 0)
        modes[str(lam)]=dict(printed_P=[[str(x) for x in row] for row in P],positive_leading_minors=list(map(str,minors)),
             printed_quartic=list(map(str,lc)),physical_quartic=list(map(str,pc)),physical_routh_column=list(map(str,rf)),
             literal_RHP=nl,physical_RHP=nr,printed_P_infinity_norm=str(norm))
    epsilon=Q(1,10);bound=2*epsilon*max(bounds);assert bound<1
    return dict(proof_protocol='cpl_bus_capacitance_assembly',Cbus_F='3/4000',load_voltage_V=385,bus_voltage_V='775/2',P_W=19250,
       droop_reference_V=400,delta_per_s=str(Q(19250)/(Q(7,10000)*385**2)),delta_box_radius_per_s=str(epsilon),
       line_graph='10-bus unit-resistance star (Laplacian eigenvalues 0, 1 eightfold, 10); also two buses with 0.2 ohm cable for modes 0,10',
       modal_blocks=modes,upper_Lyapunov_perturbation_norm=str(bound),certifies_printed_box=True,
       physical_open_RHP_count=2,scope='The result tests literal assembly of the line coefficients in the paragraph following Eq. (4). Source-current, load-current and local capacitor terms are taken from Eqs. (1)–(3). The abstract vertex-LMI condition itself remains applicable when it is supplied the correct physical Jacobian.')
if __name__=='__main__':print(json.dumps(certificate(),indent=2))
