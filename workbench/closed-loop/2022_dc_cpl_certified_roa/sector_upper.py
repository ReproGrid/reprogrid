"""Exact necessary upper bound for the chosen 14-bus sector direction."""
from fractions import Fraction as Q
from math import gcd, lcm
import json
try:
    from energy14 import EDGES
except ImportError:
    from roa14_energy import EDGES


def bound(beta=Q('0.3342')):
    n=34
    loads=[2,3,4,5,6,9,10,11,12,13,14]
    A=[{} for _ in range(n)]
    for k,(a,b) in enumerate(EDGES):
        A[k][k]=-Q(1,8)
        for bus,s in ((a,1),(b,-1)):
            j=19+bus
            A[k][j]=-s*Q(15,4)
            A[j][k]=s*Q(1,3)
    for bus in range(1,15):
        gen=bus in (1,8,2,3,6)
        j=19+bus
        A[j][j]=-10*int(gen)-Q(int(bus in loads),5)
        if bus in loads:A[j][j]+=beta*(4 if gen else 1)
    multiplier=lcm(*(Q(x).denominator for row in A for x in row.values()))
    M=[[(j,int(x*multiplier)) for j,x in row.items() if x] for row in A]
    Z=[[int(i==j) for j in range(n)] for i in range(n)]
    traces=[]
    coeff=[1]
    for k in range(1,n+1):
        Z=[[sum(x*Z[h][j] for h,x in row) for j in range(n)] for row in M]
        traces.append(sum(Z[i][i] for i in range(n)))
        v,r=divmod(-sum(coeff[k-1-i]*traces[i] for i in range(k)),k)
        assert r==0
        coeff.append(v)
    def primitive(row):
        g=gcd(*row)
        assert g
        return [x//g for x in row]
    a,b=primitive(coeff[::2]),primitive(coeff[1::2]+[0])
    signs=[1 if x[0]>0 else -1 for x in (a,b)]
    for _ in range(n-1):
        pivot=b[0];assert pivot
        c=primitive([(1 if pivot>0 else -1)*(pivot*a[j+1]-a[0]*b[j+1]) for j in range(len(b)-1)]+[0])
        assert c[0]
        signs.append(1 if c[0]>0 else -1)
        a,b=b,c
    changes=sum(a!=b for a,b in zip(signs,signs[1:]))
    assert changes==2
    return dict(beta=str(beta),direction='4 S per unit beta on mixed source/load buses, 1 S per unit beta on pure load buses.',
                positive_real_part_poles=changes,dimension=n,positive_matrix_multiplier=multiplier,
                characteristic_of_scaled_matrix=[str(x) for x in coeff],routh_first_column_signs=signs,
                implication='The all-upper sector vertex is unstable. Every larger box in this same direction contains that vertex, so a common strict Lyapunov certificate cannot include it.')
if __name__=='__main__':print(json.dumps(bound(),indent=2))
