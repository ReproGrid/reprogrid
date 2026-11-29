import numpy as np

def npc_dwell(p, phases, difference, corrected, exact_bound=False):
    T = 1/(2*p["fsw_Hz"])
    up, down = (p["dc_V"]+difference)/2, (p["dc_V"]-difference)/2
    theta = np.deg2rad(p["angle_deg_assumed"])-2*np.pi*np.arange(phases)/phases
    volts = p["m"]*p["dc_V"]/2*np.exp(1j*theta)
    currents = np.real(volts/(p["R_ohm"]+2j*np.pi*p["f0_Hz"]*p["L_H"]))
    refs = volts.real
    high = T*(.5+(refs-.5*(refs.min()+refs.max()))/p["dc_V"])
    low = T-high
    charge = -difference*p["C_F"]
    eligible = currents*charge>0
    width = np.minimum(high*p["dc_V"]/down, low*p["dc_V"]/up) if exact_bound else (
        2*np.where(high*up<low*down,high,low))
    qmax = np.where(eligible,currents*width,0)
    middle = np.zeros(phases)
    limit = min(abs(charge),abs(qmax.sum()))
    if corrected and limit>0:
        middle[eligible] = qmax[eligible]/abs(qmax.sum())*limit/currents[eligible]
    pulse = np.column_stack((low-middle*up/p["dc_V"],middle,high-middle*down/p["dc_V"]))
    requested = np.sign(charge)*limit if corrected else 0.
    return pulse, currents, np.array([-down,0,up]), requested

def npc_study(q):
    p=q["frozen_inputs"]
    T = 1/(2*p["fsw_Hz"])
    max_error = 0.
    max_residual = 0.
    traces, sensitivity = {}, {}
    for c in p["case_table"]:
        phases,difference=c["phases"],c["initial_difference_V"]
        base,i,v,_ = npc_dwell(p,phases,difference,False)
        active,_,_,requested = npc_dwell(p,phases,difference,True)
        max_error=max(max_error,abs((active-base)@v).max()/T)
        q_applied=active[:,1]@i
        max_residual=max(max_residual,abs(q_applied-requested))
        literal=active
        active,_,_,requested=npc_dwell(p,phases,difference,True,exact_bound=True)
        residual=difference*p["C_F"]+requested
        time=np.linspace(0,T,1201)
        inside=(time[:,None]>=active[:,0])&(time[:,None]<(active[:,0]+active[:,1]))
        neutral_i=inside@i
        neutral_charge=np.sum(i*np.clip(time[:,None]-active[:,0],0,active[:,1]),axis=1)
        name=f"phase{phases}_dv{difference:g}"
        traces[name]=np.column_stack([time,neutral_i,difference+neutral_charge/p["C_F"]])
        sensitivity[name]={"initial_delta_V":difference,"corrected_delta_V":residual/p["C_F"],
            "feasible_neutral_charge_C":requested,"middle_dwell_s":active[:,1],
            "source_rule_min_dwell_s":float(literal.min()),"feasible_min_dwell_s":float(active.min())}
    scan=np.arange(-12,12.25,.25)
    checks={"midpoint_limiter_assessment":"Only allocation that respects all Eq. (21) dwell bounds is applied to gates."}
    sensitivity["literal_Eq15_16_sweep"]={
        "initial_capacitor_difference_V":scan,
        **{f"phase{n}_minimum_dwell_s":[float(npc_dwell(p,n,delta,True)[0].min()) for delta in scan] for n in (3,5)}
    }
    return {"preserved_average_pole_delta":max_error,"balanced_charge_residual_C":max_residual}, checks, sensitivity,{},traces
