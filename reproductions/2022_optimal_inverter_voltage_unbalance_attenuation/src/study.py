import numpy as np

from model import abc, dq_solution, grid_impedance, independent_minimum, optimal


def evaluate(vg, z, cap, mx):
    stage, v, cur = optimal(vg,z,cap,mx)
    return {
        'stage':stage, 'V_negative_pu':abs(v),'I_negative_pu':abs(cur),
        'P_negative_pu':(v*cur.conjugate()).real, 'PCC_angle_grid_frame_deg':np.rad2deg(np.angle(v)),
        'I_pcc_frame_pu':[float((cur*np.exp(-1j*np.angle(v))).real),float((cur*np.exp(-1j*np.angle(v))).imag)],
        'independent_V_pu':independent_minimum(vg,z,cap,mx),
        'kvl_residual_pu':abs(v-vg-z*cur),
    }


def calculate(cfg, source):
    p,s = cfg['pub'],cfg['study']
    f,mx = p['f_Hz'],p['max_current_pu']
    z = grid_impedance(p['scr_post'],p['r_over_x'])
    rows, slew, traces = {},{},{}
    tq = np.linspace(0,.11,1101)
    start = p['measure_cycles']/f
    t_after = np.maximum(tq-start,0)
    w = 2*np.pi*f
    phi = np.exp(1j*np.deg2rad(p['negative_angle_deg']))
    for name,vg,cap in p['cases']:
        rows[name] = row = evaluate(vg,z,cap,mx)
        _,_,current = optimal(vg,z,cap,mx)
        slew[name] = []
        for tau_ms in s['current_response_ms']:
            ramp = np.asarray(tq>=start,dtype=float) if tau_ms==0 else 1-np.exp(-t_after/(tau_ms/1000))
            cur = ramp*current
            v = vg+z*cur
            on_10ms = min(range(len(tq)),key=lambda k:abs(tq[k]-(start+.01)))
            slew[name].append({'assumed_inner_tau_ms':tau_ms,'V_10ms_after_start_pu':abs(v[on_10ms]),
                              'peak_I_pu':max(abs(cur)),'worst_P_pu':min((v*cur.conj()).real)})
            if tau_ms==4:
                traces['transient_'+name] = np.column_stack([tq*1000,abs(v),abs(cur)])
                traces['wave_'+name] = np.column_stack([tq*1000,abc(p['positive_post_pu'],v*phi,w,tq),
                                                        abc(p['positive_post_pu'],vg*phi,w,tq),abc(0,cur*phi,w,tq)])
    loss_scan=[]
    for ell in s['loss_equivalent_storage_capacity_pu']:
        sol = evaluate(.3,z,.19+ell,mx)
        loss_scan.append([ell,sol['V_negative_pu'],sol['P_negative_pu'],sol['stage']])
    traces['loss_scan'] = np.asarray([row[:3] for row in loss_scan],dtype=float)
    cap = np.linspace(0,.3,201)
    ovua = [abs(optimal(.3,z,value,mx)[1]) for value in cap]
    traces['capacity_curve'] = np.column_stack([cap,ovua,np.full_like(cap,rows['B']['V_negative_pu'])])
    network_sensitivity = []
    for scr in s['post_scr']:
        for r_x in s['r_over_x']:
            imp = grid_impedance(scr,r_x)
            network_sensitivity.append({'SCR':scr,'R_X':r_x,**evaluate(.3,imp,.1,mx)})
    o2_i = -z.conjugate()/abs(z)*mx
    raw, _ = dq_solution(o2_i.real,o2_i.imag,.1,z)
    phasor_checks = [r for r in rows.values()]+network_sensitivity
    check = {
        'original_A1_to_D_classified_correctly':[r['stage'] for r in rows.values()]==['O1','O1','O2','O3','O3'],
        'current_and_absorption_feasible_in_primary_and_parameter_scans':len(phasor_checks)==17 and all(r['I_negative_pu']<=mx+1e-10 and r['kvl_residual_pu']<1e-10 for r in phasor_checks) and all(row['P_negative_pu']>=-setting[2]-1e-10 for row,setting in zip(rows.values(),p['cases'])),
        'independent_rectangular_phasor_program_agrees_with_analytic_solution':max(abs(r['V_negative_pu']-r['independent_V_pu']) for r in phasor_checks)<1e-7,
        'source_B_C_lossless_case_numerics_reproduced':abs(rows['B']['V_negative_pu']-.15)<1e-9 and abs(rows['C']['V_negative_pu']-.169)<.002,
        'saturated_reactive_only_and_unmodified_O2_infeasible_in_A':z.real*mx>.1 and raw<0,
    }
    return {'checks':check,'cases':rows,'post_impedance_pu':[z.real,z.imag],
            'minimum_loss_to_trigger_case_D_O2_pu':-rows['B']['P_negative_pu']-.19,
            'loss_sensitivity_case_D':loss_scan,'network_sensitivity_C':network_sensitivity,
            'current_response_sensitivity':slew,'A1_reactive_only_synchronization_excess_pu':z.real*mx-.1,
            'A2_saturated_O2_infeasible_voltage_pu':raw,'source':source['source_readback']},traces
