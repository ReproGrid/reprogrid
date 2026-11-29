import numpy as np

from studies_bridges import linear_event_trace

def utw_arm_events(p,c):
    n=p["n"]; w=p["fs"]
    phi=c["phi_pi"]/2
    edges=[0,.5,1.]
    for nn,r,phase in zip(n,c["r"],(0.,phi)):
        v=1-2*(np.arange(nn)+.5)/nn
        edges.extend((phase+.5*r*v)%1)
        edges.extend((phase+.5-.5*r*v)%1)
    cuts=np.unique(np.round(edges,14))
    mid=(cuts[:-1]+cuts[1:])/2
    states=[]
    for x in mid:
        v=np.array([1-4*abs(((x-a+.25)%1)-.5) for a in (0.,phi)])
        pwm=np.clip(v/(2*np.asarray(c["r"])),-1,1)
        u0,u1=np.rint(np.asarray(n)*(1-pwm)/2).astype(int)
        a0,a1=n[0]-u0,n[1]-u1
        states.append([u0,a0,a0,u0,u1,a1,a1,u1])
    return cuts,np.array(states)

def utw_time(p,c,cell_skew=0.,arm_r=None):
    cuts,count=utw_arm_events(p,c)
    V=np.asarray(p["V"]); n=p["n"]; ratio=p["ratio_secondary_to_primary"]
    Vcell=V/n
    n_arms=np.repeat(n,4)
    per_arm=np.repeat(Vcell,4)
    Ncaps=sum(n_arms)
    bounds=np.r_[0,np.cumsum(n_arms)]
    Vnom=np.concatenate([np.linspace(v*(1-cell_skew),v*(1+cell_skew),n0)
                         for v,n0 in zip(per_arm,n_arms)])
    vec=np.array([-1.,1.,1.,-1.,1/ratio,-1/ratio,-1/ratio,1/ratio])/2
    half_delta=np.sum((np.minimum(cuts[1:],.5)-np.minimum(cuts[:-1],.5))*((count*per_arm)@vec)/p["Lac_eq"]/p["fs"])
    i_initial=-half_delta/2
    lpr,ls=p["Larm"]
    r=p["Rarm_assumed"] if arm_r is None else arm_r
    state0=np.r_[i_initial,p["Pnom"]/(2*V[0]),p["Pnom"]/(2*V[0]),-p["Pnom"]/(2*V[1]),-p["Pnom"]/(2*V[1]),Vnom]
    i_directions=np.array([.5,-.5,-.5,.5,-.5/ratio,.5/ratio,.5/ratio,-.5/ratio])
    voltage_maps=[]; matrices=[]
    for levels in count:
        a=np.zeros((8,Ncaps))
        for k,on in enumerate(levels):
            a[k,bounds[k]:bounds[k]+on]=1.
        M=np.zeros((6+Ncaps,6+Ncaps))
        M[0,0]=-r*(1+1/ratio**2)/p["Lac_eq"]
        M[0,5:-1]=(vec@a)/p["Lac_eq"]
        for leg in range(4):
            lo=2*leg; hi=lo+2
            larm=lpr if leg<2 else ls
            M[leg+1,leg+1]=-r/larm
            M[leg+1,5:-1]=-a[lo:hi].sum(axis=0)/(2*larm)
            M[leg+1,-1]=V[leg//2]/(2*larm)
        for arm in range(8):
            M[5:-1,0]+=a[arm]*i_directions[arm]/p["C"]
            M[5:-1,arm//2+1]+=a[arm]/p["C"]
        matrices.append(M);voltage_maps.append(a)
    arminitial=state0[1:5].repeat(2)+i_directions*i_initial
    def output(x,k):
        arm=voltage_maps[k]@x[5:]
        i=x[0]
        vs=(-arm[4]+arm[5]+arm[6]-arm[7])/2
        return [i,arm[0],arm[4],x[1]+.5*i,x[3]-.5*i/ratio,vs*i/ratio]
    trace=linear_event_trace(cuts,matrices,state0,p["fs"],output,120)
    power=p["fs"]*np.trapezoid(trace[:,6],trace[:,0])
    return {"boundaries_pu":cuts,"states":count,"capinit":Vnom,"i_arm_initial":arminitial,
            "i_link0":i_initial,"mean_secondary_ac_W":power,
            "i_rms_A":[np.sqrt(p["fs"]*np.trapezoid(trace[:,j]**2,trace[:,0])) for j in (4,5)]},trace

def utw_study(q):
    p=q["frozen_inputs"]; claims={}; facts={}; sens={}; traces={}
    for c in p["cases"]:
        name=c["id"]; facts[name],traces[name]=utw_time(p,c)
        claims[name+"__arm_levels"]=[len(np.unique(facts[name]["states"][:,j])) for j in (0,4)]
        sens[name]=[{"initial_CAP_skew":z,"mean_W":utw_time(p,c,z)[0]["mean_secondary_ac_W"]}
                    for z in (0,.05,.10)]
    claims["fig21__power"]=facts["fig21"]["mean_secondary_ac_W"]
    return claims,facts,sens,{},traces
