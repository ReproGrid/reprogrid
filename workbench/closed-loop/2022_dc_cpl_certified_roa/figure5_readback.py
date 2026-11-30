"""Read the published bus-13/line-2–3 projection from a reader-supplied manuscript."""
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
import pymupdf

def readback(filename):
    assert sha256(filename.read_bytes()).hexdigest()=='efdbddc9dfe2d31fa54b5a86eab33b75a8440576a23c36d32114b7ab3c46ca35'
    doc=pymupdf.open(filename);page=doc[8]
    im=next(item for item in page.get_images(full=True) if item[2:4]==(965,896))
    pix=pymupdf.Pixmap(doc,im[0])
    rgb=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n).astype(float)
    Y,X=np.indices(rgb.shape[:2]);r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
    # Pixel centers of the 0.7/1.2 horizontal ticks and 0.0/0.4 vertical ticks.
    def unit(x,y):return [(x-222)*.5/(863-222)+.7,(584-y)*.4/(584-44)]
    red=(r>190)&(g<70)&(b<70)&(X>480)&(Y>350)&(Y<600)
    blue=(b>190)&(r<70)&(g<70)&(Y>260)&(Y<720)&(X>300)&(X<835)
    midpoint=lambda a:(float(np.min(a))+float(np.max(a)))/2
    center=unit(midpoint(X[red]),midpoint(Y[red]));corners=[]
    for side in (X<500,X>=500):
        for level in (Y<480,Y>=480):
            mask=blue&side&level
            corners.append(unit(midpoint(X[mask]),midpoint(Y[mask])))
    assert len(corners)==4 and np.sum(red)>80
    return {'primary_sha256':sha256(filename.read_bytes()).hexdigest(),'center_pu':center,'projected_corners_pu':corners,
            'axis_step_per_pixel':[.5/641,.4/540],'grid_anchor_pixels':{'horizontal':[222,863],'vertical':[584,44]},
            'marker_readout_uncertainty':'Marker center and calibrated axis lines can each shift by about a pixel. Source setpoints are published to 0.01 pu.'}
if __name__=='__main__':
    import sys
    print(json.dumps(readback(Path(sys.argv[1])),indent=2))
