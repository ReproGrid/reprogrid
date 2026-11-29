import numpy as np

def ripple_bus(y,p,row):
    return np.full_like(y,p["Vdc_base_pu"])+sum(a*np.cos(h*y+phi) for h,a,phi in row["ripple"])

def pwm_double_fourier(p,row,orders):
    y=np.arange(8192)*2*np.pi/8192.
    v=ripple_bus(y,p,row)
    d=.5*(1+row["M"]*np.cos(y))
    c=np.zeros(len(orders),dtype=complex)
    for m in range(-5,6):
        z=v*d if m==0 else v*np.sin(np.pi*m*d)/(np.pi*m)
        n=np.asarray(orders)-m*p["carrier_ratio"]
        c+=np.mean(z*np.exp(1j*n[:,None]*y),axis=1)
    return np.abs(c)*np.where(np.asarray(orders)==0,1,2)

def pwm_ripple_study(q):
    p=q["frozen_inputs"]
    t=np.arange(round(1/(p["f_Hz"]*p["switch_step_s"])))*p["switch_step_s"]
    y=2*np.pi*p["f_Hz"]*t
    carrier=4*abs(np.remainder(t*p["f_Hz"]*p["carrier_ratio"]+.5,1.)-.5)-1.
    orders=p["orders"]
    result={}
    harmonic=[]
    expected=[]
    extra={}
    for row in p["configurations"]:
        v=ripple_bus(y,p,row)
        out=v*(row["M"]*np.cos(y)>carrier)
        cs=abs(np.fft.rfft(out)/len(out))
        cs[1:]*=2
        harmonic.append(cs[orders])
        c=pwm_double_fourier(p,row,orders)
        expected.append(c)
        name=row["id"]
        result[name]=np.c_[t,v,out]
        extra[name]={str(deg):pwm_double_fourier(p,{**row,"ripple":[[h,a,phi+np.deg2rad(deg)] for h,a,phi in row["ripple"]]},orders).tolist()
                     for deg in (-15,0,15)}
    flat,third,fourth,multi=harmonic
    checks={
        "flat_DC_and_fundamental":flat[:2],"third_ripple_baseband":third[2:5],
        "fourth_ripple_baseband":fourth[3:6],
        "Eq7_fourier_coefficients":(np.concatenate(expected),np.concatenate(harmonic))
    }
    return checks,{"orders":orders,"analytical":expected,"switching":harmonic},extra,{},result
