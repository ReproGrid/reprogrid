"""Read the raster scope graticule and relative power changes in original Figs. 9–11."""
from pathlib import Path
from hashlib import sha256
import json
import sys
import pymupdf
import numpy as np
from scipy.signal import find_peaks

def read_source(path):
    doc=pymupdf.open(path);out={}
    for label,xref,direction in [('Fig9',269,1),('Fig10',286,1),('Fig11',288,-1)]:
        pix=pymupdf.Pixmap(doc,xref);img=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,pix.n)[:,:,:3].astype(int)
        h,w=img.shape[:2];r,g,b=img.transpose((2,0,1))
        neutral=(img.max(2)-img.min(2)<10)&(img.mean(2)>145)&(img.mean(2)<244)
        xx=np.arange(w);yy=np.arange(h)
        ys,_=find_peaks(neutral[:,int(w*.09):int(w*.9)].mean(1),height=.1,distance=int(.043*h))
        xs,_=find_peaks(neutral[int(.17*h):int(.88*h),:].mean(0),height=.08,distance=int(.045*w))
        ys=ys[(ys>h*.17)&(ys<h*.9)];xs=xs[(xs>w*.08)&(xs<w*.94)]
        def spacing(edges,lo,hi):
            d=np.diff(edges);d=d[(d>lo)&(d<hi)]
            if len(d)<3:raise ValueError(('missing graticule',edges))
            return float(np.median(d))
        sy=spacing(ys,.06*h,.1*h);sx=spacing(xs,.08*w,.12*w)
        masks={'load':(g-r>14)&(g-b>27)&(g>90)&(r<215),'battery':(g-r>35)&(b-r>35)&(g>100),'storage':(r-g>50)&(r-b>40)&(r>135)}
        series={}
        for key,mask in masks.items():
            vals=[]
            for x in xx:
                q=yy[mask[:,x]&(yy>h*.11)&(yy<h*.925)]
                vals.append(np.median(q) if len(q) else np.nan)
            series[key]=np.array(vals)
        initial=(xx>w*.10)&(xx<w*.27);last=(xx>w*.78)&(xx<w*.94)
        spans={key:float(np.nanmedian(y[last])-np.nanmedian(y[initial])) for key,y in series.items()}
        # Raw embedded pixel orientation is inverted relative to the plotted upward power axis.
        track=series['load'];pre=np.nanmedian(track[initial]);post=np.nanmedian(track[last])
        edge=int(xx[(xx>w*.27)&(xx<w*.53)&((track-pre)/(post-pre)>.5)][0])
        fits={}
        for key in ('battery','storage'):
            y=series[key];start=np.nanmedian(y[initial]);end=np.nanmedian(y[last])
            if key=='storage':
                near=y[edge:min(edge+int(.18*sx)+1,w)]
                start=np.nanmax(near) if direction==1 else np.nanmin(near)
            a=(y-end)/(start-end);sel=(xx>edge+.12*sx)&(xx<edge+2.7*sx)&(a>.07)&(a<.92)
            slope,intercept=np.polyfit((xx[sel]-edge)/sx,np.log(a[sel]),1)
            fits[key]={'decay_time_s':float(-1/slope),'points':int(sel.sum()),'final_minus_initial_W':spans[key]*30/sy}
        out[label]={'grid_px':[sx,sy],'source_scales':[1,30],'load_change_W':spans['load']*30/sy,
                    'one_pixel_W':30/sy,'edge_x':edge,'measurements':fits}
    return {'source_sha256':sha256(path.read_bytes()).hexdigest(),'panels':out,'method':'Changes between plateaus, using the source 1 s/div and 30 W/div graticule. Each color is traced independently. Decay constants are log-envelope fits, and do not establish an undisclosed initial load value.'}
if __name__=='__main__':print(json.dumps(read_source(Path(sys.argv[1])),indent=2))
