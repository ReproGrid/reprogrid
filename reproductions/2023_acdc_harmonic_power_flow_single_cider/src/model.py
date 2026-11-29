import numpy as np
from scipy.linalg import solve
from scipy.optimize import root
from scipy.integrate import solve_ivp


def setup(cfg,scale,frozen=False):
    p=cfg['table_I_III']; wa=2*np.pi*p['f_hz']; v0=p['grid_phase_rms_v']*np.sqrt(3)
    ratio=p['grid_r_x_ratio']; th=p['grid_z_abs']/np.sqrt(1+ratio**2)*complex(ratio,1)
    lth=th.imag/wa
    za=p['ra']+1j*wa*p['ld_a_h']; zg=p['rg']+1j*wa*p['ld_g_h']
    L=p['ld_g_h']+lth; R=p['rg']+th.real
    h=np.array(cfg['table_II_harmonics']); orders=h[:,0]*np.where(h[:,0]%6==1,1,-1)-1
    kval=np.array(p['kfb']); ktime=np.array(p['tfb']); feed=np.array(p['kft'])
    Ki=kval/ktime
    def harmonics(t):
        return v0*(1+scale*np.sum(h[:,1]*np.exp(1j*(orders*(wa*t)[...,None]+h[:,2])),axis=-1))
    def fundamental(current):
        vg=v0+th*current; vc=vg+zg*current; ia=current+1j*wa*p['cf']*vc; act=vc+za*ia
        return vg,vc,ia,act
    def solve_eq(x):
        current=complex(*x); vg,vc,ia,act=fundamental(current)
        return [(act*ia.conjugate()).real-p['p_w'],vg.real*current.imag-p['q_var']]
    eq=root(solve_eq,[p['p_w']/v0,p['q_var']/v0]); cur=complex(*eq.x)
    if not eq.success:
        raise ValueError('Fundamental power flow failed')
    vg,vc,ia,act=fundamental(cur)
    cdc=p['vdc']; src=p['p_w']/cdc
    def encode(ia,vc,ig,dc,xia,xiv,xig,xid):
        return np.stack(np.broadcast_arrays(ia.real,ia.imag,vc.real,vc.imag,ig.real,ig.imag,dc,
                                            xia.real,xia.imag,xiv.real,xiv.imag,xig.real,xig.imag,xid),axis=-1)
    initial=encode(ia,vc,cur,cdc,(act-feed[0]*vc)/Ki[0],(ia-feed[1]*cur)/Ki[1],
                   (vc-feed[2]*vg)/Ki[2],(cur.real-feed[3]*src)/Ki[3])
    def rhs(t,x,linearized=False,diagnostic=False):
        ia=x[...,0]+1j*x[...,1]; vc=x[...,2]+1j*x[...,3]; ig=x[...,4]+1j*x[...,5]; dc=x[...,6]
        xia=x[...,7]+1j*x[...,8]; xiv=x[...,9]+1j*x[...,10]; xig=x[...,11]+1j*x[...,12]; xid=x[...,13]
        thv=harmonics(np.asarray(t)); igdot_raw=(vc-thv-R*ig)/L
        vg=thv+th.real*ig+lth*igdot_raw
        src_i=src*(2-dc/cdc) if linearized else p['p_w']/dc
        ev_dc=dc-cdc; ref_d=kval[3]*ev_dc+Ki[3]*xid+feed[3]*src_i
        ref_q=p['q_var']/vg.real
        eg=ref_d+1j*ref_q-ig
        vc_ref=kval[2]*eg+Ki[2]*xig+feed[2]*vg
        ev=vc_ref-vc
        ia_ref=kval[1]*ev+Ki[1]*xiv+feed[1]*ig
        ei=ia_ref-ia
        vref=kval[0]*ei+Ki[0]*xia+feed[0]*vc
        if diagnostic:
            return vref,src_i,ig,vg
        if linearized:
            voltage=vref+act*(dc-cdc)/cdc
            dc_i=(act*ia.conjugate()+vref*initial_current.conjugate()-act*initial_current.conjugate()).real/cdc
        else:
            voltage=vref*dc/cdc
            dc_i=(vref*ia.conjugate()).real/cdc
        d_dc=(src_i-dc_i)/p['cdc']
        if frozen:
            d_dc=-(dc-cdc)*1000
            ev_dc=0*xid
        return encode((voltage-vc-p['ra']*ia)/p['ld_a_h']-1j*wa*ia,
                      (ia-ig)/p['cf']-1j*wa*vc,igdot_raw-1j*wa*ig,d_dc,ei,ev,eg,ev_dc)
    initial_current=ia
    return rhs,initial


def differential_matrix(n,period):
    ω=2*np.pi*np.fft.fftfreq(n,period/n)
    return np.fft.ifft(1j*ω[:,None]*np.fft.fft(np.eye(n),axis=0),axis=0).real


def harmonic_solution(cfg,scale,n,frozen=False,linearized=False):
    f=cfg['table_I_III']['f_hz']; period=1/(6*f); t=np.arange(n)*period/n; d=differential_matrix(n,period)
    rhs,x0=setup(cfg,scale,frozen); x=np.tile(x0,(n,1)); e=np.eye(x.shape[1]); h=1e-6
    spacing=np.maximum(abs(x0),1)*h
    for _ in range(15):
        base=rhs(t,x,linearized); fun=d@x-base
        if np.max(abs(fun))<5e-6:
            break
        jac=np.kron(d,e)
        for i,eps in enumerate(spacing):
            local=(rhs(t,x+eps*e[i],linearized)-rhs(t,x-eps*e[i],linearized))/(2*eps)
            for j in range(n):
                jac[j*len(e):(j+1)*len(e),j*len(e)+i]-=local[j]
        if frozen:
            # The integrator for the clamped DC stage carries its fundamental value.
            column=13; jac[column,:]=0; jac[column,column]=1
            fun[0,column]=x[0,column]-x0[column]
        update=solve(jac,fun.ravel()); x-=update.reshape(x.shape)
    return t,x,float(np.max(abs(d@x-rhs(t,x,linearized)))),rhs


def interpolate(time,x,query,period):
    freq=np.fft.fftfreq(len(time),period/len(time)); z=np.fft.fft(x,axis=0)/len(time)
    return (np.exp(2j*np.pi*query[:,None]*freq)@z).real


def time_solution(cfg,scale,start,query):
    fun,_=setup(cfg,scale); f=cfg['table_I_III']['f_hz']; period=1/(6*f)
    periods=round(cfg['assumptions']['measurement_time_s']/period)
    begin=(periods-1)*period
    sol=solve_ivp(fun,[0,periods*period],start,method='Radau',t_eval=begin+query,
                  rtol=2e-9,atol=1e-9,max_step=period/25)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol.y.T
