"""Hybrid switch equations for the reported CHB-DAB ports and their EMT coupling."""
from functools import lru_cache

import numpy as np


def ports(table, ron, mode):
    n = table["ratio"]
    lp = table["leakage_sec_h"]*n*n
    ci = table["cin_f"]
    h, a, b = (2*((mode >> bit)&1)-1 for bit in (2,1,0))
    resist = 2*ron
    a_mat = np.array([[-resist*(1+n*n)/lp,a/lp],[-a/ci,0]])
    b_mat = np.array([[0,-n*b/lp],[h/ci,0]])
    y_x = np.array([[0,h],[-n*b,0],[-resist,a],[resist*n,0]])
    y_u = np.array([[resist,0],[0,0],[0,0],[0,b]])
    return a_mat,b_mat,y_x,y_u


def transition(previous, current, step):
    ap,bp,_,_ = previous
    an,bn,c,d = current
    h = step/2
    xmap = np.linalg.solve(np.eye(2)-h*an, np.hstack((np.eye(2)+h*ap,h*bp,h*bn)))
    ymap = c@xmap
    ymap[:,4:] += d
    return np.vstack((xmap,ymap))


def learn(previous,current,step,generator):
    """Run one physical EMTP step per randomized training input as in (4), (7)."""
    inp = generator.normal(size=(36,6))*[50,4000,350,400,350,400]
    ap,bp,_,_ = previous
    an,bn,c,d = current
    h = step/2
    middle = inp[:,:2]+h*(inp[:,:2]@ap.T+inp[:,2:4]@bp.T+inp[:,4:]@bn.T)
    nxt = np.linalg.solve(np.eye(2)-h*an,middle.T).T
    y = nxt@c.T+inp[:,4:]@d.T
    return np.linalg.lstsq(inp,np.c_[nxt,y],rcond=None)[0].T


def gate_matrix(table,cases,time,phase):
    shift = np.arange(table["modules"])/table["modules"]
    car = 4*np.abs(np.mod(time[:,None]*table["fchb_hz"]+shift,1)-.5)-1
    ref = cases["modulation_index"]*np.sin(2*np.pi*table["fac_hz"]*time)
    sign_chb = ref[:,None]>car
    dab = time[:,None]*table["fdab_hz"]+shift
    return 4*sign_chb+2*(np.mod(dab,1)<.5)+(np.mod(dab-phase,1)<.5)


def simulation(table, author, cases, dt, phase, amplitude, method):
    n = table["modules"]
    sign = np.diag([-1/table["lac_h"],-1/table["cout_f"]])
    f = np.diag([-author["ac_series_r_ohm"]/table["lac_h"],-1/(table["cout_f"]*table["load_ohm"])])
    t = dt*np.arange(round(cases["duration_s"]/dt)+1)
    source = amplitude*np.sin(2*np.pi*table["fac_hz"]*t)/table["lac_h"]
    gates = gate_matrix(table,cases,t,phase)
    modes = [ports(table,author["switch_r_ohm"],key) for key in range(8)]
    x = np.tile([0.,cases["capacitor_init_v"]],n)
    u = np.array([0.,cases["dc_init_v"]])
    z = np.r_[x,u]
    history = [z.copy()]
    h = dt/2
    eye = np.eye(len(z))

    @lru_cache(maxsize=64)
    def block(old,new):
        return transition(modes[old],modes[new],dt)

    @lru_cache(maxsize=512)
    def global_stage(pattern):
        a_all = np.zeros_like(eye)
        a_all[-2:,-2:] = f
        for i,k in enumerate(pattern):
            p = slice(2*i,2*i+2)
            a,b,c,d = modes[k]
            a_all[p,p], a_all[p,-2:] = a,b
            a_all[-2:,p] += sign@c[:2]
            a_all[-2:,-2:] += sign@d[:2]
        return np.linalg.inv(eye-h*a_all),eye+h*a_all

    if method != "global":
        y = sum((modes[k][2]@row+modes[k][3]@u)[:2] for k,row in zip(gates[0],x.reshape(-1,2)))

    for step in range(1,len(t)):
        excitation = np.array([source[step-1]+source[step],0.])
        if method == "global":
            lhs = global_stage(tuple(gates[step]))[0]
            rhs = global_stage(tuple(gates[step-1]))[1]@z
            rhs[-2:] += h*excitation
            z = lhs@rhs
        else:
            matrices = np.asarray([block(a,b) for a,b in zip(gates[step-1],gates[step])])
            prior = np.c_[x.reshape(n,2),np.broadcast_to(u,(n,2))]
            past = np.einsum("nij,nj->ni",matrices[:,:,:4],prior)
            next_u_blocks = matrices[:,:,4:]
            past_y = np.sum(past[:,2:4],axis=0)
            coeff_y = np.sum(next_u_blocks[:,2:4],axis=0)
            rhs = (np.eye(2)+h*f)@u+h*(sign@(y+past_y)+excitation)
            lhs = np.eye(2)-h*f
            if method == "lag":
                new_u = np.linalg.solve(lhs,rhs+h*sign@coeff_y@u)
                local = past+next_u_blocks@u
            else:
                new_u = np.linalg.solve(lhs-h*sign@coeff_y,rhs)
                local = past+next_u_blocks@new_u
            y = np.sum(local[:,2:4],axis=0)
            x,u = local[:,:2].reshape(-1),new_u
            z = np.r_[x,u]
        history.append(z.copy())
    return np.c_[t,np.asarray(history)]
