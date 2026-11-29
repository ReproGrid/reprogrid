import numpy as np

def switching_intervals(voltages, pulse_width, delay, leakage, f):
    """Exact piecewise-linear state of transformer windings on one cycle."""
    voltages = np.asarray(voltages)
    leakage = np.asarray(leakage)
    gates = np.column_stack([delay,np.asarray(delay)+pulse_width])
    edges = np.unique(np.r_[0.,.5,1.,np.remainder(np.r_[gates.flat,(gates+.5).flat],1)])
    center = (edges[:-1]+edges[1:])/2
    legs = (np.remainder(center[:,None,None]-gates,1)<.5).astype(int)
    volts = voltages*(legs[:,:,0]-legs[:,:,1])
    stiff = np.flatnonzero(leakage==0)
    dynamic = leakage!=0
    inv = np.divide(1,leakage,where=dynamic,out=np.zeros_like(leakage))
    star = volts[:,stiff[0]] if stiff.size else volts@inv/sum(inv)
    dt = np.diff(edges)/f
    change = (volts-star[:,None])*inv*dt[:,None]
    initial = -0.5*change[center<.5].sum(axis=0)
    currents = np.r_[initial[None,:],initial+np.cumsum(change,axis=0)]
    if stiff.size:
        currents[:,stiff[0]] = -currents[:,dynamic].sum(axis=1)
    return edges/f, volts, currents, star

def qab_phases(p):
    v = np.array(p["V_V"])
    w = np.array(p["powers_W"])
    return np.r_[0.,np.sign(w)*np.pi/2*(1-np.sqrt(1-8*p["fs_Hz"]*p["L_base_H"]*abs(w)/(v[0]*v[1:])))]

def qab_power(p,pu,increment):
    v = np.array(p["V_V"])
    angles = qab_phases(p)
    angles[1] += increment
    L = p["L_base_H"]*np.array([pu,1,1,1])
    matrix = np.zeros((len(v),len(v)))
    for i in range(len(v)):
        for j in range(i+1,len(v)):
            other = np.delete(L,[i,j])
            if 0. in other:
                continue
            effective = L[i]+L[j]+L[i]*L[j]*sum(1/other)
            angle = angles[i]-angles[j]
            matrix[i,j] = v[i]*v[j]*angle*(1-abs(angle)/np.pi)/(2*np.pi*p["fs_Hz"]*effective)
            matrix[j,i] = -matrix[i,j]
    return matrix.sum(axis=1), angles, L

def qab_study(q):
    p = q["frozen_inputs"]
    f = p["fs_Hz"]
    traces, sweep = {}, {}
    probe = p["phase2_probe_rad"]
    for pu in p["master_leakage_pu"]:
        base,_,_ = qab_power(p,pu,0.)
        stepped,_,_ = qab_power(p,pu,probe)
        sweep[f"L1_{pu:g}"] = {"base_W":base,"perturbed_W":stepped,
                                "slave_cross_coupling_W_per_rad":(stepped-base)[2:]/probe}
        for amount,suffix in ((0.,"base"),(probe,"probe")):
            ref,a,L = qab_power(p,pu,amount)
            t,v,cur,star = switching_intervals(p["V_V"],.5,-a/(2*np.pi),L,f)
            traces[f"L1_{pu:g}_{suffix}"] = np.column_stack([t[:-1],v,cur[:-1],star])
            exact_power = (v*(cur[1:]+cur[:-1])/2).T@np.diff(t)*f
            if np.max(abs(exact_power-ref))>1e-9:
                raise ValueError("Star and delta power models disagree")
    values = {"base_leakage_uH":1e6*p["V_V"][0]**2/(8*f*2000),
              "zero_slave_coupling":max(abs(sweep["L1_0"]["slave_cross_coupling_W_per_rad"]))}
    return values,{"QAB_phases_rad":qab_phases(p)},sweep,{},traces
