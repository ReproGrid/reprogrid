import numpy as np
from model import experiment,terminal


def stats(out,p):
    x,a0,id0=out
    time=x[:,0]
    index=np.searchsorted(time,p['clear_s'])
    result={'initial_sg_angle_deg':np.rad2deg(a0),'initial_igrid_d_pu':id0,
            'maximum_angle_deg':max(x[:,1]),'minimum_angle_deg':min(x[:,1]),
            'at_clearance_speed_pu':x[index,2],'PCC_or_PLL_equilibrium_missing_samples':int(np.count_nonzero(x[:,9]==0)),
            'IBR_transient_energy_during_fault_pu_rad':x[index,5],
            'IBR_recovery_energy_pu_rad':x[-1,5]-x[index,5],
            'Dissipated_energy_pu_rad':-x[-1,6], 'max_electric_angle_slip_turns':(max(x[:,1])-min(x[:,1]))/360,
            'energy_abs_residual':max(abs(x[:,8]-x[:,7]-x[:,6]))}
    r=x[(time>=p['clear_s'])&(time<=p['clear_s']+.6)]
    result['post_clear_0p6s_max_angle_deg']=max(r[:,1])
    return result


def calculate(cfg,source):
    p,s=cfg['pub'],cfg['study']
    opt=[s['nominal_E_pu'],s['nominal_V_base_kV'],s['nominal_fault_distance'],s['nominal_LVRT_Q_slope'],1.2,1,True,True]
    traces,rows={},{}
    for row in p['cases']:
        for (sg,ramp),res in experiment(p,s,row,opt).items():
            key=f'{row[0]}_{sg}_{ramp}'
            traces[key]=res[0]
            rows[key]=stats(res,p)
    sensitive={}
    variations=[s['assumed_E_pu'],s['assumed_voltage_base_kV'],s['assumed_fault_distance'],
                s['assumed_lvrt_K'],[1.,1.2,1.5],s['assumed_sg_base_factor'],[True,False],[True,False]]
    short={**s,'dt_s':.006}
    for k,values in enumerate(variations):
        sensitive[str(k)]={}
        for value in values:
            active=opt.copy(); active[k]=value
            case=p['cases'][2] if k==1 else p['cases'][-1]
            try:
                out=experiment(p,short,case,active)
                sensitive[str(k)][str(value)]={str(key):stats(ans,p) for key,ans in out.items()}
            except RuntimeError as error:
                sensitive[str(k)][str(value)]={'identified_source_input_limitation':str(error)}
    y=1j*p['Yg_imag_pu']
    a=1j*p['Ys_imag_pu']
    core=abs(a*y/(a+y))
    pure=terminal(p,.8,opt[0],0,0,(y,y),1.2)
    nominal=p['cases'][-1]
    refined=experiment(p,{**s,'dt_s':.0005},nominal,opt)
    residual={str(mode):abs(stats(row,p)['maximum_angle_deg']-rows[f'{nominal[0]}_{mode[0]}_{mode[1]}']['maximum_angle_deg'])
              for mode,row in refined.items()}
    check={
      'phasor_network_recovers_literal_source_sg_sine_power_when_IBR_zero':abs(pure[0]-core*opt[0]*np.sin(.8))<1e-12,
      'original_energy_derivative_agrees_with_direct_kinetic_potential_sum':max(x['energy_abs_residual'] for x in rows.values())<1e-6,
      'all_original_table_II_retention_and_ramp_cases_exercised':len(rows)==14,
      'nominal_event_time_and_speed_integration_validated_after_time_refinement':max(residual.values())<.1,
      'changing_IBR_recovery_ramp_affects_original_case_7_energy':abs(rows['7_0.2_0.4']['IBR_recovery_energy_pu_rad']-rows['7_0.2_instant']['IBR_recovery_energy_pu_rad'])>1e-4,
    }
    return {'checks':check,'original_table_II':rows,'unreported_parameter_sensitivities':sensitive,
            'time_refinement_max_angle_deg':residual,'source':source['source_readback']},traces
