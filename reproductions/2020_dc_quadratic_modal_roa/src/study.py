import numpy as np
from model import complex_rhs, convert_paired_coeffs, integrate, reverse_cycle, rhs_cartesian, trace


def calculate(cfg, source):
    m1, m13, c = cfg["modal_1ohm"],cfg["modal_1p3ohm"],cfg["cases"]
    opts = cfg["assumptions"]
    f1 = lambda y: rhs_cartesian(m1["eigs"][0],m1["coeff19"],y)
    f13a = lambda y: complex_rhs(m13["eig20"],m13["complex20"],y)
    f13b = lambda y: rhs_cartesian(m13["eig21"],m13["coeff21"],y)
    fn = {"v295":(f1,c["v295"]), "v285":(f1,c["v285"]), "r10":(f1,c["r10_from_r13"]),
          "r13_eq20_table":(f13a,c["r13_table"]), "r13_eq21_table":(f13b,c["r13_table"]),
          "r13_eq20_caption":(f13a,c["r13_caption"]), "r13_eq21_caption":(f13b,c["r13_caption"])}
    sols = {k:integrate(f,start,opts["horizon_s"],opts["escape_radius"]) for k,(f,start) in fn.items()}
    traces = {k:trace(s) for k,s in sols.items()}
    def classify(s):
        if len(s.t_events[0]):
            return "escape"
        return "return" if np.linalg.norm(s.y[:,-1])<0.1 else "unresolved"
    outcomes = {k:classify(s) for k,s in sols.items()}
    alternate = integrate(lambda y:complex_rhs(m1["eigs"][0],m1["complex_coeffs"][0],y),
                          c["v295"],opts["horizon_s"],opts["escape_radius"],"RK45")
    err = np.max(np.abs(alternate.sol(traces["v295"][:,2]).T-traces["v295"][:,:2]))
    coeff_error = np.max(np.abs(np.asarray(m1["coeff19"])-convert_paired_coeffs(m1["complex_coeffs"][0])))
    traces["roa1"], crossing = reverse_cycle(f1)
    reverse_13 = {}
    for name, func in [("eq20",f13a),("eq21",f13b)]:
        backward = integrate(lambda y:-func(y),[12,0],.26,opts["escape_radius"])
        traces["roa13_"+name] = trace(backward)[:,:2]
        reverse_13[name] = {"duration":float(backward.t[-1]), "escaped":bool(len(backward.t_events[0]))}
    a,b = np.asarray(m1["real_eigs"]),np.asarray(m1["real_coeffs"])
    nonzero = -a/b
    printed = -b/a
    printed_relative_residual = np.abs((a*printed+b*printed**2)/(a*printed))
    two_cases = np.array([c["real_v295"],c["real_v285"]])
    real_modes_stable = bool(np.all(1-two_cases/nonzero>0))
    coeff21_from20 = convert_paired_coeffs(m13["complex20"])
    published = source["source_readback"]
    m = {"case_outcomes":outcomes,"case_max_abs":{k:float(max(v[:,3])) for k,v in traces.items() if k in sols},
         "eq18_19_max_coefficient_error":float(coeff_error),"independent_trajectory_error":float(err),
         "eq20_implied_cartesian_coeffs":coeff21_from20.tolist(),
         "case_nominal_r13_vdot_from_eq20":f13a(c["r13_table"]).tolist(),
         "case_nominal_r13_vdot_from_eq21":f13b(c["r13_table"]).tolist(),
         "poincare_crossings":crossing,"reverse_1p3ohm":reverse_13,"real_modal_boundaries":nonzero.tolist(),
         "eq15_printed_boundary_ratio_residual":printed_relative_residual.tolist(),
         "checks":{"figure8_return_escape":[outcomes["v295"],outcomes["v285"]]==published["fig8_cases"],
                   "figure11_table_and_reverse":[outcomes["r13_eq21_table"],outcomes["r10"]]==published["fig11_cases"],
                   "independent_complex_implementation":bool(coeff_error<1e-12 and err<1e-6),
                   "reverse_boundary_close":abs(crossing[-1]-crossing[-2])<0.3 and all(x["escaped"] for x in reverse_13.values()),
                   "riccati_boundary_residual":bool(np.max(np.abs((a*nonzero+b*nonzero**2)/(a*nonzero)))<1e-12 and np.min(printed_relative_residual)>0.9 and real_modes_stable)}}
    return m,traces
