import numpy as np

def anpc_study(q):
    p=q["frozen_inputs"]; traces={}; refs={}; sens={}
    ref_levels=np.array([.5,0,1,-.5,0,-1.])
    values={"terminal_states":ref_levels,"levels":5}
    # Resolve each ideal switched circuit as a connectivity/incidence problem.
    state_values=[]
    branches=[("N0","X"),("N0","Y"),("P","X"),("X","AC"),("Y","AC"),("Y","N")]
    for bits in p["states"]:
        names=["P","N","N0","X","Y","AC"]
        fixed=[("P","N0",.5),("N","N0",-.5),("X","Y",1.)]
        constraints=fixed+[(a,b,0.) for (a,b),f in zip(branches,bits) if f]
        row_list=[]; rhs=[]
        for a,b,v in constraints:
            row_list.append([int(k==a)-int(k==b) for k in names])
            rhs.append(v)
        row_list.append([int(k=="N0") for k in names])
        rhs.append(0.)
        state_values.append(np.linalg.lstsq(row_list,rhs,rcond=None)[0][-1])
    values["terminal_states"]=state_values
    for case in p["cases"]:
        n=round(p["fc"]/p["f0"]*200)
        t=(np.arange(n)+.5)/n/p["f0"]
        R=p["line_rms"]**2/p["P"]; omega=2*np.pi*p["f0"]
        desired=p["line_rms"]*np.sqrt(2)*np.sin(omega*t)
        u=abs(desired)/case["V"]*2
        u0=np.floor(u); mix=u-u0
        carrier=np.abs(2*(p["fc"]*t%1)-1)
        actual=np.sign(desired)*(u0+(mix>carrier))*case["V"]/2
        # L-C output filter with the printed RL load range.
        harmonics=1j*omega*np.arange(n//2+1)
        lam=1/(1+harmonics*p["Lf"]*(1/R+harmonics*p["Cfilter"]))
        result=np.fft.irfft(np.fft.rfft(actual)*lam,n=n)
        rms=np.sqrt(2)*abs(np.fft.rfft(result)[1])/n
        refs[case["id"]]={"ideal_line_rms":rms,"line_levels":np.unique(actual/case["V"]+0.)}
        traces[case["id"]]=np.column_stack([t,actual,result])[::4]
        sens[case["id"]]=[{"load_R":rr,"fundamental_rms":p["line_rms"]/
             abs(1+1j*omega*p["Lf"]*(1/rr+1j*omega*p["Cfilter"]))} for rr in (30.,R,60.)]
    values["line_rms"]=refs["fig13"]["ideal_line_rms"]
    return values,refs,sens,{},traces
