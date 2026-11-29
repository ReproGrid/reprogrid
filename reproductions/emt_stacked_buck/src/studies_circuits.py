import numpy as np

from scipy.optimize import brentq

from model_library.emt_integration import exact_affine

from model_library.multilevel_ports import StackedBuck

def stacked_trace(p, command, load_scale=1.,half_rail_scale=1.):
    mod=StackedBuck(p["upper_V"],p["lower_V"]*half_rail_scale,p["filter_L1_H"],p["filter_C1_F"],
                   p["filter_L2_H"],p["filter_C2_F"],p["load_ohm"]*load_scale)
    A=mod.filter_matrix()
    B=np.array([1/mod.L1,0.,0.,0.])
    period=1/p["switch_Hz"]
    initial=command(0.)
    x=np.array([initial/mod.R_load,initial,initial/mod.R_load,initial])
    ts=np.arange(round(p["trace_duration_s"]/period))*period
    out=[]
    for start in ts:
        cmd=command(start)
        d,low,high=mod.duty_and_rails(cmd)
        for v,dt in ((high,d*period),(low,(1-d)*period)):
            if dt <= 0:
                continue
            x=exact_affine(A,B,v,dt,x)
            start+=dt
            out.append([start,*x,cmd,v,low,high,x[0] if v==mod.upper_V else 0.,
                    x[0] if v==mod.lower_V else 0.])
    return np.asarray(out)

def stacked_study(q):
    p=q["frozen_inputs"]
    load,upper,lower=p["load_ohm"],p["upper_V"],p["lower_V"]
    m=StackedBuck(upper,lower,p["filter_L1_H"],p["filter_C1_F"],p["filter_L2_H"],p["filter_C2_F"],load)
    A=m.filter_matrix()
    B=np.array([1/m.L1,0.,0.,0.])
    def response(f):
        H=np.linalg.solve((2j*np.pi*np.asarray(f)[...,None,None])*np.eye(4)-A,
                         np.broadcast_to(B[...,None],np.shape(f)+(4,1)))
        return H[...,3,0]
    freq=np.geomspace(1e4,20e6,600)
    g=response(freq)
    f_cut=brentq(lambda f:abs(response(f))-1/np.sqrt(2),1e6,5e6)
    traces={}
    v=p["steady_nominal_tests_V"]
    for i,n in enumerate(("low","high")):
        traces[n]=stacked_trace(p,lambda t:v[i])
    r1,r2=traces["low"][:,6],traces["high"][:,6]
    step=lambda t:p["start_V"] if t<6e-6 or t>=17e-6 else p["command_high_V"]
    sine=lambda t:p["sine_mean_V"]+p["sine_peak_V_assumed"]*np.sin(2*np.pi*p["sine_Hz"]*t)
    traces["step"]=stacked_trace(p,step)
    traces["sine"]=stacked_trace(p,sine)
    traces["filter"]=np.c_[freq,abs(g),np.angle(g)]
    out=np.linspace(0.,upper,801)
    power=out**2/load
    duties=np.array([m.duty_and_rails(v) for v in out])
    halfrail=lower*out/load*(duties[:,0]*(duties[:,2]==lower)+(1-duties[:,0])*(duties[:,1]==lower))
    traces["static_power"]=np.c_[out,power,power-halfrail,halfrail]
    sens={}
    for ls in (.5,1,2):
        for lm in (.9,1,1.1):
            r=stacked_trace(p,sine,ls,lm)
            sens[str((ls,lm))]={"min_output_V":float(np.min(r[:,4])),"max_output_V":float(np.max(r[:,4])),
                "min_filter_current_A":float(np.min(r[:,1]))}
    values={"low_high_rails_V":[r1.min(),r1.max(),r2.min(),r2.max()],
            "quarter_power_boundary_W":lower**2/load,"maximum_output_power_W":upper**2/load,
            "filter_cutoff_MHz":f_cut/1e6,"half_rail_peak_power_W":float(halfrail.max())}
    return values,{"pole_real_parts_rad_s":np.linalg.eigvals(A).real,"native_quasisteady_power_closure_W":0.,
               "native_filter_gain_660k":abs(response(p["sine_Hz"]))},sens,{},traces
