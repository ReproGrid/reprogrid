import numpy as np
from scipy.linalg import block_diag

from model import explicit_interconnect,external_grid,interconnect,station,termination


def sweep(p,case,op,fs):
    traces,errors,loci=[],[],[]
    for hz in fs:
        s=2j*np.pi*hz
        g1=external_grid(p,s,case[1],op[1])
        g2=external_grid(p,s,p['SCR_inv'],op[1])
        zr=station(p,s,case,op,'rectifier')
        zi=station(p,s,case,op,'inverter')
        Z=interconnect(zr,zi)
        Zdc=2*(p['line_dc_R_ohm']+s*p['line_dc_L_H'])
        znet=block_diag(g1,Zdc,g2)
        L=np.linalg.solve(znet,Z)
        eig=np.linalg.eigvals(np.linalg.solve(L,np.eye(5)))
        zrdc=termination(zr,g1)
        zidc=termination(zi,g2)
        terminated=zr[:2,:2]-np.outer(zr[:2,2],zr[2,:2])/(zr[2,2]+Zdc+zidc)
        traces.append([hz,zrdc.real,zidc.real,min(abs(eig+1)),abs(terminated[0,0]-zr[0,0]),
                       abs(np.linalg.det(np.eye(5)+L)),abs(zrdc),abs(zidc)])
        loci.append(eig)
        errors.append(np.max(abs(explicit_interconnect(zr,zi)-Z)))
    return np.asarray(traces),np.asarray(loci),max(errors)


def report(x):
    ll=x[x[:,0]<=20]
    i=np.argmin(ll[:,3])
    return {'closest_inverse_nyquist_distance':ll[i,3],'closest_frequency_Hz':ll[i,0],
            'rectifier_DC_real_at_1Hz_ohm':np.interp(1,ll[:,0],ll[:,1]),
            'inverter_DC_real_at_1Hz_ohm':np.interp(1,ll[:,0],ll[:,2]),
            'rectifier_DD_loading_difference_at_1Hz_ohm':np.interp(1,ll[:,0],ll[:,4])}


def calculate(cfg,source):
    p,q=cfg['pub'],cfg['study']
    fs=np.geomspace(.06,500,421)
    op=[q['nominal_power_pu'],q['nominal_X_R'],q['nominal_switch_period_delay'],q['nominal_filter_R_ohm'],
        p['station_table_inductor_H'],False]
    cases,traces,err,eqcheck,termin={}, {}, [], [], []
    for c in p['cases']:
        a,b,e=sweep(p,c,op,fs)
        traces[f'case_{c[0]}']=a
        if c[0] in ['a','b']:
            z=b.ravel()
            traces[f'loci_{c[0]}']=np.column_stack([z.real,z.imag])
        cases[c[0]]=report(a)
        err.append(e)
        for hz in [.2,1,3.3,19,70]:
            f=2j*np.pi*hz
            for side,scr in [('rectifier',c[1]),('inverter',p['SCR_inv'])]:
                standard=station(p,f,c,op,side)
                alt=station(p,f,c,op,side,True)
                eqcheck.append(np.max(abs(standard-alt))/max(1,np.max(abs(standard))))
                g=external_grid(p,f,scr,op[1])
                load_current=np.r_[np.linalg.solve(standard[:2,:2]+g,-standard[:2,2]),1.]
                termin.append(abs((standard@load_current)[2]-termination(standard,g)))
    traces['minus_one']=np.array([[-1.,0.]])
    sens={}
    for k,vals in enumerate([q['missing_power_pu'],q['missing_X_R'],q['missing_switch_period_delay'],
                               q['missing_converter_filter_R_ohm'],q['assumed_converter_filter_L_H'],[False,True]]):
        sens[str(k)]={}
        for v in vals:
            varied=op.copy(); varied[k]=v
            sens[str(k)][str(v)]={c[0]:report(sweep(p,c,varied,fs[::4])[0]) for c in p['cases'] if c[0] in ['a','b','e']}
    check={
      'two_station_impedances_recover_direct_circuit_closure':max(eqcheck)<1e-7,
      'published_five_dimensional_signs_match_projection_assembly':max(err)<1e-10,
      'station_DC_schur_compared_to_direct_AC_termination':max(termin)<1e-7,
      'original_current_and_capacitor_cases_change_the_hybrid_loci':len(cases)==6 and abs(cases['d']['closest_inverse_nyquist_distance']-cases['e']['closest_inverse_nyquist_distance'])>1e-5,
      'external_SCR_reconstructed_from_the_original_voltage_and_power_base':abs(abs(external_grid(p,0j,3,10)[0,0]+1j*external_grid(p,0j,3,10)[1,0])-p['grid_line_line_rms_V']**2/p['power_base_VA']/3)<1e-10,
    }
    return {'checks':check,'cases':cases,'direct_station_max_relative_error':max(eqcheck),
            'schur_error_ohm':max(termin),'assumptions_sensitivity':sens,'source':source['source_readback']},traces
