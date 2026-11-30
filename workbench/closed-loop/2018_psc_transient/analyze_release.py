"""Read numerical windows of Figs. 9 and 10 from a reader-supplied author PDF."""
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
import pymupdf
SHA='d3d5c711f4de50eaaa6c446a2cd5f731b14a2dd165b71ee5cd8577f978c76f39'
def readback(filename):
    assert sha256(filename.read_bytes()).hexdigest()==SHA
    doc=pymupdf.open(filename);draw=doc[7].get_drawings()
    result={}
    for name,dp,da,yzero,pstep,azero,astep in [
        ('I',37,36,90.07,16.36,125.45,16.1),
        ('II-uncleared',70,85,228.42,8.29,280.60,8.17),
        ('II-late',136,135,378.81,7.87,431.94,8.24),
        ('II-early',186,189,546.08,16.42,582.42,16.93)]:
        windows={}
        for index,label,zero,step in [(dp,'power_pu',yzero,pstep),(da,'wrapped_angle_deg',azero,astep/90)]:
            d=draw[index];pts=[]
            assert len(d['items'])>300 and d['rect'].width>155
            if label=='power_pu':assert tuple(d['color'])==(1.,0.,0.)
            for row in d['items']:
                if row[0]=='l':
                    for p in row[1:3]:pts.append((p.x,p.y))
            arr=np.asarray(pts);abscissa=2+5*(arr[:,0]-d['rect'].x0)/d['rect'].width
            vals=(zero-arr[:,1])/step
            assert min(abscissa)<2.01 and max(abscissa)>6.99
            # Each output is a mean or range in calibrated axes. Vertical
            # angle wraps are averaged circularly on a uniform time grid.
            order=np.argsort(abscissa,kind='stable')
            x=abscissa[order];y=vals[order]
            for a,b in [(2.65,2.95),(3.02,3.40),(3.51,3.64),(3.71,3.95),(4.5,4.9),(6.4,6.85)]:
                dense=np.interp(np.linspace(a,b,121),x,y)
                mean=np.mean(dense) if label=='power_pu' else np.rad2deg(np.angle(np.mean(np.exp(1j*np.deg2rad(dense)))))%360
                windows.setdefault(f'{a:g}–{b:g}',{'seconds':[a,b]})[label]=float(mean)
        result[name]=windows
    return dict(primary_sha256=SHA,figure_windows=result,readout='Time uses 2–7 s horizontal ticks. Power and angle use separate calibrated y axes. PDF plotting resolution and interpolated wraps limit the practical accuracy of the window means. Diagnostic only.')
if __name__=='__main__':
    import sys
    print(json.dumps(readback(Path(sys.argv[1])),indent=2))
