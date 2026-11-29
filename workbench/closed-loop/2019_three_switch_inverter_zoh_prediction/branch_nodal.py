"""Solve independent branch voltages with an exact rational nodal conductance model."""
from fractions import Fraction as Q
import json

def solve(a,b):
    m=[r[:]+[v] for r,v in zip(a,b)]
    for i in range(len(b)):
        row=next(k for k in range(i,len(b)) if m[k][i]);m[i],m[row]=m[row],m[i]
        m[i]=[c/m[i][i] for c in m[i]]
        for k in range(len(b)):
            if k!=i:
                c=m[k][i];m[k]=[v-c*w for v,w in zip(m[k],m[i])]
    return [r[-1] for r in m]
def nodal(rc,vc,star):
    names=['x','sb','sc','B','C']+(['n'] if star else [])
    rail={'A':Q(100),'0':Q(0)}
    a=[[Q(0) for _ in names] for _ in names];b=[Q(0) for _ in names]
    def branch(p,n,r,v=Q(0)):
        for i,j,e in ((p,n,v),(n,p,-v)):
            if i in rail:continue
            k=names.index(i);a[k][k]+=1/r;b[k]+=e/r
            if j in rail:b[k]+=rail[j]/r
            else:a[k][names.index(j)]-=1/r
    branch('A','x',Q(2,100))
    for winding,out in [('sb','B'),('sc','C')]:
        branch(winding,'x',rc,Q(100));branch(winding,'0',Q(10**9))
        branch(out,'0',rc,vc);branch(out,'n' if star else '0',Q(50))
    if star:branch('A','n',Q(50))
    u=dict(zip(names,solve(a,b)));assert u['sb']>0 and u['sc']>0
    rates=[(u[i]-u[j])/Q(12,10000) for i,j in [('sb','B'),('sc','C')]]
    assert rates[0]==rates[1]
    return [str(v) for v in rates]
def main():
    rows=[dict(rc=str(r),v=str(v),star=st,physical_branch_rates_A_s=nodal(r,v,st))
          for r in [Q(1,1000),Q(1,100),Q(1,10)] for v in [Q(50),Q(100),Q(150)] for st in (True,False)]
    return dict(proof_protocol='three_switch_branch_symmetry',cases=rows,all_equal=True,
        method='Independent initial-state nodal solve using resistor currents and capacitor voltage sources behind finite ESR. Both output inductor currents and input-inductor current are initially zero. The two open MOSFET body diodes are reverse biased. Finite on/off resistances, three-wire star or phase-to-N loads. No printed state-space matrix is used.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
