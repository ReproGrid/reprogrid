"""Small-signal bandwidth of the disturbance-estimate channel in the published SPMSM ESO."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DESIGN_HZ = 100.0
SAMPLE_S = 100e-6
A = 2 * np.sqrt(2) * np.pi * DESIGN_HZ
B = 2 * np.pi * DESIGN_HZ**2
HALF_POWER = 1 / np.sqrt(2)

def response_hz(frequency, period, gain_scale=1.0):
    # z - 1 replaces T*s in the paper's forward Euler update.
    s = 2j * np.pi * np.asarray(frequency)
    rate = s if period == 0 else np.expm1(period * s) / period
    return gain_scale*B / (rate**2 + A*rate + gain_scale*B)

def cutoff(period, gain_scale):
    return brentq(lambda hz: abs(response_hz(hz, period, gain_scale)) - HALF_POWER, 1., 800.)

def inverse(hz, period):
    return brentq(lambda scale: abs(response_hz(hz, period, scale))-HALF_POWER, 0.1, 20.)

def time_domain(hz):
    samples = np.arange(12000)
    u = np.cos(2*np.pi*hz*SAMPLE_S*samples)
    e = f = 0.
    output = np.empty(len(u))
    for k, force in enumerate(u):
        output[k] = f
        e, f = e + SAMPLE_S*(-A*e + f - force), f - SAMPLE_S*B*e
    selection = samples[-8000:]
    carrier = np.exp(-2j*np.pi*hz*SAMPLE_S*selection)
    return np.dot(carrier,output[selection]) / np.dot(carrier,u[selection])

def main():
    period_grid = np.linspace(25e-6,200e-6,176)
    lo, center, hi = [np.array([inverse(hz,t) for t in period_grid]) for hz in (98.,100.,102.)]
    periods = [0.,50e-6,SAMPLE_S,200e-6]
    rows = [{'period_us': t*1e6,'cutoff_hz':cutoff(t,1.),'gain_at_100Hz_dB':20*np.log10(abs(response_hz(100,t))),
             'conditional_beta2_multiplier_98_100_102Hz':[inverse(h,t) for h in (98.,100.,102.)]} for t in periods]
    freq_grid=np.geomspace(1,500,600)
    magnitude=20*np.log10(abs(response_hz(freq_grid,SAMPLE_S)))
    simulated=time_domain(100.)
    residual=abs(simulated-response_hz(100,SAMPLE_S))
    assert residual<1e-12
    eigenvalues=np.linalg.eigvals(np.eye(2)+SAMPLE_S*np.array([[-A,1],[-B,0]]))
    assert max(abs(eigenvalues))<1
    result={'doi':'10.1109/TIE.2021.3095816','channel':'lumped disturbance to estimated disturbance; fixed input gain, decoupled axis, zero initial perturbation',
      'inputs':{'design_Hz':DESIGN_HZ,'Ts_s':SAMPLE_S,'Ld_H':0.0057,'Lq_H':0.0057,'beta1':-A,'beta2':-B},
      'registered_comparisons':[
        {'source':'Section IV and Fig. 6, manuscript p. 6','quantity':'inverse inductance','unit':'1/H','reference':175,'model':1/.0057,'absolute_tolerance':2,'passes':bool(abs(1/.0057-175)<=2)},
        {'source':'Eq. (21), manuscript p. 5, design setting on p. 6','quantity':'continuous half-power bandwidth','unit':'Hz','reference':100,'model':rows[0]['cutoff_hz'],'absolute_tolerance':2,'passes':bool(abs(rows[0]['cutoff_hz']-100)<=2)}],
      'discretization_check':{'source':'Eq. (26) and Table II','sampled_cutoff_Hz':rows[2]['cutoff_hz'],'original_100Hz_band_satisfied':bool(abs(rows[2]['cutoff_hz']-100)<=2),'dt_poles_real_imag':[[float(z.real),float(z.imag)] for z in sorted(eigenvalues,key=lambda z: z.real)]},
      'sensitivity':rows,'independent_check':{'method':'100 Hz sinusoidal excitation of the Euler state recurrence, directly estimated complex gain after transient','gain_real_imag':[simulated.real,simulated.imag],'complex_gain_absolute_difference':residual}}
    (ROOT/'results').mkdir(exist_ok=True); (ROOT/'figures').mkdir(exist_ok=True)
    (ROOT/'results/bandwidth.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    np.savetxt(ROOT/'results/conditional_gain_interval.csv',np.column_stack((period_grid*1e6,lo,center,hi)),delimiter=',',fmt='%.9g',header='sample_us,min_scale_98Hz,central_scale_100Hz,max_scale_102Hz',comments='')
    fig,axs=plt.subplots(1,2,figsize=(11.2,4.1),layout='constrained')
    ax=axs[0];ax.semilogx(freq_grid,magnitude,lw=2.7,color='#006a78',label='Printed gains · sampled')
    at_table=inverse(100,SAMPLE_S)
    ax.semilogx(freq_grid,20*np.log10(abs(response_hz(freq_grid,SAMPLE_S,at_table))),lw=1.9,color='#b05a25',label='Conditional gain ×%.3f'%at_table)
    ax.axhline(20*np.log10(HALF_POWER),lw=.9,color='#667788',ls=':');ax.axvspan(98,102,color='#d4ad36',alpha=.33)
    for hz,clr in ((rows[2]['cutoff_hz'],'#006a78'),(100,'#b05a25')):
        ax.scatter(hz,20*np.log10(HALF_POWER),s=28,color=clr,zorder=4)
    ax.annotate('12.274 Hz',(rows[2]['cutoff_hz'],-3.01),xytext=(4,-19),textcoords='offset points',color='#005361')
    ax.set(title='Disturbance channel at 100 µs',xlabel='Frequency (Hz)',ylabel='Magnitude (dB)',ylim=(-43,4));ax.legend(loc='lower left',frameon=False,fontsize=9)
    ax=axs[1];ax.fill_between(period_grid*1e6,lo,hi,color='#edd6b6',label='98–102 Hz tolerance band');ax.plot(period_grid*1e6,center,color='#a65321',lw=2.1,label='100 Hz target')
    ax.axvline(SAMPLE_S*1e6,color='#778896',ls=':',lw=1);ax.scatter(100,at_table,color='#623618',zorder=4);ax.annotate('6.012× at 100 µs',(100,at_table),xytext=(10,12),textcoords='offset points')
    ax.set(title='Gain required with the first coefficient fixed',xlabel='Euler sample period (µs)',ylabel='Multiplier on the printed second coefficient');ax.legend(loc='lower left',frameon=False,fontsize=9)
    for ax in axs:ax.grid(axis='y',alpha=.17);ax.spines[['top','right']].set_visible(False)
    fig.savefig(ROOT/'figures/observer_bandwidth.png',dpi=160,metadata={'Software':'ReproGrid'});plt.close(fig)
if __name__=='__main__':main()
