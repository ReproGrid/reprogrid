import numpy as np

def motor_point(p,c,M=None):
    self_l=p["L"+c["axis"]]
    mutual=self_l-p["Lleak"] if M is None else M
    L=np.array([[self_l,mutual],[mutual,self_l]])
    Rs=p["Rs"]
    v=p["Vdc"]/2*np.array([1,c["mode"]=="both"])
    T=1/(2*p["f_vector"])
    a=-Rs*np.linalg.inv(L)
    eig,U=np.linalg.eigh(a)
    t=np.linspace(0,T,201)
    input_vec=U.T@v/Rs
    current=(1-np.exp(t[:,None]*eig))*input_vec
    current=current@U.T
    target=T*np.linalg.solve(L,v)
    return {"source_euler_A":target,"exact_A":current[-1],"M_H":mutual},np.column_stack([t,current])

def motor_study(q):
    p=q["frozen_inputs"]; claims={}; facts={}; sens={}; traces={}
    for c in p["cases"]:
        name=c["id"]; facts[name],traces[name]=motor_point(p,c)
        claims[name]=(facts[name]["source_euler_A"],facts[name]["exact_A"])
        M=facts[name]["M_H"]
        sens[name]=[{"M_scale":s,"end_A":motor_point(p,c,M*s)[0]["exact_A"]} for s in (.8,1.,1.2)]
    claims["time_us"]=[1e6/p["f_vector"],.5e6/p["f_vector"]]
    return claims,facts,sens,{},traces
