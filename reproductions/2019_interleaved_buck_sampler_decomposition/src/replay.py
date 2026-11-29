"""Rebuild the interleaved sampler and test which operating conditions explain Table II."""
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import expm
from scipy.optimize import root

ROOT = Path(__file__).resolve().parents[1]
PERIOD = 1/75000.
SELF_L, MUTUAL_L, OUTPUT_L, COPPER_R = 185.4e-6, 184.4e-6, 5.4e-6, .029

def plant(cap_uF):
    m = np.array([[SELF_L+OUTPUT_L, OUTPUT_L-MUTUAL_L],
                  [OUTPUT_L-MUTUAL_L, SELF_L+OUTPUT_L]])
    inverse = np.linalg.inv(m)
    combined = np.zeros((5,5))
    combined[:2,:2] = -COPPER_R * inverse @ np.ones((2,2))
    combined[:2,2] = -inverse @ np.ones(2)
    combined[2,:3] = np.array([1.,1.,-1./1.8])/(cap_uF*1e-6)
    combined[:2,3:] = 400.*inverse
    return combined

def cycle(delay,cap_uF):
    # State at the phase-1 sample: two winding currents, capacitor voltage,
    # two held commands, two PI integrators, last request by phase 2.
    events = {0.:['sample_0'], .5:['sample_1'], 1.:[]}
    events.setdefault(delay,[]).append('apply_0')
    if delay < .5:
        events.setdefault(.5+delay,[]).append('apply_1')
    else:
        events.setdefault(delay-.5,[]).append('previous_1')
    combined=plant(cap_uF)
    schedule=[];last=0.
    for time,actions in sorted(events.items()):
        transition=expm(combined*((time-last)*PERIOD))
        schedule.append((transition[:3,:3],transition[:3,3:],actions));last=time
    def advance(state,reference):
        x=state[:3].copy();held=state[3:5].copy();memory=state[5:7].copy()
        requested=np.zeros(2)
        for free,drive,actions in schedule:
            x=free@x + drive@held
            for action in actions:
                if action.startswith('sample'):
                    i=int(action[-1]);error=reference-x[i]
                    memory[i]+=50.*PERIOD*error
                    requested[i]=50.*PERIOD*error+memory[i]
                elif action=='previous_1':
                    held[1]=state[7]
                else:
                    i=int(action[-1]);held[i]=requested[i]
        return np.r_[x,held,memory,requested[1]]
    return np.column_stack([advance(s,0.) for s in np.eye(8)]),advance(np.zeros(8),1.)

def modes(delay,cap):
    matrix,_=cycle(delay,cap)
    complex_poles=[z for z in np.linalg.eigvals(matrix) if z.imag>1.e-5]
    # Identify the least damped high-frequency branch; a short-memory pole can
    # also become complex above a half-period delay, far inside the unit circle.
    low=min(complex_poles,key=np.angle)
    high=max((z for z in complex_poles if np.angle(z)/(2*np.pi*PERIOD)>5000.),key=abs)
    return low,high

def oscillation(z):return float(np.angle(z)/(2*np.pi*PERIOD))
def natural(z):return float(abs(np.log(z))/(2*np.pi*PERIOD))

def readings(delay,cap):
    low,high=modes(delay,cap);mat,inp=cycle(delay,cap);state=np.zeros(len(inp))
    response=[]
    for _ in range(450):
        response.append(state[0]);state=mat@state+inp
    rise=(np.flatnonzero(np.array(response)>=.9)[0]-np.flatnonzero(np.array(response)>=.1)[0])*PERIOD*1e6
    return {'low_oscillation_Hz':oscillation(low),'high_oscillation_Hz':oscillation(high),
            'high_natural_Hz':natural(high),'high_pole_real_imag':[high.real,high.imag],
            'phase1_10_to_90_percent_rise_us':float(rise)}

def main():
    pole=.180+.872j
    def residual(params):
        _,high=modes(float(params[0]),float(params[1]))
        return [high.real-pole.real,high.imag-pole.imag]
    fit=root(residual,[.45,24.5]);assert fit.success and max(abs(np.array(residual(fit.x))))<1e-8
    delay,cap=(float(x) for x in fit.x)
    nominal=readings(.5,26.);inferred=readings(delay,cap)
    delays=np.linspace(.05,.95,91);caps=np.linspace(22.,29.,57)
    high_grid=np.array([[oscillation(modes(d,c)[1]) for d in delays] for c in caps])
    ridx=np.argmin(abs(caps-26));max_nominal=float(np.max(high_grid[ridx]))
    sampled_delay=float(delays[np.argmax(high_grid[ridx])]);assert max_nominal<16100.
    references=[('low_oscillation_Hz',1160.,25.),('high_oscillation_Hz',16400.,300.),('phase1_10_to_90_percent_rise_us',500.,55.)]
    results={'source':'Table I components, Table II interleaved poles at 400 V, 1.8 ohm, Kp=50T and Ki=50; Fig. 7(a) step criterion',
    'nominal':nominal,'reported_pole_to_frequency':{'real_imag':[pole.real,pole.imag],'oscillation_Hz':oscillation(pole),'natural_Hz':natural(pole)},
    'registered':[{ 'quantity':name,'reference':ref,'absolute_tolerance':tol,'recalculation':nominal[name],'passes':abs(nominal[name]-ref)<=tol} for name,ref,tol in references],
    'delay_sweep_at_26uF':{'fraction_of_period':[.05,.95],'step':.01,'maximum_oscillation_Hz_on_grid':max_nominal,'maximizing_delay_on_grid':sampled_delay},
    'conditional_inverse_from_single_high_complex_pole':{'fitted_delay_fraction':delay,'fitted_capacitance_uF':cap,'recalculation':inferred,
    'held_out_low_and_rise_within_original_bands':abs(inferred['low_oscillation_Hz']-1160)<=25 and abs(inferred['phase1_10_to_90_percent_rise_us']-500)<=55}}
    (ROOT/'results/timing.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')
    c,d=np.meshgrid(caps,delays,indexing='ij')
    np.savetxt(ROOT/'results/timing_sweep.csv',np.column_stack((d.ravel(),c.ravel(),high_grid.ravel())),fmt='%.8g',delimiter=',',header='update_delay_over_period,capacitance_uF,damped_high_mode_Hz',comments='')
    fig,(left,right)=plt.subplots(1,2,figsize=(11.5,4.1),layout='constrained')
    chart=left.contourf(delays,caps,high_grid/1000,levels=23,cmap='viridis')
    lines=left.contour(delays,caps,high_grid/1000,levels=[16.1,16.4,16.7],colors='white',linewidths=.85)
    left.clabel(lines,fmt='%.1f',fontsize=8)
    left.scatter([.5,delay],[26,cap],c=['#c83a16','#ffe69c'],edgecolor='#353535',s=44)
    left.annotate('Table I',(.5,26),xytext=(5,5),textcoords='offset points',color='white')
    left.annotate('Pole fit',(delay,cap),xytext=(4,-14),textcoords='offset points',color='white')
    left.set(xlabel='Duty-update delay / period',ylabel='Output capacitance (µF)',title='Damped high-mode frequency');fig.colorbar(chart,ax=left,label='kHz')
    right.plot(delays,high_grid[ridx]/1000,color='#077881',lw=2.5,label='Damped frequency, 26 µF')
    right.plot(delays,[natural(modes(d,26.)[1])/1000 for d in delays],color='#9b5a22',ls='--',lw=1.8,label='Natural frequency, 26 µF')
    right.axhspan(16.1,16.7,color='#d5dbc0',alpha=.65,label='Original 16.4 ± 0.3 kHz')
    right.axvline(.5,color='#737d83',ls=':');right.set(xlabel='Duty-update delay / period',ylabel='Frequency (kHz)',title='Delay sensitivity at the tabulated capacitance')
    right.legend(frameon=False,fontsize=8);right.spines[['top','right']].set_visible(False)
    fig.savefig(ROOT/'figures/timing_and_capacitance.png',dpi=160,metadata={'Software':'ReproGrid'});plt.close(fig)
if __name__=='__main__':main()
