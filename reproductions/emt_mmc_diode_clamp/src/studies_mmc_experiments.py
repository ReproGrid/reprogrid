import numpy as np

from scipy.integrate import cumulative_trapezoid, solve_ivp

def diode_switch_pair(p,c):
    fs=p["fc"]; D=p["duty_probe"]; L=p["Lclamp"]; C=p["C"]; Vd=p["diode_V"]; r=p["diode_R"]
    state=np.r_[c["V"],0.]
    rows=[[0.,*state,-state[0],1.]]
    for cycle in range(p["probe_cycles"]):
        for on,(lo,hi) in enumerate(((0.,D),(D,1.))):
            # Lower cell is inserted in the first dwell and bypassed in the second.
            start=(cycle+lo)/fs; stop=(cycle+hi)/fs
            def rhs(t,x):
                u,v,i=x
                drive=v-u-Vd if on else -u-Vd
                active=i>1e-11 or drive>0
                return [i/C,-i/C if on else 0.,(drive-r*i)/L if active else 0.]
            def zero(t,x):
                return x[2]+1e-10
            zero.direction=-1
            zero.terminal=True
            grid=np.linspace(start,stop,81)[1:]
            if state[2]>1e-11 or (on and state[1]-state[0]>Vd):
                sol=solve_ivp(rhs,(start,stop),state,rtol=2e-8,atol=2e-10,method="RK45",
                              max_step=(stop-start)/80,events=zero,dense_output=True)
                xf=sol.sol(np.minimum(grid,sol.t[-1])).T
            else:
                xf=np.tile(state,(len(grid),1))
            xf[:,2]=np.maximum(xf[:,2],0)
            xy=xf[:,1]-xf[:,0] if on else -xf[:,0]
            rows.extend(np.column_stack([grid,xf,xy,np.full(len(grid),1-on)]))
            state=xf[-1]
    return np.asarray(rows)

def diode_study(q):
    p=q["frozen_inputs"]; facts={}; traces={}; values={}; sens={}
    for c in p["cases"]:
        name=c["id"]
        wave=diode_switch_pair(p,c);traces[name]=wave
        values[name]=[int(wave[:,3].max()>.01),int(wave[:,3].min()>=-1e-5)]
        facts[name]={"Iclamp_peak_A":wave[:,3].max(),"I_min_A":wave[:,3].min(),
                     "initial_V":c["V"],"final_cell_V":wave[-1,1:3]}
        sens[name]=[{"Vfd":v,"Iclamp_peak_A":diode_switch_pair({**p,"diode_V":v},c)[:,3].max()}
                    for v in (.25,.35,.55)]
    offsets=p["delta"]*(.5-np.arange(p["n"])/(p["n"]-1))
    values["offset_sums"]=offsets.sum()
    facts["carrier_displacement"]=offsets
    ph=np.linspace(0,2*np.pi,40000,endpoint=False)
    mod=.5+.5*p["M"]*np.sin(ph)
    levels=np.round(p["n"]*mod)-p["n"]/2
    values["leg_level_count"]=int(len(np.unique(levels)))
    return values,facts,sens,{},traces
