"""Continuous dq averaged single-inverter plant and independent port equations."""
import numpy as np

J=np.array([[0.,-1.],[1.,0.]])
I=np.eye(2)


def rotation(theta):
    return np.cos(theta)*I+np.sin(theta)*J


def operating_point(p):
    v=np.array([p['V_pcc_peak'],0.])
    i=np.array([2*p['Vdc_V']*p['I_dc_A']/(3*v[0]),0.])
    w0=2*np.pi*p['f_Hz']
    E=v+w0*p['L_H']*(J@i)
    m=E/(p['Kpwm']*p['Vdc_V'])
    return v,i,E,m,w0


def angle_from_q(p,s,kind):
    if kind=='PI':
        g=(p['pi_pll_kp']+p['pi_pll_ki']/s)/s
    else:
        kp,wo,b0=(p[k] for k in ('k_p','wo','b_0'))
        g=((2*kp-wo)*wo*s+kp*wo**2)/(b0*s**2*(s+2*wo-kp))
    return g/(1+p['V_pcc_peak']*g)


def model(p,kind):
    v0,i0,E0,m0,w=operating_point(p)
    x0=np.r_[i0,p['Vdc_V'],i0[0]/p['Ki_v'],(m0-p['Kd']*(J@i0))/p['Ki_c'],0.,0.]
    if kind=='LADRC':
        x0=np.r_[x0,0.]

    def rhs(x,v):
        current=x[:2]; dc=x[2]; xi_v=x[3]; xi_c=x[4:6]; angle=x[6]
        into_pll=rotation(-angle)
        i_pll=into_pll@current
        y=(into_pll@v)[1]
        e_v=dc-p['Vdc_V']
        iref=np.array([p['Kp_v']*e_v+p['Ki_v']*xi_v,p['i_q_ref_A']])
        e_i=iref-i_pll
        modulation=p['Kp_c']*e_i+p['Ki_c']*xi_c+p['Kd']*(J@i_pll)
        e=p['Kpwm']*dc*(rotation(angle)@modulation)
        plant=np.r_[(e-v)/p['L_H']-w*(J@current),
                    (p['I_dc_A']-1.5*(e@current)/dc)/p['Cdc_F'],e_v,e_i]
        if kind=='PI':
            return np.r_[plant,p['pi_pll_kp']*y+p['pi_pll_ki']*x[7],y]
        h1,h2=x[7:]
        control=(p['k_p']*h1-h2)/p['b_0']
        return np.r_[plant,control,h2+p['b_0']*control+2*p['wo']*(y-h1),p['wo']**2*(y-h1)]
    return x0,v0,rhs


def coefficients(p,s,kind):
    v0,i,e,m,w=operating_point(p)
    gc=p['Kp_c']+p['Ki_c']/s
    gv=p['Kp_v']+p['Ki_v']/s
    u=p['Vdc_V']*p['Kpwm']
    ei=u*(-gc*I+p['Kd']*J)
    ed=u*gc*gv*np.array([1,0])+p['Kpwm']*m
    et=J@e-ei@(J@i)
    z=p['L_H']*(s*I+w*J)
    matrix=np.block([[z-ei,-ed[:,None]],
        [(1.5*(e+i@ei))[None,:],np.array([[p['Cdc_F']*p['Vdc_V']*s-p['I_dc_A']+1.5*(i@ed)]])]])
    a=angle_from_q(p,s,kind)*np.array([0,1])
    src=np.r_[-I+np.outer(et,a),(-1.5*(i@et)*a)[None,:]]
    return -np.linalg.solve(matrix,src)[:2]


def finite_derivative(f,x,step=1e-5):
    h=step*np.maximum(abs(x),1.)
    return np.column_stack([(f(x+e*delta)-f(x-e*delta))/(2*delta) for e,delta in zip(np.eye(len(x)),h)])


def admittance_matrices(p,kind):
    x0,v0,f=model(p,kind)
    A=finite_derivative(lambda x:f(x,v0),x0)
    B=finite_derivative(lambda v:f(x0,v),v0)
    return A,B


def grid_components(p,SCR,r_over_x):
    v,i,_,_,w=operating_point(p)
    Z=1.5*(v@v)/(p['I_dc_A']*p['Vdc_V']*SCR)
    x=Z/np.sqrt(1+r_over_x**2)
    return x*r_over_x,x/w


def joined(p,kind,SCR,rx):
    x0,v,f=model(p,kind)
    w=2*np.pi*p['f_Hz']
    rg,lg=grid_components(p,SCR,rx)
    rf,cf=p['R_damping_ohm'],p['C_F']
    vc=np.linalg.solve(I+rf*cf*w*J,v)
    ig=x0[:2]-cf*w*(J@vc)
    vg=v-(rg*I+lg*w*J)@ig
    def system(x):
        ic=x[:2]-x[-2:]
        cap=x[-4:-2]
        bus=cap+rf*ic
        return np.r_[f(x[:-4],bus),ic/cf-w*(J@cap),(bus-vg-rg*x[-2:])/lg-w*(J@x[-2:])]
    initial=np.r_[x0,vc,ig]
    return finite_derivative(system,initial),np.linalg.norm(system(initial),np.inf)


def determinant(p,kind,s,SCR,rx):
    w=2*np.pi*p['f_Hz']
    rg,lg=grid_components(p,SCR,rx)
    mat=s*I+w*J
    Yc=np.linalg.solve(I+p['R_damping_ohm']*p['C_F']*mat,p['C_F']*mat)
    return np.linalg.det(I+(rg*I+lg*mat)@(coefficients(p,s,kind)+Yc))
