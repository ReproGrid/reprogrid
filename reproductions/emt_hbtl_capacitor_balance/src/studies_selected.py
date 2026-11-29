import numpy as np

def hbtl_rms(p,current):
    vo,vin,P,n,L,Ts=(p["Vo_V"],p["Vin_V"],p["Pout_W"],p["n_turns"],p["Lr_H"],1/p["fs_Hz"])
    io=P/vo
    d=vo*n/vin+4*L*io/(n*vin*Ts)
    base=current**2+8*L*current*io**2/(n**2*vin*Ts)-2*current*io*d/n-8*L*io**3/(3*n**3*vin*Ts)
    conv=np.sqrt(base+io**2/n**2*np.array([d,1-d]))
    bal=np.sqrt(base+io**2/(2*n*n))
    return conv,np.array([bal,bal]),d

def hbtl_study(q):
    p=q["frozen_inputs"]
    ii=p["Pout_W"]/p["Vin_V"]
    a,b,d=hbtl_rms(p,ii)
    power=np.linspace(200.,1000.,41)
    rows=[]
    for P in power:
        aa,bb,_=hbtl_rms({**p,"Pout_W":P},P/p["Vin_V"])
        rows.append([P,*aa,bb[0]])
    return {"fig6_conventional_RMS_difference_A":float(a[1]-a[0]),
            "fig8_conventional_RMS_A":a,"fig8_balanced_RMS_A":b}, {
        "d1_from_Eq17":d,"d2_assumed":1-d,"static_power_input_A":ii
    }, {str(k):[x.tolist() for x in hbtl_rms(p,k*ii)[:2]] for k in (.9,1.,1.1)}, {}, {"rms":np.array(rows)}
