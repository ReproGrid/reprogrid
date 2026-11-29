import numpy as np

from numpy.polynomial import Polynomial

def hb_nodal_stamp(v_history,js_old,cap,dt,r_top,r_bottom):
    """Eq. (9) two-resistance submodule, C companion history volts and delayed arm current."""
    gc=2*cap/dt
    g1,g2=1/r_top,1/r_bottom
    return np.array([[gc+g1,-g1],[-g1,g1+g2]]),np.array([gc*v_history,js_old])

def am_weights(nodes,step):
    """Integrate the normalized Lagrange basis through a variable step."""
    nodes=np.asarray(nodes)/step
    weights=[]
    for k,t in enumerate(nodes):
        basis=Polynomial([1.])
        for i,x in enumerate(nodes):
            if i!=k:
                basis=basis*Polynomial([-x,1.])/(t-x)
        antiderivative=basis.integ()
        weights.append(step*(antiderivative(1.)-antiderivative(0.)))
    return np.asarray(weights)
