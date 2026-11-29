"""Open-loop high-frequency branches under three independent Table I unit anchors."""
import numpy as np
from scipy.optimize import root
from output import canvas,save

OMEGA=2*np.pi*50
LF,LG,CF=32e-6,60e-6,1.6e-3
TABLE=np.array([[[-2.9,5786.2],[-2.2,5158.7]],[[7.8,5785.2],[9.9,5159.9]],[[3.2,5176.],[4.3,4548.8]]])
CASES=((4,.2),(11,.2),(4,.5))
BASES={'grid_inductor':OMEGA*LG/.2,'shunt_capacitor':.048/(OMEGA*CF),'converter_inductor':OMEGA*LF/.1}
J=np.array([[0.,-1.],[1.,0.]])


def matrices(zbase,Lgrid,kq):
    # Convert actual SI element values together on this candidate base.
    lf,lg,cap=OMEGA*LF/zbase,OMEGA*Lgrid/zbase,OMEGA*CF*zbase
    line=complex(lg/6,lg)
    def residual(v):
        pcc=complex(*v)
        power=pcc*np.conj((pcc-1)/line)
        return (power.real-.5,power.imag+10*(abs(pcc)-1))
    vsol=root(residual,[1,.1])
    assert vsol.success and max(abs(np.array(residual(vsol.x))))<1e-8
    v=complex(*vsol.x);igrid=(v-1)/line;inv_current=igrid+1j*cap*v
    angle=np.angle(v+1j*lf*inv_current)
    v_complex=v*np.exp(-1j*angle)
    unit=np.array([v_complex.real,v_complex.imag])/abs(v)
    # Derivative in synchronous converter coordinates: inverter current, PCC
    # voltage, grid current, voltage-amplitude command. The q reference is open.
    def derivative(x):
        it,vc,ig=x[:2],x[2:4],x[4:6]
        return np.r_[OMEGA*((np.array([x[6],0])-vc)/lf-J@it),
                     OMEGA*((it-ig)/cap-J@vc),
                     OMEGA*((vc-line.real*ig)/lg-J@ig),
                     -kq*10*(unit@vc)]
    A=np.column_stack([derivative(e) for e in np.eye(7)])
    return A,unit,lg,lf,cap


def poles(zbase,Lgrid,kq,verify=False):
    A,unit,lg,lf,cap=matrices(zbase,Lgrid,kq)
    spectrum=np.linalg.eigvals(A)
    modes=sorted((z for z in spectrum if z.imag>2000),key=lambda a:a.imag,reverse=True)
    assert len(modes)==2
    if verify:
        # Eliminate the two current branches in the frequency domain. Retain the
        # capacitor voltage and amplitude integrator in a separate 3x3 condition.
        e=np.eye(2)
        s_scale=5000.
        def admittance_matrix(s):
            D=s/OMEGA*e+J
            yf=np.linalg.inv(lf*D); yg=np.linalg.inv(lg*D+lg/6*e)
            return np.block([[cap*D+yf+yg, -yf[:,[0]]],
                             [kq*10*unit[None,:],np.array([[s]])]])
        for z in modes:
            v=abs(np.linalg.det(admittance_matrix(z)))
            def closure(v):
                a=np.linalg.det(admittance_matrix(complex(*v)*s_scale))
                return [a.real,a.imag]
            independent=root(closure,[(z.real+.3)/s_scale,(z.imag+1.2)/s_scale],tol=1e-12)
            assert v<1e-5 and independent.success and abs(complex(*independent.x)*s_scale-z)<1e-6
    return np.array([[z.real,z.imag] for z in modes])


def main():
    fig,(left,right)=canvas("Two LCL resonance branches and the per-unit impedance base")
    records={};bands=np.array([.12,.4]);grid=[]
    for name,Z in BASES.items():
        comparisons=[]
        for ix,(kq,lg_label) in enumerate(CASES):
            # The operating hardware's stated 60 µH is known for cases 1 & 2.
            # Case 3 is specified only as 0.5 pu, so its physical L is converted.
            inductance=LG if ix<2 else lg_label*Z/OMEGA
            z=poles(Z,inductance,kq,True)
            comparisons.append(dict(case=ix+1,kq=kq,Lgrid_uH=inductance*1e6,
                                    source_real_and_imag=TABLE[ix].tolist(),recomputed=z.tolist(),
                                    within=(abs(z-TABLE[ix])<=bands).tolist()))
        records[name]=dict(base_ohm=Z,comparisons=comparisons,
                           total_within=sum(sum(sum(m) for m in c['within']) for c in comparisons))
    Z=BASES['shunt_capacitor']
    assert records['shunt_capacitor']['total_within']==12
    colors=("#197f77","#9d563c")
    for L in np.linspace(57,165,350):
        ep=poles(Z,L*1e-6,4)
        grid.append([L,ep[0,1],ep[1,1],ep[0,0],ep[1,0]])
    a=np.array(grid)
    for i,label in enumerate(("Upper mode","Lower mode")):
        left.plot(a[:,0],a[:,1+i],c=colors[i],lw=2.3,label=label)
    corrected_L=.5*Z/OMEGA*1e6
    left.scatter([60,60,corrected_L,corrected_L],np.r_[TABLE[0,:,1],TABLE[2,:,1]],c="#24384a",s=23,label="Table II, kq = 4",zorder=4)
    left.set(title="Inductance sensitivity at kq = 4",xlabel="Physical grid inductance (µH)",ylabel="Positive imaginary part (rad/s)")
    keys=list(BASES)
    for i,key in enumerate(keys):
        delta=np.array(records[key]['comparisons'][2]['recomputed'])[:,1]-TABLE[2,:,1]
        right.bar(np.arange(2)+(i-1)*.25,delta,width=.24,label=('Grid L','Shunt C','Filter L')[i],
                  color=("#526d8c","#187e78","#af663f")[i])
    right.axhspan(-.4,.4,color="#e6b753",alpha=.45,label="Frozen ±0.4 rad/s")
    right.axhline(0,color="#53616b",lw=.6)
    right.set(xticks=[0,1],xticklabels=["Upper mode","Lower mode"],title="Case 3 frequency residual",ylabel="Calculated minus Table II (rad/s)")
    left.legend(frameon=False,fontsize=9);right.legend(frameon=False,fontsize=8)
    save(fig,dict(reference="Accepted manuscript Table I (PDF p. 6), Table II (PDF p. 8).",
                  operating=dict(assumed_P_pu=.5,Q_reference_pu=0,voltage_reference_pu=1,line_X_over_R=6,
                    frequency_Hz=50,omega_base_rad_s=OMEGA,C_F=CF,C_pu=.048,Lf_H=LF,Lf_pu=.1,Lg_H=LG,Lg_pu=.2),
                  basis="B_C,pu=omega*C_SI*Z_base; L_SI=X_pu*Z_base/omega. No target poles are used in this conversion.",
                  preferred_anchor="shunt_capacitor",source_unrounded_base_known=False,frozen_real_tolerance_per_s=.12,
                  frozen_imag_tolerance_rad_s=.4,anchors=records),
         ["grid_L_uH","upper_imag_rad_s","lower_imag_rad_s","upper_real_per_s","lower_real_per_s"],grid)

if __name__=="__main__":
    main()
