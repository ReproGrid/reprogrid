"""Balanced source, physical Fig. 12(a) network and Fig. 6 current commands."""

from dataclasses import dataclass
import math

import numpy as np
from scipy.optimize import brentq, root


def clip_current(command, limit):
    factor = min(1.0, limit/max(abs(command), 1e-12))
    return factor*command, factor


@dataclass(frozen=True)
class Network:
    far: complex
    near: complex
    grounding_resistance: float
    susceptance: float
    infinite_bus: float

    @classmethod
    def build(cls, p, ground_ohm):
        near = sum(complex(*p[k]) for k in ["grid2_r_x_pu","line_r_x_pu",
                                             "transformer1_r_x_pu","transformer2_r_x_pu"])
        hv = p["voltage_bases_v_ll_rms"][-1]
        return cls(complex(*p["grid1_r_x_pu"]),near,ground_ohm/(hv**2/p["base_va"]),
                   p["filter_capacitor_susceptance_pu"],p["nominal_infinite_bus_voltage_pu"])

    def thevenin(self, fault):
        in_parallel = self.grounding_resistance/(self.grounding_resistance+self.far) if fault else 1
        return self.infinite_bus*in_parallel, self.near+self.far*in_parallel

    def terminal(self, fault):
        source, impedance = self.thevenin(fault)
        capacitor = 1 + 1j*self.susceptance*impedance
        return source/capacitor, impedance/capacitor

    def solve(self, current, fault):
        e,z = self.terminal(fault)
        voltage = e+z*current
        line = current-1j*self.susceptance*voltage
        fault_point = voltage-self.near*line
        return voltage,line,fault_point

    def solve_by_kcl(self, current, fault):
        y_near,y_far = 1/self.near,1/self.far
        y_ground = 1/self.grounding_resistance if fault else 0
        voltage,fault_point = np.linalg.solve(
            [[y_near+1j*self.susceptance,-y_near],[-y_near,y_near+y_far+y_ground]],
            [current,self.infinite_bus*y_far])
        return voltage,(voltage-fault_point)*y_near,fault_point


def feasible_cross_points(angle, e, z, limit):
    """Ray-circle intersection, with only positive voltage magnitudes kept."""
    aligned = e*np.exp(-1j*angle)
    discriminant = (abs(z)*limit)**2-aligned.imag**2
    if discriminant<0:
        return []
    offset = math.sqrt(discriminant)
    return [float(a) for a in (aligned.real+offset,aligned.real-offset) if a>0]


def baseline_circle(form, e, z, zv, limit):
    ordinary = (form-e)/(z+zv)
    if abs(ordinary) <= limit:
        return ordinary
    degree = brentq(lambda mu: abs(mu*(form-e)/(zv+mu*z))-limit, 0,1)
    return degree*(form-e)/(zv+degree*z)


def initial_condition(network, p, active_reference, current_loop=0.0, power_uses_line=False):
    e,z = network.terminal(False)
    zv = complex(*p["virtual_impedance_r_x_pu"])

    def residual(amplitude_angle):
        amplitude, angle = amplitude_angle
        form = amplitude*np.exp(1j*angle)
        current = (form-e)/(z+zv)
        voltage, line,_ = network.solve(current,False)
        measured = line if power_uses_line else current
        s = voltage*measured.conjugate()
        return [s.real-active_reference, amplitude-p["voltage_reference_pu"]
                -p["reactive_droop_pu"]*(p["reactive_reference_pu"]-s.imag)]

    equilibrium = root(residual,[1,0.55*active_reference],tol=1e-11)
    if not equilibrium.success and np.max(np.abs(residual(equilibrium.x)))>1e-9:
        raise ValueError("No pre-fault steady operating point found")
    amplitude, angle = equilibrium.x
    current = (amplitude*np.exp(1j*angle)-e)/(z+zv)
    voltage,_,_ = network.solve(current,False)
    state = [angle,0,voltage.real,voltage.imag,1.0,amplitude]
    if current_loop:
        state.extend([current.real,current.imag])
    return np.asarray(state), complex(current)


class Controls:
    """Track a reference with the filtered terminal-voltage paths of Fig. 6."""

    def __init__(self, network, p, method, fault, active_reference,
                 current_lag=0.0, power_uses_line=False, baseline_fixed_voltage=False):
        self.net = network
        self.p = p
        self.method = method
        self.fault = fault
        self.pref = active_reference
        self.lag = current_lag
        self.line_feedback = power_uses_line
        self.fixed_voltage = baseline_fixed_voltage
        self.omega = 2*math.pi*p["frequency_hz"]
        self.zv = complex(*p["virtual_impedance_r_x_pu"])
        self.limit = p["current_limit_pu"]
        self.cross = fault and method in ("implicit","explicit")
        self.source,self.impedance = network.terminal(fault)

    def direction(self, angle, vf, degree, amplitude, tracked_current=None):
        p = self.p
        unit = complex(math.cos(angle),math.sin(angle))
        v0 = p["voltage_reference_pu"]
        if self.cross:
            if self.method=="implicit":
                return (p["implicit_gain"]*v0*unit-vf/max(degree,1e-4))/self.zv, v0*unit
            return (amplitude*unit-vf)/self.zv, v0*unit
        if self.fault and self.fixed_voltage:
            return (v0*unit-vf)/self.zv, v0*unit
        # The normal voltage-reference law is instantaneous in (21c).
        # The measured terminal voltage vf is shared with the voltage control in Fig. 6.
        # Close the one real algebraic q-droop unknown at each outer step.
        drop = p["reactive_droop_pu"]
        qref = p["reactive_reference_pu"]
        if self.method=="adaptive" and self.fault:
            threshold = p.get("adaptive_threshold_pu",self.limit)
            adaptive = p["adaptive_gain"]*complex(1,p["adaptive_x_r"])
            # Input magnitude solves proportional equivalent virtual impedance (43).
            # Use the common virtual admittance as the zero-excess limit.
            def request(a):
                numerator = a*unit-vf
                nominal = abs(numerator/self.zv)
                if nominal <= threshold:
                    return numerator/self.zv
                magnitude = brentq(lambda n:n*abs(self.zv+adaptive*(n-threshold))-abs(numerator),
                                   threshold,nominal,xtol=1e-12)
                return numerator/(self.zv+adaptive*(magnitude-threshold))
        else:
            def request(a):
                return (a*unit-vf)/self.zv

        def residual(a):
            command = request(a)
            raw = command if self.method in ("unlimited","adaptive") else clip_current(command,self.limit)[0]
            current = raw if tracked_current is None else tracked_current
            measured = current-1j*self.net.susceptance*vf if self.line_feedback else current
            return a-v0-drop*(qref-(vf*measured.conjugate()).imag)

        a = brentq(residual, 0.0,3.0,xtol=1e-12)
        return request(a),a*unit

    def sample(self, state):
        angle,frequency, vd,vq, degree,amplitude = state[:6]
        vf = complex(vd,vq)
        tracked = complex(*state[6:8]) if self.lag else None
        raw,form = self.direction(angle,vf,degree,amplitude,tracked)
        target,limiter = (raw,1.0) if self.method in ("unlimited","adaptive") else clip_current(raw,self.limit)
        current = tracked if self.lag else target
        voltage, line,fault_point = self.net.solve(current,self.fault)
        measured = line if self.line_feedback else current
        s = voltage*measured.conjugate()
        active_feedback = (form*measured.conjugate()).real if self.cross else s.real
        emulated = voltage + self.zv*current
        return raw,target,limiter,current,voltage,line,fault_point,s,active_feedback,emulated,form

    def rhs(self, _, state):
        raw,target,limiter,current,voltage,_,_,_,p_feedback,_,_ = self.sample(state)
        angle,frequency,vd,vq,degree,_ = state[:6]
        p = self.p
        rate = [self.omega*frequency,(self.pref-p_feedback-p["frequency_damping_pu"]*frequency)/p["inertia_time_constant_s"],
                (voltage.real-vd)/p["lpf_voltage_s"],(voltage.imag-vq)/p["lpf_voltage_s"],
                (limiter-degree)/p["lpf_degree_s"] if self.cross and self.method=="implicit" else (1.0-degree)/p["lpf_degree_s"],
                p["explicit_integral_gain"]*(self.limit-abs(raw)) if self.cross and self.method=="explicit" else 0.0]
        if self.lag:
            rate.extend([(target.real-current.real)/self.lag,(target.imag-current.imag)/self.lag])
        return np.asarray(rate)
