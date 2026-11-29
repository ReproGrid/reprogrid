"""Read Figure 8 from a reader-supplied LJMU manuscript. Report summary statistics only."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
import pymupdf

def read_figure(source):
    with pymupdf.open(source) as pdf:
        paths=pdf[6].get_drawings()
    results={}
    for name,offset,trace in [('with_integral',0,36),('without_integral',42,78)]:
        center=lambda path,axis: (paths[path]['rect'][axis]+paths[path]['rect'][axis+2])/2
        x=np.array([center(offset+i,0) for i in range(3,14)])
        y=np.array([center(offset+i,1) for i in range(27,31)])
        tcal=np.polyfit(x,np.arange(11)*.5,1)
        ical=np.polyfit(y,[.2,.3,.4,.5],1)
        items=paths[trace]['items']
        assert len(items)>900 and paths[trace]['color'][2]>.69
        pairs=[(pt.x,pt.y) for item in items if item[0]=='l' for pt in item[1:3]]
        t,amp=np.array(pairs).T
        t=np.polyval(tcal,t);amp=np.polyval(ical,amp)
        # Weight each drawn segment by its overlap with the time window. Vertical
        # path segments have zero temporal measure; no resampling near extrema.
        windows=[]
        for left,right in [(1.15,1.45),(1.5,4.9),(3.5,4.9)]:
            integral=duration=0.
            for (t0,t1),(a0,a1) in zip(t.reshape(-1,2),amp.reshape(-1,2)):
                if t1<=t0:continue
                lo=max(left,t0);hi=min(right,t1)
                if hi<=lo:continue
                mid=(lo+hi)/2;integral+=(hi-lo)*(a0+(a1-a0)*(mid-t0)/(t1-t0));duration+=hi-lo
            assert abs(duration-(right-left))<.02
            windows.append(dict(window_s=[left,right],covered_s=duration,time_mean_A=integral/duration,
                                deviation_from_0p35_A=integral/duration-.35))
        results[name]=windows
    return dict(source='Figure 8(a,b), LJMU accepted manuscript p. 7. Vector-centerline readback, no original artwork distributed.',
                primary_sha256=sha256(source.read_bytes()).hexdigest(),reference_A=.35,windows=results)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('source',type=Path)
    print(json.dumps(read_figure(parser.parse_args().source),indent=2))
