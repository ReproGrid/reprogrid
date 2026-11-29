import numpy as np
from scipy.optimize import brentq

from model import local_break_loop,matrices,simulate


def disk(f,loop):
    margin=2*np.abs((1+loop)/(1-loop))
    m=float(np.min(margin))
    return {'alpha':m,'DGM':[(2-m)/(2+m),(2+m)/(2-m)],
            'DPM_deg':float(2*np.rad2deg(np.arctan(.5*m))),'worst_frequency_Hz':float(f[np.argmin(margin)])}


def delay_margins(p,kind,f,wc):
    fn=lambda ff:local_break_loop(p,kind,2j*np.pi*np.asarray(ff),wc=wc)
    values=fn(f)
    keys=20*np.log10(abs(values))
    crossing=[]
    for a,b,u,v in zip(f,f[1:],keys,keys[1:]):
        if u*v>=0:
            continue
        fc=brentq(lambda phi:abs(fn([phi])[0])-1,a,b)
        angle=np.angle(fn([fc])[0],deg=True)
        angle=(angle+180)%360
        crossing.append({'frequency_Hz':fc,'phase_advance_to_instability_deg':angle,
                         'additional_delay_ms':1000*angle/(360*fc)})
    return crossing


def calculate(cfg,source):
    p,s=cfg['pub'],cfg['study']
    f=np.geomspace(.0001,1e4,3001)
    j=2j*np.pi*f
    kp,ki=p['PLL_PI']; wf=p['LPF_rad_s']
    basic=kp/j+ki/(j*j)
    data={}
    agree=[]
    packed={'frequency':np.column_stack([f,20*np.log10(abs(basic/(1+basic)))])}
    direct_eq6=(wf*kp*j+wf*ki)/(j**3+wf*j*j+wf*kp*j+wf*ki)
    for kind in ['baseline','robust']:
        R=local_break_loop(p,kind,j)
        A,B=matrices(p,kind)
        C=np.eye(len(B))[0]
        Acl=A-np.outer(B,C)
        eye=np.eye(len(B))
        num=np.array([C@np.linalg.solve(q*eye-Acl,B) for q in j])
        agree.append(np.max(np.abs(num-R/(1+R))))
        data[kind]={'disk':disk(f,R),'exact_delay_margins':delay_margins(p,kind,f,1.),
                    'nominal_poles_real_imag':[[u.real,u.imag] for u in np.linalg.eigvals(Acl)]}
        packed['frequency']=np.column_stack([packed['frequency'],20*np.log10(abs(num))])
    data['without_LPF']=disk(f,basic)
    sweep=[]
    for kind in ['baseline','robust']:
        for magn in s['voltage_gain']:
            for scale in ([1.] if kind=='baseline' else s['Wuc']):
                A,B=matrices(p,kind,magn,scale)
                poles=np.linalg.eigvals(A-np.outer(B,np.eye(len(B))[0]))
                sweep.append({'scheme':kind,'detector_gain':magn,'assumed_Wuc':scale,
                              'rightmost_pole_real_per_s':max(poles.real)})
    compare={}
    for name,kind,delay in [('base_0ms','baseline',0),('base_5ms','baseline',.005),('robust_0ms','robust',0),('robust_5ms','robust',.005),('robust_Wuc_0p01_5ms','robust',.005)]:
        wc=.01 if name=='robust_Wuc_0p01_5ms' else 1.
        t,X=simulate(p,s,kind,1.,wc,delay)
        a=X[:,0]
        w=X[:,2]/(2*np.pi)
        trace=np.column_stack([t,a,w])
        packed[name]=trace[::2]
        final=(t>=.6)
        compare[name]={'tail_Hz_RMS':np.sqrt(np.mean(w[final]**2)),
                       'phase_step_peak_abs_rad':np.max(abs(a[(t>=.1)&(t<.45)])),
                       'mean_phase_tail_rad':np.mean(a[final]),'frequency_peak_abs_Hz':np.max(abs(w))}
    return {'checks':{'published_nominal_formula_equals_standard_three_state_PLL':np.max(np.abs(direct_eq6-local_break_loop(p,'baseline',j)/(1+local_break_loop(p,'baseline',j))))<1e-12,
                      'independent_dynamic_compensator_interconnection_matches_nominal_poles_and_transfer':max(agree)<1e-10,
                      'source_in_loop_LPF_reduces_balanced_disk_phase_margin':data['baseline']['disk']['DPM_deg']<data['without_LPF']['DPM_deg'],
                      'all_original_reduced_mu_nominal_modes_have_negative_real_part':max(v[0] for v in data['robust']['nominal_poles_real_imag'])<0,
                      'original_5ms_effect_can_be_integrated_with_physical_delay_buffer':all(np.isfinite(packed[name]).all() for name in compare)},
            'linear_loop_analysis':data,'uncertainty_sweep':sweep,'declared_dynamic_cases':compare,
            'source':source['source_readback']},packed
