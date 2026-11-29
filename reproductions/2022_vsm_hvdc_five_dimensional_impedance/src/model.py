"""Three-port rectifier/inverter models and two-station five-variable connection."""
import numpy as np
from scipy.linalg import block_diag

J=np.array([[0.,-1.],[1.,0.]])
ID2=np.eye(2)
ID3=np.eye(3)


def frequency_shift(function,s,w):
    plus,minus=function(s+1j*w),function(s-1j*w)
    a,b=(plus+minus)/2,(plus-minus)/(2j)
    return np.array([[a,-b],[b,a]])


def parts(p,s,case,op,side):
    _,scr,kiu,dp,C=case
    power,X_R,delay,R,L,signed=op
    ed=np.sqrt(2/3)*p['grid_line_line_rms_V']
    wr=2*np.pi*p['grid_Hz']
    dc=2*p['pole_voltage_V']
    U=np.array([ed,0.])
    I=np.array([(-1 if side=='rectifier' else 1)*power*p['power_base_VA']/(1.5*ed),0.])
    Z=(R+L*s)*ID2+wr*L*J
    D=2/dc*(U+(R*ID2+wr*L*J)@I)
    Zv=(p['virt_R_ohm']+p['virt_L_H']*s)*ID2+wr*p['virt_L_H']*J
    Vstar=U+(p['virt_R_ohm']*ID2+wr*p['virt_L_H']*J)@I
    Em=np.linalg.norm(Vstar)
    scal=1/(C*s)
    F1=np.block([[Z+3*scal/8*np.outer(D,D),(.5*scal*D)[:,None]],
                 [(3*scal/4*D)[None,:],np.array([[scal]])]])
    F2=np.zeros((3,3),complex)
    F2[:2,:2]=dc/2*ID2-3*scal/8*np.outer(D,I)
    F2[2,:2]=-3*scal/4*I
    W=block_diag(np.linalg.inv(Zv),np.zeros((1,1)))
    Fp=np.diag([1/(wr*s*(p['J_rec' if side=='rectifier' else 'J_inv']*s+(dp if side=='rectifier' else p['Dp_inv']))),
                1/(p['Q_integral_K']*s),0])
    M=np.zeros((3,3),complex)
    M[1,0]=p['Dq']/(p['Q_integral_K']*s)
    Gdc=np.zeros((3,3),complex)
    if side=='rectifier':
        Gdc[0,2]=-wr*(p['kpu']+kiu/s)
    Fi=np.zeros((3,3),complex)
    Fu=np.zeros((3,3),complex)
    Fi[:2,:2]=1.5*np.vstack([U,J@U if signed else U[::-1]])
    Fu[:2,:2]=1.5*np.vstack([I,-J@I if signed else I[::-1]])
    T=np.column_stack([np.r_[J@Vstar,0],np.r_[Vstar/Em,0],np.zeros(3)])
    sampling=2*np.pi*p['sampling_cutoff_Hz']
    flt=lambda z:sampling/(sampling+z)
    K=block_diag(frequency_shift(flt,s,wr),flt(s))
    current=lambda z:p['kp_PR']+2*p['kr_PR']*p['PR_cut_rad_s']*z/(z*z+2*p['PR_cut_rad_s']*z+wr**2)
    Gc=block_diag(frequency_shift(current,s,wr),0)
    td=delay/p['fs_Hz']
    Gd=block_diag(frequency_shift(lambda z:np.exp(-td*z),s,wr),0)
    return Z,dc,D,I,C,F1,F2,W,Fp,M,Gdc,Fi,Fu,T,K,Gd@Gc


def station(p,s,case,op,side,independent=False):
    Z,dc,D,I,C,F1,F2,W,P,M,Gdc,Fi,Fu,T,K,ctrl=parts(p,s,case,op,side)
    if not independent:
        lhs=ID3+F2@ctrl@W@(ID3+T@(M+P@(Fu+Gdc)))@K
        rhs=F1+F2@ctrl@(ID3+W@T@P@Fi)@K
        return np.linalg.solve(lhs,rhs)

    def residual(v,i):
        power=Fi@K@i+(Fu+Gdc)@K@v
        em=-T@(M@K@v+P@power)
        d=(ctrl@(W@(em-K@v)-K@i))[:2]
        vac=dc/2*d+D/2*v[2]-Z@i[:2]
        cap=-((3/4)*(D@i[:2]+I@d)+i[2])/(C*s)
        return v-np.r_[vac,cap]

    U=np.column_stack([residual(v,np.zeros(3)) for v in ID3])
    I=np.column_stack([residual(np.zeros(3),i) for i in ID3])
    return np.linalg.solve(U,I)


def external_grid(p,s,scr,X_R):
    zb=p['grid_line_line_rms_V']**2/p['power_base_VA']
    w=2*np.pi*p['grid_Hz']
    x=zb/scr/np.hypot(1,1/X_R)
    return ID2*(x/X_R+s*x/w)+J*x


def interconnect(zr,zi):
    rec=np.eye(5)[[0,1,2]]
    inv=np.eye(5)[[3,4,2]]
    inv[2]*=-1
    return rec.T@zr@rec+inv.T@zi@inv


def explicit_interconnect(zr,zi):
    Z=np.zeros((5,5),complex)
    Z[:3,:3]=zr
    Z[2,2]+=zi[2,2]
    Z[2,3:]=-zi[2,:2]
    Z[3:,2]=-zi[:2,2]
    Z[3:,3:]=zi[:2,:2]
    return Z


def termination(z,a):
    return z[2,2]-z[2,:2]@np.linalg.solve(a+z[:2,:2],z[:2,2])
