import numpy as np
from model import ports,verify_block_solver,map_polar,induction_load,model_three_inverse,min_hermitian


def scan(p,opts,f,point):
    vals=[]
    equiv=[]
    for freq in f:
        s=2j*np.pi*freq
        y=ports(s,p,point,*opts)
        independent=verify_block_solver(s,p,point,*opts)
        equiv.append(np.max(abs(y-independent)))
        j=map_polar(y,point)
        n=model_three_inverse(j,s,p)
        vals.append([min_hermitian(y),j[1,1].real,min_hermitian(n)])
    return np.array(vals),max(equiv)


def calculate(cfg,source):
    p,d=cfg["pub"],cfg["study"]
    f=np.geomspace(*p["sweep_Hz"],d["freq_count"])
    hi=f>=p["passive_claim_Hz"]
    lo=f<=10
    settings=[d["f0_assumed"][0],d["R_series_pu"][1],None,1,"pi"]
    a,b=(scan(p,settings,f,k) for k in p["points"])
    no_emulation=scan(p,[*settings[:3],0,"pi"],f,p["points"][0])[0]
    rows=[]
    for fo in d["f0_assumed"]:
        for gp in [None,*d["pll_Hz"]]:
            for R in d["R_series_pu"]:
                for style in ["pi","measured"]:
                    for case,point in enumerate(p["points"],1):
                        ys,err=scan(p,[fo,R,gp,1,style],f,point)
                        rows.append({"f0":fo,"estimator_phase_Hz":gp,"transformer_R":R,"cross":style,"case":case,
                                     "high_band_min":np.min(ys[hi,0]),"low_band_export_min":np.min(ys[lo,1]),
                                     "low_band_passivity_min":np.min(ys[lo,2]),"verification_error":err})
    load=np.array([min_hermitian(induction_load(2j*np.pi*k,p)) for k in f])
    exact_dc=min_hermitian(induction_load(0,p))
    # Eq.7 coordinate invariance, with transformer-load passive test as
    # a numerical closure separate from the original device admittance.
    k=p["points"][0]
    c=[]
    for v in [.2,10,32,200]:
        s=2j*np.pi*v
        Yp=ports(s,p,k,*settings)
        source_z=complex(d["grid_branch"][0],s.imag*d["grid_branch"][1]/(2*np.pi*settings[0]))
        grid=np.eye(2)/source_z
        E=np.array([[0,1],[-1,0]])
        Cs=np.array([[-k[1],k[0]],[k[0],k[1]]])
        g1=np.linalg.inv(Yp+grid)
        g2=np.linalg.inv(map_polar(Yp,k)+E@grid+Cs)
        c.append(np.max(abs(g2-g1@np.linalg.inv(E))))
    e=max(a[-1],b[-1],max(x["verification_error"] for x in rows))
    return ({"checks":{"source_port_block_solve_independently_agrees":e<1e-8,
                        "power_coordinate_equivalence_from_equations_7_9":max(c)<1e-9,
                        "appendix_induction_load_is_nonpassive_at_dc":exact_dc<0,
                        "emulation_changes_passivity_frequency_response":np.max(abs(a[0][:,0]-no_emulation[:,0]))>0.01},
             "frequency_cases":rows,"high_band_as_printed_computed":[np.min(a[0][hi,0]),np.min(b[0][hi,0])],
             "minimum_export_case_vsc_statcom":[np.min(a[0][lo,1]),np.min(b[0][lo,1])],
             "load_dc_min_hermitian":exact_dc,"explicit_vs_block_error":e,"coordinate_residual":max(c)},
            {"points":np.c_[f,a[0],b[0]],"baseline":np.c_[f,no_emulation],"load":np.c_[f,load]})
