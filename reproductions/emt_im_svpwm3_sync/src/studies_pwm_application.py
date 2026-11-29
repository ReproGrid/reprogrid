import numpy as np

_CLARKE = np.array([[2,-1,-1],[0,np.sqrt(3),-np.sqrt(3)]])/3

def sync_trajectory(p,M,candidate):
    f=p["f_e_Hz"]
    n=24000
    fraction=np.arange(n)/n
    theta=6*fraction
    sector=theta.astype(int)
    phase=theta-sector
    virtual=min(1,M) if candidate=="direct" else 1-np.arcsin(.5-np.sqrt(3)*np.pi*M/12)/(np.pi/6)
    active=np.array([[1,0,0],[1,1,0],[0,1,0],[0,1,1],[0,0,1],[1,0,1]])
    gate=np.zeros((n,3))
    duty_zero=(1-virtual)/2
    first=phase<duty_zero
    second=(phase>=duty_zero)&(phase<.5)
    third=(phase>=.5)&(phase<1-duty_zero)
    fourth=(phase>=1-duty_zero)
    gate[first]=(sector[first]%2)[:,None]
    gate[second]=active[sector[second]]
    gate[third]=active[(sector[third]+1)%6]
    gate[fourth]=(1-sector[fourth]%2)[:,None]
    poles=p["Vdc_V"]*(gate-.5)
    va=(poles-poles.mean(axis=1,keepdims=True))[:,0]
    vect=poles@_CLARKE.T
    flux=np.vstack([np.zeros(2),np.cumsum((vect[:-1]+vect[1:])/2,axis=0)/(f*n)])
    flux-=flux.mean(axis=0)
    achieved=2*np.sqrt(3)/np.pi*(1-2*np.sin((1-virtual)*np.pi/6))
    return np.column_stack([fraction/f,va,flux]),achieved,virtual

def sync_study(q):
    p=q["frozen_inputs"]
    traces,metrics={},{}
    worst=0.
    for M in p["M_cases"]:
        for mode in p["candidate_modes"]:
            name=f"{mode}_M{M:g}"
            wave,actual,virtual=sync_trajectory(p,M,mode)
            traces[name]=wave
            if mode=="modified":
                worst=max(worst,abs(actual-M))
            metrics[name]={"fundamental_modulation_ideal":actual,"carrier_analysis_virtual_M":virtual,
                           "flux_max_Wb":max(np.linalg.norm(wave[:,2:],axis=1))}
    values={"modulation_residual":worst,"sampling_angles_deg":np.arange(10,60,20)}
    return values,metrics,{}, {},traces
