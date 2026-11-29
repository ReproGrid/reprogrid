"""Physical dq network and independent Schur elimination of the two angle loops."""

import numpy as np
from scipy.optimize import root


EYE=np.eye(2)
J90=np.array([[0.,-1.],[1.,0.]])

def xy(value):
    return np.array([value.real,value.imag])

def pi(g,s):
    return g[0]+g[1]/s


class Hybrid:
    def __init__(self,p,*,scr=2.5,pv=.8,ess=0.,lv=.05,filters=1.,ess_cap=False,
                 identical=True,ess_l2=True,dynamic_base=True,k_ess=1.,mode='both'):
        self.p=p
        self.mode=mode
        self.pv=pv
        self.ess=ess
        self.lv=lv
        self.lg=1/scr
        self.lines=np.array([p['l_x_pu'][0],p['l_x_pu'][1] if ess_l2 else 0.])
        self.w=2*np.pi*p['base_hz']
        self.lf=np.full(2,.1*filters)
        self.cf=np.array([.05,.05 if ess_cap else 0])*filters
        self.dynamic_base=dynamic_base
        self.current_scale=k_ess if not identical else 1.
        self.term,self.curr,self.bus=self.equilibrium()

    def equilibrium(self):
        if self.mode=='pv':
            x=self.lines[0]+self.lg
            q=1j*x*self.pv
            imag=q.imag
            re=.5+.5*np.sqrt(1-4*imag**2)
            cap=re+1j*imag
            i=(cap-1)/(1j*x)
            return np.array([cap,0.]),np.array([i,0.]),1+1j*self.lg*i

        # Use the physical L2 for the nominal operating point even when its
        # estimated contribution is omitted in the small-signal approximation.
        x1,x2=self.p['l_x_pu'][:2]
        def residual(u):
            v1,v2,vp=(complex(*u[i:i+2]) for i in range(0,6,2))
            i1=(v1-vp)/(1j*x1)
            i2=(v2-vp)/(1j*x2)
            s1=v1*i1.conjugate()
            s2=v2*i2.conjugate()
            g=vp-1-1j*self.lg*(i1+i2)
            return [s1.real-self.pv,s1.imag,s2.real-self.ess,abs(v2)-1.,g.real,g.imag]
        initial=[1.,.29,1.,.14,1.,.14]
        r=root(residual,initial,tol=1e-11)
        if np.max(np.abs(residual(r.x)))>1e-8:
            raise ArithmeticError('No high-voltage AC operating point')
        v1,v2,vp=(complex(*r.x[i:i+2]) for i in range(0,6,2))
        return np.array([v1,v2]),np.array([(v1-vp)/(1j*x1),(v2-vp)/(1j*x2)]),vp

    def inductive(self,x,s):
        return x*(s/self.w*EYE+J90)

    def capacitor(self,b,s):
        return b*(s/self.w*EYE+J90)

    def admittance(self,s):
        p=self.p
        ci=pi(p['pv_current_pi'],s)
        y1=(p['pv_feedforward']-1)/(ci+s*self.lf[0]/self.w)*EYE-self.capacitor(self.cf[0],s)
        ci2=ci*self.current_scale
        cv=pi(p['gf_voltage_pi'],s)
        vf=p['gf_feedforward']/(1+s*p['gf_ff_s'])
        lf_s=self.lf[1]*s/self.w
        lhs=(ci2+lf_s)*EYE+ci2*cv*self.inductive(self.lv,s)
        rhs=(vf-1-ci2*cv)*EYE+ci2*self.cf[1]*J90-(ci2+lf_s)*self.capacitor(self.cf[1],s)
        y2=np.linalg.solve(lhs,rhs)
        return y1,y2

    def appendix_local_check(self,s,test,y1,y2):
        p=self.p
        ci=pi(p['pv_current_pi'],s)
        ci2=ci*self.current_scale
        cv=pi(p['gf_voltage_pi'],s)
        vf=p['gf_feedforward']/(1+s*p['gf_ff_s'])
        i1=y1@test
        coil1=i1+self.capacitor(self.cf[0],s)@test
        volt1=-ci*coil1+self.lf[0]*J90@coil1+p['pv_feedforward']*test
        err1=volt1-test-self.inductive(self.lf[0],s)@coil1
        i2=y2@test
        coil2=i2+self.capacitor(self.cf[1],s)@test
        ref=-self.inductive(self.lv,s)@i2
        coil2_ref=cv*(ref-test)+self.cf[1]*J90@test
        volt2=ci2*(coil2_ref-coil2)+self.lf[1]*J90@coil2+vf*test
        err2=volt2-test-self.inductive(self.lf[1],s)@coil2
        return max(np.linalg.norm(err1),np.linalg.norm(err2))

    def coordinate(self,s):
        angle=[np.angle(v) for v in self.term]
        g_pll=pi(self.p['pll_pi'],s)/s
        a1=g_pll*np.array([-np.sin(angle[0]),np.cos(angle[0])])
        v0=abs(self.term[1]) if self.mode=='both' else 1.
        base=self.w if self.dynamic_base else 1.5/self.w
        gain=-v0*base/(s*(self.p['gf_inertia']*s+self.p['gf_damping']))
        a2=gain*np.array([np.cos(angle[1]),np.sin(angle[1])])
        return a1,a2

    def frequency(self,s,independent=False):
        y1,y2=self.admittance(s)
        if self.mode=='pv':
            y2=np.zeros((2,2))
        v1,v2=map(xy,self.term)
        i1,i2=map(xy,self.curr)
        z1,z2=(self.inductive(x,s) for x in self.lines)
        zg=self.inductive(self.lg,s)
        a1,a2=self.coordinate(s)
        inj1=J90@i1-y1@J90@v1
        inj2=J90@i2-y2@J90@v2
        adm1=np.linalg.solve(EYE-y1@z1,y1)
        adm2=np.linalg.solve(EYE-y2@z2,y2)
        ir1=np.linalg.solve(EYE-y1@z1,inj1)
        ir2=np.linalg.solve(EYE-y2@z2,inj2)
        pcc=np.linalg.solve(EYE-zg@(adm1+adm2),np.column_stack((zg@ir1,zg@ir2,J90@np.array([1.,0.]))))
        i1_mat=adm1@pcc
        i2_mat=adm2@pcc
        i1_mat[:,0]+=ir1
        i2_mat[:,1]+=ir2
        v1_mat=pcc+z1@i1_mat
        v1_mat[:,0]-=J90@v1
        i2_mat[:,1]-=J90@i2
        coupling=np.vstack((a1@v1_mat,a2@i2_mat))
        direct=np.eye(2)-coupling[:,:2]
        det=direct[0,0]*direct[1,1]-direct[0,1]*direct[1,0]
        l1=direct[0,0]-1-direct[0,1]*direct[1,0]/direct[1,1]
        l2=direct[1,1]-1-direct[1,0]*direct[0,1]/direct[0,0]
        g=coupling[:,2]
        response=np.array([g[0]*direct[1,1]-direct[0,1]*g[1],g[1]*direct[0,0]-direct[1,0]*g[0]])/det
        if not independent:
            return response,l1,l2,det
        # Full solve: bus v, converter voltages, currents, and their angles.
        mat=np.zeros((12,12),complex)
        mat[0:2,0:2]=EYE
        mat[0:2,6:8]=-zg
        mat[0:2,8:10]=-zg
        mat[2:4,0:2]=-EYE
        mat[2:4,2:4]=EYE
        mat[2:4,6:8]=-z1
        mat[4:6,0:2]=-EYE
        mat[4:6,4:6]=EYE
        mat[4:6,8:10]=-z2
        mat[6:8,2:4]=-y1
        mat[6:8,6:8]=EYE
        mat[6:8,10]=-inj1
        mat[8:10,4:6]=-y2
        mat[8:10,8:10]=EYE
        mat[8:10,11]=-inj2
        mat[10,2:4]=-a1
        mat[10,10]=1+a1@J90@v1
        mat[11,8:10]=-a2
        mat[11,11]=1+a2@J90@i2
        forcing=np.r_[0.,1.,np.zeros(10)]
        elaborate=np.linalg.solve(mat,forcing)
        port_test=np.array([.14+.2j,-.11+.15j])
        err=self.appendix_local_check(s,port_test,*self.admittance(s))
        return response,l1,l2,det,elaborate[-2:],err,direct
