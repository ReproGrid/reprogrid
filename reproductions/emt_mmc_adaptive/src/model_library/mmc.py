from dataclasses import dataclass

from math import pi, sqrt

import numpy as np

def arm_values(p, active, reactive):
    """Return one phase-A upper arm from the balanced station load flow.

    Active/reactive power are positive from grid into the converter. Arm
    current is positive into the inserted capacitors from the positive DC rail.
    Phasors returned for the arm itself are cosine peak values.
    """
    power_base=p["apparent_base_va"]
    v_base=p["valve_base_ll_rms_v"]
    i_base=power_base/(sqrt(3)*v_base)
    z_base=v_base*v_base/power_base
    grid_x=power_base/p["short_circuit_va"]
    active,reactive=active/power_base,reactive/power_base
    imag=-grid_x*active
    discriminant=1-4*(imag**2+grid_x*reactive)
    if discriminant<0:
        raise ValueError("The declared PCC P/Q has no high-voltage solution.")
    pcc=complex((1+sqrt(discriminant))/2,imag)
    ac_i=(1-pcc)/(1j*grid_x)
    z_tr=complex(p.get("transformer_R_pu",0),p["transformer_L_pu"])
    valve=(pcc-z_tr*ac_i)*v_base*sqrt(2/3)
    arm_i1=-ac_i*i_base/sqrt(2)
    R=p["device_on_ohm"]*(p["hb_count"]+2*p["fb_count"])
    Vdc=p["dc_voltage_v"]
    ac_loss=power_base*z_tr.real*abs(ac_i)**2
    transfer_power=active*power_base-ac_loss-3*R*abs(arm_i1)**2
    # DC branch of power balance: R/6 * 4 = 2R/3 in terms of the six arm DC currents.
    c=2*R/3
    idc=2*transfer_power/(Vdc+sqrt(Vdc*Vdc+4*c*transfer_power))
    i0=-idc/3
    v0=Vdc/2-R*i0
    v1=-valve-complex(R,z_base*p["arm_L_pu"])*arm_i1
    cap_arm=p["energy_J_per_VA"]*power_base/(3*Vdc**2)
    return {"i_dc_a":idc,"pcc_pu":pcc,"pcc_power_pu":pcc*ac_i.conjugate(),
            "v0":v0,"v1":v1,"i0":i0,"i1":arm_i1,"cap_arm_F":cap_arm,
            "R_arm_ohm":R,"L_arm_H":z_base*p["arm_L_pu"]/(2*pi*p["frequency_hz"])}

def harmonic_initializer(v0, v1, i0, i1, cap, hz, s0, limit=1e-5, steps=80):
    """Successive solution of Stepanov et al., Eqs. (9)–(16) and Fig. 3."""
    w=2*pi*hz
    c0=2*v0
    s1,s2=v1/(2*v0),0j
    c1=c2=0j
    history=[]
    for _ in range(steps):
        previous=np.array([c0,c1,c2,s1,s2],dtype=complex)
        c2=(i0*s2+.5*i1*s1)/(2j*w*cap)
        c1=(s0*i1+i0*s1+.5*i1.conjugate()*s2)/(1j*w*cap)
        s1=(v1-s0*c1-.5*s1.conjugate()*c2-.5*s2*c1.conjugate())/c0
        c0=(v0-.5*np.real(c1*s1.conjugate()+c2*s2.conjugate()))/s0
        s2=-(s0*c2+.5*s1*c1)/c0
        values=np.array([c0,c1,c2,s1,s2],dtype=complex)
        denominator=np.maximum((abs(values)+abs(previous))*.5,1e-13)
        amp=abs(abs(values)-abs(previous))/denominator
        phase=abs(np.angle(values*previous.conjugate()))/(2*pi)
        error=float(max(max(amp),max(phase)))
        history.append(error)
        if error<=limit:
            return (c0,c1,c2),(s0,s1,s2),np.asarray(history)
    raise ArithmeticError("MMC harmonic iteration did not converge")

def harmonic_wave(coefficients, angle):
    return coefficients[0]+sum((z*np.exp(1j*n*angle)).real
                                for n,z in enumerate(coefficients[1:],1))

def pseudo_cba(request, current, mean_hb, mean_fb, counts):
    """Signed insertion per module type, from adaptive model Eqs. (15)–(20)."""
    hb,fb=map(int,counts)
    k=int(request)
    if k!=request or not -fb<=k<=hb+fb:
        raise ValueError("Insertion request is outside the line-to-line module limits.")
    if k<0:
        return np.array([0,k])
    select_fb=(current>0 and mean_hb>mean_fb) or (current<0 and mean_hb<=mean_fb)
    h=max(0,k-fb) if select_fb else min(hb,k)
    return np.array([h,k-h])

def block_modes(full_voltage, counts, mean_V, off_ohm, on_ohm):
    """Choose blocking conduction direction by the diode complementarity limits."""
    hb,fb=counts
    hp,fp=mean_V
    threshold_p=hb*hp+fb*fp
    threshold_n=-fb*fp
    if full_voltage>threshold_p:
        return (full_voltage-threshold_p)/(on_ohm*(hb+2*fb)),(hb,fb),"positive"
    if full_voltage<threshold_n:
        return (full_voltage-threshold_n)/(on_ohm*(hb+2*fb)),(0,-fb),"negative"
    return full_voltage/(off_ohm*(hb+2*fb)),(0,0),"blocked"

@dataclass
class ModuleChain:
    """HB/FB series chain; one per-arm inductor is kept in the network state.

    With detailed=False each array has length two and holds a module-class
    mean. With detailed=True it holds one value per capacitor. The companion
    stamp is v_port = v_history + r_comp * i_arm in either representation.
    """

    counts: tuple[int,int]
    csm_F: float
    voltage_V: np.ndarray
    old_charge_A: np.ndarray
    detailed: bool

    def weights(self, request, initial_current):
        if self.detailed:
            cut=self.counts[0]
            means=[np.mean(self.voltage_V[:cut]),np.mean(self.voltage_V[cut:])]
        else:
            means=self.voltage_V
        nh,nf=pseudo_cba(request,initial_current,*means,self.counts)
        if not self.detailed:
            return np.array([nh,nf],dtype=float)
        active=np.zeros(len(self.voltage_V))
        endpoints=(0,self.counts[0],sum(self.counts))
        for j,n in enumerate((nh,nf)):
            if n!=0:
                low,high=endpoints[j:j+2]
                ordered=np.argsort(self.voltage_V[low:high],kind="stable")
                if n*initial_current<0:
                    ordered=ordered[::-1]
                active[low+ordered[:abs(n)]]=np.sign(n)
        return active

    def stamp(self, active, dt_s):
        n=1 if self.detailed else np.asarray(self.counts)
        r=dt_s/(2*self.csm_F)
        history=self.voltage_V+r*self.old_charge_A
        return float(active@history),float(r*np.sum(active**2/n))

    def commit(self, i_arm, active, dt_s):
        n=1 if self.detailed else np.asarray(self.counts)
        charge=i_arm*active/n
        self.voltage_V+=dt_s/(2*self.csm_F)*(self.old_charge_A+charge)
        self.old_charge_A=charge

    def group_means(self):
        if not self.detailed:
            return self.voltage_V.copy()
        k=self.counts[0]
        return np.array([self.voltage_V[:k].mean(),self.voltage_V[k:].mean()])

    def energy_J(self):
        n=1 if self.detailed else np.asarray(self.counts)
        return float(.5*self.csm_F*np.sum(self.voltage_V**2*n))

    def change_level(self, detailed):
        if detailed==self.detailed:
            return
        if detailed:
            self.voltage_V=np.repeat(self.voltage_V,self.counts)
            self.old_charge_A=np.repeat(self.old_charge_A,self.counts)
        else:
            k=self.counts[0]
            self.voltage_V=self.group_means()
            self.old_charge_A=np.array([self.old_charge_A[:k].mean(),self.old_charge_A[k:].mean()])
        self.detailed=detailed

def series_rl_step(effort_V, history_V, companion_ohm, dt_s, r_ohm, inductance_H,
                   old_i_A, old_inductor_V):
    """One trapezoidal step coupling an arm companion to series R–L."""
    Rl=2*inductance_H/dt_s
    i=(effort_V-history_V+Rl*old_i_A+old_inductor_V)/(Rl+r_ohm+companion_ohm)
    v_arm=history_V+companion_ohm*i
    v_inductor=effort_V-r_ohm*i-v_arm
    return i,v_inductor,v_arm
