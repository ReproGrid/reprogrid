import numpy as np

from scipy.linalg import expm

from studies_bridges import linear_event_trace

def shybrid_stage(p,x,k):
    i,v1,v2=x
    conductance = 0. if "fixed_current_A" in p else 1./p["Rload"]
    constant_current = p.get("fixed_current_A",0.)
    er1,er2=p["ESR1"],p["ESR2"]
    s1,s2,s3=p["Rsw"]
    if k==0:
        j1,j2=np.linalg.solve([[1,1+er2*conductance],[s1+s2+er1,-er2]],
                               [i-v2*conductance-constant_current,v2-v1+s1*i])
        out=v2+er2*j2
        vx=out+s1*(i-j1)
    else:
        j1=i
        j2=(i-v2*conductance-constant_current)/(1+er2*conductance)
        out=v2+er2*j2
        vx=out+v1+(er1+s3)*i
    return np.array([(p["Vin"]-p["Rwire"]*i-vx)/p["L"],j1/p["C1"],j2/p["C2"]]),out,vx

def shybrid_period(p):
    fs=p["fs"]; duty=p["D"]
    edges=[0.,duty,1.]
    matrices=[]
    for ph in range(2):
        origin=shybrid_stage(p,[0.,0.,0.],ph)[0]
        A=np.column_stack([shybrid_stage(p,e,ph)[0]-origin for e in np.eye(3)])
        matrices.append(np.vstack([np.column_stack([A,origin]),np.zeros(4)]))
    ev=expm(matrices[1]*(1-duty)/fs)@expm(matrices[0]*duty/fs)
    start=np.linalg.solve(np.eye(3)-ev[:3,:3],ev[:3,3])
    w=linear_event_trace(edges,matrices,start,fs,lambda x,k:[*x,*shybrid_stage(p,x,k)[1:]],200)
    t=w[:,0]
    summary=np.array([fs*np.trapezoid(w[:,4],t),fs*np.trapezoid(w[:,1],t),np.ptp(w[:,1])])
    return summary,start,w
