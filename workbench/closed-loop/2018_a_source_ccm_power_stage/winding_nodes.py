"""Stamp both states of the Fig. 1 ideal tapped-winding network in rational arithmetic."""
from fractions import Fraction as F
import json

def solve(A,b):
    rows=[[F(v) for v in a]+[F(r)] for a,r in zip(A,b)]
    for j in range(len(rows)):
        pivot=next(i for i in range(j,len(rows)) if rows[i][j])
        rows[j],rows[pivot]=rows[pivot],rows[j]
        s=rows[j][j];rows[j]=[x/s for x in rows[j]]
        for i,row in enumerate(rows):
            if i!=j:
                k=row[j];rows[i]=[x-k*y for x,y in zip(row,rows[j])]
    return [x[-1] for x in rows]

def point(d,k):
    # x = Vc1, Vc2, choke/cap2/output nodes when on, the same three when off.
    A=[[0,-1,-1,1,0,0,0,0],[k,0,0,1,-1-k,0,0,0],[0,0,0,0,1,0,0,0],
       [0,-1,0,0,0,-1,1,0],[k,0,0,0,0,0,1,-1-k],[-1,0,0,0,0,1,0,0],
       [0,0,d,0,0,1-d,0,0],[1,0,0,0,-d,0,0,-(1-d)]]
    v1,v2,a0,b0,o0,a1,b1,o1=solve(A,[0,0,0,0,0,0,50,0])
    # Independently integrate sampled choke voltage over the two unequal intervals.
    T=F(1,30000);L=F(12,10000);rise=(50-a0)*d*T/L;end=rise+(50-a1)*(1-d)*T/L
    # With the constant load current in Sec. II(d), preserve the DC ampere-turns.
    # Solve zero net capacitor charge. Check unilateral device feasibility at
    # both endpoints; between those endpoints the currents are affine.
    mean=rise/2;mag=mean;load=mag-(1+k)*d*mean/(1-d)
    secondary_off=(mag-load)/(1+k)
    c2mean=-d*mean+(1-d)*secondary_off
    diode_off_avg=mean+secondary_off
    c1mean=(1-d)*diode_off_avg-mag
    assert load>0 and (v1-a0)>0 and secondary_off>=0 and mag-load>=0
    assert c2mean==c1mean==0 and 50*mean==(1-d)*o1*load
    return {n:str(x) for n,x in dict(d=d,turns_ratio=k,vc1=v1,vc2=v2,
        on_choke_end=a0,off_choke_end=a1,off_output=o1,rise_A=rise,end_A=end,
        load_current_A=load,dc_magnetizing_current_A=mag,diode_min_forward_current_A=secondary_off,
        minimum_switch_current_A=mag-load,capacitor1_mean_current_A=c1mean,
        capacitor2_mean_current_A=c2mean).items()}
def main():
    return dict(proof_protocol='a_source_choke_volt_seconds',design=point(F(1,4),1),
                sweep=[point(d,k) for k in (1,2,3) for d in (F(1,20),F(1,10),F(3,20))])
if __name__=='__main__':print(json.dumps(main(),indent=2))
