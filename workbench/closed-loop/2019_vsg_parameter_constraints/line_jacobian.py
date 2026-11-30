"""Independent seven-state converter/line Jacobian and exact rational root-disk checks."""
from fractions import Fraction as Q
from math import comb
import json
def mul(a,b):
    return [[sum(u*v for u,v in zip(row,col)) for col in zip(*b)] for row in a]
def char(A):
    n=len(A);eye=[[Q(i==j) for j in range(n)] for i in range(n)];B=eye
    poly=[Q(1)]
    for k in range(1,n+1):
        AB=mul(A,B);ck=-sum(AB[j][j] for j in range(n))/k;poly.append(ck)
        B=[[AB[i][j]+ck*eye[i][j] for j in range(n)] for i in range(n)]
    return poly
def cprod(a,b):return (a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0])
def translate(p,z):
    out=[]
    for k in range(len(p)):
        v=(Q(0),Q(0))
        for j in range(len(p)-1,k-1,-1):
            a,b=cprod(v,z);v=(a+p[j]*comb(j,k),b)
        out.append(v)
    return out
def matrix(M,D):
    E=Q(8165);L=Q('.1');R=Q('.0124');k=Q('.02');h=Q('4.36');C=Q('.000029');tau=Q('.0005')
    omega=Q('314.1592653589793');den=C*tau
    z=[[Q(0) for _ in range(7)] for _ in range(7)]
    # Inputs are internal VSG angle/speed, output angle and two derivatives,
    # followed by voltage-oriented d/q grid line currents. Power = (3/2) E i_d.
    z[0][1]=1;z[1][1]=-Q(D,M);z[1][5]=-3*E/(2*M)
    z[2][3]=z[3][4]=1
    z[4][:5]=[h/den,k/den,-h/den,-k/den,-C/den]
    z[5][5]=-R/L;z[5][6]=omega;z[6][5]=-omega;z[6][6]=-R/L;z[6][2]=E/L
    return z
def disk(M,D,point):
    z=tuple(map(Q,point));radius=Q('.035')
    cp=char(matrix(M,D));a=translate(cp[::-1],z)
    b=lambda pair:abs(pair[0])+abs(pair[1])
    error=b(a[0])+sum(b(a[j])*radius**j for j in range(2,len(a)))
    strong=max(abs(a[1][0]),abs(a[1][1]))*radius
    assert strong>error and z[0]-radius>0
    return dict(M=M,D=D,center_rad_s=list(map(str,z)),radius_rad_s=str(radius),remainder_over_linear_upper=str(error/strong),
                characteristic_monic_descending=list(map(str,cp)),one_open_RHP_root_in_disk=True,also_has_conjugate=True)
def run():
    return dict(proof_protocol='vsg_reduced_crossover_sufficiency',physical_states=7,omega_rad_s='314.1592653589793',
       table_inertia_witness=disk(2600,1591500,['.645635','313.329117']),
       lower_inertia_witness=disk(100,159150,['10.862','308.373']),
       argument='Faddeev–LeVerrier coefficients are computed from the physical Jacobian at a rational frequency. On each disk the linear Taylor term dominates the sum of all other terms. The separate input-interval proof checks the sinusoidal frequency 100π exactly by enclosure.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
