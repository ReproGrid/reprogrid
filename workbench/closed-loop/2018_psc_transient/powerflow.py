"""Static source operating points, fault transfer, dynamic eigenvalues and reverse clearing time."""
from fractions import Fraction
import json
from itertools import product
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

def data(units,kind):
    V,S=(50,1000) if units=='bench' else (220000,1e9)
    if units=='pu':return (.02,.85,.85,.5) if kind=='I' else (.8,.15,.8,.5)
    vals=([.0005,.021,.021,.012] if kind=='I' else [.019,.003,.019,.012]) if units=='bench' else ([.01,.39,.39,.23] if kind=='I' else [.37,.07,.37,.23])
    return np.array(vals)*2*np.pi*50/(3*V*V/S)

def calc(row,kind):
    T,A,B,G=row
    pre=T+A*B/(A+B);post=T+A
    if pre>=1 or post>=1:
        return dict(pre_X_pu=pre,post_X_pu=post,missing_distinct_steady_angles=True)
    d0=np.arcsin(pre);ds=np.arcsin(post);du=np.pi-ds
    # Solve the sending node directly at a grid angle of zero.
    def P(angle,ground):
        v=np.exp(1j*angle)
        y1=1/(1j*T);y2=1/(1j*A)+1/(1j*B)
        n=(y1*v+y2)/(y1+y2+(1/(1j*G) if ground else 0))
        i=y1*(v-n)
        return (v*np.conj(i)).real
    yf=P(np.pi/2,True)
    def clock(end):
        return quad(lambda ang:1/(9.3*(1-P(ang,True))),d0,end,epsabs=1e-12,epsrel=1e-12)[0]
    z=dict(pre_deg=float(np.rad2deg(d0)),post_deg=float(np.rad2deg(ds)),post_unstable_deg=float(np.rad2deg(du)),
           static_pre_power_pu=float(P(d0,False)),pre_X_pu=pre,post_X_pu=post,static_fault_Pmax_pu=yf)
    if kind=='II' and yf<1:z['static_CCT_s']=clock(du)
    # Independently derive a rotating-converter-frame Jacobian in seconds.
    for tag,X,angle in [('pre',pre,d0),('post',post,ds)]:
        real,imag=np.sin(angle)/X,(np.cos(angle)-1)/X
        w=2*np.pi*50;k=9.3
        a=np.array([[-k*imag,w,w*real],[-w+k*real,0,w*np.cos(angle)/X],[-k,0,0]])
        poles=np.linalg.eigvals(a);assert sum(p.real>0 for p in poles)==2
        z[tag+'_unfiltered_full_line_poles_per_s']=[[float(p.real),float(p.imag)] for p in poles]
    return z

def run():
    out={u:{k:calc(data(u,k),k) for k in ('I','II')} for u in ('pu','si','bench')}
    # Original CCT ± half printed digit; vary only the published SI shunt.
    R=data('si','II');base=2*np.pi*50/(3*220000**2/1e9)
    def cct(g):return calc([*R[:3],g*base],'II')['static_CCT_s']
    reverse=brentq(lambda g:cct(g)-.58,.220,.240)
    out['shunt_rounding_sensitivity']={'original_H':.23,'reported_time_s':.58,'implied_H':reverse,
                                       'times_at_half_last_digit_s':[cct(.225),cct(.235)]}
    for units,zbase,half in [('si',145.2,.005),('bench',7.5,.0005)]:
        base=2*np.pi*50/zbase
        row=np.array(data(units,'II'))
        corners=[]
        for signs in product((-1,1),repeat=4):
            changed=row+half*base*np.array(signs)
            value=calc(changed,'II')
            corners.append(dict(half_digit_signs=list(signs),cct_s=value.get('static_CCT_s')))
        measured=[v['cct_s'] for v in corners if v['cct_s'] is not None]
        # The printed SI values can be moved continuously between endpoints.
        # Locate one joint witness when two geometric corners span 0.58 s.
        low=next((x for x in corners if x['cct_s'] is not None and x['cct_s']<=.58),None)
        high=next((x for x in corners if x['cct_s'] is not None and x['cct_s']>=.58),None)
        exact=None
        if low and high:
            a=.99*np.array(low['half_digit_signs']);b=.99*np.array(high['half_digit_signs'])
            f=lambda t:calc(row+half*base*(a+t*(b-a)),'II')['static_CCT_s']-.58
            t=brentq(f,0,1);values=row/base+half*(a+t*(b-a))
            exact=dict(inductances_H=values.tolist(),cct_s=calc(values*base,'II')['static_CCT_s'])
        out[units+'_rounding']=dict(half_printed_digit_H=half,sampled_range_s=[min(measured),max(measured)],corners=corners,
                                    jointly_inferred_for_0p58=exact)
    return out
if __name__=='__main__':print(json.dumps(run(),indent=2))
