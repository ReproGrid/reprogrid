import numpy as np
from scipy.integrate import solve_ivp


def functions(p,load,printed_charge=False):
    wr,wg=2*np.pi*np.array([p['rail_hz'],p['grid_hz']]); angles=-2*np.pi/3*np.arange(3)
    er=p['grid_ll_rms']/np.sqrt(3); vr=p['rail_rms']; ir=vr/load; r=p['r_arm']; l=p['l_arm']; c=p['c_sub']/p['submodules']
    # Active power plus the three pairs of arm copper losses at the phasor working point.
    pr=vr*ir+3*r*2*(ir/3)**2
    ig=2*pr/(3*er+np.sqrt((3*er)**2-4*1.5*r*pr))
    def wave(t):
        ac=np.sqrt(2)*er*np.cos(wg*t+angles); train=np.sqrt(2)*vr*np.cos(wr*t)
        ia=np.sqrt(2)*ig*np.cos(wg*t+angles); ic=np.sqrt(2)*ir/3*np.cos(wr*t)
        dia=-wg*np.sqrt(2)*ig*np.sin(wg*t+angles); dic=-wr*np.sqrt(2)*ir/3*np.sin(wr*t)
        mu=(train/2-ac+r*(ic+ia/2)+l*(dic+dia/2))/p['cap_nom']
        ml=(train/2+ac+r*(ic-ia/2)+l*(dic-dia/2))/p['cap_nom']
        return ac,mu,ml
    sign=1 if printed_charge else -1
    def differential(t,x):
        iu,il,vu,vl=np.split(x,4)
        ac,mu,ml=wave(t)
        rail=load*sum(iu+il)/2
        return np.r_[(-r*iu+ac+mu*vu-rail/2)/l,(-r*il-ac+ml*vl-rail/2)/l,
                     sign*mu*iu/c,sign*ml*il/c]
    return differential,wave


def harmonic(p,load,order):
    differential,_=functions(p,load)
    w=2*np.pi*p['rail_hz']; period=1/p['rail_hz']; x0=np.zeros(12)
    tap=64; samples=np.arange(tap)*period/tap
    f=np.array([differential(t,x0) for t in samples]); dynamic=np.array([[differential(t,x)-fi for x in np.eye(12)] for t,fi in zip(samples,f)]).transpose(0,2,1)
    dynam=np.fft.fft(dynamic,axis=0)/tap; forcing=np.fft.fft(f,axis=0)/tap
    nodes=np.arange(-order,order+1); matrix=np.zeros((12*len(nodes),12*len(nodes)),complex)
    for i,ki in enumerate(nodes):
        for j,kj in enumerate(nodes):
            q=ki-kj
            if q in (0,-3,-1,1,3):
                matrix[i*12:(i+1)*12,j*12:(j+1)*12]=-dynam[q]
        matrix[i*12:(i+1)*12,i*12:(i+1)*12]+=1j*w*ki*np.eye(12)
    x=np.linalg.solve(matrix,forcing[nodes].ravel()).reshape(-1,12)
    return nodes,x,float(max(abs(matrix@x.ravel()-forcing[nodes].ravel()))),differential


def orbit(nodes,x,p,t):
    return (np.exp(2j*np.pi*p['rail_hz']*t[:,None]*nodes)@x).real


def numerical(p,diff,start,opts):
    period=1/p['rail_hz']; ts=np.arange(opts['n_time'])*period/opts['n_time']
    sol=solve_ivp(diff,[0,period],start,rtol=1e-10,atol=1e-9,t_eval=ts,max_step=period/200)
    return ts,sol.y.T


def power_balance_and_multiplier(p,load,initial,printed=False):
    differential,_=functions(p,load,printed)
    t=1/(p['rail_hz']*6)
    ac,_,_=functions(p,load)[1](t)
    iu,il,vu,vl=np.split(initial,4)
    vdot=differential(t,initial)
    stored_derivative=np.dot(initial,vdot*np.r_[np.full(6,p['l_arm']),np.full(6,p['c_sub']/p['submodules'])])
    load_current=(sum(iu)+sum(il))/2
    expected=ac@(iu-il)-load*load_current**2-p['r_arm']*(iu@iu+il@il)
    period=1/p['rail_hz']; zero=np.zeros(12); eye=np.eye(12)
    def matrix(t,x):
        f=differential(t,zero)
        mat=np.array([differential(t,z)-f for z in eye]).T
        return (mat@x.reshape((12,12))).ravel()
    sol=solve_ivp(matrix,[0,period],eye.ravel(),rtol=5e-8,atol=1e-10,max_step=period/120)
    multipliers=np.linalg.eigvals(sol.y[:,-1].reshape((12,12)))
    return abs(stored_derivative-expected),max(abs(multipliers))
