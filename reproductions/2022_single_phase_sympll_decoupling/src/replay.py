"""Close the PCC-aligned steady operating point before computing loop gain."""
import numpy as np
from scipy.optimize import brentq
from output import canvas,save

W=100*np.pi
VG=110*np.sqrt(2.)
CURRENT=20.
L1,L2,C,TS=.001,.0006,5e-6,50e-6
INDUCTANCES=(.009,.011)
SOURCE=(146.,116.)
TOL=5.


def pcc_voltage(lg):
    # The real axis is the PCC voltage and injected current. Zg is purely inductive.
    return np.sqrt(VG**2-(W*lg*CURRENT)**2)


def feedthrough(s,voltage):
    # Symmetric magnitude and phase tracking leaves only the central frequency term.
    quadrature=2*.707*W**2/(s*s+2*.707*W*s+W**2)
    def pll(z):
        return (2.4*z+158.6)/(z*z+voltage*(2.4*z+158.6))
    return CURRENT/2*(pll(s-1j*W)*(1+1j*quadrature)+pll(s+1j*W)*(1-1j*quadrature))


def admittance(frequency,voltage,nodal=False):
    s=2j*np.pi*frequency
    d=np.exp(-s*TS)*(-np.expm1(-s*TS))/(s*TS)
    controller=d*(6.9+11941*s/(s*s+W*W))
    h=feedthrough(s,voltage)
    if nodal:
        # Unit PCC excitation, local current setpoint h amps and negative
        # grid-current output define the admittance sign in the published diagram.
        mat=[[-1,s*L1,1,0],[0,0,1,-s*L2],[0,1,-s*C,-1],[1,0,0,controller]]
        return -np.linalg.solve(mat,[0,1,0,controller*h])[3]
    denominator=L1*L2*C*s**3+(L1+L2)*s+controller
    return (1+L1*C*s*s-h*controller)/denominator


def crossover(lg,v,grid):
    loop=lambda f:2j*np.pi*f*lg*admittance(f,v)
    margins=abs(loop(grid))-1
    k=np.flatnonzero(np.signbit(margins[1:])!=np.signbit(margins[:-1]))[0]
    f=brentq(lambda x:abs(loop(x))-1,grid[k],grid[k+1])
    pm=180-np.angle(loop(f),deg=True)%360
    return f,float(pm)


def main():
    fig,(left,right)=canvas("How the PCC operating voltage shifts the first crossover")
    display=np.geomspace(60,280,400)
    full=np.geomspace(.01,2000,2600)
    sweep=[]
    counts=[]
    for lg,src,col in zip(INDUCTANCES,SOURCE,("#177c76","#ac593a")):
        v=pcc_voltage(lg)
        vg_phasor=v-1j*W*lg*CURRENT
        assert abs(abs(vg_phasor)-VG)<1e-10
        f,pm=crossover(lg,v,full)
        fb,pb=crossover(lg,VG,full)
        err=max(abs(admittance(t,v)-admittance(t,v,True)) for t in display)
        assert err<1e-9 and abs(f-src)<=TOL
        counts.append(dict(grid_inductance_mH=lg*1e3,source_peak_V=VG,corrected_PCC_peak_V=v,
                           source_Fig14_Hz=src,original_tolerance_Hz=TOL,
                           earlier_fixed_voltage_Hz=fb,earlier_fixed_voltage_PM_deg=pb,
                           recalculated_Hz=f,phase_margin_deg=pm,within=True,max_nodal_delta_S=float(err)))
        db=20*np.log10(abs(2j*np.pi*display*lg*admittance(display,v)))
        left.plot(display,db,color=col,lw=2.3,label=f"{lg*1e3:.0f} mH · {v:.1f} V peak")
        left.scatter(f,0,color=col,s=45,zorder=3)
    left.axhline(0,color="#495a67",ls=":",lw=.9)
    left.set(title="Return ratio at the corrected operating points",xlabel="Frequency (Hz)",ylabel="Magnitude (dB)")
    for lg in np.linspace(.008,.012,121):
        v=pcc_voltage(lg)
        f,pm=crossover(lg,v,full)
        fb,_=crossover(lg,VG,full)
        sweep.append([lg*1e3,v,f,pm,fb])
    arr=np.array(sweep)
    right.plot(arr[:,0],arr[:,2],color="#147d76",lw=2.5,label="PCC operating voltage")
    right.plot(arr[:,0],arr[:,4],color="#485f82",ls="--",lw=1.7,label="Fixed grid-source voltage")
    right.errorbar(np.array(INDUCTANCES)*1e3,SOURCE,TOL,fmt="D",ms=5,elinewidth=1.5,capsize=4,
                   color="#ac593a",label="Fig. 14 ±5 Hz")
    right.set(title="First gain crossover",xlabel="Grid inductance (mH)",ylabel="Frequency (Hz)")
    for ax in (left,right): ax.legend(frameon=False,fontsize=9)
    save(fig,dict(source="Table I, Fig. 7 (p. 5); Fig. 11 (p. 7); Fig. 14 (p. 8).",grid_voltage_rms_V=110.,
                  grid_current_peak_A=CURRENT,power_factor_angle_rad=0,grid_frequency_Hz=50.,
                  held_results=counts),["grid_L_mH","PCC_peak_V","first_crossover_Hz","phase_margin_deg","fixed_source_voltage_crossover_Hz"],sweep)

if __name__=="__main__":
    main()
