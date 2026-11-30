"""Evaluate the same initial energy slopes from linear Lyapunov equations and terminal derivatives."""
from fractions import Fraction as F
import json
U=F(200);R=F(6,125);L=F(1,20000);C=F(1,40)

def solve(matrix,rhs):
    a=[list(row)+[b] for row,b in zip(matrix,rhs)]
    for i in range(3):
        j=next(k for k in range(i,3) if a[k][i]);a[i],a[j]=a[j],a[i]
        factor=a[i][i];a[i]=[v/factor for v in a[i]]
        for j in range(3):
            if i!=j:
                k=a[j][i];a[j]=[v-k*w for v,w in zip(a[j],a[i])]
    return [row[-1] for row in a]

def evaluate(power,i,v,ref=None):
    a,b,c=-R/L,-1/L,1/C
    electric_rate=(U-R*i-v)/L; charge_rate=(i-power/v)/C
    m=v if ref is None else ref
    d=power/(C*m*m)
    # Solve J^T H+HJ=-I directly for H11,H12,H22.
    A=[[2*a,2*c,F(0)],[b,a+d,c],[F(0),2*b,2*d]]
    h,beta,gamma=solve(A,[-1,0,-1])
    dprime=-2*power*charge_rate/(C*v**3) if ref is None else 0
    dh,db,dg=solve(A,[0,-beta*dprime,-2*gamma*dprime])
    di2=(-R*electric_rate-charge_rate)/L
    dv2=(electric_rate+power*charge_rate/v**2)/C
    fx,fy=electric_rate,charge_rate
    s=2*(fx*h+fy*beta)*di2+2*(fx*beta+fy*gamma)*dv2
    moving=fx*fx*dh+2*fx*fy*db+fy*fy*dg
    return dict(fixed_matrix_contribution=str(s),matrix_motion_contribution=str(moving),total=str(s+moving))
def certificate():
    variable=evaluate(F(65000),F(0),F(200))
    p=F(118750,3);fixed=evaluate(p,F(375),F(182),F(190))
    assert F(variable['fixed_matrix_contribution'])<0<F(variable['total']) and F(fixed['total'])>0
    # Equilibrium upper root lies within 180..220 even for the cold 65 kW case.
    assert 180*(200-180)/R>65000>190*(200-190)/R
    return dict(proof_protocol='dc_large_signal_lyapunov_derivative',statewise_H=variable,equilibrium_H=fixed)
if __name__=='__main__':print(json.dumps(certificate(),indent=2))
