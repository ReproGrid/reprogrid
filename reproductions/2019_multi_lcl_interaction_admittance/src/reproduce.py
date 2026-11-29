"""Linear passive circuit modes, with capacitance at the filter and grid nodes."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.linalg import eigh
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]
L1, L2, CF = 1.5e-3, 1e-3, 4.7e-6
LG, CPCC = .8e-3, 7e-6
TARGET, TOL = 2510., 20.


def single(lg, cf=CF):
    return np.sqrt((1/L1 + 1/(L2+lg)) / cf)/(2*np.pi)


def modes(lg, cpcc):
    # Independent nodal generalized eigenproblem for the two capacitor voltages.
    stiffness = [[1/L1+1/L2,-1/L2],[-1/L2,1/L2+1/lg]]
    w2 = eigh(stiffness, np.diag([CF,cpcc]), eigvals_only=True)
    return np.sqrt(w2)/(2*np.pi)


def run():
    nominal = float(single(LG))
    mapped = float(brentq(lambda lg: single(lg)-TARGET,1e-5,.007,xtol=1e-15))
    c_fit = (1/L1 + 1/(L2+LG)) / ((2*np.pi*TARGET)**2)
    grid_bounds = [float(brentq(lambda lg:single(lg)-t,1e-5,.007)) for t in [TARGET+TOL,TARGET-TOL]]
    actual = modes(LG,CPCC)
    # Verify the two-mesh nodal result by integrating the five-state lossless model's eigenvalues.
    state = np.array([[0,0,0,-1/L1,0],[0,0,0,1/L2,-1/L2],
                      [0,0,0,0,1/LG],[1/CF,-1/CF,0,0,0],[0,1/CPCC,-1/CPCC,0,0]])
    roots = np.linalg.eigvals(state)
    np.testing.assert_allclose(np.sort(roots.imag[roots.imag>1.])/ (2*np.pi),actual,rtol=1e-12)
    assert np.min(abs(actual-TARGET)) > TOL and abs(nominal-TARGET)>TOL
    res = {"source_table":"I, PDF p. 16", "inputs_si":{"L1_H":L1,"L2_H":L2,"Cf_F":CF,"Lg_H":LG,"Cpcc_F":CPCC},
           "source_hz":TARGET,"absolute_tolerance_hz":TOL,"isolated_hz":float(single(0)),
           "series_grid_hz":nominal,"series_grid_within":abs(nominal-TARGET)<=TOL,
           "grid_shunt_modes_hz":actual.tolist(),"shunt_mode_errors_hz":(actual-TARGET).tolist(),
           "series_target_Lg_mH":mapped*1000,"series_target_Lg_allowed_mH":[1000*v for v in grid_bounds],
           "series_target_Cf_uF":c_fit*1e6}
    (ROOT/"results/diagnostic.json").write_text(json.dumps(res,indent=2)+"\n")
    grid=np.linspace(.1,3,330)
    cap=np.linspace(3.8,6.2,240)
    G,C=np.meshgrid(grid,cap)
    vals=single(G*1e-3,C*1e-6)
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10.5,4.4),constrained_layout=True)
    im=ax.contourf(G,C,vals/1000,levels=24,cmap="viridis")
    line=ax.contour(G,C,vals,levels=[TARGET],colors="white",linewidths=2)
    ax.clabel(line,fmt="2.51 kHz",fontsize=8)
    ax.scatter([.8],[4.7],c="#f58232",edgecolors="black",s=70,label="Table I")
    ax.set(xlabel="Grid inductance (mH)",ylabel="Filter capacitance (µF)",title="Series grid model")
    ax.legend(loc="upper right",frameon=True,fontsize=8)
    fig.colorbar(im,ax=ax,label="Mode (kHz)")
    branch=np.array([modes(g*1e-3,CPCC) for g in grid])
    bx.plot(grid,branch[:,0]/1000,label="lower mode, grid shunt",color="#157a76",lw=2.3)
    bx.plot(grid,branch[:,1]/1000,label="upper mode, grid shunt",color="#394f79",lw=2.3)
    bx.plot(grid,single(grid*1e-3)/1000,label="series grid only",color="#b35d25",lw=2.1)
    bx.axhspan((TARGET-TOL)/1000,(TARGET+TOL)/1000,color="#604e5b",alpha=.32,label="table value ± tolerance")
    bx.axvline(.8,ls=":",color="black")
    bx.set(xlabel="Grid inductance (mH)",ylabel="Natural frequency (kHz)",title="Adding the 7 µF grid shunt separates modes")
    bx.grid(axis="y",alpha=.18)
    bx.spines[["top","right"]].set_visible(False)
    bx.legend(frameon=False,fontsize=8)
    fig.savefig(ROOT/"figures/diagnostic.png",dpi=175)
    plt.close(fig)

if __name__ == "__main__":
    run()
