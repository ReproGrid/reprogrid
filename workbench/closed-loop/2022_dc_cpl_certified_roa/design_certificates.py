"""Check printed and independently computed commands with rational endpoint inequalities."""
from fractions import Fraction as Q
from math import isqrt
from pathlib import Path
import json

def q(x):return Q(str(x))
def sqrt_interval(x):
    scale=10**10
    n=isqrt((x.numerator*scale**2)//x.denominator)
    return Q(n,scale),Q(n+1,scale)
def check(case):
    design=case['design'];a,b=map(q,case['half_widths'])
    pp=case['inputs'];r,L,c,p,G=map(q,[pp[k] for k in ('r','l','c','power_w','shunt_s')])
    h=q(design['h'])
    U,V,W=(q(design['p'][0][0]),q(design['p'][0][1]),q(design['p'][1][1]))
    score=U+W+2*abs(V)
    scale=1/(max(Q(1),score)+Q(1,10**10))
    U*=scale;V*=scale;W*=scale
    det=U*W-V*V
    assert U>0 and det>0 and U+W+2*abs(V)<1
    signs=[]
    for gain in [0,h]:
        aa,ab,ac,ad=-r/L,-b/(a*L),a/(b*c),(gain-G)/c
        s11=2*(U*aa+V*ac);s12=U*ab+V*ad+V*aa+W*ac;s22=2*(V*ab+W*ad)
        assert s11<0 and s11*s22-s12*s12>0
        signs.append({'gain_S':str(gain),'minus_S11':str(-s11),'determinant':str(s11*s22-s12*s12)})
    _,radius=sqrt_interval(b*b*U/det)
    def max_gain(command):
        k=1+r*G;delta=command*command-4*k*r*p
        v_lo=(command+sqrt_interval(delta)[0])/(2*k)
        if v_lo<=radius:return None
        return p/(v_lo*(v_lo-radius))
    verified_command=Q(-((-q(design['command_v'])*1000)//1),1000)+Q(1,1000)
    actual=max_gain(verified_command);assert actual is not None and actual<h
    paper=max_gain(q(case['published_V']))
    return dict(case=case['case'],verified_source_V=str(verified_command),published_source_V=case['published_V'],
       whole_input_box_covered=True,certificate_h_S=str(h),source_command_sector_upper_S=str(actual),
       printed_command_also_certified=paper is not None and paper<h,radius_upper_V=str(radius),
       negative_derivative_endpoints=signs,scale_for_exact_corner_inclusion=str(scale))
if __name__=='__main__':
    data=json.loads((Path(__file__).parent/'designs.json').read_bytes())
    print(json.dumps([check(c) for c in data],indent=2))
