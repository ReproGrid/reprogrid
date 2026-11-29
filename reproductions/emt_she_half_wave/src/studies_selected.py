import numpy as np

def she_spectrum(row, harmonics):
    edges = np.r_[0., row["theta"], np.pi]
    levels = row["initial"] + np.r_[0, np.cumsum(row["steps"])]
    k = np.asarray(harmonics)[:, None]
    integral = np.exp(-1j*k*edges[:-1]) * -np.expm1(-1j*k*np.diff(edges)) / (1j*k)
    return 2/np.pi*abs(integral @ levels)

def she_study(q):
    p = q["frozen_inputs"]
    k = np.arange(1, p["max_harmonic_for_THD_assumed"]+1, 2)
    triples, ninths, thds, residual = [], [], [], []
    sensitivity, traces, check = {}, {}, {}
    for row in p["angles"]:
        key = str(row["m"])
        z = she_spectrum(row, k)
        z = 100*z/z[0]
        rule = (k > 1) & (k % 3 != 0)
        triples.append(z[np.where(k == 3)[0][0]])
        ninths.append(z[np.where(k == 9)[0][0]])
        thds.append(np.linalg.norm(z[rule]))
        residual.append(max(z[np.isin(k, p["eliminate"])]))
        sensitivity[key] = {str(hmax):float(np.linalg.norm(z[rule & (k <= hmax)])) for hmax in (49,99,199,999)}
        check[key] = {"peak_fundamental_pu_cell": she_spectrum(row, [1])[0],
                      "angles_rounded_decimals": 4}
        traces[key] = np.c_[k, z]
    return {"third_harmonic_pct":triples, "ninth_harmonic_pct":ninths,
            "line_voltage_THD_pct":thds,"eliminated_harmonic_max_pct":residual}, check, sensitivity, {}, traces
