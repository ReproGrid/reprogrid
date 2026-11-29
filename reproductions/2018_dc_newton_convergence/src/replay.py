"""Check the scalar Newton certificate using only Table II's printed quantities."""
from itertools import product
import numpy as np
from numpy.polynomial import Polynomial
from scipy.optimize import brentq
from output import canvas,save

RHO,MU=.2443,.1231
TARGET=1.2406


def h(a,r,m):
    return a*r*r*(1-a*r)*(a+m)/(1-2*a*r-m*r)**3


def bound(r,m):
    # Only this pre-singularity interval can satisfy the original voltage-ball condition.
    return brentq(lambda a:h(a,r,m)-.25,0,(1-m*r)/(2*r)-.001)


def main():
    a=Polynomial([0,1])
    roots=(4*a*RHO**2*(1-a*RHO)*(a+MU)-(1-2*a*RHO-MU*RHO)**3).roots()
    physical=[v.real for v in roots if abs(v.imag)<1e-8 and 0<v.real<(1-MU*RHO)/(2*RHO)]
    maximum=bound(RHO,MU)
    assert len(physical)==1 and abs(physical[0]-maximum)<1e-10
    corner=[bound(r,m) for r,m in product([RHO-.00005,RHO+.00005],[MU-.00005,MU+.00005])]
    inverse_r=brentq(lambda r:h(TARGET,r,MU)-.25,.05,.27)
    calc=h(.8,RHO,MU)
    assert abs(calc-.1827)<=.0001 and abs(maximum-TARGET)>.0005
    figure,(left,right)=canvas("A Newton convergence certificate for DC power flow")
    alphas=np.linspace(.05,1.28,501)
    vals=h(alphas,RHO,MU);left.semilogy(alphas,vals,c="#1b7f79",lw=2.4,label="Sufficient-condition expression")
    left.axhline(.25,ls="--",c="#526e92",label="Certificate boundary 1/4")
    left.scatter([.8,maximum,TARGET],[calc,.25,h(TARGET,RHO,MU)],c=["#187f77","#315980","#b45e38"],zorder=4)
    left.annotate("Table II operating point",(.8,calc),xytext=(-14,-25),textcoords="offset points",ha="right",fontsize=8)
    left.annotate("1.2406 pu",(TARGET,h(TARGET,RHO,MU)),xytext=(-8,4),textcoords="offset points",ha="right",fontsize=8)
    left.set(xlabel="Maximum power parameter α (pu)",ylabel="Left side of sufficient condition",title="Certificate on the physical branch")
    r_grid=np.linspace(.14,.29,201); mu_grid=np.linspace(.06,.18,141)
    rs,ms=np.meshgrid(r_grid,mu_grid)
    # Unique admissible root; bisection evaluated over the full parameter plane.
    low=np.zeros_like(rs);high=(1-ms*rs)/(2*rs)-.001
    for _ in range(48):
        mid=(low+high)/2;below=h(mid,rs,ms)<.25;low=np.where(below,mid,low);high=np.where(below,high,mid)
    field=(low+high)/2
    col=right.pcolormesh(rs,ms,field,cmap="viridis",rasterized=True,shading="nearest")
    figure.colorbar(col,ax=right,label="Certified power bound (pu)")
    right.contour(rs,ms,field,levels=[TARGET],colors="white",linewidths=1.6)
    right.scatter(RHO,MU,color="#ffcc6d",edgecolor="black",label="Table II")
    right.plot(inverse_r,MU,"o",mec="white",mfc="none",label="1.2406 contour")
    right.set(xlabel="Grid impedance norm ρ",ylabel="Flat-start mismatch μ",title="Parameter dependence of the bound")
    left.legend(frameon=False,fontsize=8)
    right.legend(frameon=True, facecolor="white", framealpha=.95, fontsize=8)
    result=dict(reference="Manuscript Eq. (6) p. 3, Eq. (8) p. 4, Table II and power-bound statement p. 6.",
                table_parameters=dict(alpha=.8,rho=RHO,mu=MU),
                registered=[dict(quantity="h",source=.1827,recomputed=calc,tolerance=.0001,within=True),
                            dict(quantity="Pmax (pu)",source=TARGET,recomputed=maximum,tolerance=.0005,within=False)],
                h_at_source_bound=h(TARGET,RHO,MU),admissible_polynomial_root=physical[0],
                bound_min_max_all_four_rounding_corners=[min(corner),max(corner)],table_rounding_assumption=.00005,
                illustrative_rho_for_source_bound_at_fixed_mu=inverse_r)
    save(figure,result,["alpha_pu","sufficient_condition"],zip(alphas,vals))

if __name__=="__main__":
    main()
