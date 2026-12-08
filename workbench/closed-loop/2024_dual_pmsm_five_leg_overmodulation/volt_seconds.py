"""Check the shared bridge using individual pole volt-seconds and sector bits."""

from fractions import Fraction
import json


def check():
    # Shared C is low for both sector-I active states and for the zero state.
    d=Fraction(5,16)
    states=((1,0,0,0,1),(1,1,0,1,1),(0,0,0,0,0))
    voltage=[64*(d*a+d*b+(1-2*d)*z) for a,b,z in zip(*states)]
    values=[]
    for i,j,k in ((0,1,2),(4,3,2)):
        a,b,c=(voltage[n] for n in (i,j,k))
        alpha=(2*a-b-c)/3
        beta_sq=(b-c)**2/3
        values.append(alpha**2+beta_sq)
    assert values==[Fraction(1600,3)]*2
    active=((1,0,0),(1,1,0),(0,1,0),(0,1,1),(0,0,1),(1,0,1))
    c_states=[{active[i][2],active[(i+1)%6][2]} for i in range(6)]
    sector_i_iv='C' if c_states[0].isdisjoint(c_states[3]) else None
    sector_i_vi='D' if len(c_states[0])==1 and len(c_states[5])==2 else None
    assert sector_i_iv=='C' and sector_i_vi=='D'
    return dict(proof_protocol='five_leg_eq9_volt_seconds',averaged_poles_V=[str(x) for x in voltage],
                printed_result_magnitude_squared=[str(x) for x in values],sector_I_IV=sector_i_iv,sector_I_VI=sector_i_vi)


if __name__=='__main__':
    print(json.dumps(check(),indent=2))
