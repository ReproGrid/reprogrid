import numpy as np

from itertools import combinations

def fivephase_modulation(M,angle,method):
    θ=np.deg2rad(angle)
    phase=2*np.pi*np.arange(5)/5
    vfund=M*np.cos(θ-phase)
    third=np.column_stack([np.cos(3*phase),np.sin(3*phase)])
    diff=(third[:,None,:]-third[None,:,:]).reshape(-1,2)
    rhs=(1-vfund[:,None]+vfund[None,:]).ravel()
    vector=np.zeros(2)
    if method=="extended" and min(rhs)<0:
        vertices=[]
        for a,b in zip(diff,rhs):
            norm=a@a
            if norm>0:
                vertices.append(a*b/norm)
        for i,j in combinations(range(len(rhs)),2):
            pair=[i,j]
            mat=diff[pair]
            if abs(np.linalg.det(mat))>1e-12:
                vertices.append(np.linalg.solve(mat,rhs[pair]))
        feasible=[x for x in vertices if np.all(diff@x<=rhs+1e-12)]
        vector=min(feasible,key=lambda x:x@x)
    pole=vfund+third@vector
    duty=np.clip(pole+.5*(1-pole.max()-pole.min()),0.,1.)
    return duty,vector

def fivephase_vector(u):
    α=2*np.pi*np.arange(5)/5
    return 2/5*(np.exp(1j*np.outer([1,3],α))@u)

def fivephase_study(q):
    p=q["frozen_inputs"]
    traces,records={},{}
    error=0.
    for M in p["MI"]:
        for angle in p["angles_deg"]:
            for mode in ("extended","undistorted_clip"):
                key=f"{mode}_{M:g}_{angle:g}"
                d,a=fivephase_modulation(M,angle,mode)
                vector=fivephase_vector(d)
                if mode=="extended":
                    error=max(error,abs(vector[0]-M*np.exp(1j*np.deg2rad(angle))))
                x=np.linspace(0,1,1201)
                g=(np.abs(2*x[:,None]-1)<d).astype(float)
                g[:,d>=1-1e-10]=1.
                traces[key]=np.column_stack([x/p["fc_Hz"],p["Vdc_V"]*g])
                records[key]={"duty":d,"m1_complex_pu":[vector[0].real,vector[0].imag],
                              "m3_complex_pu":[vector[1].real,vector[1].imag],"minimal_compensator_pu":a}
    return {"linear_radius":1/(2*np.cos(np.pi/10)),
            "extended_radius":.4*(1+2*np.cos(2*np.pi/5))*np.cos(np.pi/10),
            "extended_fundamental_error":error},records,{}, {},traces
