"""Read the three-phase simulation and the per-device transition counts from the supplied primary PDF."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np
import pymupdf
PIN='3e6058f9ac799e6208cea602576fa770fac835100f30790c049931e0a7767cef'
def points(path):
    return np.array([tuple(p) for it in path['items'] if it[0] in ('l','c') for p in (it[1],it[-1])])
def fundamental(path,axis):
    a,b,ymax,ymin,val=axis
    z=points(path);xs=(z[:,0]-a)*.2/(b-a);ys=val*(1-2*(z[:,1]-ymax)/(ymin-ymax))
    x,inv=np.unique(np.round(xs,7),return_inverse=True)
    y=np.bincount(inv,weights=ys)/np.bincount(inv)
    t=np.linspace(.02,.18,8000,endpoint=False);yy=np.interp(t,x,y)
    A=np.column_stack([np.cos(2*np.pi*50*t),np.sin(2*np.pi*50*t),np.ones(len(t))]);p=np.linalg.lstsq(A,yy,rcond=None)[0]
    return complex(p[0],-p[1])
def source(pdf):
    assert sha256(pdf.read_bytes()).hexdigest()==PIN
    with pymupdf.open(pdf) as doc:
        drawings={p['seqno']:p for p in doc[5].get_drawings()}
        phases={}
        for i,ph in enumerate('ABC'):
            v=fundamental(drawings[384+i],(81.834,281.907,230.075,301.53,500))
            a=fundamental(drawings[412+i],(85.635,282.086,350.521,420.681,4000))
            z=v/a
            phases[ph]=dict(voltage_peak_V=abs(v),current_peak_A=abs(a),load_Z_ohm=[z.real,z.imag],
                measured_voltage_lead_deg=float(np.angle(z,deg=True)),current_phase_deg=float(np.angle(a,deg=True)))
        paths={p['seqno']:p for p in doc[7].get_drawings()}
        modes=[]
        for k in [461,463,465,467,469,471]:
            rects=[q[1] for q in drawings[k]['items'] if q[0]=='re']
            assert len(rects)==31 and rects[1].y0<rects[0].y0
            modes.append([(272.28638-q.y0)*600/(272.28638-198.07) for q in rects[1:21]])
        groups={}
        for label,ids in [('direct',[413,417,421,425]),('feedback',[429,433,437,441])]:
            counts=[]
            for id in ids:
                z=points(paths[id]);u=z[z[:,0]>=547.60,1];assert len(u)>1
                counts.append(float((579.40-np.median(u))*400/(579.40-492.88)))
            groups[label]=counts
    return dict(source_sha256=PIN,fig8_by_phase=phases,fig16_leg_counts_100ms=groups,
        fig9b_harmonics_summary=[dict(order=j+1,six_leg_range_A=[float(min(v)),float(max(v))],six_leg_mean_A=float(np.mean(v))) for j,v in enumerate(zip(*modes))],
        fig16_total_count_ratio=sum(groups['feedback'])/sum(groups['direct']),
        scope='Fig. 8 plots ten fundamental periods. A shared 20–180 ms fit gives the simulated load-terminal V/I. Fig. 16 uses the terminal y position of the filled vector strokes at 100 ms, in four colors per mode. The ratio of total counts uses all four legs.')
if __name__=='__main__':print(json.dumps(source(Path(sys.argv[1])),indent=2))
