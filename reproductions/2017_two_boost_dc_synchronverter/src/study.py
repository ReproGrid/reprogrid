import numpy as np
from model import eq_poles,simulate,less_x,ripple_reactive


def calculate(cfg,source):
    p,s=cfg["pub"],cfg["study"]
    rows=[]; err=[]
    for Xi in p["xi"]:
        for P in s["load_range"]:
            for df in s["df_range"]:
                analytic,mat,delta,q,i,v=eq_poles(p,Xi,df,P)
                vals=np.linalg.eigvals(mat)
                d=np.max(abs(np.sort_complex(vals)-np.sort_complex(analytic)))
                err.append(d)
                rows.append({"xi":Xi,"load_W":P,"df":df,"delta":delta,"bus_V":v,"I_A":i.tolist(),
                             "poles":[[x.real,x.imag] for x in analytic],"matrix_agreement":d})
    freq=[]
    for df in np.linspace(.02,.35,101):
        freq.append([df,*[np.max(eq_poles(p,Xi,df,p["p0_pole"])[0].real) for Xi in p["xi"]]])
    series=simulate(p,s,p["A"],1)
    step_log=[]
    for t in [.65,1.65,2.49]:
        k=np.argmin(abs(series[:,0]-t))
        step_log.append(series[k].tolist())
    robust=[]
    for A in s["low_A"]:
        zz=[simulate(p,s,A,q) for q in s["AC_model_X_scales"]]
        robust.append([A,*[abs(q[-1,1]-q[-1,2]) for q in zz[1:]]])
    R=np.asarray(p["pole_r"])
    exact=ripple_reactive(.13,p,R,np.zeros(2),1e15)
    theoretical=less_x(.13,p,R)
    f_delta=step_log[0][3]-step_log[1][3]
    return ({"checks":{"independent_DC_and_ripple_linearization_recovers_all_source_poles":max(err)<1e-5,
                      "unloaded_AC_branch_matches_source_approximation":np.max(abs(exact-theoretical))<1e-10,
                      "source_nonzero_load_sharing_approaches_equal_DC_current":abs(series[-1,1]-series[-1,2])<0.05,
                      "exact_feed_current_conservation_all_time":np.max(series[:,-1])<1e-9,
                      "source_five_amp_example_does_not_equal_point_six":abs(5*p["df"]-p["test_claim_df_Hz"])>.1},
            "poles":rows,"source_pole_agreement":max(err),"current_and_frequency_before_after_steps":step_log,
            "first_frequency_drop_rebuilt_Hz":f_delta,"arithmetic_five_A_source_df_Hz":5*p["df"],"amplitude_sweep":robust},
           {"poles":np.asarray(freq),"step":series,"sens":np.asarray(robust)})
