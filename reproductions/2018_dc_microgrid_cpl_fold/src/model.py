"""Conductance, CPL continuation and quadratic eigenvalue model."""

import numpy as np
from scipy.linalg import eigvals
from scipy.optimize import root


class LoadFlowLimit(RuntimeError):
    """The positive-voltage high branch is unavailable at the given source voltages."""


def admittance(cfg):
    table=cfg["table_i"]
    y=np.zeros((table["nodes"],)*2)
    for i,j,r in table["resistive_edges"]:
        v=np.zeros(len(y))
        v[[i-1,j-1]]=[1,-1]
        y += np.outer(v,v)/r
    return y


def partition(y,n):
    return y[:n,:n],y[:n,n:],y[n:,n:]


def schur(y,n,k):
    ss,sl,ll=partition(y,n)
    hard=ss+np.eye(n)/k
    return ll-sl.T@np.linalg.solve(hard,sl)


def fold(matrix,p,voltage_seed):
    n=len(p)
    beta=matrix@np.ones(n)

    def solve(x):
        u, v, w=x[:n],x[n],x[n+1:]
        j=matrix-np.diag(p/u**2)
        return np.r_[matrix@u-beta*v+p/u,j@w,np.linalg.norm(w)-1]

    ones=np.ones(n)
    x=root(solve,np.r_[0.55*voltage_seed*ones,voltage_seed,ones/np.sqrt(n)],tol=1e-11)
    if np.linalg.norm(solve(x.x),ord=np.inf)>1e-8 or not np.all(x.x[:n+1]>0):
        raise RuntimeError("Fold equations did not converge.")
    return x.x[:n],float(x.x[n]),float(np.linalg.norm(solve(x.x),ord=np.inf))


def high_solution(matrix,b,p,initial=None):
    """Newton on the high branch, checked by the positive-definite Jacobian."""
    upper=np.linalg.solve(matrix,b)
    u=upper if initial is None else initial.copy()
    if np.any(u<=0):
        raise LoadFlowLimit()
    last=np.inf
    for _ in range(60):
        f=matrix@u-b+p/u
        n=float(np.max(abs(f)))
        if n<2e-9 and np.linalg.eigvalsh(matrix-np.diag(p/u**2))[0]>0:
            return u
        if n>1e3 or n>=last*(1+1e-9):
            raise LoadFlowLimit()
        last=n
        j=matrix-np.diag(p/u**2)
        if np.linalg.eigvalsh(j)[0]<=0:
            raise LoadFlowLimit()
        u-=np.linalg.solve(j,f)
        if np.any(u<=0):
            raise LoadFlowLimit()
    raise LoadFlowLimit()


def independent_steady(y,n,k,p,ref,load_guess):
    def residual(v):
        i=y@v
        return np.r_[v[:n]+k*i[:n]-ref,v[n:]*i[n:]+p]

    x=root(residual,np.r_[ref*np.ones(n),load_guess],tol=1e-11)
    if np.linalg.norm(residual(x.x),ord=np.inf)>2e-7:
        raise RuntimeError("Full nodal solve did not converge.")
    return x.x


def small_signal(y,n,k,c,b,u,p):
    ss,sl,ll=partition(y,n)
    yeq=ss-sl@np.linalg.solve(ll-np.diag(p/u**2),sl.T)
    eye=np.eye(n)
    cm=np.diag(c)
    cinv=np.diag(1/c)
    j=np.block([[-eye/b,-eye/(b*k)],[cinv,-cinv@yeq]])
    damping=cm/b+yeq
    physical_stiffness=(yeq+eye/k)/b
    literal_printed=yeq+eye/(b*k)
    return j,yeq,cm,damping,physical_stiffness,literal_printed


def polynomial_poles(cm,damping,stiff):
    n=len(cm)
    eye=np.eye(n)
    zero=np.zeros_like(eye)
    a=np.block([[zero,eye],[-stiff,-damping]])
    b=np.block([[eye,zero],[zero,cm]])
    return eigvals(a,b)
