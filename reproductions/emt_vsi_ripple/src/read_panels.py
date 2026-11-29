"""Extract aggregate ripple magnitudes from the source experimental curves."""
import argparse
import json
from pathlib import Path
import numpy as np

# In the frozen PDF each grey experimental path is distinct from its two darker envelopes.
# Each tuple gives phase count, m, load-angle label, frame, traces and y-axis full scale (V).
PANELS={
    10:[(5,.25,20,48,[95],2.),(5,.25,70,153,[212],.6),
        (5,.50,20,262,[309],2.),(5,.50,70,367,[426,427],.6)],
    11:[(7,.25,20,490,[549],3.),(7,.25,70,599,[650],.8),
        (7,.50,20,708,[767],3.),(7,.50,70,817,[868],.8)]}


def extract(path):
    import pymupdf

    summary=[]
    with pymupdf.open(path) as document:
        for page,panels in PANELS.items():
            drawings=document[page-1].get_drawings()
            for n,m,angle,frame,curves,span in panels:
                rect=drawings[frame]["rect"]
                points=[]
                for k in curves:
                    items=drawings[k]["items"]
                    assert all(item[0]=="l" for item in items)
                    points.extend([items[0][1],*(item[2] for item in items)])
                x,y=np.asarray(points).T
                t=(x-rect.x0)/rect.width*.020
                v=(rect.y1-y)/rect.height*span-span/2
                # Keep complete 0.5 ms windows. Offsets test sensitivity to unknown carrier origin.
                estimates=[]
                for offset in (0,.25,.5,.75):
                    bins=np.floor(t*2000.-offset).astype(int)
                    blocks=[np.ptp(v[bins==i]) for i in range(40 if offset==0 else 39)]
                    estimates.append(float(max(blocks)))
                touches_edge=bool(min(abs(y-rect.y0).min(),abs(y-rect.y1).min())<.15)
                summary.append({"phases":n,"figure":8 if n==5 else 10,"m":m,"load_angle_label_deg":angle,
                                "measured_max_period_ripple_V":estimates[0],"phase_offset_quarter_cycle_maxima_V":estimates,
                                "curve_touches_display_limit":touches_edge})
    return summary


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf",type=Path)
    print(json.dumps(extract(parser.parse_args().pdf),indent=2))
