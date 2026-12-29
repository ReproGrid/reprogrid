"""Recount transmissions, recompute load diagnostics and test the semantics of a threshold jump."""
from fractions import Fraction as F
from pathlib import Path
import argparse,json,tempfile,subprocess,shutil
import numpy as np
root=Path(__file__).resolve().parent
def read(f):return json.loads((root/f).read_bytes())
cfg=read('protocol.json');cases=cfg['cases'];p=cfg['table'];V=380*np.sqrt(2/3)
def boundary():
    # Frequency deviations. One undirected edge. Only node 1 pinned. Unit gain.
    alpha,beta=F(49,80),F(5,21)
    h1,h2=F(1,4),F(1,3)
    for h,d in [(h1,F(3,2)),(h2,F(1))]:
        assert 0<beta<1/d and h*h==alpha*beta*(1-beta*d)/d
    # The held first sample p decays geometrically to q/2. Node 2 never
    # transmits under a root-only guard since its error escapes by a jump.
    q=F(-1,2);u=F(1);v=q;rows=[]
    for n in range(64):
        assert u==q/2+(1-q/2)*F(1,2)**n
        e1=q-2*u;e2=u-q;assert e1<0 and e2>F(1,4)
        if n:assert v-q>h2*e2
        err1=abs(h1*e1);assert err1==h1*abs(e1)
        v+=h1*e2
        before=(v-q)**2-(h2*e2)**2
        u+=h1*e1
        after=(v-q)**2-(h2*(u-q))**2
        if n==0:
            assert u==F(3,8) and v==F(-1,8) and before<0 and after>0
        else:assert before>0
        assert after>0 and v==q+F(n+1,16)+F(5,8)*(1-F(1,2)**(n+1))
        if n+1 in [1,2,3,4,16,32,64]:
            rows.append(dict(n=n+1,time=str((n+1)*h1),held1=str(u),held2=str(q),actual2=str(v),f2_before=str(before),f2_after=str(after)))
    # With a nonnegative crossing check on reception, node 2 also sends
    # at the first update. Its post-update guard is strictly negative.
    pair=(F(3,8),F(-1,8))
    new_e=[pair[1]-2*pair[0],pair[0]-pair[1]]
    guards=[-(e*h)**2 for e,h in zip(new_e,[h1,h2])]
    assert max(guards)<0
    # A second positive control uses one common periodic update per 1/4 s.
    # The infinity norm of the square of the transition matrix is < 1.
    M=[[F(1,2),F(1,4)],[F(1,4),F(3,4)]]
    m2=[[sum(M[i][k]*M[k][j] for k in range(2))for j in range(2)]for i in range(2)]
    bound=max(map(sum,m2));assert bound==F(15,16)
    return dict(alpha=str(alpha),beta=str(beta),threshold_ratios=[str(h1),str(h2)],equality_only=rows,
       crossing_plus_reception_guard=list(map(str,guards)),periodic_two_step_bound=str(bound),
       scope='A jump can skip a literal equality test in Eqs. 17 and 18. Reception checks remove this example. The periodic control is separate. No inference about the PSCAD implementation.')
def independent():
    # Use the branch incidence residuals, rather than solving the nodal initial flow again.
    b=cfg['initial']
    def z(name):return np.array([complex(x,y) for x,y in b[name]])
    i=z('current');v=z('voltage');line=z('line_i');load=z('load_i')
    freq=100*np.pi-p['Dp'][0]*b['P'][0]
    bus=v-(p['DG_R']+1j*freq*p['DG_L'])*i
    kcl=i-np.diff(np.r_[0,line,0])-np.array([0,load[0],0,load[1]])
    kvl=np.diff(bus)+(np.array(p['line_R'])+1j*freq*np.array(p['line_L']))*line
    s=1.5*v*i.conj()
    y=np.array(b['Z']);load_v=load*(y[:,0]+1j*freq*y[:,1]/(100*np.pi))
    errors=dict(KCL_A=max(abs(kcl)),KVL_V=max(max(abs(kvl)),max(abs(load_v-bus[[1,3]]))),
        omega=max(abs(freq+np.array(p['Dp'])*s.real-100*np.pi)),droop_V=max(abs(abs(v)+np.array(p['Dq'])*s.imag-V)))
    assert max(errors.values())<1e-8
    stamps=[ms for ms in range(2000,6001,5)]
    return dict(initial_equilibrium={k:float(x)for k,x in errors.items()},initial_P_W=b['P'],primary_frequency_rad_s=freq,
      periodic_reference={'(2,6]':sum(2000<x<=6000 for x in stamps),'(2,6)':sum(2000<x<6000 for x in stamps),'[2,6]':len(stamps)})
def pair(key,replay):
    if not replay:return [read('traces/'+key+'_'+str(step)+'.json') for step in (1,2)]
    with tempfile.TemporaryDirectory() as folder:
        dest=Path(folder);manifest=read('release.json');idx=manifest['project_files'].index(key+'.peproj.json')
        for field in ('project_files','receipts'):
            name=manifest[field][idx];assert name==key+('.peproj.json' if field=='project_files' else '.receipt.json')
            manifest[field]=[name];shutil.copyfile(root/name,dest/name)
        fine=key+'.half.peproj.json'
        if (root/fine).is_file():shutil.copyfile(root/fine,dest/fine)
        (dest/'release.json').write_text(json.dumps(manifest))
        helper=root/'replay.cjs';helper=helper if helper.is_file() else root.parents[1]/'closed_loop/replay.cjs'
        shutil.copyfile(helper,dest/'replay.cjs')
        subprocess.run(['node','replay.cjs','--trace-project',key+'.peproj.json','--trace-out',folder],cwd=dest,check=True,stdout=subprocess.DEVNULL)
        return [read(dest/name)for name in ['original.json','half.json']]
def signals(tr):
    a=np.asarray(tr['rows']);assert np.isfinite(a).all()
    t=a[:,0];assert np.max(abs(t-.005*np.arange(len(t))))<1e-9
    get=lambda tag:a[:,1+tr['names'].index(tag+'.y')]
    c={};b={}
    for key in 'VWP':
        packed=get('SUM'+key)
        assert np.array_equal(packed,packed.astype(np.int64))
        x=packed.astype(np.int64)
        c[key]=np.stack([get('N'+key+'1'),x%4096,(x//4096)%4096,x//16777216],axis=1)
        b[key]=np.stack([get(key+str(i))for i in range(1,5)],axis=1)
    return t,b['V']/V+1,b['W']+100*np.pi,b['P']/1e3,np.stack([c[k] for k in 'VWP'],axis=2)
def ideal_voltage(x,a,b,clock=.00025,n=800):
    # Closed-form hold update of the compensated voltage channel. No electrical simulation.
    D=np.diff(np.eye(4),axis=0)
    A=-(D.T@D+np.diag([1,0,0,0]))
    X=np.tile(x,(len(a),1));last=X.copy();old=np.zeros_like(X)
    d=np.array([1.5,2,2,1])
    threshold=a[:,None]*b*(1-b*d)/d
    counter=np.zeros_like(X,dtype=int)
    values=[]
    for j in range(n+1):
        # DG command latch is one local tick ahead of the values on the scope.
        xi=X+clock*old
        transmit=(last-xi)**2>threshold*(last@A)**2+1e-15
        last=np.where(transmit,xi,last)
        counter+=transmit
        new=6*(last@A)
        X+=(.005-4*clock)*new+4*clock*old
        old=new
        if len(a)<=4:values.append(X.copy())
    return counter,np.asarray(values)
def inverse(x):
    alpha=np.arange(3000,18000)/100000
    c,_=ideal_voltage(x,alpha,.25)
    return dict(alpha_with_DG1_223=alpha[c[:,0]==223].tolist(),alpha_start=.03,alpha_stop_excluded=.18,step=.00001,
      voltage_events_DG1_range=[int(c[:,0].min()),int(c[:,0].max())],role='Post hoc ideal-inner-loop sweep. Recheck in the native circuits. Not a source comparison.')
def measure(tr,key):
    t,v,w,pw,counts=signals(tr);case=cases[key]
    # Scopes at a controller edge report the counter just before the edge.
    # Therefore diff[k] represents sends at t[k]. The reset/init is excluded.
    sends=np.diff(counts,axis=0);assert ((sends==0)|(sends==1)).all() and not sends[:400].any()
    assert (sends[400]==(case['mode']!='primary')).all()
    number=sends[401:1201].sum(axis=0).astype(int)
    if case['mode']=='periodic':assert sends[400:].all()
    def median(x,a,b):
        return float(np.median(x[(t>=a-1e-10)&(t<=b+1e-10)]))
    evidence={'008-01':median(v[:,0],2.45,2.65),'008-02':median(v[:,0],5.4,5.65),'008-03':median(w.mean(axis=1),5.55,5.85)}
    if t[-1]>=12:evidence['008-04']=median(w.mean(axis=1),11.2,11.65)
    x=dict(packets_V_W_P=number.tolist(),packet_total=int(number.sum()),DG1_open_interval=int(number[0,1]-sends[1200,0,1]),
       windows=evidence,initial_average_P_kW=pw[399].tolist(),final_frequency_rad_s=w[-1].tolist(),end_voltage_pu=v[-1].tolist(),
       active_spread_rad_s=float(np.ptp(pw[-1]*np.array(p['Dp'])*1000)),
       voltage_range_pu=[float(v[1:].min()),float(v[1:].max())],frequency_range_rad_s=[float(w.min()),float(w.max())])
    if t[-1]>=17:
        x['combined_power_kW']=[median(pw.sum(axis=1),a,a+.3) for a in (6.5,11.5,16.5)]
    if key=='event' or key.startswith('inverse'):
        initial=(v[400]-1)*V
        pred,curve=ideal_voltage(initial,np.array([case.get('alphaV',case['alpha'])]),case['beta'])
        err=np.max(abs(curve[:,0,:]-(v[401:1202]-1)*V))
        assert err<1e-7 and (pred[0]==number[:,0]).all(),(key,err,pred[0],number[:,0])
        x['independent_voltage_max_error_V']=float(err)
        x['V_initial_deviation_V']=initial.tolist()
    return x
def analyze(replay=False):
    data={k:[measure(tr,k)for tr in pair(k,replay)]for k in cases}
    rows={x['row_id']:x for x in cfg['archived']}
    r=rows['008-06'];values=[x['packets_V_W_P'][0][1]for x in data['lc_periodic']]
    assert r['evidence_scope']=='paper' and r['tolerance_abs']==1 and r['source_value']==799
    comparison=dict(**r,case='lc_periodic',readings=values,passed=[abs(v-r['source_value'])<=r['tolerance_abs']for v in values])
    assert all(comparison['passed'])
    diagnostics=[]
    for key,r in sorted(rows.items()):
        if key=='008-06':continue
        readings=[x['windows'][key] if key in x['windows'] else x['packets_V_W_P'][0][{'008-05':1,'008-07':0,'008-08':2}[key]] for x in data['lc_event']]
        diagnostics.append(dict(**r,readings=readings,case='lc_event',counted=False))
    return dict(inversion=inverse(data['event'][1]['V_initial_deviation_V']),source_comparisons=[comparison],assumed_diagnostics=diagnostics,measurements=data,reference=independent(),guard=boundary())
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    g=ap.add_mutually_exclusive_group()
    g.add_argument('--local',action='store_true');g.add_argument('--replay',action='store_true')
    a=ap.parse_args();print(json.dumps(analyze(a.replay)if a.local or a.replay else dict(reference=independent(),guard=boundary()),indent=2,allow_nan=False))
