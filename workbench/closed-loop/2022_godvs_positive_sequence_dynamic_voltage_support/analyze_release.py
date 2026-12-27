"""Extract positive and negative sequence from solved phase signals. Python standard library only."""
import math,cmath,json,subprocess,argparse,tempfile,shutil
from pathlib import Path
root=Path(__file__).resolve().parent
def read(f):return json.loads((root/f).read_bytes())
cfg=read('protocol.json');cases=cfg['cases'];P=cfg['published'];S=cfg['settings']
def geometry(c):
    # With PCC real, feasible angles inside the current circle minimize real power at -arg Z or the circle edge.
    E=c['vg'];L=c['limit'];cap=1000*c['p_kw']/P['S_W'];Z=1/c['scr'];phi=math.atan2(1,c['rx'])
    def evaluate(v):
        edge=math.acos(min(1,max(0,(v*v+E*E-(Z*L)**2)/(2*v*E))))
        angle=-min(phi,edge)
        i=(v-E*cmath.exp(-1j*angle))/(Z*cmath.exp(1j*phi))
        return v*i.real,i,angle
    lo,hi=E,E+Z*L
    if evaluate(hi)[0]<=cap:
        return dict(v=hi,angle_deg=0,i=L,p=hi*L*math.cos(phi),mode=1)
    for _ in range(64):
        m=(lo+hi)/2
        if evaluate(m)[0]>cap:hi=m
        else:lo=m
    power,i,a=evaluate(lo)
    assert abs(power-cap)<1e-10 and abs(i)<=L+1e-10 and abs(a)<math.pi/2
    return dict(v=lo,angle_deg=math.degrees(a),i=abs(i),p=power,mode=2 if abs(abs(i)-L)<1e-8 else 3)
def pair(key,replay):
    if not replay:return [read('traces/'+key+'_'+str(step)+'.json') for step in (1,2)]
    with tempfile.TemporaryDirectory() as folder:
        dest=Path(folder);manifest=read('release.json');idx=manifest['project_files'].index(key+'.peproj.json')
        for field in ('project_files','receipts'):
            name=manifest[field][idx];assert name==key+('.peproj.json' if field=='project_files' else '.receipt.json')
            manifest[field]=[name];shutil.copyfile(root/name,dest/name)
        (dest/'release.json').write_text(json.dumps(manifest));shutil.copyfile(root/'replay.cjs',dest/'replay.cjs')
        subprocess.run(['node','replay.cjs','--trace-project',key+'.peproj.json','--trace-out',folder],cwd=dest,check=True,stdout=subprocess.DEVNULL)
        return [read(dest/name)for name in ['original.json','half.json']]
def phases(r,k,b):
    return complex((2*r[k]-r[k+2]-r[k+4])/3,(r[k+2]-r[k+4])/math.sqrt(3))/b
vbase=math.sqrt(2/3)*P['voltage_LV_VLL'];ibase=P['S_W']/(1.5*vbase)
def meter(tr,c):
    assert tr['names']==[s+'.y' for s in 'VDC LFA VPA LFB VPB LFC VPC MODE POS EST ID IQ'.split()]
    h=S['record_us']*1e-6
    n=round(.1/h);rows=tr['rows']
    assert len(rows)==1+round(S['stop_s']/h)
    def window(data):
        v=i=nv=ni=0j;power=dc=0
        for r in data:
            rot=cmath.exp(-2j*math.pi*P['frequency_Hz']*r[0]);a=phases(r,3,vbase);b=phases(r,2,ibase)
            v+=a*rot;i+=b*rot;nv+=a*rot.conjugate();ni+=b*rot.conjugate()
            power+=(a*b.conjugate()).real;dc+=r[1]
        v/=n;i/=n;nv/=n;ni/=n
        pred=c['vg']+i*cmath.rect(1/c['scr'],math.atan2(1,c['rx']))
        return dict(voltage=abs(v),angle_deg=math.degrees(cmath.phase(v)),current=abs(i),vminus=abs(nv),iminus=abs(ni),p_pu=power/n,dc_V=dc/n,
            network_residual=abs(pred-v),mode=round(data[-1][8]),vgrid_est=data[-1][10],stationary_spread=max(z[9] for z in data)-min(z[9]for z in data))
    u=window(rows[-n:]);u.update(previous_window=window(rows[-2*n:-n])['voltage'],instantaneous_current_max=max(abs(phases(r,2,ibase)) for r in rows))
    return u
def analyze(replay=False):
    ref={k:geometry(c) for k,c in cases.items()}
    data={k:[meter(z,c)for z in pair(k,replay)]for k,c in cases.items()}
    results=[]
    for j,k in enumerate('ABC'):
        row=cfg['archived'][j];target=row['source_value'];tol=row['tolerance_abs']
        assert target==[.55,.5157,.1557][j] and tol==.002
        sample=[q['voltage'] for q in data[k]];diff=[x-target for x in sample]
        assert all(abs(q['voltage']-q['previous_window'])<.0002 and q['stationary_spread']<.001 and q['mode']==j+1 and q['network_residual']<.001 for q in data[k])
        assert abs(ref[k]['v']-target)<tol
        results.append(dict(row_id=row['row_id'],case=k,location=['Sec. V-A p. 7','Sec. V-B p. 7','Sec. V-C pp. 7-8'][j],reported=target,tolerance_abs=tol,readings=sample,signed_errors=diff,independent=ref[k]['v'],passed=[abs(v)<tol for v in diff]))
    return dict(reference=ref,measurements=data,source_comparisons=results,notes='Only three theoretical voltage targets count. Extra cases are sensitivity probes. The direct-angle run can lose tracking. The reference column describes an ideal feasible optimum even for failed or biased realizations.')
def dense():
    # Denser odd recording strides sample different phases of the digital hold.
    runner=r'''
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const read=f=>JSON.parse(fs.readFileSync(f));
(async()=>{
const {ctx}=await require(path.join(path.resolve(process.env.REBUILDIEEE_EMT_STUDIO),'src/topologies/check_phil_ripple.cjs')).load();
const validate=vm.runInContext('validateProject',ctx),solve=vm.runInContext('compute',ctx);
const rt={simulate:p=>solve(validate(p)).time};
let check={};
for(let k of ['A','B','C','A_faster','B_faster','C_faster']){
 let checks=[];
 for(let j of [1,2]){
 let p=read(k+'.peproj.json');p.solver.dt/=j;p.solver.stride=p.solver.dt>1e-5?1:(p.solver.dt>5e-6?3:5);let t=rt.simulate(p),n=Math.round(.1/p.solver.dt/p.solver.stride),rows=t.rows.slice(-n);
 let a=0,b=0,g=0,h=0,w=0
 for(let r of rows){
 let c=Math.cos(120*Math.PI*r[0]),s=Math.sin(120*Math.PI*r[0]);
 for(let z of [2,3]){
 let base=z===3?250*Math.sqrt(2/3):250*Math.sqrt(8/3)*2;
 let x=(2*r[z]-r[z+2]-r[z+4])/(3*base),y=(r[z+2]-r[z+4])/(Math.sqrt(3)*base)
 if(z===3){a+=x*c+y*s;b+=y*c-x*s}else{g+=x*c+y*s;h+=y*c-x*s}
 }
 w+=(r[2]*r[3]+r[4]*r[5]+r[6]*r[7])/250000
 }
 checks.push([n,Math.hypot(a,b)/n,Math.hypot(g,h)/n,w/n]);
 }
 check[k]=checks;
}
console.log(JSON.stringify(check,null,2))
})()
'''
    return json.loads(subprocess.check_output(['node','-e',runner],cwd=root))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    g=ap.add_mutually_exclusive_group();g.add_argument('--local',action='store_true');g.add_argument('--replay',action='store_true')
    g.add_argument('--dense',action='store_true')
    args=ap.parse_args()
    print(json.dumps(dense() if args.dense else analyze(args.replay) if args.local or args.replay else {k:geometry(c) for k,c in cases.items()},indent=2,allow_nan=False))
