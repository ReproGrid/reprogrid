from itertools import permutations, product

import numpy as np

ANGLES = np.pi/3*np.arange(6)

VSD = np.array([np.cos(ANGLES),np.sin(ANGLES),np.cos(2*ANGLES),np.sin(2*ANGLES),
                np.full(6,.5),.5*(-1.)**np.arange(6)])/3

def npc_phase_voltage(levels, voltage):
    levels = np.asarray(levels)
    return (levels-levels.mean(axis=-1,keepdims=True))*voltage/2

def state_counts():
    states = np.array(list(product(range(3),repeat=6)),dtype=int)
    orders = [np.argsort(-np.cos(x-ANGLES)) for x in np.pi/12*(1+2*np.arange(12))]
    admissible = np.zeros(len(states),dtype=bool)
    for axes in orders:
        admissible |= np.all(np.diff(states[:,axes],axis=1)<=0,axis=1)
    retained = states[admissible]
    distinct = lambda data: len(np.unique(data[:,:5]-data[:,5:],axis=0))
    sector = states[np.all(np.diff(states[:,orders[0]],axis=1)<=0,axis=1)]
    starts = sector[np.max(sector,axis=1)<2]
    paths = []
    for start in starts:
        for order in permutations(range(6)):
            additions = np.r_[np.zeros((1,6),dtype=int),np.cumsum(np.eye(6,dtype=int)[list(order)],axis=0)]
            path = start+additions
            if np.all(np.diff(path[:,orders[0]],axis=1)<=0):
                paths.append(path)
    patterns = set()
    for path in paths:
        # The final state is the first state shifted by one common-mode
        # level. A redundant starting state can enter the same closed
        # trajectory at a different vertex, as in the examples of Sec. II-C.
        cycle = tuple(map(tuple,path[:-1,:5]-path[:-1,5:]))
        patterns.add(min(cycle[k:]+cycle[:k] for k in range(len(cycle))))
    return [len(states),distinct(states),len(retained),distinct(retained),len(sector),len(starts),len(paths),len(patterns)]

def symmetry(sequence, sector):
    table = np.asarray(sequence)
    if sector%2:
        table = table[:,(1-np.arange(6))%6]
    return np.roll(table,sector//2,axis=1)

def table_index(p, target, sector):
    inner = target - sector*np.pi/6
    if sector%2:
        inner = np.pi/6-inner
    v_ref = p["target_peak"]
    a,b,c,d = v_ref*np.cos((np.arange(4)-1)*np.pi/6-inner)
    Vdc = p["Vdc_V"]
    long, short = Vdc*np.sqrt(3)/6,Vdc/4
    if b<=short: return 0
    if c<=long: return 1
    if a<=long: return 2 if d<=short else 3
    return 4 if d<=short else 5

def npc_plan(p, angle, modulation):
    angle %= 2*np.pi
    sector = int(np.floor(angle/(np.pi/6))) % 12
    peak = p["Vdc_V"]*modulation/2
    target = np.r_[peak*np.cos(angle),peak*np.sin(angle),0,0,1,0]
    selected = table_index({**p,"target_peak":peak},angle,sector)
    table = np.array([list(map(int,state)) for state in p["Table_I"][selected]])
    sequence = symmetry(table,sector)
    poles = sequence[:6]*p["Vdc_V"]/2
    matrix = VSD@poles.T
    matrix[4,:] = 1.
    dwell = np.linalg.solve(matrix,target)
    if np.min(dwell) < -1e-10:
        raise ValueError(f"Table II chose unavailable sub-sector {selected} at {np.rad2deg(angle):.4g} degrees")
    dwell = np.maximum(dwell,0)
    half = np.r_[dwell[0]/4,dwell[1:]/2,dwell[0]/4]
    durations = np.r_[half,half[::-1]]
    states = np.r_[sequence,sequence[::-1]]
    return {
        "edges_cycles": np.r_[0,np.cumsum(durations)], "states":states,
        "sector":int(sector)+1, "subsector":"ABCDEF"[selected],
        "desired_V":peak*np.cos(angle-ANGLES),
        "va_expected_V": durations @ npc_phase_voltage(states,p["Vdc_V"]),
    }

def npc_period(p, m):
    T = 1/p["f_Hz"]
    ts = 1/p["fsw_Hz"]
    carrier_count = round(T/ts)
    time,tvec,fund = [],[],0j
    omega = 2*np.pi*p["f_Hz"]
    for k in range(carrier_count):
        data = npc_plan(p,omega*(k+.5)*ts,m)
        edges = (k+data["edges_cycles"])*ts
        phase = npc_phase_voltage(data["states"],p["Vdc_V"])
        time.extend(np.column_stack((edges[:-1],phase)))
        tvec.extend(np.column_stack((edges[1:],phase)))
        fund += np.dot(phase[:,0], (np.exp(-1j*omega*edges[:-1])-np.exp(-1j*omega*edges[1:]))/(1j*omega))
    endpoints = np.stack((time,tvec),axis=1).reshape(-1,7)
    return endpoints,2*abs(fund)/T

def sixphase_npc_study(q):
    p = q["frozen_inputs"]
    peaks,traces,info = [],{},{}
    for m in p["modulation"]:
        waveform,peak = npc_period(p,m)
        peaks.append(peak)
        traces[f"m{m:g}"] = waveform
    errors = []
    for c in p["cases"]:
        plan = npc_plan(p,np.deg2rad(c["angle_deg"]),c["m"])
        info[c["id"]] = plan
        errors.extend(plan["va_expected_V"]-plan["desired_V"])
    return {"state_and_sequence_counts":state_counts(), "published_fundamental_peak":peaks,
            "voltage_second_plane_balance":max(abs(np.array(errors)))}, info, {}, {}, traces
