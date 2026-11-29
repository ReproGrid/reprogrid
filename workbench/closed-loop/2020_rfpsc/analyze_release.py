"""Recalculate the manuscript's Fig. 3 pole-zero comparison from Eq. (19)."""
import json
import math
import numpy as np
def polynomials(iq,id_,ra=.2,ind=.5,xi=1):
    alpha=ra/ind
    a=ind*iq;b=-ra*ra*(iq/ind+id_*id_+iq*iq)
    c=ra*id_;d=ra*ra*iq/ind
    constant=(1+a+b)*alpha
    return [xi*c,(a+xi*(1+c))*alpha,xi*(c+d+alpha**2),constant],[1,(2+a)*alpha,alpha**2+1,constant]
def check():
    out=[]
    for did,diq in [(0.,0.),(.7,.7),(-.7,.7),(-.7,-.7)]:
        num,den=polynomials(diq,did)
        zp=[x for x in np.roots(num) if x.imag>0][0]
        pp=[x for x in np.roots(den) if x.imag>0][0]
        out.append(dict(id_pu=did,iq_pu=diq,positive_frequency_pole_pu=[pp.real,pp.imag],positive_frequency_zero_pu=[zp.real,zp.imag],distance_per_s=float(abs(zp-pp)*2*math.pi*50)))
    assert out[0]['distance_per_s']<1.e-5
    assert all(x['distance_per_s']>1.e-5 for x in out[1:])
    return out
if __name__=='__main__':print(json.dumps(check(),indent=2))
