"""Check Fig. 14 under alternate Eq. (13) coefficients. No fitting of a source current."""
from pathlib import Path
import json
import numpy as np
from scipy.optimize import brentq
from model import InertiaLoop

def evaluate(cfg):
    p=cfg['table_I']
    target=cfg['figure_conditions']['reported_damping_margins']
    g0=target['proposed_gm_db']
    p0=target['proposed_pm_deg']
    ua=p['vd_v']
    rating=p['nominal_va']/(1.5*ua)
    km=p['kp_pll']
    def network(f,current):
        # Independent five-equation solve, with unit voltage error.
        s=2j*np.pi*f
        lt=p['lc_h']+p['lg_h']
        ratio=p['lg_h']/lt
        gi=p['kp_i']+p['ki_i']/s
        gv=p['kp_v']+p['ki_v']/s
        pll=km+p['ki_pll']/s
        delay=1+s*p['delay_samples']/p['fs_hz']
        # Unknowns: id, iq, converter d and q voltages, estimated angle.
        rows=[[s*lt,0,-1,0,0],[2*np.pi*p['f_nom_hz']*lt,s*lt,0,-1,0],
              [gi,0,delay,0,0],[0,gi,0,delay,-ua-gi*current],
              [0,0,0,-ratio*pll,s+ua*pll]]
        direct,_,_,uq,angle=np.linalg.solve(rows,[0,0,-gi*gv,0,0])
        bus=-1.5*ua*direct/(p['vdc_v']*p['cdc_f']*s)
        return bus-p['inertia_gain_v_per_rad_s']*(pll-km)*(ratio*uq-ua*angle)
    def measure(i):
        fun=lambda f:network(f,i)
        u=brentq(lambda f:abs(fun(f))-1,150,260)
        c=brentq(lambda f:fun(f).imag,270,350)
        assert fun(c).real<0
        return float(-20*np.log10(abs(fun(c)))),float(np.angle(-fun(u),deg=True)),u,c
    rows=[]
    for name,current in [('lossless_no_load',0),('positive_rated',rating),('negative_rated',-rating),('old_code_equivalent',.007)]:
        model=InertiaLoop(p,current_A=current)
        g,h,u,c=measure(current)
        f=np.geomspace(10,10000,1201)
        s=2j*np.pi*f
        values=model.response(s,km)
        assert np.count_nonzero(np.diff(np.sign(abs(values)-1)))==1
        assert np.count_nonzero((values.real[:-1]<0)&(np.diff(np.sign(values.imag))!=0))==1
        ref=np.array([network(x,current) for x in f])
        residual=max(np.max(abs(z-ref)/np.maximum(1,abs(ref))) for z in (values,model.branch(s,km)))
        if residual>1e-9:raise ValueError('Nodal and polynomial calculations disagree.')
        rows.append(dict(branch=name,current_A=current,gain_dB=g,phase_deg=h,unity_Hz=u,phase_crossing_Hz=c,
                         gain_error_dB=g-g0,phase_error_deg=h-p0,max_model_residual=float(residual),
                         joint_numeric_pass=abs(g-g0)<.2 and abs(h-p0)<1,
                         later_bands_numeric_pass=abs(g-g0)<=.08 and abs(h-p0)<=.2))
    def inverse(index,target):
        return brentq(lambda a:measure(a)[index]-target,-rating,rating)
    def limits(g,h):
        return [max(inverse(0,g0+g),inverse(1,p0+h)),min(inverse(0,g0-g),inverse(1,p0-h))]
    grid=np.linspace(-rating,rating,301)
    sweep=np.array([[i,*measure(i)[:2]]for i in grid])
    assert (np.diff(sweep[:,1:],axis=0)<0).all()
    return dict(figure='14',units=['A','dB','degrees'],source=[g0,p0],
                paper_matches_confirmed=0,unresolved_source_values=2,
                note='No plotted current has been independently confirmed. The intervals are numerical sensitivity diagnostics only.',
                cases=rows,zero_error_current_A=[inverse(0,g0),inverse(1,p0)],
                estimated_joint_interval_A=limits(.2,1),estimated_later_interval_A=limits(.08,.2)),sweep

if __name__=='__main__':
    cfg=json.loads((Path(__file__).resolve().parents[1]/'configs/protocol.json').read_text())
    print(json.dumps(evaluate(cfg)[0],indent=2))
