"""Rotor-frame injection and PLL phase response at the paper parameters."""
import numpy as np
from scipy.optimize import brentq
from model import finite_speed, frozen

def calculate(config, source):
    p = config['published']
    study = config['study']
    kp, ki = p['pll_kp'], p['pll_ki']

    def transfer(omega):
        s = 1j * omega
        return (kp*s + ki) / (s**2 + kp*s + ki)

    f45 = brentq(lambda w: np.angle(transfer(w)) + np.pi/4, .1, 1500) / (2*np.pi)
    hz = np.geomspace(.1, 200, 500)
    response = transfer(2*np.pi*hz)
    degrees = np.linspace(-180,180,181)
    currents = np.array([frozen(p,d) for d in np.deg2rad(degrees)])
    independent = max(np.linalg.norm(finite_speed(p,d,0,0)-frozen(p,d)) for d in (-.3,.1,.8,1.2))
    sweep = [{'Rs_ohm':rs, 'rpm':rpm, 'angle_deg':angle,
              'response_A':finite_speed(p,np.deg2rad(angle),rs,rpm).tolist()}
             for rs in study['Rs_ohm'] for rpm in study['signed_rpm'] for angle in (0,15,45,90)]
    reported = source['pll_reported_45deg_Hz']
    metrics = {'reported_45deg_Hz':reported, 'normalized_PLL_45deg_Hz':f45,
               'frozen_rotation_crosscheck_A':independent, 'finite_speed_and_resistance_cases':sweep,
               'checks':{'original_table_symmetric_injection_matches_independent_ode':independent<1e-10,
                         'source_P_I_gains_reproduce_phase_bandwidth_conditionally':abs(f45-reported)<.3,
                         'source_rotor_axis_detector_is_pi_periodic':np.max(abs(currents[:90]-currents[90:180]))<1e-10}}
    traces = {'angle':np.column_stack([degrees,currents]),
              'pll_frequency':np.column_stack([hz,20*np.log10(abs(response)),np.angle(response,deg=True)])}
    return metrics,traces
