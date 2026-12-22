"""PV static power-flow boundary. Run python3 analyze_release.py with NumPy,
Node.js and REBUILDIEEE_EMT_STUDIO. Both grids of every project are replayed.
Read references.json for the initial-state and measurement conventions."""
import numpy as np,json
from pathlib import Path
def model(j):
 o=j['op']
 w=2*np.pi*60
 V,I,G=o['v'],complex(o['id'],o['iq']),complex(o['id'],o['giq'])
 E=np.exp(-1j*o['angle']*np.pi/180);X=o['x']
 y0=np.array([I.real,I.imag,V,0,G.real,G.imag,o['ipv'],500,0,0,I.real,I.imag,.003*I.real,.003*I.imag,0])
 def fun(y):
  i,v,g=(complex(*y[k:k+2]) for k in [0,2,4])
  ipv,d,theta,z,aid,aiq,bid,biq,ff=y[6:]
  rot=np.exp(1j*theta);il=i/rot;vl=v/rot
  p=d*d/250000-1;q=(v*(g if j.get('line') else i).conjugate()).imag
  e=complex(aid+p,aiq+q)-il
  U=(complex(vl.real,ff)+.15j*il+.3*e+complex(bid,biq))*rot
  ig=w/X*(v-E-.1*X*g)-1j*w*g
  di=w/.15*(U-v-.003*i)-1j*w*i
  dv=w/.25*(i-g)-1j*w*v
  return np.r_[di.real,di.imag,dv.real,dv.imag,ig.real,ig.imag,(o['edc']-d-.42*ipv)/.003,(ipv-400000*(U*i.conjugate()).real/d)/j.get('cap',.0543),60*vl.imag+z,1400*vl.imag,100*p,100*q,5*e.real,5*e.imag,(vl.imag-ff)*1000]
 assert max(abs(fun(y0)))<1e-7
 h=np.maximum(1,abs(y0))*1e-6
 J=np.column_stack([(fun(y0+e*g)-fun(y0-e*g))/(2*g) for e,g in zip(np.eye(15),h)])
 return sorted(np.linalg.eigvals(J),key=lambda z:-z.real)
import argparse,subprocess,math
here=Path(__file__).resolve().parent
def read(f):return json.loads((here/f).read_bytes())
cfg=read('protocol.json');tr=cfg['trial'];paper=cfg['paper'];bounds=cfg['internal'];target=cfg['original']
names=['nominal']+['x%d_d%d'%(round(x*100),d) for x in tr['X'] for d in tr['phase_deg']]+['line_q','rounded','pulse','cold']
def gettraces(k,source):
    if source=='local':return [read(k+'-'+str(i)+'.json') for i in [1,2]]
    # Same API used in replay.cjs, retaining measured samples for the comparison.
    js="""
    const path=require('node:path'),fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto');
    const read=k=>JSON.parse(fs.readFileSync(k)),sha=s=>crypto.createHash('sha256').update(s).digest('hex');
    (async()=>{const {ctx}=await require(path.resolve(process.env.REBUILDIEEE_EMT_STUDIO,'src/topologies/check_phil_ripple.cjs')).load();
    const rec=read(process.argv[1]+'.receipt.json');
    const results=['','half_'].map(pre=>{
     const file=rec[pre+'project'],buf=fs.readFileSync(file);
     if(sha(buf)!==rec[pre?'half_project_sha256':'sha256'])throw Error('Project changed');
     const t=vm.runInContext('compute',ctx)(vm.runInContext('validateProject',ctx)(JSON.parse(buf))).time;
     if(sha(JSON.stringify(t.rows))!==rec[pre+'trace_sha256'])throw Error('Trace changed');
     return {names:t.names,rows:t.rows}
    });process.stdout.write(JSON.stringify(results))})().catch(e=>{console.error(e.message);process.exitCode=1});
    """
    return json.loads(subprocess.check_output(['node','-e',js,k],cwd=here))
def traces(obj):
    data=np.asarray(obj['rows']);time=data[:,0]
    def get(n):return data[:,1+obj['names'].index(n+'.y')]
    def space(k,base):
        a,b,c=[get(k+ph) for ph in 'ABC']
        return ((2*a-b-c)/3+1j*(b-c)/np.sqrt(3))/base
    vb=paper['Vac_ll_V']*np.sqrt(2/3);ib=vb*paper['S_W']/paper['Vac_ll_V']**2
    i,v,g,e=space('I',ib),space('V',vb),space('J',ib),space('E',vb)
    return time,v,i,g,e,get('VDC'),get('LPV')
def measure(obj):
    t,v,i,g,e,d,ip=traces(obj)
    a,b=tr['reference_window_s'];ix=(t>=a-1e-9)&(t<b-1e-9)
    assert ix.sum()==500
    s=v*i.conjugate();line=v*g.conjugate()
    phase=np.angle(np.mean(v[ix]*e[ix].conjugate()))*180/np.pi
    return dict(p=s.real[ix].mean(),q=s.imag[ix].mean(),q_grid=line.imag[ix].mean(),
         v=abs(v[ix]).mean(),vdc=d[ix].mean(),deg=phase,
         max_kcl=float(abs(i[ix]-g[ix]-1j*paper['B1_pu']*v[ix]).max()),
         peak_q=float(abs(s.imag[ix]).max()),span_p=float(np.ptp(s.real[ix])),
         max_abs_q_trace=float(abs(s.imag).max()))
def critical(b,E=1.):
    # At the nose the quadratic in squared voltage has a repeated positive root.
    P=target['P_pu'];r=paper['Rg_over_Xg']
    def disc(x):return (E*E+2*r*x*P)**2-4*((1-b*x)**2+(r*b*x)**2)*(1+r*r)*(x*P)**2
    lo,hi=.1,1.1
    assert disc(lo)>0>disc(hi)
    for _ in range(65):
        m=(lo+hi)/2
        if disc(m)>0:lo=m
        else:hi=m
    return (lo+hi)/2
def peak(obs,x):
    rows=[obs['x%d_d%d'%(round(100*x),d)] for d in tr['phase_deg']]
    a=np.array([v['deg'] for v in rows]);b=np.array([v['p'] for v in rows])
    c=np.linalg.solve(np.column_stack([a*a,a,np.ones_like(a)]),b)
    mid=-c[1]/2/c[0];assert c[0]<0 and min(a)<mid<max(a)
    return dict(phase_deg=mid,p_pu=np.polyval(c,mid))
def evaluate(source):
    result=[{},{}]
    for k in names:
        orders=read(k+'.receipt.json')['shooting']
        if k!='cold':assert max(o['residual'] for o in orders)<2e-11
        for m,obj in enumerate(gettraces(k,source)):result[m][k]=measure(obj)
    estimates=[];maxima=[]
    expected=critical(paper['B1_pu'])
    for group in result:
        nom=group['nominal']
        assert abs(nom['p']-target['P_pu'])<=bounds['P_operating_pu']
        assert abs(group['line_q']['q_grid'])<bounds['Q_operating_pu']
        for k,row in group.items():
            if k in ('pulse','cold'): continue
            assert row['max_kcl']<bounds['grid_kcl_pu'] and abs(row['vdc']-500)<bounds['dc_error_V'],(k,row)
            if k!='line_q':assert row['peak_q']<bounds['Q_operating_pu']
        x,y=tr['X'];u,v=peak(group,x),peak(group,y);a,b=u['p_pu'],v['p_pu']
        assert a>target['P_pu']>b
        estimate=x+(y-x)*(a-target['P_pu'])/(a-b)
        assert abs(estimate-expected)<bounds['X_vs_independent_pu']
        maxima.append([u,v]);estimates.append(estimate)
    assert abs(estimates[0]-estimates[1])<bounds['X_grids_pu']
    # Isolate the Thevenin voltage convention. The inverse value is not used to initialize the circuit.
    X=target['Xg_pu'];B=paper['B1_pu'];R=paper['Rg_over_Xg'];P=target['P_pu']
    E=math.sqrt(2*X*P*(math.sqrt(((1-B*X)**2+(R*B*X)**2)*(1+R*R))-R))
    assert abs(critical(B,E)-X)<1e-9
    mode=model(read('nominal.receipt.json')['job'])[0]
    assert mode.real>0 and all(o['cold']['peak_q']>.01 for o in result)
    return dict(source='Table II, converter branch at PCC',original=target,
        main_and_half_X_pu=estimates,errors=[x-target['Xg_pu'] for x in estimates],
        within_tolerance=bool(all(abs(x-target['Xg_pu'])<=target['abs_tol_pu'] for x in estimates)),
        analytical_double_root_pu=expected,line_side_pu=critical(0),peak_estimates=maxima,
        sensitivity={'X_at_E_099':critical(B,.99),'X_at_E_101':critical(B,1.01),'E_for_exact_074':E},
        internal={'assumed_continuous_Q_loop_leading_mode_per_s':[mode.real,abs(mode.imag)],
                  'limitation':'The sampled solution needs periodic initialization. The continuous Q-loop assumption has a growing small-signal mode. No stability result is claimed for the paper.'},
        observations=result,source_targets=1,full_paper=False,hardware=False)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Recalculate the static Table II comparison from all editable projects. Requires Node.js, NumPy and REBUILDIEEE_EMT_STUDIO.')
    parser.add_argument('--local',action='store_true',help=argparse.SUPPRESS)
    args=parser.parse_args()
    print(json.dumps(evaluate('local' if args.local else 'replay'),indent=2,allow_nan=False))
