"""Full average LCL state and switched SRF-PLL / power-droop control."""

from dataclasses import dataclass

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root_scalar


J=np.array([[0.,-1.],[1.,0.]])

def rot(theta):
    c,s=np.cos(theta),np.sin(theta)
    return np.array([[c,-s],[s,c]])

def dq(z):
    return np.array([z.real,z.imag])


@dataclass
class Commands:
    current: np.ndarray
    voltage: np.ndarray
    power: float


class Converter:
    def __init__(self,p,p_frac=.51,v_mapping='line_rms',cc=300,vc=30,pll=20,boost=1/np.sqrt(3)):
        self.p=p
        wn=2*np.pi*np.array([cc,vc,pll])
        self.w=2*np.pi*p['f_hz']
        self.v_source=p['v_grid_label']*np.sqrt(2/3) if v_mapping=='line_rms' else p['v_grid_label']
        self.vgv=np.array([self.v_source,0.])
        self.z_g=complex(p['rg'],self.w*p['lg'])
        self.z_f=complex(p['rf'],self.w*p['lf'])
        self.cc_p=2*np.sqrt(.5)*wn[0]*p['lf']-p['rf']
        self.cc_i=wn[0]**2*p['lf']
        self.vc_p=2*np.sqrt(.5)*wn[1]*p['cf']
        self.vc_i=wn[1]**2*p['cf']
        self.pll_p=2*np.sqrt(.5)*wn[2]/self.v_source
        self.pll_i=wn[2]**2/self.v_source
        self.m_p=.02*self.w/p['p_rated']
        self.w_lpf=2*np.pi*10
        self.v_lim=p['vdc']*boost
        self.plant,self.angle,self.iref,self.voltage=self.ac_equilibrium(p['p_rated']*p_frac)
        self.default=Commands(self.iref,np.array([self.voltage,0.]),p['p_rated']*p_frac)

    def ac_equilibrium(self,target):
        def local(i):
            v_gq=-self.z_g.imag*i
            v_gd=np.sqrt(self.v_source**2-v_gq**2)
            return complex(v_gd,v_gq)+self.z_g*i

        limit=.98*self.v_source/self.z_g.imag
        il=root_scalar(lambda i:1.5*i*local(i).real-target,bracket=[-.4*limit,.4*limit],xtol=1e-12).root
        pcc=local(il).real
        angle=np.arcsin(self.z_g.imag*il/self.v_source)
        iloc=il+1j*self.w*self.p['cf']*pcc
        states=np.r_[dq(il*np.exp(1j*angle)),dq(pcc*np.exp(1j*angle)),dq(iloc*np.exp(1j*angle))]
        return states,angle,dq(iloc),pcc

    def steady(self,mode):
        igrid,v,il=np.split(self.plant,3)
        act=v+self.p['rf']*il+self.w*self.p['lf']*J@il
        x_i=rot(-self.angle)@act
        a=self.iref if mode=='gfm' else np.zeros(2)
        return np.r_[self.plant,self.angle,x_i,a,0.,self.default.power]

    def read(self,x,cmd,mode,saturate=True):
        theta=x[6]
        v,il=x[2:4],x[4:6]
        r_inv=rot(-theta)
        iloc=r_inv@il
        vloc=r_inv@v
        ev=cmd.voltage-vloc
        iref=self.vc_p*ev+x[9:11] if mode=='gfm' else cmd.current
        ei=iref-iloc
        raw=rot(theta)@(self.cc_p*ei+x[7:9])
        norm=np.linalg.norm(raw)
        output=raw*min(1.,self.v_lim/max(1e-12,norm)) if saturate else raw
        return output,ev,ei,vloc,norm

    def flow(self,t,x,cmd,mode):
        ig,v,i=np.split(x[:6],3)
        u,ev,ei,v_loc,_=self.read(x,cmd,mode)
        did=(u-v-self.p['rf']*i)/self.p['lf']-self.w*J@i
        dig=(v-self.vgv-self.p['rg']*ig)/self.p['lg']-self.w*J@ig
        dv=(i-ig)/self.p['cf']-self.w*J@v
        power=1.5*(v@ig)
        if mode=='gfm':
            omega=self.m_p*(cmd.power-x[-1])
            z_v=self.vc_i*ev
            z_pll=0.
        else:
            omega=self.pll_p*v_loc[1]+x[11]
            z_v=np.zeros(2)
            z_pll=self.pll_i*v_loc[1]
        return np.r_[dig,dv,did,omega,self.cc_i*ei,z_v,z_pll,self.w_lpf*(power-x[-1])]

    def transfer(self,x,cmd,old_mode,new_mode,strategy,phase_error,voltage_error=0):
        pre=self.read(x,self.default,old_mode)[0]
        y=x.copy()
        v,i=x[2:4],x[4:6]
        align=strategy in ('mapped','phase')
        magnitude=strategy in ('mapped','amplitude')
        y[6]=x[6] if align else x[6]+phase_error
        vloc=rot(-y[6])@v
        iloc=rot(-y[6])@i
        if new_mode=='gfm':
            y[9:11]=iloc-self.vc_p*(cmd.voltage-vloc) if magnitude else 0.
        else:
            y[11]=0.
        if magnitude:
            _,_,err_i,_,_=self.read(y,cmd,new_mode,saturate=False)
            y[7:9]=(rot(-y[6])@pre)*(1+voltage_error)-self.cc_p*err_i
        return y,pre

    def record(self,t,x,cmd,mode):
        phase=self.w*(t-2)
        v,i=x[2:4],x[4:6]
        pr=np.array([np.cos(phase),-np.sin(phase)])
        return [t,i@pr,v@pr,1.5*(v@x[:2]),x[6],np.linalg.norm(i),np.linalg.norm(v),
                self.read(x,cmd,mode)[-1]]

    def simulate(self,old,new,strategy,event,angle=.226,errors=0,shift=0,wait=0,refine=False):
        old_x=self.steady(old)
        old_cmd=self.default
        new_cmd=Commands(old_cmd.current.copy(),old_cmd.voltage.copy(),old_cmd.power+shift)
        if new=='gfl' and shift:
            new_cmd.current=self.ac_equilibrium(new_cmd.power)[2]

        cmd=old_cmd if wait else new_cmd
        y,pre=self.transfer(old_x,cmd,old,new,strategy,angle,errors)
        output=self.read(y,cmd,new)[0]
        jump=np.linalg.norm(output-pre)
        initial_vector_defect=np.linalg.norm(self.flow(event,y,cmd,new)[:6])
        record=[self.record(t,old_x,old_cmd,old) for t in np.linspace(event-.05,event-1e-8,200)]
        final=event+.27
        timing=[(event,event+wait,cmd),(event+wait,final,new_cmd)] if wait else [(event,final,cmd)]
        for t0,t1,row in timing:
            t_eval=np.linspace(t0,t1,max(3,int((t1-t0)/.0004)+1))
            result=solve_ivp(self.flow,(t0,t1),y,method='DOP853',t_eval=t_eval,
                             args=(row,new),rtol=1e-9,atol=1e-10,max_step=.0001 if refine else .00035)
            if not result.success:
                raise ArithmeticError(result.message)
            record.extend(self.record(t,x,row,new) for t,x in zip(result.t,result.y.T))
            y=result.y[:,-1]
        return np.asarray(record),jump,initial_vector_defect

    def phasor_check(self,mode):
        x=self.steady(mode)
        u,_,_,_,_=self.read(x,self.default,mode)
        ig,v,il,ui=(complex(*p) for p in (x[:2],x[2:4],x[4:6],u))
        branch=max(abs(v-self.v_source-self.z_g*ig),
                   abs(il-ig-1j*self.w*self.p['cf']*v),
                   abs(ui-v-self.z_f*il))
        return branch,np.max(abs(self.flow(2,x,self.default,mode)))
