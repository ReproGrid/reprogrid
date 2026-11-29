"""Read duty and AC current swing from the scope image in the separately obtained paper."""
import argparse
import io
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import find_objects,label


def extract(path):
    from PIL import Image
    import pymupdf

    with pymupdf.open(path) as doc:
        image=doc.extract_image(142)["image"]
    rgb=np.asarray(Image.open(io.BytesIO(image)).convert("RGB"),dtype=int)
    red,green,blue=rgb.transpose(2,0,1)
    switch=(blue>red+17)&(blue>green+14)|(rgb.max(axis=2)<80)
    mask=switch[284:287,45:981].any(axis=0)
    centers=[]
    for (span,) in find_objects(label(mask)[0]):
        if span.stop-span.start>1:
            centers.append(45+(span.start+span.stop-1)/2)
    assert len(centers)==8
    current=(red>green+25)&(blue>green+25)&(red>80)
    ydiv=(449.-28.)/8.
    rows=[]
    for k in range(3):
        a,b,c=centers[2*k:2*k+3]
        ys=[]
        for col in current[100:180,round(a):round(c)].T:
            if col.any():
                ys.append(np.median(np.flatnonzero(col)))
        rows.append({"switch_period_ns":(c-a)*200./((985.-43.)/10.),"low_node_fraction":(c-b)/(c-a),
                     "current_peak_to_peak_A":float(np.ptp(ys)/ydiv)})
    return {"cycles":rows,"scope_CH2_mean_V":3.28,"scope_CH3_mean_A":2.93}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf",type=Path)
    print(json.dumps(extract(parser.parse_args().pdf),indent=2))
