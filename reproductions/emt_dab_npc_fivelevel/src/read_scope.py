"""Extract electrical bridge-voltage dwell intervals and plateau levels from six source panels."""
import argparse
import io
import json
from pathlib import Path
import numpy as np
from scipy.ndimage import median_filter

# PDF image object, screen window count, primary V, two channel V/div, zero ordinates,
# nominal-polarity limits. A positive voltage points down in each embedded source bitmap.
PANELS={"22a":(439,2,150,250,250,171,119,1),"22b":(424,2,150,250,250,171,119,.5),
        "24SPS":(465,4,70,100,500,169,119,1),"24MCS":(466,4,70,100,500,169,119,1),
        "25SPS":(494,4,200,250,500,166,119,1),"25MCS":(495,4,200,250,500,166,119,1)}


def signal(mask, bounds, center):
    lo,hi=bounds
    values=[]
    for col in mask[lo:hi,20:472].T:
        yy=np.flatnonzero(col)
        values.append(np.median(yy)+lo-center if len(yy) else np.nan)
    v=np.array(values)
    col=np.arange(len(v));good=np.isfinite(v)
    return np.interp(col,col[good],v[good])


def dwell(channel,cycles,gain,levels,periods):
    k=np.arange(1000)/1000
    x=np.arange(len(channel))
    aligned=np.stack([np.interp((j+k)*len(x)/cycles,x,channel) for j in range(cycles)])
    # Remove one-column edge artifacts using the repeat median, independently at each phase.
    normalized=np.median(aligned,axis=0)*gain
    choices=np.array(levels)
    closest=choices[np.argmin(abs(normalized[:,None]-choices[None,:]),axis=1)]
    closest=median_filter(closest,5,mode="wrap")
    # Voltage plateau centers are independent scope readings, with DC offsets removed downstream.
    observed={str(float(level)):float(np.median(normalized[closest==level]))
              for level in np.unique(closest)}
    cuts=np.r_[0,1+np.flatnonzero(np.diff(closest)),1000]
    return {"intervals":[[float(a/10),float(b/10),float(closest[a])] for a,b in zip(cuts[:-1],cuts[1:])],
            "measured_plateau_V":observed}


def extract(path):
    import pymupdf
    from PIL import Image
    out={}
    with pymupdf.open(path) as doc:
        for name,(ref,cycles,v1,scale1,scale2,c1,c2,top) in PANELS.items():
            img=Image.open(io.BytesIO(doc.extract_image(ref)["image"])).convert("RGB")
            r,g,b=np.asarray(img,dtype=int).transpose(2,0,1)
            va=signal((b>r+15)&(b>g+14),(143,193),c1)
            vb=signal((g>r+15)&(b>r+15),(83,155),c2)
            primary=[-v1,v1] if name.endswith("SPS") else [-v1,0,v1]
            secondary=([-300,300] if name.endswith("SPS") else [j*150 for j in range(-int(2*top),int(2*top)+1)])
            out[name]={"primary":dwell(va,cycles,scale1/25,primary,cycles),
                       "secondary":dwell(vb,cycles,scale2/25,secondary,cycles)}
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf",type=Path)
    print(json.dumps(extract(parser.parse_args().pdf),indent=2))
