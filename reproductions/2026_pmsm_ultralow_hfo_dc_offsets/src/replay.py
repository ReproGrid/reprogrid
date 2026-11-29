"""Local poles of a surface-PMSM flux observer at nonzero mechanical speed."""
import numpy as np
from scipy.optimize import brentq
from output import canvas,save

PAIRS, ZETA, BANDWIDTH = 14, .707, 30.


def matrix(rpm,bw,adaptive=False):
    speed=rpm*PAIRS*np.pi/30
    kp=2*ZETA*bw
    ki=bw*bw
    km=ki/speed if adaptive else 0.
    return np.array([[-kp,speed],[-speed+ki/speed-km,0.]])


def main():
    fig,(left,right)=canvas("Low-speed boundary of a surface-PMSM flux observer")
    rpm=np.linspace(.5,42,440); bw=np.linspace(15,45,180)
    w=PAIRS*np.pi*rpm/30
    kp=2*ZETA*bw[:,None]
    det=w[None,:]**2-bw[:,None]**2
    growth=(-kp+np.emath.sqrt(kp*kp-4*det)).real/2
    hm=left.pcolormesh(rpm,bw,growth,cmap="RdBu_r",vmin=-30,vmax=30,shading="nearest",rasterized=True)
    cb=fig.colorbar(hm,ax=left,pad=.02);cb.set_label("Rightmost pole (1/s)")
    left.contour(rpm,bw,growth,levels=[0],colors="black",linewidths=1.7)
    left.scatter(20,BANDWIDTH,c="#ffda69",s=45,edgecolor="black",label="Reported threshold")
    left.set(title="Conventional PI observer",xlabel="Mechanical speed (rpm)",ylabel="Observer natural frequency (rad/s)")
    left.legend(frameon=True,fontsize=8)
    grid=[]
    for x in rpm:
        a,b=[max(np.linalg.eigvals(matrix(x,BANDWIDTH,mode)).real) for mode in (False,True)]
        grid.append([x,a,b])
    rows=np.array(grid)
    right.axvspan(19,21,color="#e9bd58",alpha=.3,label="20 ± 1 rpm")
    right.plot(rpm,rows[:,1],color="#ab593e",lw=2,label="Conventional PI")
    right.plot(rpm,rows[:,2],color="#147d77",lw=2,label="Adaptive PI")
    right.axhline(0,color="#586575",ls=":",lw=.9)
    right.set(title="Nominal 30 rad/s bandwidth",xlabel="Mechanical speed (rpm)",ylabel="Rightmost pole (1/s)")
    right.legend(frameon=False,fontsize=9)
    cross=brentq(lambda x:max(np.linalg.eigvals(matrix(x,BANDWIDTH)).real),15,30)
    expected=BANDWIDTH*30/(np.pi*PAIRS)
    assert abs(cross-expected)<1e-11 and abs(cross-20)<=1
    # At 30 rpm, re-evaluate the constant term of the adaptive denominator.
    wm=30*PAIRS*np.pi/30
    direct=float(np.linalg.det(matrix(30,BANDWIDTH,True)))
    ki=BANDWIDTH**2
    sub=wm**2+(ki/wm)*wm-ki
    assert abs(sub-direct)<1e-10 and min(direct,2*wm**2)>0
    save(fig,dict(reference="Accepted manuscript pp. 5–7, Fig. 5, Eqs. (33), (39), (47)–(49); Tables IV–V.",
                  pole_pairs=PAIRS,damping_ratio=ZETA,observer_bandwidth_rad_s=BANDWIDTH,
                  conventional_PI_threshold=dict(source_rpm=20.,absolute_tolerance_rpm=1.,recomputed_rpm=cross,closed_form_rpm=expected,within=True),
                  adaptive_coefficients_at_30rpm=dict(electrical_rad_s=wm,state_matrix_determinant=direct,
                    substitute_into_eq47=sub,eq49_constant_as_printed=2*wm**2,same_value=False,both_positive=True)),
         ["mechanical_rpm","conventional_rightmost_pole_per_s","adaptive_rightmost_pole_per_s"],grid)

if __name__=="__main__":
    main()
