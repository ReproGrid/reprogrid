"""Analytical linear dq port of the published current controller."""
import numpy as np

I=np.eye(2)
J=np.array([[0,-1],[1,0]])


def components(s,p,point, f0, resistance, phase_bandwidth, emulation, cross_style):
    x=p["xl"]
    po,qo=point
    v=np.array([0.,1.])
    i=np.array([-qo,po])
    u=v+resistance*i-x*J@i
    phase = np.array([1.,0.],dtype=complex)
    if phase_bandwidth:
        phase *= (2*np.pi*phase_bandwidth)/(s+2*np.pi*phase_bandwidth)
    d_vloc = I+np.outer(J@v,phase)
    d_iloc = np.outer(J@i,phase)
    dp=p["freq_gain"]*s/(1+s*p["derivative_tau"])**2
    lead,zero,pole=p["Q_lead"]
    dq=(p["Q_proportional"]+lead*(1+s*zero)/(1+s*pole))/(1+s*p["derivative_tau"])
    di_ref = np.array([[0,dq+qo],[-dp, -po]],dtype=complex)
    di_ref[1,0] *= phase[0]
    sh,rs = np.array([p["shunt_G_num"],p["series_R_num"]])*s/(1+s*p["derivative_tau"])*emulation
    kp,ki=p["current_PI"]
    current_PI=kp+ki/s
    transformer=(resistance+s*x/(2*np.pi*f0))*I-x*J
    if cross_style=="pi":
        cross_PI=I-x*J
        cross_i=-rs*I
    else:
        cross_PI=I
        cross_i=-rs*I-x*J
    return (transformer,phase,d_vloc,d_iloc,di_ref,sh,current_PI,cross_PI,cross_i,u)


def ports(s,p,point,f0,resistance,phase_bandwidth,emulation,cross_style):
    Z,phase,Fv,Fi,D,G,C,L,X,u=components(s,p,point,f0,resistance,phase_bandwidth,emulation,cross_style)
    ctrl_i=X-L*C
    ctrl_v=Fv+L*C@(D-Fi-G*Fv)+X@Fi-np.outer(J@u,phase)
    y_inj=np.linalg.solve(Z-ctrl_i,ctrl_v-I)
    return -y_inj


def verify_block_solver(s,p,point,f0,resistance,phase_bandwidth,emulation,cross_style):
    Z,phase,Fv,Fi,D,G,C,L,X,u=components(s,p,point,f0,resistance,phase_bandwidth,emulation,cross_style)
    # Keep 2-vector current, PI output, and terminal bridge-voltage signal separate.
    M=np.block([[Z,np.zeros_like(I),-I],
                [C*I,I,np.zeros_like(I)],
                [-X,-L,I]])
    rhs=np.r_[-I, C*(D-Fi-G*Fv), Fv+X@Fi-np.outer(J@u,phase)]
    return -np.linalg.solve(M,rhs)[:2]


def map_polar(Y,point):
    i_d,i_q=-point[1],point[0]
    E=np.array([[0,1],[-1,0]])
    C=np.array([[i_d,i_q],[i_q,-i_d]])
    return E@Y-C


def min_hermitian(Y):
    return np.linalg.eigvalsh(Y+Y.conjugate().T)[0]


def model_three_inverse(Jp,s,p):
    out=Jp-np.diag([0,p["qv_export"]])
    return (s/(1+s*p["derivative_tau"]))*np.linalg.inv(out)


def induction_load(s,p):
    kpf,kpv,kqf,kqv=p["load_example"]
    K=np.array([[kpf,kpv],[kqf,kqv]])
    return np.diag([1,s/(1+s*p["derivative_tau"])])@np.linalg.inv(K)
