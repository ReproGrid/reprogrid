'use strict';
// Reopen the original serialized circuit. Both integrator grids use the same controller sampling clock.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const crypto = require('node:crypto');
const sha = data => crypto.createHash('sha256').update(data).digest('hex');
const json = filename => JSON.parse(fs.readFileSync(filename));
async function main(){
  const studio=process.env.REBUILDIEEE_EMT_STUDIO;
  if(!studio)throw Error('Set REBUILDIEEE_EMT_STUDIO to your installed PHIL workbench directory.');
  const report=json(path.join(__dirname,'release.json'));
  const args=process.argv.slice(2);
  if(args.length && (args.length!==4 || args[0]!=='--trace-project' || !report.project_files.includes(args[1]) || args[2]!=='--trace-out'))
    throw Error('Use --trace-project <manifest project> --trace-out <directory> to export both solver grids.');
  const {ctx,hash}=await require(path.join(path.resolve(studio),'src/topologies/check_phil_ripple.cjs')).load();
  const validate=vm.runInContext('validateProject',ctx), solve=vm.runInContext('compute',ctx);
  const output=[];
  for(const [index,file] of report.project_files.entries()){
    const bytes=fs.readFileSync(path.join(__dirname,file));
    const receipt=json(path.join(__dirname,report.receipts[index]));
    if(sha(bytes)!==receipt.sha256)throw Error('Modified circuit: '+file);
    const project=JSON.parse(bytes), tr=solve(validate(project)).time;
    if(tr.rows.length<2||tr.rows.some(row=>row.some(x=>!Number.isFinite(x))))throw Error('Non-finite waveform: '+file);
    const first=sha(JSON.stringify(tr.rows));
    if(first!==receipt.trace_sha256)throw Error('Waveform differs on the original grid: '+file);
    let fine;
    if(receipt.half_project){
      const finePath=path.resolve(__dirname,path.dirname(report.receipts[index]),receipt.half_project);
      if(!finePath.startsWith(path.resolve(__dirname)+path.sep))throw Error('Invalid fine project path');
      const fineBytes=fs.readFileSync(finePath);
      if(sha(fineBytes)!==receipt.half_project_sha256)throw Error('Modified fine-grid circuit: '+file);
      fine=JSON.parse(fineBytes);
      if(Math.abs(2*fine.solver.dt-project.solver.dt)>1e-14)throw Error('Incorrect refined step');
    }else{
      fine=JSON.parse(bytes);fine.solver.dt/=2;fine.solver.stride*=2;
    }
    const second=solve(validate(fine)).time;
    const fineHash=sha(JSON.stringify(second.rows));
    if(second.rows.length<2||second.rows.some(r=>r.some(x=>!Number.isFinite(x))))throw Error('Non-finite refined waveform: '+file);
    if(receipt.half_trace_sha256&&fineHash!==receipt.half_trace_sha256)throw Error('Refined waveform differs: '+file);
    if(args.length && file===args[1]){
      fs.mkdirSync(args[3],{recursive:true});
      for(const [name,data] of [['original',tr],['half',second]])
        fs.writeFileSync(path.join(args[3],name+'.json'),JSON.stringify({names:data.names,rows:data.rows}));
    }
    output.push({project:file,sha256:receipt.sha256,samples:tr.rows.length,half_samples:second.rows.length,trace:first,half_trace:fineHash});
  }
  console.log(JSON.stringify({doi:report.doi,kernel:hash,projects:output}));
}
main().catch(e=>{console.error(e.message);process.exitCode=1;});
