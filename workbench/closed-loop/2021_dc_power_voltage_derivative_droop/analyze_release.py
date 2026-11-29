"""Identify the eight local modes from a native MNA port trace."""
import json,sys
import numpy as np
from scipy.optimize import linear_sum_assignment
def analyze(payload):
    data=np.asarray(payload['rows'],dtype=float)
    cols=[payload['names'].index(s+'.y')+1 for s in ['E1','E2','P1','P2','VF','XI','SHIFT','ILOAD']]
    t=data[:,0];x=data[:,cols];span=t[2:]-t[:-2];mid=t[1:-1]
    # Remove all discontinuous injected-state updates, along with their sample-boundary transients.
    keep=mid>.0004
    for n in range(8):keep &= np.abs(mid-.0015*(n+1))>6e-6
    dx=(x[2:]-x[:-2])/span[:,None];scales=np.max(abs(x),axis=0)
    ns=x[1:-1][keep]/scales
    A=np.linalg.lstsq(ns,dx[keep]/scales,rcond=None)[0].T
    roots=np.linalg.eigvals(A);expected=np.asarray([-1.24,-2.07+2.18j,-2.07-2.18j,-14.9+16j,-14.9-16j,-29.7,-30,-645])
    left,right=linear_sum_assignment(abs(expected[:,None]-roots[None,:]))
    vals=roots[right[np.argsort(left)]]
    return {'native_operator_eigenvalues':[[r.real,r.imag] for r in vals],
            'state_names':['delta_V1','delta_V2','delta_P1','delta_P2','delta_Vf','delta_Xi','delta_shift','delta_Iload'],
            'jacobian_in_normalized_state_coordinates':A.tolist(),'column_scales':scales.tolist(),
            'normalized_design_condition':float(np.linalg.cond(ns)),
            'normalized_relative_residual':float(np.linalg.norm(ns@A.T-dx[keep]/scales)/np.linalg.norm(dx[keep]/scales))}
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--project':
        import os, subprocess
        from pathlib import Path
        # Run the public workbench on the project without altering its control clocks.
        js="""const path=require('node:path'),fs=require('node:fs'),vm=require('node:vm');
        (async()=>{const studio=process.env.REBUILDIEEE_EMT_STUDIO;
        if(!studio)throw Error('Set REBUILDIEEE_EMT_STUDIO to the workbench installation');
        const {ctx}=await require(path.join(path.resolve(studio),'src/topologies/check_phil_ripple.cjs')).load();
        const project=JSON.parse(fs.readFileSync(process.argv[1]));
        const time=vm.runInContext('compute',ctx)(vm.runInContext('validateProject',ctx)(project)).time;
        process.stdout.write(JSON.stringify({rows:time.rows,names:time.names}));})().catch(e=>{console.error(e.message);process.exitCode=1;});"""
        data=json.loads(subprocess.check_output(['node','-e',js,str(Path(sys.argv[2]))]))
    else:
        data=json.load(sys.stdin)
        if 'names' not in data and data.get('signals',[None])[0]=='time_s':
            data['names']=data['signals'][1:]
    print(json.dumps(analyze(data),allow_nan=False))
