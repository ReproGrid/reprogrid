import numpy as np

from model import InertiaLoop
from current_check import evaluate


def phase(z):
    angle=np.rad2deg(np.unwrap(np.angle(z)))
    if angle[0]>0:
        angle-=360
    return angle


def crossings(f,amp,p):
    def interpolated(test,quantity,reference):
        roots=[]
        for i in np.flatnonzero((test[:-1]-reference)*(test[1:]-reference)<0):
            u=(reference-test[i])/(test[i+1]-test[i])
            frequency=np.exp(np.log(f[i])*(1-u)+np.log(f[i+1])*u)
            roots.append([frequency,quantity[i]*(1-u)+quantity[i+1]*u])
        return roots
    gain=[[f,-a] for f,a in interpolated(p,amp,-180)]
    pm=[[f,a+180] for f,a in interpolated(amp,p,0)]
    return {'gain_crossing_freq_hz_margin_db':gain,'unity_crossing_freq_hz_margin_deg':pm}


def calculate(cfg,source):
    p,k=cfg['table_I'],cfg['figure_conditions']
    current=cfg["assumptions"]["main_current_coefficient_A"]
    model=InertiaLoop(p,current_A=current)
    f=np.geomspace(.001,1e6,7000)
    z=2j*np.pi*f
    label=[('no',False,0),('conventional',True,0),('improved',True,p['kp_pll'])]
    gains=[]
    phases=[]
    graphics={}
    metrics={}
    base_error=0.
    for typ,w,k_m in label:
        loop=model.response(z,k_m,enable=w)
        poles=model.poles(k_m,enable=w)
        amp=20*np.log10(abs(loop))
        ph=phase(loop)
        gains.append(amp)
        phases.append(ph)
        metrics[typ]={'poles_re_im':np.column_stack((poles.real,poles.imag)).tolist(),
                      'rightmost_real_s':max(poles.real),'rhp':int(np.sum(poles.real>1e-4)),
                      **crossings(f,amp,ph)}
        graphics[typ+'_poles']=np.column_stack((poles.real,poles.imag))
        if w:
            independent=model.branch(z,k_m)
            base_error=max(base_error,np.max(abs(loop-independent)/np.maximum(1.,abs(loop))))
    lgrid=np.linspace(0,.015,73)
    sweep=[]
    for l in lgrid:
        optional=InertiaLoop(p,current_A=current,lg=l)
        r=[]
        for km in [0,p['kp_pll']]:
            r.append(max(optional.poles(km).real))
        sweep.append([1000*l,*r])
    variants=[]
    for l in k['lg_grid_h']:
        for d in [1.,p['delay_samples'],2.]:
            scan=InertiaLoop(p,current_A=current,lg=l,delay=d)
            for km in k['km_to_kp']:
                pp=scan.poles(km*p['kp_pll'])
                variants.append([l,d,km,max(pp.real)])
    gm=metrics['improved']['gain_crossing_freq_hz_margin_db']
    pm=metrics['improved']['unity_crossing_freq_hz_margin_deg']
    gm_value=gm[-1][1]
    p_margin=pm[-1][1]
    crs=source['source_readback']
    audit,graphics['current_sweep']=evaluate(cfg)
    return {'current_check':audit,'current_coefficient_A':current,'verified_paper_conditions':False,'cases':metrics,'independent_block_vs_polynomial_loop_max_error':base_error,
            'gain_margin_recovered_db':gm_value,'phase_margin_recovered_deg':p_margin,
            'gain_margin_abs_error_db':abs(gm_value-crs['published_margin_gain']),
            'phase_margin_abs_error_deg':abs(p_margin-crs['published_margin_phase']),
            'calculated_inertia_s':p['cdc_f']*p['vdc_v']**2/(2*p['nominal_va'])*(p['inertia_gain_v_per_rad_s']*2*np.pi*p['f_nom_hz']/p['vdc_v']),
            'sensitivity_columns':['Lg_H','delay_samples','km_over_kp','rightmost_real_s'],
            'virtual_inertia_grid_delay_sensitivity':variants,
            'checks':{'source_exact_lc_lg_and_delay':p['lc_h']==crs['virtual_lc_h'] and p['lg_h']==crs['virtual_lg_h'] and p['delay_samples']==crs['virtual_delay_samples'],
                      'rebuilt_cascade_matches_independent_rational':base_error<1e-9,
                      'published_rhp_pair_and_recovered_stability':metrics['conventional']['rhp']==2 and metrics['improved']['rhp']==0 and metrics['no']['rhp']==0,
                      'no_load_joint_numeric_check_only':abs(gm_value-crs['published_margin_gain'])<.2 and abs(p_margin-crs['published_margin_phase'])<1,
                      'strong_grid_coupling_term_zero':np.max(abs(InertiaLoop(p,current_A=current,lg=0).response(z,0)-InertiaLoop(p,current_A=current,lg=0).response(z,0,False)))<1e-10,
                      'matched_2p5s_inertia':abs(p['cdc_f']*p['vdc_v']*p['inertia_gain_v_per_rad_s']*2*np.pi*p['f_nom_hz']/(2*p['nominal_va'])-p['published_inertia_s'])<.06}},{
                        **graphics,'bode':np.column_stack((f,*gains)),'phase':np.column_stack((f,*phases)),
                        'l_sweep':np.array(sweep)}
