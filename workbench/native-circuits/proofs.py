"""Exact arithmetic for method statements, independent of the native circuit solver."""
from fractions import Fraction as F
from pathlib import Path
import json
from itertools import permutations
from math import prod

HERE=Path(__file__).resolve().parent

def flicker(samples):
    steps=[(v-u)/v for u,v in zip(samples,samples[1:])]
    assert all(s > 0 for s in samples) and samples[0]==samples[-1]
    ratios=[u/v for u,v in zip(samples,samples[1:])]
    assert prod(ratios)==1
    # AM–GM: the mean of positive ratios with product one is >= 1.
    return tuple(100*sum(values)/len(steps) for values in (steps,[abs(x) for x in steps]))

def cubic_discriminant(a,b,c,d):
    return b*b*c*c-4*a*c**3-4*d*b**3-27*a*a*d*d+18*a*b*c*d

out={"flicker":[],"equilibrium_family":[]}
for amplitude in (F(0),F(1,100),F(4,100)):
    values=[1+amplitude*(-1)**(k+1) for k in range(11)]
    signed,abs_step=flicker(values)
    assert signed==-200*amplitude**2/(1-amplitude**2)
    assert abs_step==200*amplitude/(1-amplitude**2)
    out["flicker"].append(dict(modulation=str(amplitude),VF_percent=str(signed),
                               absolute_step_percent=str(abs_step)))
for r in (F(1,2), F(1), F(3,2)):
    # alpha=v*=1, |z|=1, phi=arg(z), frequency offset zero.
    # Set vg=r^(3/2) and rotated setpoint = 3r/2 + j sqrt(3)r/2.
    A=3*r/2
    C2=3*r*r/4
    coeff=(1,-2*A,A*A+C2,-r**3)
    assert coeff==(1,-3*r,3*r*r,-r**3)
    assert cubic_discriminant(*coeff)==0
    # u=sqrt(r)*(-1+j sqrt(3))/2, |u|²=r. Multiply (A-r+jC)u.
    # Real coefficient after dividing by r^1.5 is -1; imaginary coefficient 0.
    assert ((A-r)*F(-1,2)-3*r/4)==-r
    assert ((A-r)/2-r/4)==0
    out["equilibrium_family"].append(dict(r=str(r),coefficients=[str(c) for c in coeff],
                                        discriminant=0,distinct_positive_roots=1))
def degrees(n, edges):
    incoming, outgoing = [0]*n, [0]*n
    for src, dst in edges:
        outgoing[src] += 1
        incoming[dst] += 1
    assert sum(incoming) == sum(outgoing) == len(edges)
    return incoming, outgoing


edges = list(permutations(range(4), 2))
qualified = 0
for mask in range(1 << len(edges)):
    graph = [edge for bit, edge in enumerate(edges) if mask & (1 << bit)]
    incoming, outgoing = degrees(4, graph)
    qualified += all(i > o for i, o in zip(incoming, outgoing))
assert qualified == 0
fig2 = degrees(4, [(0, 1), (1, 2), (2, 3)])
assert fig2 == ([0, 1, 1, 1], [1, 1, 1, 0])
out["graph_certificate"] = dict(four_node_graphs=1 << len(edges), eligible=qualified,
                                fig2_in=fig2[0], fig2_out=fig2[1])
(HERE/'proofs.json').write_text(json.dumps(out,indent=2)+'\n')
print('Exact signed-window, triple-root and directed-degree checks passed.')
