import numpy as np

from model import frequency,gains,port,solve_cct,trajectory


def calculate(cfg,source):
    p,f,o=cfg['table_I'],cfg['table_III'],cfg['assumptions']; ref=o['p_reference_pu']; e=o['source_e_pu']; methods=('LPF','PI','LL')
    d=np.linspace(0,np.pi,801); dg=[]; power=[]; ds_err=0.; im=0.
    for ang in d:
        pairs=[port(p,ang,v,e,l) for v in (f['grid_pre'],f['grid_during']) for l in (False,True)]
        for trial,(v,lin) in zip(pairs,[(v,lin) for v in (f['grid_pre'],f['grid_during']) for lin in (False,True)]):
            h=1e-6
            fd=(port(p,ang+h,v,e,lin)[0]-port(p,ang-h,v,e,lin)[0])/(2*h)
            ds_err=max(ds_err,abs(fd-trial[1])); im=max(im,trial[2] if lin else 0)
        power.append([ang,*[z[0] for z in pairs]])
        damp=[gains(p,method)[0]+2*p['inertia']*gains(p,method)[1]*p['w_nom']*pairs[0][1] for method in methods]
        damp.append(p['kd']+2*p['inertia']*p['kp']*p['w_nom']*pairs[1][1]); dg.append([ang,*damp])
    results=[]; plotted=[]
    for lin in (False,True):
        for meth in methods:
            for trial in (0,1):
                idx=len(results)//2
                n,l=solve_cct(p,f,o,meth,lin,trial,'omega_continue',ref,e)
                r,k=solve_cct(p,f,o,meth,lin,trial,'native',ref,e)
                n,l,r,k=(1000*x if x is not None else None for x in (n,l,r,k))
                old=source['source_readback']['cctr_ms'][idx][trial]
                results.append({'method':meth,'current_limiter':lin,'voltage_phase_case':trial+1,'published_ms':old,
                                'original_energy_ms':source['source_readback']['cctl_ms'][idx][trial],
                                'frequency_continuous_ms':n,'integrator_continuous_ms':r,
                                'frequency_continuous_energy_ms':l,'integrator_continuous_energy_ms':k})
                plotted.append([len(results),old,n,r])
    custom=[]
    for case in [(False,1,.9,1,False),(False,1,1.1,1,False),(False,1,1,1,True),(False,0,1,.8,False),
                 (True,1,1,1,True),(True,0,1,.8,False)]:
        lim,trial,pr,v,undo=case
        value=solve_cct(p,{**f,'grid_post':v},o,'LL',lim,trial,'native',pr,e,undo)[0]
        custom.append({'current_limiter':lim,'case':trial+1,'pref':pr,'post_v':v,'reverse_phase_shift_on_clear':undo,
                       'll_native_cct_ms':None if value is None else value*1000})
    t=np.linspace(0,.65,601); omega=[]
    for style in ('omega_continue','native'):
        crv,_=trajectory(p,f,o,'PI',False,1,style,ref,e,stop_dur=t[-1]); a,q=crv.sol(t)
        omega.append([frequency(p,'PI',x,y,f['grid_during'],e,False,ref,style) for x,y in zip(a,q)])
    visual=np.array([[a,b,np.nan if c is None else c,np.nan if d is None else d] for a,b,c,d in plotted])
    delta=abs(omega[0][0]-omega[1][0]); kp_lim=p['kd']/(2*p['inertia']*p['w_nom']*e*f['grid_pre']/p['xg'])
    m={'cct_runs':results,'sensitivity':custom,'power_slope_crosscheck':ds_err,'largest_limited_current_pu':im,
       'pi_case_two_initial_frequency_gap_pu':delta,'full_angle_ll_kp_bound_lossless':kp_lim,
       'checks':{'all_original_cct_cases':len(results)==12 and all(r['frequency_continuous_ms'] is not None for r in results),
                 'exact_current_limiter_equation':abs(im-p['i_max'])<1e-12,
                 'all_continuous_power_derivatives_verified':ds_err<1e-4,
                 'breakpoint_feedforward_impulse_is_visible':delta>1e-3,
                 'source_negative_dynamic_damping_recovered':np.min(np.array(dg)[:,3])<0}}
    return m,{'power':np.array(power),'damp':np.array(dg),'cct':visual,'transient':np.c_[t,*omega]}
