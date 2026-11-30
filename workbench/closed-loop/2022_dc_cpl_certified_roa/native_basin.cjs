'use strict';
// Replay a public native template while changing only command and starting state.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const crypto=require('node:crypto');
async function main(){
 const runtime=process.env.REBUILDIEEE_EMT_STUDIO;
 if(!runtime)throw Error('Set REBUILDIEEE_EMT_STUDIO to the installed workbench.');
 const template=process.argv[2]||path.join(__dirname,'one-sink-64.8--20--20-2-300-.001-.0005-.5-0-2','one-sink-64.8--20--20-2-300-.001-.0005-.5-0-2.peproj.json');
 const {ctx,hash}=await require(path.join(path.resolve(runtime),'src/topologies/check_phil_ripple.cjs')).load();
 const validate=vm.runInContext('validateProject',ctx),compute=vm.runInContext('compute',ctx);
 const raw=fs.readFileSync(template),base=JSON.parse(raw);
 const refOp=ref=>{const v=(ref+Math.sqrt(ref*ref-600))/2;return {v,i:300/v};};
 function classify(ref,i,v,dt){
   const project=JSON.parse(JSON.stringify(base));const part=Object.fromEntries(project.parts.map(q=>[q.id,q]));
   part.I.params.i0=i;part.V.params.v0=v;
   // Preserve the same controller sample clock when refining the physical integrator.
   const clock=10e-6;
   part.DROOP.params.ts=clock;part.CPL.params.ts=clock;
   part.DROOP.code='out[0]=clamp(('+ref+'-.1*(t<Ts*.5?'+i+':in[0]))/500,0,1);';
   part.CPL.code='state[0]=t<Ts*.5?'+v+':in[0];\nout[0]=.75/fmax(.75,state[0]);';
   project.solver={...project.solver,dt,stop:.17,stride:Math.round(.00004/dt)};
   const tr=compute(validate(project)).time;
   const vi=1+tr.names.indexOf('V.y'),ii=1+tr.names.indexOf('I.y'),last=tr.rows.at(-1),op=refOp(ref);
   if(tr.rows.some(r=>r[vi]<=2))return -1;
   return Math.hypot(last[vi]-op.v,last[ii]-op.i)<.03?1:0;
 }
 const axis=(a,b,n)=>Array.from({length:n},(_,j)=>a+(b-a)*j/(n-1));
 const fine=[];
 for(const dt of [1e-5,5e-6]){
   const currents=axis(-75,85,25),voltages=axis(4,150,25);
   const map=voltages.map(v=>currents.map(i=>classify(64.8,i,v,dt)));
   let lower=57,upper=62;
   const attempts=[];
   // Grid all 49 states around each newly computed operating point.
   function test(ref){
     const op=refOp(ref);const tally={'-1':0,'0':0,'1':0};
     for(const vi of axis(-20,20,7))for(const ii of axis(-20,20,7)){
       const cls=classify(ref,op.i+ii,op.v+vi,dt);tally[String(cls)]++;
     }
     attempts.push({command_V:ref,counts:tally});return tally['1']===49;
   }
   if(test(lower)||!test(upper))throw Error('Initial native interval does not bracket the all-grid recovery boundary.');
   while(upper-lower>.0391){const mid=(lower+upper)/2;if(test(mid))upper=mid;else lower=mid;}
   fine.push({dt_s:dt,controller_sample_s:1e-5,currents_A:currents,voltages_V:voltages,outcomes:map,
     finite_recovery_bracket_V:[lower,upper],search:attempts,counts:Object.fromEntries([-1,0,1].map(k=>[k,map.flat().filter(x=>x===k).length]))});
 }
 const out={source:'Table I, 300 W, 0.5 ohm, 1 mH, 0.5 mF; 0.17 s finite time, 2 V guard and 0.03 terminal joint residual.',kernel:hash,template_sha256:crypto.createHash('sha256').update(raw).digest('hex'),grids:fine};
 console.log(JSON.stringify(out));
}
main().catch(e=>{console.error(e);process.exitCode=1;});
