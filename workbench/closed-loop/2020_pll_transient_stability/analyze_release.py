"""Read frequency and angle windows from the two balanced-fault figures in the supplied paper."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
import pymupdf

PIN='e2711a74f5ce25801dbcd9d11e6493c2eab0ce3f4aef7feed9fa0204e90ae533'
# Coordinates are in square image pixels after rescaling the embedded panel to height 1000.
# Each tuple gives x(2s), x(4s), crop top, crop bottom, y(tick1), tick1, y(tick2), tick2.
PANELS={
 15:{
 'case_I':((43,281,333,403,339,55,398.2,45),(327,553,72,167,79.79,0,153.76,-1000)),
 'case_II':((53,290,706,771,707.2,55,769.8,45),(62,290,806,847,819.8,0,846.1,-200)),
 'adaptive':((663,893,194,256,195.69,55,254.8,45),(673,891,290,328,290.62,100,326.88,-200)),
 'freeze':((663,886,799,859,800.2,55,857.5,45),(673,886,891,928,891.38,100,927.34,-200))},
 16:{
 'case_I':((61,292,309,377,314.5,55,371.7,45),(335,555,58,150,66.06,0,135.63,-1000)),
 'case_II':((43,276,734,804,740.1,55,797.3,45),(319,542,481,573,489.3,0,571.91,-1000)),
 'adaptive':((670,898,192,254,193.51,55,252.41,45),(680,898,287,326,287.78,100,324.61,-200)),
 'freeze':((677,893,795,855,795.8,55,854.3,45),(685,893,888,927,888.78,100,925.46,-200))}}
WINDOWS={'prefault':(2.3,2.48),'first_swing':(2.52,2.75),'late_fault':(2.94,3.08),'clearing':(3.11,3.24),'settled':(3.7,3.94)}

def measure(im,reg,kind):
    scale=im.shape[0]/1000
    left,right,top,bottom,y1,t1,y2,t2=reg
    y0,yend=(int(round(v*scale)) for v in (top,bottom))
    x0,xend=(int(round(v*scale)) for v in (left,right))
    r,g,b=np.moveaxis(im[y0:yend+1,x0:xend+1].astype(np.int16),-1,0)
    mask=(r-g>52)&(b-g>52)&(r>130)&(b>145) if kind=='frequency' else (b-r>38)&(g-r>12)&(b-g>3)&(b>104)
    cols=[];vals=[]
    for j in np.nonzero(mask.any(axis=0))[0]:
        yy=np.flatnonzero(mask[:,j])
        y=(np.median(yy)+y0)/scale
        cols.append(2+2*((x0+j)/scale-left)/(right-left))
        vals.append(t1+(y-y1)*(t2-t1)/(y2-y1))
    t=np.asarray(cols);v=np.asarray(vals);out={}
    for name,(a,b) in WINDOWS.items():
        values=v[(t>=a)&(t<b)]
        expected=(b-a)*(right-left)*scale/2
        assert .78*expected<len(values)<1.03*expected,(kind,name,len(values),expected)
        out[name]=dict(mean=float(np.mean(values)),min=float(np.min(values)),max=float(np.max(values)),colored_columns=len(values))
    return dict(windows=out,one_display_pixel=abs((t2-t1)/(y2-y1)),horizontal_pixel_s=2/(right-left),unit='Hz' if kind=='frequency' else 'degrees')

def extract(pdf):
    if sha256(pdf.read_bytes()).hexdigest()!=PIN:raise ValueError('Source PDF differs from the calibrated edition.')
    ret={}
    with pymupdf.open(pdf) as doc:
        for fig,page in [(15,9),(16,10)]:
            im=doc.extract_image(doc[page].get_images()[0][0])['image']
            array=np.asarray(Image.open(BytesIO(im)).convert('RGB'))
            ret[str(fig)]={k:{n:measure(array,reg,n) for n,reg in zip(('frequency','angle'),t,strict=True)} for k,t in PANELS[fig].items()}
    return dict(primary_sha256=PIN,figures=ret,windows_s=WINDOWS,readout='Center of the colored trace in each original raster column. Each mean covers one stated time window. Vertical jumps at an individual column are ambiguous. The original images remain in the reader-supplied PDF.')

if __name__=='__main__':print(json.dumps(extract(Path(sys.argv[1])),indent=2))
