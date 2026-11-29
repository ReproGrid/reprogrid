import numpy as np

from model import Hybrid


def db(x):
    return 20*np.log10(np.maximum(abs(x),1e-15))


def sweep(model,freq):
    arrays=[model.frequency(s) for s in 2j*np.pi*freq]
    response,l1,l2,det=(np.asarray(x) for x in zip(*arrays))
    return response,l1,l2,det


def crossings(freq,loop):
    magnitude=np.log(abs(loop))
    phase=np.rad2deg(np.unwrap(np.angle(loop)))
    crossings=np.where(magnitude[1:]*magnitude[:-1]<=0)[0]
    out=[]
    for i in crossings:
        weight=-magnitude[i]/(magnitude[i+1]-magnitude[i])
        frequency=np.exp(np.log(freq[i])*(1-weight)+np.log(freq[i+1])*weight)
        phi=phase[i]+weight*(phase[i+1]-phase[i])
        out.append([frequency,phi+180.])
    return out


def calculate(cfg,source):
    p,f=cfg['appendix_B'],cfg['figs5_11']
    osc=np.geomspace(.005,2500,340)
    standard=Hybrid(p)
    rr,base,ess,det=sweep(standard,osc)
    alone=[sweep(Hybrid(p,mode='pv',scr=scr),osc)[1] for scr in f['scr']]
    lv_cases=[sweep(Hybrid(p,lv=l),osc)[1] for l in f['lv_x_pu']]
    probes=[]
    check_results=[]
    for s in 2j*np.pi*np.geomspace(.01,3000,28):
        for h in (standard,Hybrid(p,ess_cap=True),Hybrid(p,mode='pv',scr=6.)):
            ans,l1,l2,determ,ind,inner,mat=h.frequency(complex(s),independent=True)
            check_results.append([max(abs(ans-ind))/max(1.,max(abs(ans))),
                                  abs(determ-(1+l1)*mat[1,1])/max(1.,abs(determ)),
                                  abs(determ-(1+l2)*mat[0,0])/max(1.,abs(determ)),inner])
    cases={
       'printed_eq5':{},'retain_cf2':{'ess_cap':True},'neglect_l2':{'ess_l2':False},
       'literal_psc_base':{'dynamic_base':False},'filter_0p5x':{'filters':.5},
       'filter_2x':{'filters':2.},'ess_current_pi_0p5x':{'identical':False,'k_ess':.5},
       'ess_current_pi_2x':{'identical':False,'k_ess':2.},
       **{f'pv_{x}':{'pv':x} for x in f['p_pv_pu']},
       **{f'virtual_x_{x}':{'lv':x} for x in f['lv_x_pu']}}
    for label,options in cases.items():
        model=Hybrid(p,**options)
        resp,lpll,lpsc,det_i=sweep(model,osc)
        probes.append({'case':label,'pll_crossovers_hz_phase_margin_deg':crossings(osc,lpll),
                       'psc_crossovers_hz_phase_margin_deg':crossings(osc,lpsc),
                       'max_grid_to_pv_angle_gain':np.max(abs(resp[:,0])),
                       'max_grid_to_ess_angle_gain':np.max(abs(resp[:,1])),
                       'minimum_return_difference':np.min(abs(det_i))})
    c2=Hybrid(p,ess_cap=True)
    y5=np.array([np.linalg.norm(standard.admittance(s)[1])/np.sqrt(2) for s in 2j*np.pi*osc])
    yfull=np.array([np.linalg.norm(c2.admittance(s)[1])/np.sqrt(2) for s in 2j*np.pi*osc])
    independent=np.max(check_results,axis=0)
    terminal_powers=standard.term*standard.curr.conj()
    steady_kcl=abs((standard.bus-1)/(1j*standard.lg)-standard.curr.sum())
    margins=[crossings(osc,x) for x in alone]
    return {'solo_pv_crossovers_by_scr':margins,'sensitivity_cases':probes,
            'ess_admittance_max_delta_db':np.max(abs(db(y5)-db(yfull))),
            'closed_loop_vs_independent_12x12':independent[0],
            'schur_return_difference_errors':independent[1:3].tolist(),
            'appendix_local_constitutive_max_residual':independent[3],
            'operating_point_cap_v_re_im':np.column_stack((standard.term.real,standard.term.imag)).tolist(),
            'operating_point_pq':np.column_stack((terminal_powers.real,terminal_powers.imag)).tolist(),
            'steady_kcl_pu':steady_kcl,
            'checks':{'source_base_and_original_three_links':p['l_x_pu']==source['source_readback']['line_reactances']
                       and p['base_hz']==source['source_readback']['sampling_ac_base_hz'],
                      'original_grid_and_current_operating_constraints':steady_kcl<1e-10 and abs(terminal_powers[0]-.8)<1e-10,
                      'two_siso_systems_equal_uneliminated_dq':max(independent[0:3])<1e-9,
                      'appendix_terminal_equations_independent_check':independent[3]<5e-10,
                      'capacitance_omission_changes_admittance':np.max(abs(db(y5)-db(yfull)))>.1,
                      'pv_grid_strength_change_resolvable':len(margins)==3 and np.max(abs(alone[0]-alone[2]))>1e-3}}, {
                       'pv_margins':np.column_stack((osc,*map(db,alone),db(base))),
                       'angle':np.column_stack((osc,db(rr[:,0]),db(rr[:,1]))),
                       'nyquist':np.column_stack([a for x in lv_cases for a in (x.real,x.imag)]),
                       'admittance':np.column_stack((osc,db(y5),db(yfull)))}
