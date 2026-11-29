"""Harmonic injection, matched transient pairs and physical grid power from native port readings."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import numpy as np

def read(p):return json.loads(p.read_bytes())
def measured(m,name):
    return m[:,name] if isinstance(name,int) else None
def phase_complex(j,arr,tag):
    abc=arr[:,[1+j['names'].index(tag+k+'.y') for k in 'ABC']]
    return (2*abc[:,0]-abc[:,1]-abc[:,2]+1j*np.sqrt(3)*(abc[:,1]-abc[:,2]))/3
def impedance(j,hz):
    a=np.array(j['rows']);t=a[:,0];keep=(t>=.42)&(t<.92);a=a[keep];t=t[keep]
    frequencies=list(dict.fromkeys([0,50,-50,hz,100-hz,-hz,hz-100]))
    basis=np.exp(2j*np.pi*t[:,None]*np.array(frequencies)[None,:])
    v=np.linalg.lstsq(basis,phase_complex(j,a,'PCC'),rcond=None)[0][frequencies.index(hz)]
    i=np.linalg.lstsq(basis,phase_complex(j,a,'IW'),rcond=None)[0][frequencies.index(hz)]
    return dict(hz=hz,port_voltage_injected_V=float(abs(v)),positive_sequence_wind_impedance_ohm=float(abs(v/i)),grid_impedance_ohm=float(abs(.01+2j*np.pi*hz*.0004)))
def crossing(entries):
    a=sorted(entries,key=lambda d:d['hz']);out=[]
    for lo,hi in zip(a,a[1:]):
        l=lo['positive_sequence_wind_impedance_ohm']-lo['grid_impedance_ohm'];r=hi['positive_sequence_wind_impedance_ohm']-hi['grid_impedance_ohm']
        if l*r<0:out.append(lo['hz']-l*(hi['hz']-lo['hz'])/(r-l))
    return out
def transient(pulse,quiet):
    a=np.array(pulse['rows']);b=np.array(quiet['rows']);t=a[:,0];assert np.array_equal(t,b[:,0])
    idx=1+pulse['names'].index('P_WIND.y');dp=a[:,idx]-b[:,idx]
    centers=[];rms=[]
    for begin in np.arange(.34,.73,.04):
        sel=(t>=begin)&(t<begin+.06);x=dp[sel];rms.append(float(np.sqrt(np.mean((x-x.mean())**2))));centers.append(float(begin+.03))
    slope=float(np.polyfit(centers,np.log(rms),1)[0])
    win=(t>=.34)&(t<.73);dt=np.median(np.diff(t[win]));spectrum=abs(np.fft.rfft((dp[win]-np.mean(dp[win]))*np.hanning(sum(win)),65536))
    fr=np.fft.rfftfreq(65536,dt);band=(fr>15)&(fr<130)
    return dict(rms_window_centers_s=centers,rms_W=rms,growth_per_s=slope,positive_frequency_peak_Hz=float(fr[band][np.argmax(spectrum[band])]),grows=slope>0)
def grid_power(j):
    a=np.array(j['rows']);t=a[:,0]
    def v(tag):return a[:,1+j['names'].index(tag+'.y')]
    pg=sum(v('PCC'+p)*v('ZG'+p) for p in 'ABC');return t,pg
def analyze(folder,raw):
    projects=read(folder/'release.json')['project_files']
    rs=[(Path(f).parent.as_posix(),read(folder/(Path(f).parent/'receipt.json'))['parameters']) for f in projects]
    def tr(n):return raw[n]
    freq=[impedance(tr(n),r['hz']) for n,r in rs if r['mode']=='scan']
    rates={}
    for n,r in rs:
        if r['run']=='pulse' and r.get('sensor')=='separate' and n.replace('-pulse-','-quiet-') in raw:
            k='no-BESS' if r['mode']=='none' else str(round(r['wf']/(2*np.pi)))+'Hz'
            rates[k]=transient(tr(n),tr(n.replace('-pulse-','-quiet-')))
    figs={}
    for n,r in rs:
        if r['run'].startswith('fig'):
            t,p=grid_power(tr(n));figs[n]={}
            for lo,hi in [(.045,.095),(.29,.36),(.58,.66),(.82,.90),(1.40,1.55)]:
                mask=(t>=lo)&(t<hi)
                if mask.any():figs[n][str(lo)]=float(np.mean(p[mask]))
    return dict(impedance=sorted(freq,key=lambda v:v['hz']),magnitude_crossings_Hz=crossing(freq),matched_gfl_modes=rates,event_grid_power_W=figs)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--fine',action='store_true');opt=ap.parse_args()
    base=Path(__file__).resolve().parent;rep=read(base/'release.json')
    cmd="""const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');(async()=>{const s=process.env.REBUILDIEEE_EMT_STUDIO;const {ctx}=await require(path.resolve(s,'src/topologies/check_phil_ripple.cjs')).load();let p=JSON.parse(fs.readFileSync(process.argv[1]));if(process.argv[2]==='fine'){p.solver.dt/=2;p.solver.stride*=2;}const t=vm.runInContext('compute',ctx)(vm.runInContext('validateProject',ctx)(p)).time;process.stdout.write(JSON.stringify({names:t.names,rows:t.rows}));})().catch(e=>{console.error(e.message);process.exitCode=1;});"""
    args={}
    for f in rep['project_files']:
        args[Path(f).parent.as_posix()]=json.loads(subprocess.check_output(['node','-e',cmd,str(base/f),'fine' if opt.fine else 'base']))
    print(json.dumps(analyze(base,args),indent=2,allow_nan=False))
