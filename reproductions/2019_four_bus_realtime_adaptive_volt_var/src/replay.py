"""Small-signal iteration of the published closed-switch two-inverter matrix."""
from itertools import product
import numpy as np
from output import canvas,save

B=np.array([[.224,-.623],[-.646,-.055]])


def roots(matrix):
    a,b,c,d=matrix.ravel()
    half_gap=np.sqrt((a-d)**2/4+b*c)
    return np.array([(a+d)/2+half_gap,(a+d)/2-half_gap])


def main():
    exact=roots(B)
    assert np.allclose(exact,sorted(np.linalg.eigvals(B),reverse=True),atol=1e-14)
    corners=np.array([roots(B+.0005*np.array(delta).reshape(2,2)) for delta in product((-1,1),repeat=4)])
    assert corners[:,0].min()>0 and corners[:,1].max()<0
    figure,(left,right)=canvas("Closed-switch Volt–VAR error dynamics")
    coupling=np.linspace(0,1.12,401)
    grid=[]
    for k in coupling:
        matrix=B.copy()
        matrix[0,1]*=k; matrix[1,0]*=k
        grid.append([k,*roots(matrix)])
    grid=np.array(grid)
    for i,label,color in ((1,"Slow positive mode","#198478"),(2,"Alternating mode","#aa5739")):
        left.plot(grid[:,0],grid[:,i],label=label,color=color,lw=2.4)
        left.scatter(1,exact[i-1],color=color,zorder=3)
    left.axvline(1,color="#5e6973",ls=":",label="Published coupling")
    left.axhline(0,color="#73808c",lw=.8)
    left.set(title="Sensitivity to off-diagonal coupling",xlabel="Multiplier on both cross terms",ylabel="Discrete eigenvalue")
    # Each trajectory joins successive discrete outer-loop updates.
    starts=[(.9,.8),(-.9,.7),(.88,-.55),(-.7,-.82)]
    for e,color in zip(starts,("#198478","#bc6836","#4676a8","#a05a86")):
        v=np.array(e);points=[v]
        for _ in range(8):
            v=B@v;points.append(v)
        a=np.array(points);right.plot(*a.T,color=color,lw=1.5,alpha=.85)
        right.scatter(*a[0],color=color,s=25);right.scatter(*a[-1],color=color,s=8)
        right.annotate("",xy=a[1],xytext=(a[1]+a[0])*.5,arrowprops=dict(arrowstyle="->",color=color))
    right.axhline(0,color="#87949e",ls=":",lw=.8);right.axvline(0,color="#87949e",ls=":",lw=.8)
    right.set(title="Eight outer-loop updates",xlabel="Bus 3 normalized error",ylabel="Bus 4 normalized error",aspect="equal")
    left.legend(frameon=False,fontsize=9)
    save(figure,dict(source="Original manuscript p. 7, small test case, paragraph following the Fig. 11(c) discussion.",
                     printed_matrix=B.tolist(), decimal_rounding_per_entry=.0005,
                     printed_signed_eigenvalues=[.73,.56],recomputed_signed_eigenvalues=exact.tolist(),
                     frozen_absolute_tolerance=.01,within=[bool(abs(x-y)<=.01) for x,y in zip(exact,(.73,.56))],
                     corner_min=corners.min(axis=0).tolist(),corner_max=corners.max(axis=0).tolist(),
                     spectral_radius=float(max(abs(exact))),determinant=float(np.linalg.det(B))),
         ["cross_coupling_multiplier","positive_mode","negative_mode"],grid)

if __name__=="__main__":
    main()
