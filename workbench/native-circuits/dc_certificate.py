"""Check the pointwise Krasovskii matrix with exact rational arithmetic."""
from fractions import Fraction as F
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def solve(coeff,target):
    rows=[list(map(F,row))+[F(value)] for row,value in zip(coeff,target)]
    n=len(rows)
    for i in range(n):
        j=next(k for k in range(i,n) if rows[k][i])
        rows[i],rows[j]=rows[j],rows[i]
        rows[i]=[x/rows[i][i] for x in rows[i]]
        for j in range(n):
            if j!=i:
                weight=rows[j][i]
                rows[j]=[x-weight*y for x,y in zip(rows[j],rows[i])]
    return [row[-1] for row in rows]

source,r,l,c,power,voltage,current=map(F,[200,"0.048","0.00005","0.025",65000,200,0])
a,b,cj,d=-r/l,-1/l,1/c,power/(c*voltage**2)
op=[[2*a,2*cj,0],[b,a+d,cj],[0,2*b,2*d]]
h=solve(op,[-1,0,-1]); dv=-2*power/(c*voltage**3)
hv=solve(op,[0,-dv*h[1],-2*dv*h[2]])
x,y=(source-r*current-voltage)/l,(current-power/voltage)/c
fixed=-(x*x+y*y)
extra=(hv[0]*x*x+2*hv[1]*x*y+hv[2]*y*y)*y
assert a+d<0 and a*d-b*cj>0 and h[0]>0 and h[0]*h[2]>h[1]**2
assert fixed<0<fixed+extra
report=dict(doi="10.1109/TPEL.2020.3019311",source="Table II, Fig. 3(c), Eqs. (17)–(21), Sec. III-A",
    operating_state=[0,200],power_W=65000,Jacobian=[str(v) for v in [a,b,cj,d]],
    H_symmetric=[str(v) for v in h],H_du=[str(v) for v in hv],
    printed_pointwise_derivative=str(fixed),missing_term=str(extra),
    actual_pointwise_derivative=str(fixed+extra),actual_float=float(fixed+extra),
    scope="Evaluate Eq. (21) at each state; a constant matrix chosen at one equilibrium omits this term but needs a separate domain proof.")
(HERE/"dc-certificate.json").write_text(json.dumps(report,indent=2)+"\n")
print(float(fixed),float(extra),float(fixed+extra))
