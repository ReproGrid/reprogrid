"""Two-line SG–IBR network and the transient-energy decomposition."""
import numpy as np
from scipy.optimize import root
from scipy.integrate import solve_ivp


def topology(p,distance,fault_R_ohm,base_kV):
    Yg=1j*p['Yg_imag_pu']
    x=2/abs(Yg)
    healthy=1/(1j*x)
    a,b=1/(1j*x*distance),1/(1j*x*(1-distance))
    r=fault_R_ohm*p['base_MVA']/base_kV**2
    if r==0:
        return healthy+a,healthy
    d=a+b+1/r
    return healthy+a-a*a/d,healthy+a*b/d


def terminal(p,theta,E,i_d,k,mode,limit):
    ys,yw=1j*p['Ys_imag_pu'],1j*p['Yw_imag_pu']
    Y,B=mode
    excitation=E*np.exp(1j*theta)
    z=1/(ys+Y)+1/yw
    a=(ys*excitation+B)/(ys+Y)
    # Ideal instantaneous PLL. For a conductance-bearing network update the q term explicitly.
    R,X=z.real,z.imag
    iq=0.
    for _ in range(5):
        orth=X*i_d-R*iq
        mag=np.sqrt(max(abs(a)**2-orth**2,0))
        v=mag+R*i_d+X*iq
        available=np.sqrt(max(0,limit**2-i_d**2))
        iq=np.clip(k*(1-mag-R*i_d)/(1+X*k),0,available)
    angle=np.angle(a)+np.arcsin(np.clip((X*i_d-R*iq)/max(abs(a),1e-12),-1,1))
    inj=(i_d-1j*iq)*np.exp(1j*angle)
    node=(ys*excitation+B+inj)/(ys+Y)
    local=node+inj/yw
    Pe=(excitation*np.conj(ys*(excitation-node))).real
    Pe0=(excitation*np.conj(ys*(excitation-(ys*excitation+B)/(ys+Y)))).real
    safe=abs(X*i_d-R*iq)<=abs(a)
    return Pe,abs(local),Pe0-Pe,safe


def experiment(p,s,row,opt):
    E,base,loc,k,cap,scale,post_restore,retention=opt
    name,Pw,Pm,fault,levels,ramps=row
    Pw/=p['base_MVA']; Pm/=p['base_MVA']
    gy=1j*p['Yg_imag_pu']
    orig=(gy,gy)
    failed=topology(p,loc,fault,base)
    post=orig if post_restore else (gy/2,gy/2)
    Rw=2*np.pi*p['f_Hz']
    TJ=p['TJ_s']*scale; D=p['D']*scale
    def find(x):
        a,i=x
        power,v,_,_=terminal(p,a,E,i,0,orig,cap)
        return [power-Pm,v*i-Pw]
    nominal=root(find,[.9,Pw],tol=1e-11)
    if max(abs(np.array(find(nominal.x))))>1e-8:
        raise RuntimeError('SG–IBR pre-fault equilibrium is missing.')
    a0,i0=nominal.x
    outcomes={}
    for sg in levels:
        for ramp in ramps:
            held=min(cap,sg*i0 if retention else sg)
            keys=((0,p['fault_s'],'pre'),(p['fault_s'],p['clear_s'],'fault'),(p['clear_s'],s['end_s'],'post'))
            last=np.array([a0,0,0,0,0,0])
            parts=[]
            def config(t,stage):
                if stage=='pre':
                    return i0,orig,0
                if stage=='fault':
                    return held,failed,k
                if ramp=='instant':
                    return i0,post,0
                return min(i0,held+ramp*(t-p['clear_s'])),post,0
            for lo,hi,stage in keys:
                def rhs(t,x):
                    a,w=x[:2]
                    current,grid,K=config(t,stage)
                    elec,_,inj,_=terminal(p,a,E,current,K,grid,cap)
                    base_power,_,base_inj,_=terminal(p,a,E,i0,0,orig,cap)
                    dw=(Pm-elec-D*w)/TJ
                    dx=Rw*w
                    return [dx,dw,(elec-base_power)*(-dx), (inj-base_inj)*dx, -D*w*dx,
                            (base_power-Pm)*dx]
                dt=s['dt_s']
                t=np.linspace(lo,hi,round((hi-lo)/dt)+1)
                out=solve_ivp(rhs,[lo,hi],last,t_eval=t,rtol=2e-8,atol=2e-10,max_step=.015)
                last=out.y[:,-1]
                x=out.y.T
                details=np.empty((len(t),3))
                for h,(t0,angle) in enumerate(zip(t,x[:,0])):
                    current,grid,K=config(t0,stage)
                    _,V,__,ok=terminal(p,angle,E,current,K,grid,cap)
                    details[h]=current,V,ok
                conversion=np.column_stack([t,np.rad2deg(x[:,0]),x[:,1],details[:,:2],x[:,3],x[:,4],x[:,2],
                                            x[:,5]+.5*TJ*Rw*x[:,1]**2,details[:,2]])
                parts.append(conversion[:-1] if stage!='post' else conversion)
            trajectory=np.vstack(parts)
            outcomes[(sg,ramp)]=(trajectory,a0,i0)
    return outcomes
