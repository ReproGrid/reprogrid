import numpy as np
from scipy.integrate import solve_ivp

from model import apply_limits,bases,jacobian,load_impedance,pendulum,per_source,power_cosine,power_phasor


def calculate(cfg,source):
    p,s=cfg['pub'],cfg['study']
    zb,ib=bases(p)
    I=p['Imax_peak_A']/ib
    w=2*np.pi*p['f_Hz']
    t=np.linspace(0,s['duration_s'],1201)
    a=np.linspace(-np.pi,np.pi,361)
    validation=[]
    rows={}
    jj=[]; wave=[t]; powers=[np.rad2deg(a)]
    for case in ('inductive','capacitive','resistive'):
        Z=load_impedance(p,case,p['f_Hz'])
        point=[]
        arr=[]
        for d in a:
            v,P=power_phasor(Z,I,[0,d])
            P2=power_cosine(Z,I,d)
            validation.append(np.max(np.abs(P-P2)))
            validation.append(abs(sum(P)-Z.real*abs(I*(1+np.exp(1j*d)))**2))
            arr.append(P)
        powers.append(np.array(arr)[:,0])
        for dt in (0,np.pi):
            v,P=power_phasor(Z,I,[0,dt])
            J=jacobian(p,Z,I,dt)
            eig=np.linalg.eigvals(J)
            energy=2*I*I*Z.imag*(1-np.cos(dt))
            point.append({'phase_deg':np.rad2deg(dt),'eig_per_s':eig.real.tolist(),
                          'eig_imag_per_s':eig.imag.tolist(),'P_each_W':(P*p['power_each_W']).tolist(),
                          'pcc_phase_peak_V':abs(v)*p['line_RMS_V']*np.sqrt(2/3),
                          'each_common_frequency_Hz':(p['f_Hz']*(1+(p['Pref_pu']-P)/p['D_pu'])).tolist(),
                          'potential_relative_pu':energy})
            eps=1e-6
            linear=np.column_stack([(pendulum(p,Z,I,0,np.array([dt,0])+eps*d,0)-pendulum(p,Z,I,0,np.array([dt,0])-eps*d,0))/(2*eps) for d in np.eye(2)])
            jj.append(np.max(abs(linear-J)))
        rows[case]={'Zeq_ohm':[Z.real*zb,Z.imag*zb],'equilibria':point,
                    'literal_eq2_pole_RHP_per_s':max(np.linalg.eigvals(jacobian(p,Z,I,0.,base_time=False)).real),
                    'slope_boundary_scan':[[slope,max(np.linalg.eigvals(jacobian(p,Z,I,0.,slope)).real)] for slope in s['gamma_offset_slope']]}
        if case=='resistive':
            continue
        d0=np.deg2rad(s['initial_relative_angle_deg'])
        d=solve_ivp(lambda t,x:pendulum(p,Z,I,t,x,0),[0,t[-1]],[d0,0],t_eval=t,
                    method='DOP853',rtol=1e-10,atol=1e-11,max_step=.008)
        full=solve_ivp(lambda t,x:per_source(p,Z,I,t,x,0),[0,t[-1]],[0,d0,0,0],t_eval=t,
                    method='DOP853',rtol=1e-10,atol=1e-11,max_step=.008)
        rows[case]['maximum_reduced_vs_full_relative_angle_deg']=np.rad2deg(np.max(abs(d.y[0]-(full.y[1]-full.y[0]))))
        rows[case]['final_current_phase_deg']=np.rad2deg(d.y[0,-1])
        rows[case]['local_reactance_over_Hertz']=[[f,zb*load_impedance(p,case,f).imag] for f in s['frequency_Hz_sensitivity']]
        wave.append(np.rad2deg(d.y[0]))
        wave.append(p['line_RMS_V']*np.sqrt(2/3)*abs(Z*I*(1+np.exp(1j*d.y[0]))))
        energy=.5*(w*d.y[1])**2-w*I*I*Z.imag/p['H_s']*np.cos(d.y[0])
        rows[case]['largest_energy_increment']=np.max(np.diff(energy))
    tolerance=max(abs(np.linalg.norm(apply_limits(c,I,k))-I) for c in [(2.,3.),(-4.,.3),(1.,2.),(.6,-3.)] for k in [False,True])
    return {'checks':{'analytical_cosine_powers_and_original_physical_PCC_match':max(validation)<1e-12,
                      'jacobian_of_saturated_pendulum_matches_perturbation':max(jj)<1e-7,
                      'pair_of_full_voltage_angle_equations_matches_reduced_model':max(rows[c]['maximum_reduced_vs_full_relative_angle_deg'] for c in ['inductive','capacitive'])<1e-5,
                      'load_reactance_switches_the_locally_stable_current_angle':rows['inductive']['final_current_phase_deg']<1 and rows['capacitive']['final_current_phase_deg']>170,
                      'both_source_current_limiter_maps_retain_the_same_saturated_magnitude':tolerance<1e-12},
            'Imax_pu_from_56_A':I,'cases':rows,'source_summary':source['source_readback']},{
              'cases':np.column_stack(wave),'power':np.column_stack(powers),
              'angle_sensitivity':np.column_stack([s['gamma_offset_slope'],
                                                   *[np.asarray(rows[k]['slope_boundary_scan'])[:,1] for k in ['inductive','capacitive']]])}
