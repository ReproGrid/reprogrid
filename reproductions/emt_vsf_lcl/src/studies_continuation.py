import numpy as np

def lcl_response(p, hz):
    s = 2j*np.pi*np.asarray(hz)
    lc, lg, c = (p[k] for k in ("Lc_H", "Lg_H", "Cf_F"))
    resonance_squared = (lc+lg)/(lc*lg*c)
    return 1/(lc*lg*c*s*(s*s+resonance_squared))

def vsf_band(t, poles, p):
    n = len(t)
    bins = np.fft.rfftfreq(n, 1/(n*p["f0_Hz"]))
    diff = poles[:, 0]-poles.mean(axis=1)
    dm = 2*abs(np.fft.rfft(diff))/n
    cm = 2*abs(np.fft.rfft(poles.mean(axis=1)))/n
    select = abs(bins-p["fc_Hz"]) <= 2*p["fb_Hz"]+1
    return np.column_stack([bins[select], dm[select], cm[select]])

def vsf_reference(p, profile, fm, sample_s=5e-8):
    n = round(1/p["f0_Hz"]/sample_s)
    t = np.arange(n)/(n*p["f0_Hz"])
    # Exact primitive of the carrier frequency, independent of an EMT step.
    carrier_cycles = t*p["fc_Hz"]
    fb = p["fb_Hz"]
    if profile == "sine":
        carrier_cycles += fb/(2*np.pi*fm)*(1-np.cos(2*np.pi*fm*t))
    elif profile == "triangle":
        tau = np.remainder(t*fm, 1)
        carrier_cycles += fb/fm*np.where(tau<.5, tau-2*tau**2, 2*tau**2-3*tau+1)
    triangular = np.abs(2*np.remainder(carrier_cycles,1)-1)
    w = 2*np.pi*p["f0_Hz"]
    ig = p["power_W"]/(3*p["grid_V_rms"])
    vc = p["grid_V_rms"] + 1j*w*p["Lg_H"]*ig
    ic = ig + 1j*w*p["Cf_F"]*vc
    e = vc + 1j*w*p["Lc_H"]*ic
    vref = np.sqrt(2)*np.real(e*np.exp(1j*(w*t[:,None]-np.arange(3)*2*np.pi/3)))
    poles = p["Vdc_V"]*((.5+vref/p["Vdc_V"]>=triangular[:,None]).astype(float)-.5)
    return vsf_band(t, poles, p)

def vsf_study(q):
    p = q["frozen_inputs"]
    lc,lg,c = (p[k] for k in ("Lc_H","Lg_H","Cf_F"))
    hz = np.sqrt((lc+lg)/(lc*lg*c))/(2*np.pi)
    cases = [("fixed",0), *((profile,fm) for fm in p["fm_Hz_assumed"] for profile in ("sine","triangle"))]
    traces = {f"{s}_{fm:g}":vsf_reference(p,s,fm) for s,fm in cases}
    sens = {name:{"DM_peak_V":max(x[:,1]),"CM_peak_V":max(x[:,2])} for name,x in traces.items()}
    return {"resonance_ratio":hz/p["fc_Hz"]},{"resonance_Hz":hz,"injection_Hz":p["injection_probe_Hz"],
        "injection_gain_A_per_V":abs(lcl_response(p,p["injection_probe_Hz"]))},sens,{},traces
