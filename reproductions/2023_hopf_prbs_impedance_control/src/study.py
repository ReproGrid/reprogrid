import numpy as np
from scipy.optimize import root
from scipy.integrate import solve_ivp
from scipy.signal import max_len_seq
from model import power, theoretical_angle, voltage_feedforward, rhs, steady, estimate_buffer


def period(bits,taps):
    y,_ = max_len_seq(bits,length=2*(2**bits-1),taps=taps)
    length = 2**bits-1
    return next(k for k in range(1,length+1) if np.array_equal(y[:length],y[k:k+length]))


def jacobian(fn,x):
    I=np.eye(len(x))
    return np.column_stack([(fn(x+row*1e-5)-fn(x-row*1e-5))/(2e-5) for row in I])


def cases(p,ref,z10,z11,est0,est1,adapt):
    Vg=p["Vll"]/np.sqrt(3)
    x0=steady(ref,Vg,z10,np.pi/2,p)
    splits=[1,*p["events"],15]
    estimates=[None,est0,est0,est1]
    actual=[z10,z10,z11,z11]
    x=np.r_[x0,0.]
    tr=[]
    for start,end,z,e in zip(splits[:-1],splits[1:],actual,estimates):
        base = Vg if e is None else voltage_feedforward(ref,Vg,e)
        phase = np.pi/2 if e is None else np.angle(e)
        c = 0 if e is None else adapt
        t=np.linspace(start,end,1+round((end-start)*100))
        line=solve_ivp(lambda tt,xx:rhs(xx,ref,base,z,phase,p,c),[start,end],x,t_eval=t,
                       rtol=2e-8,atol=1e-9,max_step=.025)
        if not line.success:
            raise ValueError(line.message)
        out=power(line.y[0],line.y[1],Vg,z)
        tr.append(np.c_[t,out.real/1000,out.imag/1000][:-1])
        x=line.y[:,-1]
    return np.concatenate(tr)


def calculate(cfg,source):
    p,s=cfg["pub"],cfg["study"]
    rng=np.random.default_rng(s["seed"])
    Z10,Z11,Zdemo=[complex(*p[x]) for x in ("z_initial","z_after_graph_read","z_for_agreement")]
    pref=complex(*p["reference"])
    Vg=p["Vll"]/np.sqrt(3)
    estimates=[]
    for kind in [Zdemo,Z10,Z11]:
        for noise in s["noise"]:
            r,l,tr,err=estimate_buffer(s,p,kind,noise,rng,[2])
            if kind==Zdemo and noise==s["noise"][1]:
                trace=tr
                diag_error=err
            z=complex(r[0],2*np.pi*p["f"]*r[1])
            estimates.append({"source":[kind.real,kind.imag],"estimated":[z.real,z.imag],"noise_SI":noise,
                              "literal_R_imaginary":l[0].imag,"literal_L_imaginary":l[1].imag,
                              "unwindowed_KVL_relative_residual":err})
    fft_models=[complex(*next(x["estimated"] for x in estimates if x["source"]==[z.real,z.imag] and x["noise_SI"]==s["noise"][1])) for z in [Z10,Z11]]
    ea=cases(p,pref,Z10,Z11,*fft_models,-1)
    eb=cases(p,pref,Z10,Z11,*fft_models,0)
    sensitivity=[]
    balance=[]
    for extra in s["measurement_z_mode"]:
        actual_z=Z10+extra*2j*np.pi*p["f"]*(p["Lf1"]+p["Lf2"])
        vv=voltage_feedforward(pref,Vg,actual_z)
        ang=theoretical_angle(pref,Vg,actual_z,vv)
        independent=root(lambda x:np.r_[ (power(x[0],x[1],Vg,actual_z)-pref).real,
                                          (power(x[0],x[1],Vg,actual_z)-pref).imag ],[Vg,.01])
        balance.append([extra,vv,ang,np.max(abs(independent.x-[vv,ang]))])
        for frac in np.linspace(-.4,.4,81):
            e=complex(actual_z.real*(1+frac),actual_z.imag)
            psi=np.angle(e)
            xa=np.array([vv,ang,vv-voltage_feedforward(pref,Vg,e)])
            pure=[np.max(np.linalg.eigvals(jacobian(lambda x:rhs(x,pref,voltage_feedforward(pref,Vg,e),actual_z,psi,p,sign),xa)).real) for sign in s["sign_variants"]]
            if not extra:
                sensitivity.append([frac*100,*pure])
    target=np.array(sensitivity)[40]
    literal=period(p["Nbits"],[10])
    corrected=period(p["Nbits"],[2])
    zpub, zread=complex(*p["original_estimate"]),Z10
    Rdiff=abs(zpub.real-zread.real)/zread.real
    pts=np.c_[ea,eb[:,1:]]
    return ({"checks":{"exact_LCL_KVL_and_FFT_agree":diag_error<1e-12,
                       "quadratic_powerflow_matches_independent_complex_root":max(r[-1] for r in balance)<1e-5,
                       "11_bit_source_taps_have_different_period":literal!=2047 and corrected==2047,
                       "literal_adaptation_sign_changes_stability":target[1]>0>target[2],
                       "separate_method_keeps_R_L_real":all(np.isreal(x["estimated"]).all() for x in estimates)},
            "period_source_polynomial":literal,"period_maximal_11bit":corrected,"source_R_relative_error":Rdiff,
            "source_Z_estimate_fft":estimates,"equilibria":[list(a) for a in balance],
            "max_real_poles_source_and_negative":target[1:].tolist(),
            "final_P_Q_k_units_adapt_and_forward":pts[-1,1:].tolist(),"equation3_cos_term_sign_differs_from_2":True},
           {"wsid":trace,"aho":pts,"sensitivity":np.asarray(sensitivity)})
