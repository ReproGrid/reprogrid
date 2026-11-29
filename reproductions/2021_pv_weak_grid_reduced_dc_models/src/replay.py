"""Steady-state limit of the two-bus transfer with a shunt at the PCC."""
import numpy as np
from scipy.optimize import brentq, root

from output import canvas, save

P, E, R_OVER_X = .935, 1., .1


def coeff(x, b, power=P):
    a=(1-b*x)**2+(R_OVER_X*b*x)**2
    m=E**2+2*R_OVER_X*x*power
    c=(1+R_OVER_X**2)*(x*power)**2
    return a,m,c


def limit(b,power=P):
    def disc(x):
        a,m,c=coeff(x,b,power)
        return m*m-4*a*c
    return brentq(disc,.1,1.45)


def balance(y, x, b):
    # Two real balances expressed in polar form reduce to this voltage residual,
    # after the slack angle has been eliminated. y is squared PCC voltage.
    v=np.sqrt(y)
    current=np.conj((P+1j*b*y)/v)
    return abs(v-x*(R_OVER_X+1j)*current)**2-E**2


def main():
    figure,(left,right)=canvas("Where is zero reactive power measured?")
    rows=[]
    grid=[]
    for b,label,color in ((0.,"Line-side zero Q","#bb6541"),(.25,"Converter-side zero Q","#187f78")):
        nose=limit(b)
        def system(z):
            yy,xx=z; h=1e-5
            return balance(yy,xx,b),(balance(yy+h,xx,b)-balance(yy-h,xx,b))/(2*h)
        numerical=root(system,[.6,nose])
        assert numerical.success and abs(numerical.x[1]-nose)<1e-8
        a,m,c=coeff(nose,b)
        v_nose=np.sqrt(m/(2*a))
        xs=nose*(1-np.linspace(1,0,450)**2)
        a,m,c=coeff(xs,b);d=np.sqrt(np.maximum(0,m*m-4*a*c))
        high,low=np.sqrt((m+d)/(2*a)),np.sqrt((m-d)/(2*a))
        left.plot(xs,high,color=color,lw=2.3,label=label); left.plot(xs,low,color=color,lw=1.5,ls="--")
        left.scatter(nose,v_nose,c=color,zorder=3)
        grid.extend(zip([b]*len(xs),xs,high,low))
        rows.append(dict(shunt_B_pu=b, zero_Q_location=label, paper_table_II_X_pu=.74,
                         recomputed_fold_X_pu=nose, phasor_fold_X_pu=float(numerical.x[1]),
                         frozen_tolerance_pu=.007, within=abs(nose-.74)<=.007))
    bgrid=np.linspace(0,.32,161)
    for p,style in ((.90,"--"),(P,"-"),(.97,":")):
        right.plot(bgrid,[limit(b,p) for b in bgrid],ls=style,label=f"P = {p:.3f} pu",lw=2)
    right.axhspan(.733,.747,color="#e5b85c",alpha=.35,label="Table II ±0.007 pu")
    right.scatter([0,.25],[r["recomputed_fold_X_pu"] for r in rows],c=["#bb6541","#187f78"],zorder=4)
    left.set(title="Voltage branches at P = 0.935 pu",xlabel="Grid reactance (pu)",ylabel="PCC voltage (pu)")
    right.set(title="Transfer-limit sensitivity",xlabel="Shunt susceptance at zero-Q boundary (pu)",ylabel="Critical grid reactance (pu)")
    for ax in (left,right): ax.legend(frameon=False,fontsize=9)
    assert [r['within'] for r in rows]==[False,True]
    save(figure,dict(reference="Fig. 1, Table I and Table II, accepted manuscript pp. 2–3.",
                     conditions=dict(P_pu=P,E_pu=E,R_over_X=R_OVER_X,nominal_shunt_B_pu=.25),
                     rows=rows),["shunt_B_pu","grid_X_pu","high_branch_V_pu","low_branch_V_pu"],grid)

if __name__=="__main__":
    main()
