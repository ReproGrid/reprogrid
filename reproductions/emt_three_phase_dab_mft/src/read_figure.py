"""Read aggregate timing, current and phase active power from the published Figure 14."""
import argparse
import json
from pathlib import Path
import numpy as np


def centerline(drawing, frame, zero_y, units_per_pt, t):
    vertices=[]
    for item in drawing["items"]:
        if item[0]=="l":
            vertices.extend([tuple(item[1]),tuple(item[2])])
        elif item[0]=="re":
            rect=item[1]
            vertices.extend([(rect.x0,rect.y0),(rect.x1,rect.y1)])
    x,y=np.array(vertices).T
    x=(x-frame.x0)/frame.width*50.
    y=(zero_y-y)*units_per_pt
    bins=np.round(x/(t[1]-t[0])).astype(int)
    order=np.argsort(bins)
    unique,starts=np.unique(bins[order],return_index=True)
    centers=np.array([np.median(vals) for vals in np.split(y[order],starts[1:])])
    return np.interp(t,unique*(t[1]-t[0]),centers)


def crossing(t, v, center, voltage, direction):
    indices=np.flatnonzero((t[1:]>center-3.8)&(t[1:]<center+3.8)&
                           (v[1:]*direction>=voltage*direction)&(v[:-1]*direction<voltage*direction))
    if not len(indices):
        raise ValueError("Voltage transition missing")
    i=indices[np.argmin(abs(t[indices]-center))]
    return float(t[i]+(t[i+1]-t[i])*(voltage-v[i])/(v[i+1]-v[i]))


def extract(path):
    import pymupdf
    with pymupdf.open(path) as doc:
        drawings=doc[7].get_drawings()
    frame=drawings[0]["rect"]
    current_frame=drawings[108]["rect"]
    zero_v=drawings[28]["rect"].y0+drawings[28]["rect"].height/2
    plus500=drawings[40]["rect"].y0+drawings[40]["rect"].height/2
    zero_i=(current_frame.y0+current_frame.y1)/2.
    answer=[]
    for width in (.025,.05,.1):
        t=np.arange(0,50.00001,width)
        u1,u4=[centerline(drawings[k],frame,zero_v,500/(zero_v-plus500),t) for k in (88,89)]
        current=centerline(drawings[243],current_frame,zero_i,200/current_frame.height,t)
        edges=[(50/6,600,1),(50/3,600,-1),(25,0,-1),(100/3,-600,-1),(125/3,-600,1)]
        shifts=[crossing(t,u4,tm,v,s)-crossing(t,u1,tm,v,s) for tm,v,s in edges]
        answer.append({"bin_us":width,"secondary_minus_primary_delay_us":shifts,
                       "Fig14_measured_phase_peak_absolute_A":float(max(abs(current))),
                       "Fig14_positive_peak_A":float(max(current)),"Fig14_negative_peak_A":float(min(current)),
                       "three_phase_primary_power_assuming_balanced_kW":float(3*np.trapezoid(u1*current,t)/50/1000.)})
    return answer


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf",type=Path)
    print(json.dumps(extract(parser.parse_args().pdf),indent=2))
