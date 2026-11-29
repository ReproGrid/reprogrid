"""Independent periodic steady-state ripple of three ideal series battery cells."""
import json
import numpy as np
from scipy.optimize import brentq

def estimate(d,center,L):
    V,R,C,f=4.19,4.8,54.7e-6,20000.
    n=np.arange(1,1400);s=2j*np.pi*f*n
    coeff=V/(np.pi*n)*np.sum(np.sin(np.pi*n[:,None]*d)*np.exp(-1j*n[:,None]*center),axis=1)
    parallel=1/(1/R+s*C);i=coeff/(s*L+parallel);u=i*parallel
    spec=np.zeros(8193,complex);spec[1:len(u)+1]=u
    return [float(1000*np.sqrt(2*sum(abs(i)**2))),float(1000*np.ptp(np.fft.irfft(spec)*16384))]
def run():
    d=np.array([.75,1.20,3.00])/4
    g=np.sin(np.pi*d)
    a=np.arccos((g[2]**2-g[0]**2-g[1]**2)/(2*g[0]*g[1]))
    optimum=np.array([0,a,np.angle(-g[0]-g[1]*np.exp(1j*a))])
    L=.0003;aligned=np.pi*d
    inductances=[brentq(lambda h:estimate(d,aligned,h)[j]-v,.0002,.0004) for j,v in enumerate([103,43])]
    labels=np.deg2rad([28.6,-71.8,231.3])
    return dict(physical_parameters={'cell_V':4.19,'duties':d.tolist(),'L_series_H':L,'R_ohm':4.8,'C_F':54.7e-6,'f_Hz':20000},
      metrics=['RMS current ripple (mA)','peak-to-peak output voltage (mV)'],
      exact_aligned_nominal=estimate(d,aligned,L),ideal_fundamental_null=estimate(d,optimum,L),
      figure7_phase_readings={'as_delayed_rising_edge':estimate(d,labels+np.pi*d,L),
                              'as_advanced_clock_phase':estimate(d,-labels+np.pi*d,L),
                              'as_weighted_center':estimate(d,labels,L)},
      source_simulation={'aligned':[103,43],'after_phase_control':[26,6]},
      inductance_required_to_match_each_initial_metric_mH=[v*1000 for v in inductances],
      both_metrics_at_those_inductances=[estimate(d,aligned,v) for v in inductances],
      interpretation='Initial in-phase case gives two independent implied inductances. The optimum uses geometric cancellation of the first harmonic and the entire spectrum for ripple. This periodic prediction does not estimate controller convergence time.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
