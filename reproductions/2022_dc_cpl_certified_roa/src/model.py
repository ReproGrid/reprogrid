import numpy as np
from scipy.optimize import minimize


def operating(p,command):
    r=p['r']; gain=1+r*p['shunt_s']
    v=(command+np.sqrt(command**2-4*gain*r*p['power_w']))/(2*gain)
    return np.array([p['power_w']/v+p['shunt_s']*v,v])


def command_voltage(p,v):
    return v+p['r']*(p['power_w']/v+p['shunt_s']*v)


def certificate(p,half,h,eps,initial=None):
    """Solve the 2D form of Eq. (9) and return explicitly checked eigenvalues."""
    amp_i,amp_v=half; scale=1000.
    a=np.array([[-p['r']/p['l'],-amp_v/(amp_i*p['l'])],
                [amp_i/(amp_v*p['c']),-p['shunt_s']/p['c']]])/scale
    b=np.array([0.,1.]); c1=np.array([0.,1/(p['c']*scale)])
    def condition(z):
        p11,p22,p12,g1,g2,tau=z
        q=np.array([[p11,p12],[p12,p22]])
        block=q@b+0.5*tau*h*c1
        mat=np.block([[q@a+a.T@q+q/scale,block[:,None]],[block[None,:],np.array([[-tau]])]])
        return np.r_[np.linalg.eigvalsh(q)-eps,np.linalg.eigvalsh(np.diag([g1,g2])-q),
                     -np.linalg.eigvalsh(mat)-eps,1-g1-g2]
    def target(z):
        det=z[0]*z[1]-z[2]**2
        return -np.log(max(det,1e-14))+max(0,-det)*1e10
    if initial is None:
        initial=[.35,.35,.04,.5,.5,2]
    bounds=[(eps,1),(eps,1),(-.5,.5),(eps,1),(eps,1),(eps,1000)]
    opt=minimize(target,initial,method='SLSQP',bounds=bounds,constraints=[{'type':'ineq','fun':condition}],
                 options={'ftol':5e-10,'maxiter':130})
    ok=min(condition(opt.x))>-1e-8
    if not ok:
        return None
    q=np.array([[opt.x[0],opt.x[2]],[opt.x[2],opt.x[1]]]); d=amp_v*np.sqrt(np.linalg.inv(q)[1,1])
    v=(d+np.sqrt(d*d+4*p['power_w']/h))/2
    endpoint=[max(np.linalg.eigvalsh(q@(a+x*np.outer(b,c1))+(a+x*np.outer(b,c1)).T@q)) for x in [0,h]]
    return {'p':q.tolist(),'h':h,'voltage_radius':d,'command_v':command_voltage(p,v),'minimum_voltage_v':v,
            'minimum_lmi_slack':min(condition(opt.x)), 'normalized_endpoint_max_eig':max(endpoint), 'solver':opt.x.tolist()}


def search(p,half,opts):
    upper=p['shunt_s']+p['r']*p['c']/p['l']; low=0.; high=upper
    starts=None; records=[]
    for _ in range(opts['h_bisection_steps']):
        mid=(low+high)/2
        value=certificate(p,half,mid,opts['solver_regularization'],starts)
        if value:
            records.append(value);low=mid;starts=value['solver']
        else:
            high=mid
    h=opts['nominal_certificate_scaling']*low
    main=certificate(p,half,h,opts['solver_regularization'],starts)
    if main is None:
        raise RuntimeError('LMI search could not verify a certificate')
    return main,records


def rhs(p,state,u):
    i,v=state
    return np.vstack(((u-p['r']*i-v)/p['l'],(i-p['power_w']/np.maximum(v,.25)-p['shunt_s']*v)/p['c']))


def classify(p,command,points,opts,trace=False):
    x=np.array(points,dtype=float).T.copy(); active=np.ones(x.shape[1],bool)
    t=opts['trajectory_step_s']; steps=round(opts['trajectory_duration_s']/t)
    keep=[]
    if trace:
        keep.append(x[1].copy())
    for j in range(steps):
        r1=rhs(p,x,command); r2=rhs(p,x+t/2*r1,command); r3=rhs(p,x+t/2*r2,command); r4=rhs(p,x+t*r3,command)
        dx=t/6*(r1+2*r2+2*r3+r4)
        x[:,active]+=dx[:,active]
        active &= x[1]>opts['collapse_v']
        x[1,~active]=opts['collapse_v']
        if trace:
            keep.append(x[1].copy())
    err=np.linalg.norm(x-operating(p,command)[:,None],axis=0)
    cls=np.where(active,np.where(err<.03,1,0),-1)
    return cls,np.asarray(keep)
