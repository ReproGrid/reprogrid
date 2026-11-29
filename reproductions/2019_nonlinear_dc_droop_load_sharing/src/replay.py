"""Current sharing near the voltage limit of two identical DC sources."""
import numpy as np
from scipy.optimize import brentq

from output import canvas, save

IR, DV = 25., 20.
COLORS = ("#2b6da5","#198479")


def normalized_current(r,law):
    ratio=IR*r/DV
    if law=="Linear":
        return 1+1/(1+ratio)
    return 1+1/np.sqrt(1+ratio**2)


def solve_load_bus(r,law):
    def vdroop(i):
        q=i/IR
        return DV*q if law=="Linear" else DV*(1-np.sqrt(max(0,1-q*q)))
    return 1+brentq(lambda i:vdroop(i)+i*r-DV,0,IR)/IR


def main():
    figure,(left,right)=canvas("Feeder resistance and the 380 V load limit")
    resistance=np.linspace(0,.45,401)
    rows,grid=[],[]
    for i,(law,ref,color) in enumerate(zip(("Linear","Elliptic"),(1.76,1.96),COLORS)):
        calc=normalized_current(.2,law)
        check=solve_load_bus(.2,law)
        assert abs(check-calc)<1e-10
        ref_tol=.025
        rlo,rhi=[brentq(lambda r:normalized_current(r,law)-target,0,1) for target in (ref+ref_tol,ref-ref_tol)]
        rinv=brentq(lambda r:normalized_current(r,law)-ref,0,1)
        result=normalized_current(resistance,law)
        grid.extend(zip([law]*len(resistance),resistance,result))
        left.plot(resistance,result,lw=2.5,color=color,label=law)
        left.fill_between([rlo,rhi],ref-ref_tol,ref+ref_tol,color=color,alpha=.17)
        left.plot(.2,calc,"o",color=color)
        right.plot([rlo,rhi],[i,i],lw=11,c=color,solid_capstyle="butt")
        right.plot(rinv,i,marker="D",mec="white",color=color)
        rows.append(dict(law=law, source_pu=ref,recomputed_at_0p2_ohm_pu=calc,
                         tolerance_pu=ref_tol,within=bool(abs(calc-ref)<=ref_tol),
                         inferred_R_for_central_label_ohm=rinv, compatible_R_ohm=[rlo,rhi],
                         at_20m_one_way_ohm=.104,one_way_result_pu=normalized_current(.104,law),
                         at_20m_return_loop_ohm=.208,loop_result_pu=normalized_current(.208,law)))
    joint=[max(k['compatible_R_ohm'][0] for k in rows),min(k['compatible_R_ohm'][1] for k in rows)]
    assert joint[0]<joint[1] and [r["within"] for r in rows]==[False,True]
    left.axvline(.2,ls=":",color="#2c3743",label="Specified 0.2 Ω")
    right.axvspan(*joint,color="#739aab",alpha=.12,label="Joint interval")
    right.axvline(.2,ls=":",color="#2c3743",label="Specified 0.2 Ω")
    right.set(yticks=[0,1],yticklabels=["Linear","Elliptic"],ylim=(-.6,1.6),xlim=(.08,.36))
    left.set(title="Combined source current at 380 V",xlabel="Resistance of remote feeder (Ω)",ylabel="Load current / single-source rating")
    right.set(title="Resistance consistent with Fig. 11",xlabel="Feeder resistance (Ω)")
    for ax in (left,right): ax.legend(frameon=False,fontsize=9)
    save(figure,dict(reference="Accepted manuscript p. 8, Fig. 10, Fig. 11 and discussion.",
                     conditions=dict(no_load_V=400,voltage_drop_V=DV,rated_current_A=IR,remote_R_ohm=.2),
                     rows=rows,joint_inferred_ohm=joint),["law","effective_feeder_R_ohm","load_limit_pu"],grid)

if __name__=="__main__":
    main()
