"""Identify effective branch reactances and the placement score from native terminal traces."""
import numpy as np
import json,subprocess,tempfile,shutil,argparse,math,itertools
from pathlib import Path
root=Path(__file__).resolve().parent
def read(p):return json.loads((root/p).read_bytes())
cfg=read('protocol.json');cases=cfg['cases'];p=cfg['table']
edges=np.array(p['lines'])
def score(Q,gfm):
    rem=[k for k in range(4) if k+1 not in gfm]
    return float(np.linalg.eigvalsh(Q[np.ix_(rem,rem)])[0])
def kron(xs):
    D=np.array([np.eye(10)[i-1]-np.eye(10)[j-1] for i,j in edges[:,:2].astype(int)])[:,:9]
    Q=D.T@(D/np.array(xs)[:,None])
    return Q[:4,:4]-Q[:4,4:]@np.linalg.solve(Q[4:,4:],Q[4:,:4])
def reference():
    # Each entry of the open-port impedance is the shared reactance on paths to bus 10.
    paths=[(0,4,5,7),(1,4,5,7),(2,8,6,7),(3,8,6,7)]
    B=np.array([[i in path for i in range(9)] for path in paths],dtype=float)
    Q=np.linalg.inv((B*edges[:,2])@B.T)
    assert abs(Q-kron(edges[:,2])).max()<1e-10
    ev,u=np.linalg.eigh(Q)
    single=[score(Q,[j])for j in range(1,5)]
    pairs={n:score(Q,c['gfm'])for n,c in cases.items()if not c['loads']}
    return dict(matrix=Q.tolist(),all_pll=float(ev[0]),participation=(u[:,0]**2).tolist(),one=single,two=pairs,
      as_edge_weights=score(kron(1/edges[:,2]),[]),best=max(pairs,key=pairs.get))
def strict_test():
    # The two feeder groups meet only at a fixed-voltage grid node. See conditions in the README.
    # Give both units capacity one and branch weights 2 and 5. Pin converter 2.
    records=[]
    for b in [0,.01,.1,1,3]:
        # Adding a transfer branch of weight b makes the reduced network irreducible for b>0.
        low=(7+2*b-math.sqrt(9+4*b*b))/2
        Q=np.array([[2+b,-b],[-b,5+b]])
        assert abs(low-min(np.linalg.eigvalsh(Q)))<1e-12
        records.append(dict(coupling=b,before=low,after=2+b,gain=2+b-low))
    assert records[0]['gain']==0 and all(r['gain']>0 for r in records[1:])
    return records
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
def measure(tr,c):
    data=np.asarray(tr['rows']);t=data[:,0];a=data[:,1:];assert np.isfinite(data).all()
    if c['loads']:
        assert tr['names']==[s+str(j)+'.y'for j in range(1,5)for s in ['PE','Q','DW','MOD']]
        p=a[:,::4];init=(t>.16)&(t<.1999);end=(t>.28)&(t<=.32);trans=(t>.2)&(t<=.24)
        return dict(initial_error=float(np.max(abs(p[init]-1))),max_mod_vector=float(a[:,3::4].max()),
             third_power_first_swing=float(abs(p[trans,2]-1).max()),third_power_recovery_rms=float(np.mean((p[end,2]-1)**2)**.5),
             final_rms=float(np.mean((p[-400:,2]-1)**2)**.5),final_p=p[-1].tolist())
    assert tr['names']==['PE1.y','PE3.y']+[s+str(j)+'.y'for j in range(9)for s in ['Ia','Ua']]
    # Four cycles. Use the last three to avoid initialization. Apply trapezoidal KVL at every electrical step.
    use=t>.01999;I=a[use,2::2].copy();U=a[use,3::2]
    I[:,[5,6]]*=2 # one of two identical parallel branches is instrumented
    dt=np.diff(t[use]);w=2*np.pi*cfg['table']['base_hz']
    z=(np.diff(I,axis=0)/dt[:,None]+c['tau_per_s']*(I[:-1]+I[1:])/2)/w
    y=(U[1:]+U[:-1])/2
    xs=(z*y).sum(0)/(z*z).sum(0)
    error=np.sqrt(np.mean((z*xs-y)**2,axis=0)/np.mean(y*y,axis=0))
    assert max(error)<1e-5 and np.min(xs)>0
    Q=kron(xs)
    return dict(x=xs.tolist(),max_kvl_relative=float(max(error)),gscr=score(Q,c['gfm']),p1_p3_max_error=float(abs(a[use,:2]-1).max()))
def analyze(replay=False):
    ref=reference()
    results={k:[measure(z,c)for z in pair(k,replay)]for k,c in cases.items()}
    rows=[]
    for (i,j),r in zip(itertools.combinations(range(1,5),2),cfg['archived']):
        name='pair'+str(i)+str(j)
        assert cases[name]['gfm']==[i,j] and str([i,j])in r['metric'] and r['tolerance_abs']==.00006
        x=[q['gscr'] for q in results[name]];goal=r['source_value'];d=[v-goal for v in x]
        rows.append(dict(row_id=r['row_id'],case=name,location='Table I, accepted manuscript p. 7',reported=goal,tolerance_abs=r['tolerance_abs'],readings=x,independent=ref['two'][name],errors=d,passed=[abs(y)<r['tolerance_abs']for y in d]))
    return dict(reference=ref,source_comparisons=rows,measurements=results,strictness_example=strict_test(),
      scope='Six static scores only. Overload responses, single placements, alternate weights and the two-feeder construction are separate diagnostics.')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    g=ap.add_mutually_exclusive_group();g.add_argument('--local',action='store_true');g.add_argument('--replay',action='store_true')
    args=ap.parse_args()
    print(json.dumps(analyze(args.replay) if args.local or args.replay else dict(reference=reference(),strictness_example=strict_test()),indent=2,allow_nan=False))
