"""Three switching cells: restore the two Fig. 7 phase conditions."""
import numpy as np
from scipy.linalg import expm
from output import canvas,save

DUTY=np.array([.75,1.20,3.00])/4.
T=1/20000
L,C,R,V=300e-6,54.7e-6,4.8,4.19
TOLERANCES=np.array([4.,2.])


def complex_series(phases):
    n=np.arange(1,1501)
    turn_on=-np.deg2rad(phases)
    voltage=V*np.sum(np.sin(np.pi*n[:,None]*DUTY)*
                     np.exp(-1j*n[:,None]*(turn_on+np.pi*DUTY)),axis=1)/(np.pi*n)
    s=2j*np.pi*n/T; output=1/(1/R+s*C)
    currents=voltage/(s*L+output)
    samples=16384
    v=np.fft.irfft(np.r_[0.,currents*output],n=samples)*samples
    return np.array([1000*np.sqrt(2*np.sum(abs(currents)**2)),1000*np.ptp(v)])


def time_domain(phases):
    # Independently integrate each constant source-voltage segment in periodic steady state.
    on=(-np.array(phases)/360)%1
    off=(on+DUTY)%1
    edges=np.unique(np.r_[0,1,on,off])
    A=np.array([[0.,-1/L],[1/C,-1/(R*C)]])
    limits=[];total_f=np.eye(2);bias=np.zeros(2)
    for left,right in zip(edges,edges[1:]):
        gates=(((left+right)/2-on)%1)<DUTY
        equilibrium=np.array([1/R,1])*V*sum(gates)
        F=expm(A*T*(right-left));b=(np.eye(2)-F)@equilibrium
        bias=F@bias+b;total_f=F@total_f
        limits.append((left,right,F,b,equilibrium))
    state=np.linalg.solve(np.eye(2)-total_f,bias)
    phase=np.arange(4096)/4096.
    out=np.empty((len(phase),2))
    vals,vec=np.linalg.eig(A)
    for left,right,F,b,equilibrium in limits:
        select=(phase>=left)&(phase<right)
        ts=(phase[select]-left)*T
        out[select]=equilibrium+(np.exp(ts[:,None]*vals)*np.linalg.solve(vec,state-equilibrium)) .dot(vec.T).real
        state=F@state+b
    i,u=out.T
    return phase*T,np.column_stack([i-i.mean(),u-u.mean()])*1000,np.array([np.std(i),np.ptp(u)])*1000


def main():
    fig,(left,right)=canvas("Three-cell switching ripple before and after phase balancing")
    records=[];sweep=[]
    for kind,ph,src,col in [('before',[0.,20.,111.],[103.,43.],"#b2643c"),
                             ('after',[28.6,-71.8,231.3],[26.,6.],"#147d77")]:
        rs=complex_series(ph); ts,y,by_steps=time_domain(ph)
        assert np.max(abs(rs-by_steps))<.02 and np.all(abs(rs-np.array(src))<=TOLERANCES)
        records.append(dict(condition=kind,phase_advance_deg=ph,source_ripple_mArms_mVpp=src,
                            frequency_solution=rs.tolist(),independent_event_solution=by_steps.tolist(),
                            tolerance_mA_mV=TOLERANCES.tolist(),within=[True,True]))
        for j,ax in enumerate((left,right)):
            ax.plot(np.r_[ts,ts+T]*1e6,np.tile(y[:,j],2),color=col,lw=2,
                    label=f"{kind.title()} · {rs[j]:.1f} "+("mA RMS" if j==0 else "mV pp"))
        sweep.extend([kind,tt*1e6,ic,vc] for tt,(ic,vc) in zip(ts,y))
    left.set(xlabel="Time (µs)",ylabel="AC inductor current (mA)",title="Current over two PWM periods")
    right.set(xlabel="Time (µs)",ylabel="AC capacitor voltage (mV)",title="Voltage over two PWM periods")
    for ax in (left,right): ax.legend(frameon=False,fontsize=9)
    save(fig,dict(reference="Table I and Fig. 7, accepted manuscript p. 6. Section VIII sets the capacity base to 4 Ah.",
                  series_L_H=L,load_R_ohm=R,load_C_F=C,nominal_cell_V=V,duty_cycles=DUTY.tolist(),cases=records,
                  earlier_assumed_coincident_rising_edges=complex_series([0,0,0]).tolist(),
                  independent_readback_of_published_current_insets_mArms=[102.863,25.228]),
         ["condition","time_us","AC_current_mA","AC_output_voltage_mV"],sweep)
if __name__=="__main__":
    main()
