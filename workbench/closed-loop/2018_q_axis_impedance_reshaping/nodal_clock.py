"""An independent exact clocked nodal model for the published q-axis loop."""
from fractions import Fraction as F
import json


def matrix(gain, sample_offset=F(0), grid_H=F(1,100), beta=F(1)):
    # State: inductor current, angle, PLL rate/integral/error, current PI integral/error,
    # previous output voltage, and sampled feedforward filter state.
    time=F(1,10000)
    half=time/2
    lc=F(1,500)
    v=F(100)
    p=F(15)
    ki=F(300)
    weight=p+ki*half
    total_L=lc+grid_H
    state_count=9

    def tick(state):
        i, angle, omega, pll_integral, last_error, integral, last_current_error, held, fed=state
        pcc=held*grid_H/total_L
        next_angle=(angle+half*(omega+ki*(pll_integral+half*last_error)+weight*pcc))/(1+half*weight*v)
        phase_error=pcc-v*next_angle
        next_integral=pll_integral+half*(phase_error+last_error)
        rate=p*phase_error+ki*next_integral
        filtered=fed+beta*(pcc-fed)
        tracking=gain*filtered-i+4*next_angle
        next_current_integral=integral+half*(tracking+last_current_error)
        volts=p*tracking+ki*next_current_integral+v*next_angle
        i_next=i+time/total_L*((1-sample_offset)*held+sample_offset*volts)
        return [i_next,next_angle,rate,next_integral,phase_error,next_current_integral,tracking,volts,filtered]

    columns=[tick([F(i==j) for i in range(state_count)]) for j in range(state_count)]
    return [list(r) for r in zip(*columns)]


def det_minus(z, state):
    a=[[z*F(i==j)-x for j,x in enumerate(row)] for i,row in enumerate(state)]
    out=F(1)
    for j in range(len(a)):
        pivot=next((i for i in range(j,len(a)) if a[i][j]),None)
        if pivot is None:return F(0)
        if pivot!=j:
            a[j],a[pivot]=a[pivot],a[j]
            out=-out
        out*=a[j][j]
        for i in range(j+1,len(a)):
            factor=a[i][j]/a[j][j]
            for k in range(j+1,len(a)):a[i][k]-=factor*a[j][k]
            a[i][j]=0
    return out


def bracket(left,right,m):
    a,b=det_minus(left,m),det_minus(right,m)
    assert a*b<0
    return [str(a),str(b)]


def verify():
    l,r=F(-11845,10000),F(-11844,10000)
    direct=matrix(F(-1,10))
    adc=matrix(F(-1,10),F(1,100))
    empty=matrix(F(0))
    assert det_minus(F(-1),matrix(F(-17,200)))==0
    assert det_minus(F(-1),empty)*det_minus(F(-3,2),empty)>0
    return dict(proof_protocol="q_axis_negative_real_pole",
                nodal_pole_interval=[str(l),str(r)],
                exact_nodal_determinant_endpoints=bracket(l,r,direct),
                one_percent_sample_offset=dict(interval=["-1.186","-1.185"],
                    exact_determinant=bracket(F(-1186,1000),F(-1185,1000),adc)),
                edge_gain_check="The determinant at z=-1 vanishes for Kqf=-17/200 A/V with no within-period sampling offset.")


if __name__=="__main__":
    print(json.dumps(verify(),indent=2))
