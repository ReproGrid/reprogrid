"""Read selected numerical checkpoints from Fig. 6 of a locally held author manuscript."""
import json
import math
import sys
import numpy as np
import pymupdf


def extract(filename):
    with pymupdf.open(filename) as doc:
        paths=doc[4].get_drawings()
    curves=[p for p in paths if 140<len(p['items']) and 95<p['rect'].x0<97 and
            259<p['rect'].x1<261 and 67<p['rect'].y0<p['rect'].y1<124 and p['type']=='s']
    assert len(curves)==3
    border=next(p['rect'] for p in paths if len(p['items'])==1 and 163<p['rect'].width<166
                and p['rect'].height<.01 and 122.9<p['rect'].y0<123.2)
    top=next(p['rect'].y0 for p in paths if len(p['items'])==1 and 163<p['rect'].width<166
                and p['rect'].height<.01 and 68.3<p['rect'].y0<68.6)
    marker=next(p['rect'].x0 for p in paths if 206<p['rect'].x0<208 and p['rect'].width<.01 and p['rect'].height>125)
    def frequency(x):return float(10**(2+2*(x-border.x0)/border.width))
    def db(y):return float(40-60*(y-top)/(border.y0-top))
    rows=[]
    for p in curves:
        dashes=p['dashes'].split(']')[0].replace('[','').split()
        resistance={0:5,2:15,4:27}[len(dashes)]
        points=np.array([(s[1].x,s[1].y) for s in p['items']]+[(p['items'][-1][2].x,p['items'][-1][2].y)])
        assert np.all(np.diff(points[:,0])>=0)
        x,y=points.T
        band=np.array([1700<frequency(v)<4000 for v in x])
        dip=x[band][np.argmax(y[band])]
        vals={str(f):db(np.interp(border.x0+border.width*math.log10(f/100)/2,x,y)) for f in (300,1100,1800,2290,2600,3000)}
        rows.append(dict(Rd_ohm=resistance,published_vertical_marker_Hz=frequency(marker),
                         magnitude_at_marker_dB=db(np.interp(marker,x,y)),minimum_frequency_Hz=frequency(dip),
                         local_minimum_dB=db(np.interp(dip,x,y)),digitized_dB=vals))
    return dict(source='Fig. 6 d-axis magnitude, PDF p. 5. Log frequency axis from 100 to 10000 Hz, magnitude axis -20 to +40 dB. Read separately at Table I frequency, dashed marker and each curve minimum.',comparisons=sorted(rows,key=lambda r:r['Rd_ohm']))


if __name__=='__main__':
    print(json.dumps(extract(sys.argv[1]),indent=2))
