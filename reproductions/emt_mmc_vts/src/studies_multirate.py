import numpy as np

from model_library.mmc_modulation import am_weights, hb_nodal_stamp

def vts_nodal_checks(p):
    C=p["C_table_example_F"]
    src=[]
    numeric=[]
    for dt in (p["h_min_s"],p["h_max_s"]):
        for R1,R2 in ((p["Ron_ohm"],p["Roff_ohm_assumed"]),(p["Roff_ohm_assumed"],p["Ron_ohm"])):
            v0=p["cell_V0_V_assumed"]
            i=p["local_i0_A_assumed"]
            a,b=hb_nodal_stamp(v0,i,C,dt,R1,R2)
            u=np.linalg.solve(a,b)
            numeric.append(u)
            Rcap=dt/(2*C)
            # Solve the series branch current before eliminating the midpoint.
            upper_current=(i*R2-v0)/(R1+R2+Rcap)
            src.append([v0+upper_current*Rcap,R2*(i-upper_current)])
    return src,numeric

def exact_rl_sine(t,L,R,f):
    w=2*np.pi*f
    return (np.exp(1j*w*t)/(R+1j*w*L)).real

def vts_study(q):
    p=q["frozen_inputs"]
    a,b=vts_nodal_checks(p)
    T=p["h_min_s"]
    weights=24*am_weights(np.array([T,0,-T,-2*T]),T)/T
    f=100000.
    L,R=p["L_arm_local_H"],p["R_arm_local_ohm_assumed"]
    def rhs(t,y): return (np.cos(2*np.pi*f*t)-R*y)/L
    def trapezoid(t,y,h):
        return (y+h/2*(rhs(t,y)+np.cos(2*np.pi*f*(t+h))/L))/(1+h*R/(2*L))
    steps=np.geomspace(*p["lte_fit_h_s"],24)
    measures=[]
    t_probe=2.3e-6
    for h in steps:
        times=t_probe+np.array([0.,-h,-2*h])
        vals=exact_rl_sine(times,L,R,f)
        trap=trapezoid(t_probe,vals[0],h)
        am=vals[0]+np.dot(am_weights([h,0.,-h,-2*h],h),np.r_[rhs(t_probe+h,trap),rhs(times,vals)])
        measures.append([h,abs(trap-am)])
    measures=np.asarray(measures)
    order=float(np.polyfit(np.log(measures[:,0]),np.log(measures[:,1]),1)[0])
    sensitivity={}
    traces={"smooth_local_error":measures}
    for budget in (1e-11,1e-10,1e-9):
        y=exact_rl_sine(0.,L,R,f)
        t=0.
        h=T
        times=[-2*T,-T,0.]
        vals=list(exact_rl_sine(np.asarray(times),L,R,f))
        trace=[]
        rejected=0
        while t<p["fts_planning_s"]-1e-15:
            h=min(h,p["fts_planning_s"]-t)
            ynew=trapezoid(t,y,h)
            nodes=np.r_[h,np.asarray(times[-3:])[::-1]-t]
            deriva=np.r_[rhs(t+h,ynew),rhs(np.asarray(times[-3:])[::-1],np.asarray(vals[-3:])[::-1])]
            ya=y+np.dot(am_weights(nodes,h),deriva)
            e=abs(ya-ynew)
            if e>budget and h>p["h_min_s"]*1.01:
                h=max(p["h_min_s"],h/2)
                rejected+=1
                continue
            t+=h
            y=ynew
            times.append(t)
            vals.append(y)
            trace.append([t,y,h,e,exact_rl_sine(t,L,R,f)])
            if e<budget/10:
                h=min(2*h,p["h_max_s"])
        z=np.asarray(trace)
        label=f"absolute_target_{budget:g}_A"
        sensitivity[label]={"steps":len(z),"rejected_steps":rejected,"max_current_error_A":float(max(abs(z[:,1]-z[:,4]))),
                            "min_h_ns":float(min(z[:,2])*1e9),"max_h_ns":float(max(z[:,2])*1e9)}
        if budget==1e-10:
            traces["adaptive"]=z
    return {"eq9_nodal_volts":(a,b),"eq6_AM_weights":weights,"lcl_vts_lte_order":order},{},sensitivity,{},traces
