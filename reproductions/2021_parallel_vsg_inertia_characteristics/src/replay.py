"""Compare the identical-unit common-mode solution and scope-derived event-to-endpoint rates."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
HZ=50.
H=3.
DROOP=.01
UNIT_W=5000.
STEP_W=2500.
def main():
    read=json.loads((ROOT/'results/figure_readings.json').read_text())
    load_share=STEP_W/(2*UNIT_W);tau=2*H*DROOP;fall=HZ*DROOP*load_share
    initial_rate=fall/tau
    t=np.linspace(0,1,1001);freq=-fall*(-np.expm1(-t/tau))
    w=t[1:];model=-freq[1:]/w
    r=read['window_scan'][1];droop_range=r['droop_extrema_over_these_windows_Hz_per_s']
    out={'original_check':{'quantity':'initial frequency slope magnitude','figure':'Fig. 15(a), manuscript p. 9; panel (b) shows active power',
      'printed_text_value':.16,'printed_unit':'Hz','frozen_rate_interpretation':'Hz/s','frozen_absolute_tolerance':.03,
      'model':initial_rate,'passes':bool(abs(initial_rate-.16)<=.03)},
      'model':{'half_step_load_per_unit':load_share,'time_constant_s':tau,'steady_frequency_change_Hz':-fall},
      'measurement_test':{'estimator':'pre-event frequency to endpoint secant, 2 ms centered averaging of the endpoint',
      'window_range_s':[.02,.99],'window_step_s':.001,'VSG_compatible_window_extrema_s':r['vsg_compatible_window_extrema_s'],
      'droop_range_on_same_windows_Hz_per_s':droop_range,'additional_droop_value_in_text_Hz_per_s':1.1,
      'common_window_can_reach_the_quoted_droop_value':bool(droop_range[0]<=1.1<=droop_range[1])}}
    (ROOT/'results/window_test.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    np.savetxt(ROOT/'results/model_sweep.csv',np.column_stack((w,freq[1:],model)),delimiter=',',fmt='%.9g',header='time_s,common_mode_frequency_change_Hz,event_to_endpoint_magnitude_Hz_per_s',comments='')
    fig,(ax,bx)=plt.subplots(1,2,figsize=(11.4,4.1),layout='constrained')
    examples=np.array(read['windows_s']);vsg=np.array(read['vsg_secant_Hz_per_s']);other=np.array(read['droop_secant_Hz_per_s'])
    ax.plot(t,freq*1000,lw=2.5,color='#076d75',label='Identical-unit model');ax.scatter(examples,-1000*examples*vsg,color='#bf492c',marker='D',s=27,label='VSG · figure readings',zorder=4)
    ax.set(xlabel='Time after 2.5 kW load step (s)',ylabel='Frequency change (mHz)',title='Frequency transient');ax.legend(frameon=False)
    bx.loglog(w,model,color='#076d75',lw=2.4,label='VSG model');bx.scatter(examples,vsg,marker='D',color='#bf492c',s=27,label='VSG · figure readings');bx.scatter(examples,other,facecolor='none',edgecolor='#645195',s=43,label='Droop · figure readings')
    bx.axhspan(.13,.19,color='#b4dccc',alpha=.6);bx.axhline(1.1,color='#645195',ls=':',lw=1.4);bx.text(.39,1.2,'Droop text: 1.1 Hz/s',color='#5c4584',fontsize=9)
    bx.set(xlim=(.015,1),ylim=(.09,8),xlabel='Averaging window (s)',ylabel='Event-to-endpoint |Δf| / window (Hz/s)',title='One window applied to both controllers')
    bx.legend(loc='upper right',frameon=False,fontsize=8.3)
    for axis in (ax,bx):axis.grid(axis='y',alpha=.15);axis.spines[['top','right']].set_visible(False)
    (ROOT/'figures').mkdir(exist_ok=True);fig.savefig(ROOT/'figures/common_window.png',dpi=160,metadata={'Software':'ReproGrid'});plt.close(fig)
if __name__=='__main__':main()
