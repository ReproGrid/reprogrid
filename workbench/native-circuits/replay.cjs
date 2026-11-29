'use strict';
// Run a serialized project via the installed PHIL workbench without rebuilding its topology.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto');
const sha=data=>crypto.createHash('sha256').update(data).digest('hex');
async function main(){
  const studio=process.env.REBUILDIEEE_EMT_STUDIO;
  if(!studio||process.argv.length!==3)throw Error('Set REBUILDIEEE_EMT_STUDIO to the workbench directory; pass --all or one .peproj.json path.');
  const recorded=JSON.parse(fs.readFileSync(path.join(__dirname,'runtime-lock.json'),'utf8'));
  const actual=require('./runtime-lock.cjs').inspect(studio).lock;
  const {ctx,hash}=await require(path.resolve(studio,'src/topologies/check_phil_ripple.cjs')).load();
  const validate=vm.runInContext('validateProject',ctx),compute=vm.runInContext('compute',ctx);
  const all=process.argv[2]==='--all';
  const files=all?JSON.parse(fs.readFileSync(path.join(__dirname,'index.json'),'utf8'))
    .flatMap(p=>p.projects.map(c=>path.join(__dirname,c.project))):[path.resolve(process.argv[2])];
  let identical=0;
  for(const file of files){
    const bytes=fs.readFileSync(file),r=JSON.parse(fs.readFileSync(path.join(path.dirname(file),'receipt.json'),'utf8'));
    if(sha(bytes)!==r.sha256)throw Error('Project checksum mismatch: '+path.basename(file));
    const result=compute(validate(JSON.parse(bytes))).time,trace=sha(JSON.stringify(result.rows));
    const out={project:path.relative(__dirname,file),samples:result.rows.length,kernel:hash,recorded_kernel:r.kernel,
      trace_sha256:trace,recorded_trace_sha256:r.trace_sha256,trace_identical:trace===r.trace_sha256};
    if(out.trace_identical)identical++;
    if(!all||!out.trace_identical)console.log(JSON.stringify(out,null,2));
  }
  if(all)console.log(JSON.stringify({total:files.length,identical,kernel:hash,emt_kernel:actual.wasm.emtWasm64,
    runtime_fingerprint:actual.fingerprint,recorded_runtime_matches:actual.fingerprint===recorded.fingerprint}));
  if(identical!==files.length)process.exitCode=2;
}
main().catch(e=>{console.error(e.message);process.exitCode=1;});
