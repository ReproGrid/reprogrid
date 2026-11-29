"""Check relative degree, a normalized network closure and the dynamic index."""
import numpy as np
from scipy.signal import step

from model import dynamic_index, factors, feedback_model, normalized


def calculate(cfg, source):
    p = cfg["study"]
    f = np.logspace(-3, 5, 2401)
    s = 1j*f
    curves = normalized([1,2,3,4], s)
    reference,v,c,lag = factors(p["stages"],s)
    device = reference*v*c
    g_c = dynamic_index(p["stages"],s)
    trans = s*g_c*device
    untrans = s*device
    exact_trans = s*reference
    trans_lag = trans*lag
    trans_delay = trans*np.exp(-s*p["stages"]["Td"])
    h = p["index_network_H"]
    network = h/(s*g_c)
    idx = []
    for scale in [.7,1.,1.3]:
        for delay in [0.,.0002,.0005]:
            par = {**p["stages"],"Cf":p["stages"]["Cf"]*scale,"Lf":p["stages"]["Lf"]*scale}
            ref,vv,cc,_ = factors(par,s)
            value=s*dynamic_index(par,s)*ref*vv*cc*np.exp(-s*delay)
            idx.append([scale,delay,float(value.real.min())])
    eig = {}
    traces = {"cascade":np.c_[f,np.real(curves).T,np.imag(curves).T],
              "index":np.c_[f,untrans.real,trans.real,exact_trans.real,trans_lag.real,trans_delay.real,network.real]}
    w_cross = []
    for n, v_n in enumerate(curves,1):
        m = np.where(v_n.real < -1e-10)[0]
        w_cross.append(None if not len(m) else float(f[m[0]]))
    polynomial_delta = []
    time = np.linspace(0, 12, 1201)
    for gain in p["SCR"]:
        tf = feedback_model(3,gain,p["pole_tau"])
        pol = np.roots(tf.den)
        max_real = max(pol.real)
        expected = max((-1+z)/p["pole_tau"] for z in np.roots([1,0,0,gain]).real)
        polynomial_delta.append(abs(max_real-expected))
        _, output = step(tf,T=time)
        traces[f"scr{gain}"] = np.c_[time,output]
        eig[str(gain)] = {"maximum_pole_real_per_s":max_real,
                         "poles":[[x.real,x.imag] for x in pol],"step_end":output[-1],
                         "dc_gain":gain/(1+gain)}

    # Relative degree two Markov check, independent from evaluating the transfer.
    A=np.array([[-1,1],[0,-1]])
    B=np.array([[0.],[1.]])
    C=np.array([[1.,0.]])
    check_s=1j*np.geomspace(.01,100,50)
    ss=np.array([(C@np.linalg.solve(x*np.eye(2)-A,B))[0,0] for x in check_s])
    gram_bound = (B.T@B)[0,0]
    checks={
        "unit_relative_degree_has_nonnegative_real_response": np.min(curves[0].real) > 0,
        "higher_degree_examples_cross_negative_real_region": all(x is not None for x in w_cross[1:]),
        "transfer_and_state_space_for_degree_two_agree": max(abs(ss-(1+check_s)**-2)) < 3e-16,
        "CB_zero_and_positive_B_Gram_in_minimal_model": abs((C@B)[0,0])<1e-14 and abs((C@A@B)[0,0]-1)<1e-14 and gram_bound>0,
        "closed_loop_poles_match_cubic_formula":max(polynomial_delta)<1e-13,
        "normalized_conditions_different_stability":eig["3"]["maximum_pole_real_per_s"]<0<eig["10"]["maximum_pole_real_per_s"],
        "full_inverse_recovers_original_reference":max(abs(s*(v*c)**-1*device-exact_trans)) < 2e-15,
    }
    out={"doi":cfg["doi"],"checks":checks,"normalized_degree_sweep":{
        "first_negative_real_approx_rad_s":w_cross,"minimum_real_each":np.min(curves.real,axis=1).tolist(),
        "degree_4_real_dc_and_at_upper_grid":[1.,curves[3,-1].real]},
        "passivity_index":{
            "minimum_real_differential":untrans.real.min(),"minimum_real_dynamic":trans.real.min(),
            "minimum_real_with_one_lag":trans_lag.real.min(),"minimum_real_with_exact_delay":trans_delay.real.min(),
            "network_H":h,"minimum_real_transformed_network":network.real.min(),
            "LC_and_delay_sensitivity":idx},
        "SCR_sweep":eig,"critical_normalized_SCR":8}
    return out,traces
