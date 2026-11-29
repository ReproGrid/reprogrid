"""Original VSG electromagnetic model and virtual-PCC feedback."""
import numpy as np

J=np.array([[0,-1],[1,0]])


def plant(t,rg,lv,d,fh):
    v=t["grid_v_ll_rms"]*np.sqrt(2/3)
    e=v*np.array([np.cos(d),np.sin(d)])
    l=t["lf_h"]+t["lg_h"]+lv
    r=t["rf_ohm"]+rg
    w=t["omega_rad_s"]
    z=r*np.eye(2)+w*l*J
    y=np.linalg.solve(z,e-[v,0])
    de=np.column_stack([J@e,e/v])
    # Derivatives of the original 3/2 (e_d i_d + e_q i_q) and Q.
    fx=1.5*np.stack([e,J@e])
    fu=1.5*np.stack([y@de,-y@J@de])
    # Q = e_q * i_d - e_d * i_q, corresponding to -J e.
    fx[1]*=-1
    lc=2*np.pi*fh
    af=np.block([[-z/l,np.zeros((2,2))],[lc*fx,-lc*np.eye(2)]])
    bf=np.r_[de/l,lc*fu]
    cf=np.c_[np.zeros((2,2)),np.eye(2)]
    return af,bf,cf


def physical_power(t,rg,lv,delta,e):
    vg=t["grid_v_ll_rms"]*np.sqrt(2/3)
    ee=e*np.exp(1j*delta)
    sz=t["rf_ohm"]+rg+1j*t["omega_rad_s"]*(t["lf_h"]+t["lg_h"]+lv)
    return 1.5*ee*((ee-vg)/sz).conjugate()


def response(p,s):
    a,b,c=p
    return c@np.linalg.solve(s*np.eye(len(a))-a,b)


def inner(p):
    a,b,c=p
    return c@np.linalg.solve(-a,b)


def poles(t,p,dp):
    a,b,c=p
    nn=len(a)
    # States Delta, omega, E, two current states and two filter states.
    j=t["jp"]*t["omega_rad_s"]
    a0=np.array([[0,1,0],[0,-dp/j,0],[0,0,0]])
    sel=np.array([[1,0,0],[0,0,1]])
    coupl=np.vstack([np.zeros(nn),-c[0]/j,-c[1]/t["jq"]])
    return np.linalg.eigvals(np.block([[a0,coupl],[b@sel,a]]))


def coupling(t,mat,s,dp):
    g1=1/(t["jp"]*t["omega_rad_s"]*s*s+dp*s)
    g2=1/(t["jq"]*s)
    return g1*g2*mat[0,1]*mat[1,0]/((1+g1*mat[0,0])*(1+g2*mat[1,1]))


def h_effect(t,mat,s):
    return mat[0,0]-mat[0,1]*mat[1,0]/(t["jq"]*s+mat[1,1])
