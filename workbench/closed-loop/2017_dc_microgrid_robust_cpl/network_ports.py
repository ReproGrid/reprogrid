"""Port-admittance derivation on an explicit star graph, independent of the state matrix."""
from fractions import Fraction as Q
from pathlib import Path
import json
def plus(*xs):
    return [sum((x[j] if j<len(x) else 0) for x in xs) for j in range(max(map(len,xs)))]
def times(x,y):
    z=[Q(0)]*(len(x)+len(y)-1)
    for i,a in enumerate(x):
        for j,b in enumerate(y):z[i+j]+=a*b
    return z
def reconstruct(G):
    cb=Q(3,4000);cl=Q(7,10000);L=Q(9,10000);g=Q(50,385)
    Zs=[Q(1,4),L];Zl=[Q(1,20),L];Yout=[-g,cl]
    load_den=plus([1],times(Zl,Yout))
    eq=plus(times([G,cb],times(Zs,load_den)),load_den,times(Yout,Zs))
    return [q/eq[-1] for q in reversed(eq)]
def check_full(proof):
    # Reconstruct a common P on the ten named physical buses. The three
    # orthogonal projectors are given directly by the star's symmetry.
    star=[9]+[-1]*9
    Pm={k:[[Q(x) for x in row] for row in proof['modal_blocks'][str(k)]['printed_P']] for k in (0,1,10)}
    n=40;A=[[Q(0)]*n for _ in range(n)];P=[[Q(0)]*n for _ in range(n)]
    for a in range(10):
        ai=4*a
        A[ai][ai]=-Q(1,4)/Q(9,10000);A[ai][ai+2]=-1/Q(9,10000)
        A[ai+1][ai+1]=-Q(1,20)/Q(9,10000);A[ai+1][ai+2]=1/Q(9,10000);A[ai+1][ai+3]=-1/Q(9,10000)
        A[ai+2][ai]=1/Q(3,4000);A[ai+2][ai+1]=-1/Q(3,4000)
        A[ai+3][ai+1]=1/Q(7,10000);A[ai+3][ai+3]=Q(50,385)/Q(7,10000)
        for b in range(10):
            bi=4*b;q0=Q(1,10);q10=Q(star[a]*star[b],90);q1=int(a==b)-q0-q10
            for i in range(4):
                for j in range(4):
                    P[ai+i][bi+j]=q0*Pm[0][i][j]+q1*Pm[1][i][j]+q10*Pm[10][i][j]
            if a==b:A[ai+2][bi+2]=-(9 if a==0 else 1)
            elif a==0 or b==0:A[ai+2][bi+2]=1
    for i in range(n):
        for j in range(i,n):
            assert sum(A[k][i]*P[k][j]+P[i][k]*A[k][j] for k in range(n))==-int(i==j)
    return n
def certificate():
    v=[9]+[-1]*9
    lap=[sum(v[0]-w for w in v[1:])]+[w-v[0] for w in v[1:]]
    assert lap==[10*w for w in v]
    actual=reconstruct(Q(10));printed=reconstruct(Q(10)*Q(3,4000))
    a,b,c,d,e=actual
    disc=b*c*d-a*d*d-b*b*e
    assert min(actual)>0 and disc<0 and b*c>a*d
    qa,qb,qc,qd,qe=printed
    assert min(printed)>0 and qb*qc>qa*qd and qb*qc*qd>qa*qd*qd+qb*qb*qe
    result=dict(proof_protocol='cpl_bus_capacitance_assembly',physical_quartic=list(map(str,actual)),printed_quartic=list(map(str,printed)),
        actual_third_Hurwitz_determinant=str(disc),actual_RHP_roots=2,no_positive_real_root=True,
        anti_symmetric_current_test='9 A source-node basis against −1 A at every leaf; the Laplacian gain on this physical voltage shape equals 10.')
    f=Path(__file__).with_name('proof.json')
    if f.is_file():
        result['full_star_dimension_checked']=check_full(json.loads(f.read_bytes())['lyapunov'])
    return result
if __name__=='__main__':print(json.dumps(certificate(),indent=2))
