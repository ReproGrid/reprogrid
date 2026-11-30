"""All-branch equilibria, reference-voltage inversion and load-port Jacobian."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import root,brentq

def network(cfg,size,rline,droop):
    spec=cfg['eight_bus' if size==8 else 'nine_bus'];par=cfg['components']
    n=size;s=np.array(spec['sources'])-1;l=np.array(spec['loads'])-1
    G=np.zeros((n,n))
    for a,b in spec['edges']:
        d=np.zeros(n);d[a-1]=1;d[b-1]=-1;G+=np.outer(d,d)/rline
    def operating(vref,power):
        p=np.broadcast_to(power,len(l))
        def residual(z):
            v=z[:n];q=z[n:];Is=(vref-v[s])/(droop+par['source_r_ohm']);Il=p/q
            balance=G @ v;balance[s]-=Is;balance[l]+=Il
            return np.r_[balance,q+par['load_r_ohm']*Il-v[l]]
        z=root(residual,np.full(n+len(l),vref,dtype=float),tol=1e-11).x
        assert min(z)>.5*vref and max(abs(residual(z)))<1e-7
        return dict(bus=z[:n].tolist(),load=z[n:].tolist(),
                    source_current=((vref-z[s])/(droop+par['source_r_ohm'])).tolist(),
                    load_current=(p/z[n:]).tolist())
    def matrix(delta):
        ns,nl=len(s),len(l);N=ns+nl+n+nl
        A=np.zeros((N,N));I=slice(0,ns);H=slice(ns,ns+nl);V=slice(ns+nl,ns+nl+n);W=slice(ns+nl+n,None)
        T=np.eye(n)[s,:];U=np.eye(n)[l,:]
        Ls,Ll,Cb,Cl=[par[k] for k in ('source_l_h','load_l_h','bus_c_f','load_c_f')]
        A[I,I]=-np.eye(ns)*(par['source_r_ohm']+droop)/Ls;A[I,V]=-T/Ls
        A[H,H]=-np.eye(nl)*par['load_r_ohm']/Ll;A[H,V]=U/Ll;A[H,W]=-np.eye(nl)/Ll
        A[V,I]=T.T/Cb;A[V,H]=-U.T/Cb;A[V,V]=-G/Cb;A[W,H]=np.eye(nl)/Cl;A[W,W]=np.eye(nl)*delta
        return A
    return spec,operating,matrix
def figure8(cfg,targets):
    spec,solve,A=network(cfg,8,.3,.2);load7=spec['loads'].index(7);load6=spec['loads'].index(6)
    rows=[]
    for j,value in enumerate(targets):
        p=(10+j)*1000
        row=dict(power_W=p,source_V=value)
        for ref in (440,450):
            s=solve(ref,p)
            row[str(ref)]={k:s['load'][idx] for k,idx in [('terminal_7',load7),('terminal_6',load6)]}
            row[str(ref)]['bus_7']=s['bus'][6]
            delta=p/(cfg['components']['load_c_f']*np.array(s['load'])**2)
            row[str(ref)]['rightmost_per_s']=float(np.max(np.linalg.eigvals(A(delta)).real))
        row['reference_at_bus7_match']=brentq(lambda v:solve(v,p)['load'][load7]-value,430,465)
        rows.append(row)
    return rows
if __name__=='__main__':
    cfg=json.loads((Path(__file__).parent/'protocol.json').read_bytes())
    print(json.dumps(figure8(cfg,cfg['source_plateaus_V']),indent=2))
