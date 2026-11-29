"""Current boundary from terminal phasors and the source swing-energy relations."""

import numpy as np
from scipy.integrate import quad, solve_ivp


def magnitude_angle(r_over_x):
    return np.arctan(r_over_x)


def power(delta, e, u, z, phi):
    return (3*e*u*np.sin(delta+phi)-3*u**2*np.sin(phi))/z


def equilibria(e,u,z,phi,target):
    a=(target*z+3*u**2*np.sin(phi))/(3*e*u)
    if abs(a)>=1:
        return None
    left=np.arcsin(a)-phi
    return left,np.pi-2*phi-left


def energy(delta,domega,e,u,z,phi,target,inertia,stable_delta):
    return (.5*inertia*domega**2 - (target+3*u*u*np.sin(phi)/z)*(delta-stable_delta)
            -3*e*u/z*(np.cos(delta+phi)-np.cos(stable_delta+phi)))


def energy_margin(e,u,z,phi,target,inertia,state):
    roots=equilibria(e,u,z,phi,target)
    if roots is None:
        return None
    stable, saddle=roots
    return energy(saddle,0,e,u,z,phi,target,inertia,stable)-energy(*state,e,u,z,phi,target,inertia,stable)


def exact_current(e,u,z,phi,delta):
    A=np.sqrt(2)*(e*np.sin(phi)+u*np.sin(delta-phi))/z
    B=np.sqrt(2)*(-e*np.cos(phi)+u*np.cos(delta-phi))/z
    waveform=A*np.sin(np.linspace(0,2*np.pi,40001))+B*np.cos(np.linspace(0,2*np.pi,40001))
    return float(np.hypot(A,B)),float(waveform.max()),float(np.sqrt(2)*abs(e-u*np.exp(-1j*delta))/z)


def swing(e,u,z,phi,target,inertia,damping,state,duration):
    eq=equilibria(e,u,z,phi,target)
    right=eq[1] if eq else np.pi
    if state[0]>=right:
        raise ValueError("initial angle is outside the trajectory test domain")

    def ode(_,y):
        return [y[1],(target-power(y[0],e,u,z,phi)-damping*y[1])/inertia]

    def escape(_,y):
        return y[0]-right

    escape.terminal=True
    escape.direction=1
    sol=solve_ivp(ode,[0,duration],state,events=escape,rtol=1e-9,atol=1e-10,max_step=.02,dense_output=True)
    if not sol.success:
        raise ValueError(sol.message)
    time=np.linspace(0,sol.t[-1],1001)
    angle,vel=sol.sol(time)
    if eq:
        en=energy(angle,vel,e,u,z,phi,target,inertia,eq[0])
    else:
        en=energy(angle,vel,e,u,z,phi,target,inertia,0)
    lost_energy = damping * quad(lambda x: float(sol.sol(x)[1]**2), 0, time[-1], epsabs=1e-9)[0]
    energy_residual = abs(en[-1]-en[0]+lost_energy)
    return np.column_stack((time,angle,vel,power(angle,e,u,z,phi),en)),bool(len(sol.t_events[0])),energy_residual
