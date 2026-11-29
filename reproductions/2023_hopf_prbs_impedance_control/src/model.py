"""Thevenin AHO and a separate small-signal LCL impedance measurement."""
import numpy as np
from scipy.signal import max_len_seq
from scipy.optimize import root


def power(voltage, angle, grid, impedance):
    v = voltage*np.exp(1j*angle)
    return 3*v*((v-grid)/impedance).conjugate()


def voltage_feedforward(reference, grid, impedance):
    b = grid**2 + 2/3*np.real(reference*impedance.conjugate())
    c = abs(reference*impedance/3)**2
    return np.sqrt((b+np.sqrt(b*b-4*c))/2)


def theoretical_angle(ref, grid, impedance, terminal):
    # S Z* / 3 = U^2 - UV_g exp(j delta).
    return np.angle(terminal**2-ref*impedance.conjugate()/3)


def rhs(x, ref, base, z, psi, p, adaptation, angle_sign=1):
    V,theta = x[:2]
    inc = x[2] if len(x)==3 else 0
    w = power(V,theta,p["Vll"]/np.sqrt(3),z)-ref
    c,s = np.cos(psi),np.sin(psi)
    a = p["Kv"]*p["Ki"]/(3*p["C"])
    ep = c*w.real+s*w.imag
    eq = s*w.real+angle_sign*c*w.imag
    f = [2*p["xi"]/p["Kv"]**2*V*((base+inc)**2-V*V) - a/V*ep,
         -a/V**2*eq]
    if len(x)==3:
        f.append(adaptation*p["Kdelta"]*ep)
    return np.asarray(f)


def estimate_buffer(data, source, z, noise, rng, taps):
    n,fs = source["N"],source["fs"]
    f = np.fft.rfftfreq(n,1/fs)
    s = 2j*np.pi*f
    v_base = source["Vll"]/np.sqrt(3)
    waveform = max_len_seq(source["Nbits"],length=n,taps=taps)[0]*2-1
    command = v_base*(source["prbs_pu"]*waveform + source["fund_pu"]*np.sin(2*np.pi*source["f"]*np.arange(n)/fs))
    grid = z.real+s*(z.imag/(2*np.pi*source["f"]))
    out = grid+s*source["Lf2"]
    shunt = s*source["Cf"]/(1+s*source["Cf"]*source["Rd"])
    input_ = out+s*source["Lf1"]*(1+out*shunt)
    current = np.fft.irfft(np.fft.rfft(command)/input_,n)
    voltage = np.fft.irfft(np.fft.rfft(command)*grid/input_,n)
    perturb_i = current+rng.normal(0,noise,n)
    perturb_v = voltage+rng.normal(0,noise,n)
    window = np.hanning(n)
    iz = np.fft.rfft(window*perturb_i)
    vz = np.fft.rfft(window*perturb_v)
    mask = (f>=f[1])&(f<=data["max_freq_Hz"])&(np.abs(iz)>0.002*np.max(np.abs(iz)))
    f,iz,vz,s,grid = (a[mask] for a in (f,iz,vz,s,grid))
    ratio = vz/iz
    design = np.c_[np.ones(len(s)),s]
    weight = np.where(abs(f-source["f"])<1e-9,source["weight50"],1)
    weighted = (weight**0.5)[:,None]*design
    obs = (weight**0.5)*ratio
    constrained = np.linalg.lstsq(np.r_[weighted.real,weighted.imag],np.r_[obs.real,obs.imag],rcond=None)[0]
    literal = np.linalg.solve(design.T@(weight[:,None]*design),design.T@(weight*ratio))
    # Same period without a time window must recover Z(f) in the exact circuit.
    iz0 = np.fft.rfft(current)[mask]
    vz0 = np.fft.rfft(voltage)[mask]
    err = np.max(abs(vz0-grid*iz0))/max(1,np.max(abs(vz0)))
    return constrained,literal,np.c_[f,abs(ratio),abs(design@constrained),abs(grid)],err


def steady(ref,v,z,psi,p):
    got = root(lambda x:rhs(x,ref,v,z,psi,p,0),[v,.02])
    if not got.success:
        raise ValueError(got.message)
    return got.x
