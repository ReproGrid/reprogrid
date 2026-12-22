"""Validate one Fig. 3(a) scope on two grids. Requires NumPy and SciPy.
With PyMuPDF and a local copy of the Aalborg manuscript, --paper reads the
first swing directly. The paper and vector curves are not redistributed.
Use --replay to reopen all PHIL projects, or supply --traces with exports
named table_0/original.json, table_0/half.json, table_10/original.json, etc.
"""
import argparse,json,subprocess,hashlib,tempfile
from math import sin,cos
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root
P=Path(__file__).resolve().parent
def read(path):return json.loads(path.read_bytes())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
C=read(P/'protocol.json');T=C['paper_conditions'];A=C['implementation'];F=C['figure3a_gate']
gains=T['Kh_pu'];names=['table_'+str(k) for k in gains]
grid=np.linspace(*F['angle_band_rad'],F['samples'])
def speed(u):
    """Keep the first rising branch only, covering the complete registered band."""
    i=np.flatnonzero(u[:,0]>=grid[0])[0]
    i=max(0,i-1)
    stops=np.flatnonzero(np.diff(u[i:,0]) < -1e-10)
    v=u[i:i+stops[0]+1] if len(stops) else u[i:]
    x,k=np.unique(v[:,0],return_index=True)
    assert x[0]<=grid[0] and x[-1]>=grid[-1],(x[0],x[-1])
    return np.interp(grid,x,v[k,1])
def paper_curves(pdf):
    import pymupdf
    assert sha(pdf)==C['source_sha256'],'Use the accepted Aalborg manuscript'
    with pymupdf.open(pdf) as doc:
        paths={x['seqno']:x for x in doc[3].get_drawings()}
        out={}
        for gain,seq,count in zip(gains,(406,407,388,408,409),(62,88,206,251,126)):
            lines=paths[seq]['items']
            assert len(lines)==count and all(l[0]=='l' for l in lines)
            xy=np.array([[p.x,p.y] for p in [lines[0][1]]+[l[2] for l in lines]])
            xy[:,0]=.5+2*(xy[:,0]-351.113)/(553.507-351.113)
            xy[:,1]=-.5+2.5*(xy[:,1]-267.531)/(127.752-267.531)
            out[gain]=speed(xy)
    return out
def independent(gain,R=.048,w=314,L=.012,dynamic=True):
    """Continuous grid-frame current and VSG with HPF power x, no PWM or sampling.
    A separate option enforces steady line admittance at every instant.
    """
    def ac(z,e):
        ang,V=z;u=V*complex(cos(ang),sin(ang))
        i=(u-e)/complex(R,w*L)
        return 1.5*u*i.conjugate(),i
    def mismatch(z):
        s,_=ac(z,100)
        return [s.real-2000,z[1]-100+.005*s.imag]
    equilibrium=root(mismatch,[.55,98.],tol=1e-12)
    assert max(abs(equilibrium.fun))<1e-7
    d0,U=equilibrium.x;_,i0=ac(equilibrium.x,100)
    def rhs(t,y):
        d,f,x,ia,ib=y;co=cos(d);si=sin(d)
        if dynamic:
            v=100/(1+.0075*(si*ia-co*ib))
            p=1.5*v*(ia*co+ib*si)
            da=(v*co-60-R*ia)/L+w*ib
            db=(v*si-R*ib)/L-w*ia
        else:
            a=1.5*.005*w*L/(R*R+(w*L)**2)
            b=1-1.5*.005*60*(w*L*co+R*si)/(R*R+(w*L)**2)
            v=200/(b+(b*b+400*a)**.5)
            p=ac((d,v),60)[0].real
            da=db=0.
        g=(2000-p-25*2000/w*f-x)/(20*2000/w)
        return [f,g,gain*2000/w*g-3*x,da,db]
    ti=np.arange(2701)*.001
    z=solve_ivp(rhs,(0,ti[-1]),(d0,0,0,i0.real,i0.imag),method='DOP853',rtol=2e-10,atol=1e-10,t_eval=ti,max_step=.002)
    assert z.success
    return speed(z.y[:2].T),float(z.y[0].max())
def rmse(x,y):return float(np.mean((x-y)**2)**.5)
def measure(folder,receipt):
    values=[]
    for name,prefix in [('original',''),('half','half_')]:
        data=read(folder/(name+'.json'))
        x=np.array(data['rows'])
        def column(tag):return x[:,1+data['names'].index(tag+'.y')]
        assert x.shape[0]==receipt[prefix+'samples']==2801
        assert np.all(np.isfinite(x))
        ix=x[:,0]>=A['sag_s']-1e-9
        before=(x[:,0]>.06)&(x[:,0]<.0999)
        assert abs(column('P')[before].mean()-2000)<C['internal']['max_presag_P_error_W']
        assert abs(column('VREF')[before].mean()-receipt['metrics']['initial_V'])<C['internal']['max_presag_V_error_V']
        assert max(abs(column('VREF')))<200
        assert abs(max(column('DELTA'))-receipt[prefix+'metrics']['max_delta_rad'])<1e-10
        values.append(speed(np.column_stack((column('DELTA')[ix],column('SPEED')[ix]))))
    return values
def analyze(traces=None,pdf=None):
    refs=paper_curves(pdf) if pdf else None
    entries=[]
    for gain,name in zip(gains,names):
        rec=read(P/(name+'.receipt.json'))
        assert sha(P/rec['project'])==rec['sha256'] and rec['identical']
        assert rec['variant']==dict(name=name,kh=gain,R=.048,w=314,L=.012,Ts=.0001)
        cont,peak=independent(gain)
        alg,alg_peak=independent(gain,dynamic=False)
        item=dict(gain_pu=gain,continuous_line_peak_angle_rad=peak,algebraic_peak_angle_rad=alg_peak)
        if refs is not None:item['equation_source_rmse_rad_s']=rmse(alg,refs[gain])
        if traces is not None:
            u,v=measure(traces/name,rec)
            item['time_grid_rmse_rad_s']=rmse(u,v)
            item['vs_continuous_rmse_rad_s']=[rmse(t,cont) for t in (u,v)]
            if refs is not None:item['source_rmse_rad_s']=[rmse(t,refs[gain]) for t in (u,v)]
        entries.append(item)
    out=dict(doi=C['doi'],scope='Fig. 3(a) Table I first rising swings only, speeds over 0.56 to 1.65 rad',entries=entries)
    if traces is not None:
        out['paired_grid_check']=max(row['time_grid_rmse_rad_s'] for row in entries)<C['internal']['max_first_swing_paired_speed_rmse_rad_s']
    if traces is not None and refs is not None:
        out['original_limit_rad_s']=F['strict_max_rmse_rad_s']
        out['max_rmse_rad_s']=max(max(row['source_rmse_rad_s']) for row in entries)
        out['first_swing_gate']=out['max_rmse_rad_s']<out['original_limit_rad_s']
    return out
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--paper',type=Path)
    x=ap.add_mutually_exclusive_group();x.add_argument('--traces',type=Path);x.add_argument('--replay',action='store_true')
    a=ap.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        if a.replay:
            a.traces=Path(temp)
            for name in names:
                subprocess.run(['node',str(P/'replay.cjs'),'--trace-project',name+'.peproj.json','--trace-out',str(a.traces/name)],check=True,stdout=subprocess.DEVNULL)
        print(json.dumps(analyze(a.traces,a.paper),indent=2,allow_nan=False))
