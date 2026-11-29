"""Independent standard-library certificate. Run with Python 3, no installed modules."""
from fractions import Fraction as F
import json

EDGES=[(0,1),(1,2),(2,3),(0,3),(1,3)]
LINE_R=[F(1,4)]*4+[F(3,4)]
LT, CT, LT_LINE = F(33,12500), F(11,10000), F(1,500000)
RT,Y,K1,K2,K3,KP,BETA=F(1,20),F(1,100),F(-1),F(-3),F(5,2),F(5,2),F(20)
TV,TT,TP=F(1,200),F(1,10),F(1,200)

def inject(q):
    i,v,theta,phi=q
    return [i]*4+[v]*4+[0]*5+[0]*5+[theta]*4+[phi]*4

def literal_rhs(x):
    """Deviations, implementing Eq. (1)/(2), then Eqs. (9)–(11); W=I."""
    it,v,line,comm,theta,phi=x[:4],x[4:8],x[8:13],x[13:18],x[18:22],x[22:]
    dline=[(v[a]-v[b]-r*il)/LT_LINE for (a,b),r,il in zip(EDGES,LINE_R,line)]
    dcomm=[-(it[a]-it[b])/TV for a,b in EDGES]
    Bl=[F(0)]*4;Bc=[F(0)]*4
    for e,(a,b) in enumerate(EDGES):
        Bl[a]+=line[e];Bl[b]-=line[e];Bc[a]+=comm[e];Bc[b]-=comm[e]
    z=[KP*(th-ii)+cb for th,ii,cb in zip(theta,it,Bc)]
    duty_volts=[K1*vv+K2*ii+K3*pp+(1-K1)*zz/BETA for vv,ii,pp,zz in zip(v,it,phi,z)]
    dit=[(u-vv-RT*ii)/LT for u,vv,ii in zip(duty_volts,v,it)]
    dv=[(ii-il-Y*vv)/CT for ii,il,vv in zip(it,Bl,v)]
    dtheta=[(ii-th)/TT for ii,th in zip(it,theta)]
    dphi=[(-BETA*vv+zz)/TP for vv,zz in zip(v,z)]
    return dit+dv+dline+dcomm+dtheta+dphi

def matmul(A,B):
    return [[sum(a*b for a,b in zip(row,col)) for col in zip(*B)] for row in A]

def charpoly(A):
    """Faddeev–LeVerrier with exact fractions, independently of determinant expansion."""
    n=len(A);B=[[F(i==j) for j in range(n)] for i in range(n)];out=[F(1)]
    for k in range(1,n+1):
        B=matmul(A,B)
        coefficient=-sum(B[j][j] for j in range(n))/k
        out.append(coefficient)
        for j in range(n):B[j][j]+=coefficient
    assert all(not elem for row in B for elem in row)
    return out

def certificate():
    cols=[]
    for i in range(4):
        dx=literal_rhs(inject([F(i==j) for j in range(4)]))
        common=[dx[j] for j in [0,4,18,22]]
        assert dx==inject(common), "Symmetric subspace fails exact invariance"
        cols.append(common)
    A=list(map(list,zip(*cols)))
    coefficients=charpoly(A)
    one,a,b,c,d=coefficients
    d2=a*b-c
    d3=c*d2-a*a*d
    first_col=[one,a,d2/a,d3/d2,d]
    count=sum(x*y<0 for x,y in zip(first_col,first_col[1:]))
    assert count==2 and d3<0
    k3_bound=TT*(RT-K2)*(1-K1)/(BETA*LT)
    equilibrium_duty=(48+RT*(48*Y))/100
    denominator=(RT-K2)*(1-K1)-LT*BETA*K3/TP
    printed_p11=LT*(RT-K2)/denominator
    assert 0<K3<k3_bound and K1<1 and K2<RT and 0<equilibrium_duty<1
    assert 48*Y<1 and printed_p11<0
    return {"exact_matrix":[[str(x) for x in row] for row in A],"descending_charpoly":[str(x) for x in coefficients],"delta2":str(d2),"delta3":str(d3),"routh_first_column":[str(x) for x in first_col],"open_right_half_plane_roots":count,"K3_theorem_upper":str(k3_bound),"equilibrium_duty":str(equilibrium_duty),"P_i_11_of_Eq18":str(printed_p11)}
if __name__=="__main__":print(json.dumps(certificate(),indent=2))
