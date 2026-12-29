"""Reconstruct live digraphs and the differential frequency state from measured PHIL outputs."""
import argparse,hashlib,json,math,subprocess,tempfile,shutil
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
def read(p):return json.loads((root/p).read_bytes())
cfg=read('protocol.json');cases=cfg['cases'];p=cfg['assumed'];o=cfg['source']
def reference():
    independent={}
    # Reference pin at DG1. Traverse the surviving Fig. 7 edges without consulting the projects.
    for name,adj in [('G1',{1:[2],2:[3],3:[4],4:[5]}),('G2',{1:[2],2:[3],3:[4,5]})]:
        live={1,2,3,5};seen={1}
        for _ in range(5):seen.update([j for i in seen for j in adj.get(i,[]) if j in live])
        independent[name]=dict(reached=sorted(seen),unreached=sorted(live-seen))
    # DG4 and DG5 both receive DG3. Their nominal frequencies are omega+mP.
    g=o['K']*o['aomega0'];assert g==2000
    ex=[(2.503/2.5)**(sign*g) for sign in [1,-1]]
    return dict(graph=independent,rate_at_enable_per_s=g/2.5,legacy_gain_per_s=5000/2.5,
        continuous_3ms=dict(printed=ex[0],reversed=ex[1]),
        caveat='The sign test uses Eqs. (1), (23) and (25) directly with Fig. 7(b). It does not assume that Eq. (21) simultaneously holds under varying power.')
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
def wiring(key):
    doc=read(key+'.peproj.json');pairs={w['b']:w['a'] for w in doc['wires']}
    parent=[]
    for k in range(2,6):
        a=pairs[f'K{k}.u6'];b=pairs[f'K{k}.u7']
        j=int(a[1]);assert a==f'K{j}.y2' and b==f'K{j}.y3' and j<k
        parent.append([j,k])
    return parent

def topology(edges,active,rx):
    # On this rooted forest the count of unpinned components equals rank deficiency.
    M=np.zeros((5,5));M[0,0]=rx[0]
    usable=[]
    for i,j in edges:
        if rx[j-1]:
            assert i in active and j in active
            M[j-1,j-1]+=1;M[j-1,i-1]-=1;usable.append([i,j])
    idx=np.array(active)-1;M=M[np.ix_(idx,idx)]
    return dict(receiving=rx.astype(int).tolist(),edges=usable,block=M.astype(int).tolist(),unanchored=int(len(idx)-np.linalg.matrix_rank(M)))
def inspect(tr,c,wires):
    assert tr['names']==[tag+str(j)+'.y' for j in range(1,6) for tag in ['P','HZ','V','RX']]
    a=np.array(tr['rows']);assert np.isfinite(a).all()
    t=a[:,0];P=a[:,1::4];F=a[:,2::4];V=a[:,3::4];R=a[:,4::4]
    assert np.all(np.abs(t-np.arange(len(t))*.0005)<1e-8)
    x=F*(2*np.pi)+P*np.array(p['mp'])*1000*c['droop']
    init=(t>1.3)&(t<1.49)
    result=dict(primary_Hz=float(np.mean(F[init])),primary_kW=P[init].mean(0).tolist(),primary_V=V[init].mean(0).tolist(),
        last_Hz=F[-1].tolist(),peak_voltage_V=float(V.max()))
    if 'delta' in c:
        assert c['graph']=='G2' and wires[-2:]==[[3,4],[3,5]]
        delta=x[-7:,3]-x[-7:,4];gains=delta/c['delta'];h=c['Ts']
        assert abs(gains[0]-1)<1e-8
        phi=np.cumprod([1+c['sign']*2000*h/(2.5+j*h) for j in range(round(.003/h))])
        check=np.r_[1,phi[round(.0005/h)-1::round(.0005/h)]]
        err=max(abs(check-gains))
        assert err<1e-8
        result['sibling']=dict(measured_gain=gains.tolist(),euler=check.tolist(),max_abs_err=float(err))
    if c['stop']<3:return result,x[:,4]
    def rx(lo,hi):
        r=R[(t>lo)&(t<hi)];assert np.all(r==r[0]) and set(np.unique(r)).issubset({0,1})
        return r[0]
    full=[1,2,3,4,5]
    pre=topology(wires,full,rx(2.6,2.99))
    post=topology(wires,full,rx(3.51,4.22))
    live=[1,2,3,5] if c['cut'] and not c['relay'] else full
    mid=topology(wires,live,rx(3.01,3.49))
    assert pre==post and not pre['unanchored']
    dur=(t>3.3)&(t<3.49)
    if c['cut']:assert np.max(abs(P[dur,3]))<.1
    result.update(before_and_after=pre,during=mid,disconnected_kW=P[dur].mean(0).tolist(),
        dispersed_Hz=float(np.std(F[dur,4])),DG5_command_span=float(np.ptp(x[dur,4])),
        peak_rejoin_kW=float(P[(t>=3.5)&(t<3.7),3].max()),final_V=V[-1].tolist())
    return result,x[:,4]
def analyze(replay=False):
    ref=reference();results={};cmd={};pulse={}
    for name,c in cases.items():
        wires=wiring(name);assert wires==[[a+1,b+1]for a,b in o[c['graph']]]
        raw=pair(name,replay);items=[inspect(v,c,wires)for v in raw]
        results[name]=[r for r,x in items];cmd[name]=np.array([x for r,x in items])
    rows=[]
    for name,r in zip(('G1','G2'),cfg['archived']):
        readings=[x['during']['unanchored'] for x in results[name]]
        ref_num=len(ref['graph'][name]['unreached'])
        assert r['tolerance_abs']==0 and name in r['metric'] and ref_num==r['source_value']
        rows.append(dict(row_id=r['row_id'],case=name,location='Fig. 7, PDF p. 8 and Section V-A. Structural consequence assuming simultaneous loss of DG4 communications and power.',
                         archived_graph_implication=ref_num,readings=readings,tolerance_abs=0,passed=[k==ref_num for k in readings]))
        # Paired 0.25 rad/s impulses at 3.1 s, no new noise. Preserve the physical feedback path.
        u=cmd[name+'_pulse']-cmd[name+'_quiet']
        pulse[name]=[dict(after_0_5ms=float(x[6201]),after_10ms=float(x[6220]),after_50ms=float(x[6300]),after_300ms=float(x[6800])) for x in u]
    assert results['G1_relay'][0]['during']['unanchored']==results['G1_hold'][1]['during']['unanchored']==0
    return dict(reference=ref,source_comparisons=rows,measurements=results,pulse_response=pulse,
        scope='Two graph implications only. Growth, relay assumptions, packet noise, timing and electrical response are separate internal diagnostics.')
if __name__=='__main__':
    ap=argparse.ArgumentParser();m=ap.add_mutually_exclusive_group()
    m.add_argument('--local',action='store_true');m.add_argument('--replay',action='store_true');a=ap.parse_args()
    print(json.dumps(analyze(a.replay) if a.replay or a.local else reference(),indent=2,allow_nan=False))
