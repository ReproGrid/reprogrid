import numpy as np

from model_library.dab import cycle_stats, pulse_cycle

def ideal_power(p, c):
    turns = p["turns"]/(1 if c["complementary"] else 2)/(2 if c["series"] else 1)
    delay = c["phi"]/2
    result, pieces = cycle_stats(p["Vin"],c["Vo"],p["L_H"],0,p["fs_Hz"],turns,pulse_cycle((.5,.5,delay)))
    native = np.stack([pieces[:,[0,2,3,4]],pieces[:,[1,2,3,5]]],axis=1).reshape(-1,4)
    native[:,1] *= p["Vin"]
    native[:,2] *= c["Vo"]*turns
    native = np.column_stack([native,(-1 if c["complementary"] else 1)*native[:,3]])
    return 2*c["Vo"]*result["i_output_A"],native

def pivo_study(q):
    p = q["frozen_inputs"]
    values, info, traces = {},{},{}
    for c in p["cases"]:
        power,wave = ideal_power(p,c)
        name = c["id"]
        turns = p["turns"]/(1 if c["complementary"] else 2)/(2 if c["series"] else 1)
        source = turns*p["Vin"]*c["Vo"]/(p["L_H"]*p["fs_Hz"])*c["phi"]*(1-abs(c["phi"]))
        values[name] = (source,power)
        info[name] = {"matched_initial_A":wave[0,3:].tolist(),"average_output_W":power,"effective_turns":turns,
                      "peak_leakage_A":np.max(abs(wave[:,3]))}
        traces[name] = wave
    values["Fig15f_600V"] = info["II_600"]["average_output_W"]
    return values,info,{}, {},traces
