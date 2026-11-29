"""Tooth-coil winding phasors and periodic Maxwell pressure selection."""

import numpy as np


def star_of_slots(slots,pairs):
    angle=np.arange(slots)*2*np.pi/slots
    elec=np.exp(1j*pairs*angle)
    coils=elec-np.roll(elec,-1)
    phase_axes=np.exp(2j*np.pi*np.arange(3)/3)
    phase_sign=np.r_[np.ones(3),-np.ones(3)]
    candidates=[]
    for b in np.arange(721)*np.pi/2160:
        axes=np.r_[phase_axes,-phase_axes]*np.exp(1j*b)
        assignments=np.argmax((coils[:,None]*np.conj(axes)).real,axis=1)
        phases=assignments%3
        if not np.array_equal(np.bincount(phases,minlength=3),np.full(3,slots//3)):
            continue
        signs=phase_sign[assignments]
        sums=np.array([np.sum(coils[phases==k]*signs[phases==k]) for k in range(3)])
        kw=abs(sums)/(2*slots/3)
        if np.ptp(kw)<1e-10:
            candidates.append((kw.mean(),assignments,sums))
    if not candidates:
        raise ArithmeticError('No balanced winding for the given tooth/pole pair')
    kw,assignments,sums=max(candidates,key=lambda row:row[0])
    starts=np.r_[phase_axes,-phase_axes][assignments]
    return kw,starts,sums,assignments


def phasor_factor_independent(slots,pairs):
    # All voltage star phasors have equal magnitude for a uniform coil pitch.
    # Sort against one phase axis and average the periodic distance to nearest
    # 60-degree belt. No reference to the phase table or chosen winding.
    ph=np.angle(np.exp(2j*np.pi*pairs*np.arange(slots)/slots))
    axis=np.linspace(0,np.pi/3,12001)
    representatives=np.mod(ph[:,None]-axis+np.pi/6,np.pi/3)-np.pi/6
    distribution=np.max(np.mean(np.cos(representatives),axis=0))
    return abs(np.sin(np.pi*pairs/slots))*distribution


def mmf_coefficients(winding,p,limit,radius,opening):
    n=len(winding)
    phases=2*np.pi*np.arange(n)/n
    sides=winding-np.roll(winding,1)
    orders=np.arange(1,limit+1)
    spectrum=np.abs(np.exp(-1j*orders[:,None]*phases[None,:])@sides)
    reverse=np.abs(np.exp(1j*orders[:,None]*phases[None,:])@sides)
    mmf=np.hypot(spectrum,reverse)/orders
    use=spectrum>reverse
    direction=np.where(use,1,-1)
    direction*=direction[p-1]
    correction=np.sinc(orders*opening/(2*np.pi*radius))
    return (mmf/mmf[p-1],abs(correction)*mmf/(mmf[p-1]*abs(correction[p-1])),
            direction,sides)


def verify_fft(sides,n_max):
    n=len(sides)
    resolution=4096*n
    waveform=np.repeat(np.cumsum(sides),resolution//n)
    numerical=np.fft.fft(waveform)[1:n_max+1]/resolution
    orders=np.arange(1,n_max+1)
    numerical*=np.sinc(orders/resolution)
    expected=np.exp(-2j*np.pi*orders[:,None]*np.arange(n)/n)@sides/(2j*np.pi*orders)
    return np.max(abs(abs(numerical)-abs(expected)))


def slot_pressure_orders(q,p,epsilon):
    scale=4096
    angles=2*np.pi*np.arange(scale)/scale
    pressure=(np.cos(p*angles)*(1+epsilon*np.cos(q*angles)))**2
    coef=np.abs(np.fft.rfft(pressure))/scale
    return np.flatnonzero(coef>1e-11)
