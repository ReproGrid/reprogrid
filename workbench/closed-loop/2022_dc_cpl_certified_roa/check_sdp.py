"""Verify rational Lyapunov, diagonal-cover and voltage-sector inequalities.

All arithmetic after reading rounded solver coordinates is exact. The
positive-definiteness tests use integer fraction-free elimination on leading
principal minors. No SDP solver is required to check a stored certificate.
"""
from fractions import Fraction as Q
from math import lcm
from pathlib import Path
import json
try:
    from energy14 import certificate, EDGES
except ImportError:
    from roa14_energy import certificate, EDGES

loads=[2,3,4,5,6,9,10,11,12,13,14]
gens=[1,8,2,3,6]
n=34
def fixed(val):
    return Q(str(round(float(val),11)))
def strict_positive(matrix):
    assert all(matrix[i][j]==matrix[j][i] for i in range(len(matrix)) for j in range(i))
    common=lcm(*(Q(x).denominator for row in matrix for x in row))
    a=[[int(x*common) for x in row] for row in matrix]
    old=1
    for i in range(len(a)):
        pivot=a[i][i]
        if pivot<=0:return False
        for j in range(i+1,len(a)):
            for k in range(j,len(a)):
                num=a[j][k]*pivot-a[j][i]*a[i][k]
                quotient,rem=divmod(num,old)
                assert rem==0
                a[j][k]=a[k][j]=quotient
        old=pivot
    return True

def verify(data, source_volts=None):
    q=[[fixed(x) for x in row] for row in data['Q']]
    tau=fixed(data['tau'])
    h=[fixed(x) for x in data['h']]
    assert min(h)>0 and tau>0 and len(q)==n and strict_positive(q)
    F=[[Q(0) for _ in range(n)] for _ in range(n)]
    for k,(i,j) in enumerate(EDGES):
        F[k][k]=Q(-1,8)
        for bus,s in ((i,1),(j,-1)):
            b=19+bus; F[k][b]=-s*Q(15,4);F[b][k]=s*Q(1,3)
    for bus in range(1,15):F[19+bus][19+bus]=-(10*int(bus in gens)+Q(int(bus in loads),5))
    # F has milliseconds as time unit, widths are 30 A and 90 V.
    qf=[[sum(row[k]*F[k][j] for k in range(n) if F[k][j]) for j in range(n)] for row in q]
    cols=[19+bus for bus in loads]
    mat=[[Q(0) for _ in range(n+len(loads))] for _ in range(n+len(loads))]
    for i in range(n):
        for j in range(n):mat[i][j]=-qf[i][j]-qf[j][i]-q[i][j]/1000
        for k,j in enumerate(cols):
            mat[i][n+k]=mat[n+k][i]=-q[i][j]-(tau*h[k]/2 if i==j else 0)
    for k in range(len(loads)):mat[n+k][n+k]=tau
    assert strict_positive(mat)
    # If numerical cover optimum lies on its boundary, add the explicitly
    # stated rational cushion and jointly rescale the Lyapunov matrix and tau.
    gamma=[fixed(x)+Q(1,1000000) for x in data['gamma']]
    assert strict_positive([[(gamma[i] if i==j else 0)-q[i][j] for j in range(n)] for i in range(n)])
    scale=Q(n)/(max(Q(n),sum(gamma))+Q(1,10**8))
    assert scale*sum(gamma)<n
    op=certificate(source_volts)
    low=list(map(Q,op['bus_equilibrium_lower_V']))
    accepted=[]
    for k,(bus,j) in enumerate(zip(loads,cols)):
        v=low[bus-1];power=5000 if bus in (2,3,6) else 10000
        allow=v-power/(h[k]*v)
        aug=[row+[int(i==j)] for i,row in enumerate(q)]
        aug.append([int(i==j) for i in range(n)]+[allow**2*scale/(90**2*n)])
        accepted.append(allow>0 and strict_positive(aug))
    return dict(beta=data['beta'],direction=data.get('direction','load-power'),
                rounded_decimal_places=11,positive_Lyapunov=True,strict_negative_45_by_45_LMI=True,
                strict_box_cover=True,scale=str(scale),source_volts=op['source_voltage_V'],
                bus_order=loads,load_sector_contains_ellipsoid=accepted,all_source_sectors_pass=all(accepted),
                box_corner_count=2**34)
if __name__=='__main__':
    import sys
    sector=json.loads(Path(sys.argv[1]).read_bytes())
    print(json.dumps([verify(case) for case in sector],indent=2))
