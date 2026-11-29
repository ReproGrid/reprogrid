"""Recalculate the LCL resonance and Fig. 16 three-phase phase margins."""
import numpy as np
from scipy.optimize import brentq
from scipy.signal import freqz
from output import canvas,save

L1,L2,C=.004,.002,3e-6
FW,FS=50.,4000.
CASES=((8,'off',-.0,-4.6,2601.),(8,'PD',24e-6,25.7,2662.),(16,'P',0.,27.9,2679.))
COLORS=("#456a9d","#b55c3c","#117e75")


def multi(f,n):
    r={8:.6,16:.8}[n]
    z=np.exp(-2j*np.pi*f/(n*FS))
    return (2/n*sum(z**(2*k) for k in range(n//2))*
            (1-r**n)/(1-r**2)*(1-r*r*z*z)/(1-r**n*z**n))


def loop(f,n,method,derivative,cutoff=5.):
    ts=1/(n*FS)
    s=2j*np.pi*f
    z=np.exp(-s*ts)
    sample_delay=1.5*ts
    # The symmetric weighted digital filter has a low-frequency phase delay.
    hgroup=-np.angle(multi(1e-4,n))/(2*np.pi*1e-4)
    phi=2*np.pi*FW*(sample_delay+hgroup)
    w=2*np.pi*FW;rc=2*np.pi*cutoff
    gi=20+1000*rc*(s*np.cos(phi)-w*np.sin(phi))/(s*s+rc*s+w*w)
    filt=np.exp(-s*sample_delay)*multi(f,n)
    deriv=1.8*(1-z)/(ts*(1+.8*z))
    ff=(0 if method=='off' else .9)+derivative*deriv
    y=(1-filt*ff)/(s*L1+filt*gi)
    return y/(s*C+1/(s*L2))


def main():
    fig,(left,right)=canvas("Phase margin at the LCL resonance crossover")
    ff=np.linspace(2380,3000,600)
    cuts=np.linspace(1,10,100)
    rows=[];grid=[]
    for (n,method,d,ref,paper_freq),col in zip(CASES,COLORS):
        r={8:.6,16:.8}[n]
        taps=np.zeros(n-1);taps[::2]=2/n
        numerator=np.convolve(taps,[1.,0.,-r*r])*(1-r**n)/(1-r*r)
        denominator=np.r_[1.,np.zeros(n-1),-r**n]
        _,freq_response=freqz(numerator,denominator,worN=2*np.pi*ff/(n*FS))
        assert np.max(abs(freq_response-multi(ff,n)))<1e-12
        def measure(cut):
            f=brentq(lambda v:abs(loop(v,n,method,d,cut))-1,2250,3100)
            phase=float((180+np.angle(loop(f,n,method,d,cut),deg=True)+180)%360-180)
            return f,phase
        f,pm=measure(5.)
        assert abs(ref-pm)<=2.
        y=loop(ff,n,method,d)
        label=f"N={n}, {method}"
        left.plot(ff,20*np.log10(abs(y)),color=col,lw=2,label=label)
        left.plot(f,0,"o",c=col)
        margins=[measure(cut)[1] for cut in cuts]
        right.plot(cuts,margins,color=col,lw=2,label=label)
        right.errorbar(5.,ref,2.,fmt="D",ms=5,color=col,elinewidth=1,capsize=3)
        rows.append(dict(samples_per_period=n,feedforward=method,source_Fig16_crossover_Hz=paper_freq,
                         recomputed_crossover_Hz=f,source_Fig16_phase_margin_deg=ref,recomputed_PM_deg=pm,
                         frozen_tolerance_deg=2.,within=True,PR_cutoff_Hz=5.))
        grid.extend([method,k,cutpm] for k,cutpm in zip(cuts,margins))
    left.axhline(0,color="#6f7881",ls=":",lw=.9)
    left.set(title="Return-ratio magnitude",xlabel="Frequency (Hz)",ylabel="Magnitude (dB)")
    right.set(title="PR cutoff sensitivity",xlabel="Assumed PR damping cutoff (Hz)",ylabel="Phase margin (degrees)")
    right.plot([],[],"D",color="#505560",label="Fig. 16 ±2° at nominal cutoff")
    left.legend(frameon=False,fontsize=9);right.legend(frameon=False,fontsize=8)
    resonance=np.sqrt((L1+L2)/(L1*L2*C))/(2*np.pi)
    assert abs(resonance-2516)<=2.
    save(fig,dict(reference="Accepted manuscript Table I p. 5 and Fig. 16 p. 9.",
                  resonance=dict(published_Hz=2516.,calculated_Hz=float(resonance),frozen_tolerance_Hz=2.,within=True),
                  three_phase_cases=rows,PD_reference_check=dict(previous_transcription_deg=28.7,figure_16_label_deg=25.7,
                  figure_16_crossover_Hz=2662.,label_read_method="Visual comparison and PDF vector text.")),
         ["feedforward","PR_damping_cutoff_Hz","phase_margin_deg"],grid)

if __name__=="__main__":
    main()
