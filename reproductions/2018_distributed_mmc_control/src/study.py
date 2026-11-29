"""Check digital margins, six individual capacitor states, and switched energy balance."""
import numpy as np
from model import pr_frequency,simulate,zoh_rl


def margin(f,values):
    mag=20*np.log10(abs(values))
    crossings=np.flatnonzero(mag[:-1]*mag[1:]<=0)
    phase=np.unwrap(np.angle(values))*180/np.pi
    return [[float(f[k]),float(180+phase[k])] for k in crossings]


def calculate(cfg,source):
    p,q=cfg["pub"],cfg["study"]
    periods=q["cutoff_w"]
    fs=2*p["N"]*p["fc"]
    f=np.geomspace(2.,.49*fs,1501)
    z=np.exp(2j*np.pi*f/fs)
    data=[]
    traces={}
    for cut in periods:
        pr=pr_frequency(*p["PR_out"],2*np.pi*p["f"],cut,1/fs,z)
        pr2=pr_frequency(*p["PR_diff"],4*np.pi*p["f"],cut,1/fs,z)
        g_out=pr/z*zoh_rl(p["Rload"],p["Lout"],1/fs,z)
        g_physical=pr/z*zoh_rl(p["Rload"]+.5*p["Rarm"],p["Lout"]+.5*p["Larm"],1/fs,z)
        g_diff=pr2/z*zoh_rl(p["Rarm"],p["Larm"],1/fs,z)
        data.append(dict(cutoff_rad_s=cut,printed_io=margin(f,g_out),physical_io=margin(f,g_physical),
                         differential=margin(f,g_diff)))
        if cut==q["nominal_cutoff_w"]:
            traces["freq"]=np.c_[f,20*np.log10(abs(g_out)),20*np.log10(abs(g_physical)),
                                 20*np.log10(abs(g_diff))]
    metrics={}
    for tag,case,bal,sub in [("current","current",True,8),("voltage","voltage",True,8),
                               ("no_balancer","current",False,8),("steps16","current",True,16)]:
        trace,energy,voltage_states,peak=simulate(p,{**q,"step_kind":case},q["nominal_cutoff_w"],bal,sub)
        tail=trace[max(0,len(trace)-round(.12*fs)):]
        cells=tail[:,4:10].mean(axis=0)
        metrics[tag]=dict(energy_eps_W=energy,seven_level_state_indices=voltage_states,
                          max_terminal_step_V=peak,simulated_until_s=trace[-1,0],
                          average_per_cell_V=cells.tolist(),spread_in_average_voltage_V=np.ptp(cells),
                          current_error_rmse_A=np.sqrt(np.mean((tail[:,1]-tail[:,2])**2)))
        traces[tag]=trace
    checks=dict(
        source_delay_samples=int(fs)==12000 and p["N"]==3,
        current_and_voltage_programs_complete=metrics["current"]["simulated_until_s"]>.44 and metrics["voltage"]["simulated_until_s"]>.44,
        physical_switch_energy_conservation=max(x["energy_eps_W"] for x in metrics.values())<2e-12,
        load_reference_has_positive_closed_loop_action=metrics["current"]["current_error_rmse_A"]<1.5,
        phase_shift_gives_seven_output_states=len(metrics["current"]["seven_level_state_indices"])==7,
        finite_digital_margin_computed=all(row["differential"] and row["printed_io"] for row in data),
        switched_integrator_refinement_predicts_similar_steady_average=abs(metrics["current"]["current_error_rmse_A"]-
                                   metrics["steps16"]["current_error_rmse_A"])<.6)
    return dict(doi=cfg["doi"],checks=checks,source_sampling_delays_us=[1.5e6/fs,2.5e6/fs],
                loop_margins=data,switched_cases=metrics),traces
