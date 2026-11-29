import numpy as np

def boost_harmonic_equilibrium(p,order):
    k=np.arange(-order,order+1)
    L,C,R,V=(p["L_H"],p["C_F"][0],p["R_ohm"][0],p["Vg_V"])
    difference=k[:,None]-k
    duty=np.sinc(difference*p["D"])*p["D"]
    off=np.eye(len(k))-duty
    diag=np.diag(2j*np.pi*p["f_carrier_Hz"]*k)
    matrix=np.block([[diag,off/L],[-off/C,diag+np.eye(len(k))/(R*C)]])
    stimulus=np.zeros(2*len(k),dtype=complex)
    stimulus[order]=V/L
    return np.linalg.solve(matrix,stimulus).reshape(2,len(k))

def boost_average_trial(p,idx,probe=False):
    V,L,C,R=p["Vg_V"],p["L_H"],p["C_F"][idx],p["R_ohm"][idx]
    fs,d,dt=p["f_carrier_Hz"],p["D"],p["dt_s"]
    v=V/(1-d) if idx==0 else .5*V*(1+np.sqrt(1+2*d*d*R/(L*fs)))
    i=v/(R*(1-d)) if idx==0 else 0.
    t=np.arange(round(p["duration_s"]/dt))*dt
    duty=d+(p["probe_duty"]*np.cos(2*np.pi*p["probe_Hz"][idx]*t) if probe else np.zeros(len(t)))
    carrier=2*abs(np.remainder((t+dt/2)*fs+.5,1.)-.5)
    ctl=duty>carrier
    x=np.empty((len(t),4))
    for n,on in enumerate(ctl):
        off=not on
        if idx==1 and off and i<=0 and V<v:
            i=0.
            v*=np.exp(-dt/(R*C))
        else:
            vi=v+.5*dt*(off*i-v/R)/C
            i_new=i+dt*(V-off*vi)/L
            i_new=max(0.,i_new) if idx==1 else i_new
            v+=dt*(off*(i+i_new)/2-vi/R)/C
            i=i_new
        x[n]=[t[n],i,v,duty[n]]
    return x

def boost_generalized_study(q):
    p=q["frozen_inputs"]
    traces={}
    case_values=[]
    gaps=[]
    k=p["sideband_order"]
    fourier=boost_harmonic_equilibrium(p,k)
    for n,m in enumerate(("CCM","DCM")):
        b=boost_average_trial(p,n)
        traces[m]=b
        traces[m+"_probe"]=boost_average_trial(p,n,True)
        late=b[b[:,0]>=p["duration_s"]-10/p["f_carrier_Hz"]]
        gaps.append(int(np.min(abs(late[:,1]))<.001))
        case_values.append(np.mean(late[:,2]))
    return {"mean_steady_DC_voltage":case_values,"has_nonconduction_interval":gaps,
            "DC_CCM_harmonic_balance":(float(fourier[1,k].real),float(case_values[0]))}, {
                "harmonic_orders":list(range(-k,k+1)),"voltage_phase_coefficients":np.c_[fourier[1].real,fourier[1].imag]
            }, {str(w):float(boost_harmonic_equilibrium(p,w)[1,w].real) for w in (0,1,3,9,21,49)}, {}, traces
