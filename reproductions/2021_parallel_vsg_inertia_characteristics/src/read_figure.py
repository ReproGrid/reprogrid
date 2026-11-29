"""Extract a few calibrated measurements from Fig. 15 of a locally supplied manuscript."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np

PDF_SHA256 = '857c030f00a8945a03a7742edc06fd120310d3bd5fa1711e9432943c9d26be81'
def read(manuscript):
    import pymupdf
    if hashlib.sha256(manuscript.read_bytes()).hexdigest() != PDF_SHA256:
        raise ValueError('The coordinate calibration requires the identified accepted manuscript.')
    with pymupdf.open(manuscript) as doc:
        drawings = doc[8].get_drawings()
    x_grid, y_grid, power_grid, curves = [], [], [], {}
    power_step = None
    for d in drawings:
        x,y,X,Y=d['rect'];color=d['color']
        if color is None:continue
        if 333<y<334 and Y>391 and abs(x-X)<0.01 and 325<x<435:x_grid.append(x)
        if 324<x<325.1 and 434<X<435 and abs(y-Y)<0.01 and 332<y<392:y_grid.append(y)
        if 449<x<561 and 330<y<352 and Y-y>55 and abs(X-x)<0.01:power_grid.append(x)
        if 324<x<325 and 434<X<435 and len(d['items'])>2000 and y<340:
            name='vsg' if color[0]==1 else 'droop' if color[1]>.6 else 'model'
            curves[name]=np.array([[v[2].x,v[2].y] for v in d['items']])
        if 451<x<453 and 559<X<561 and color==(0.,0.,0.) and len(d['items'])>2000:
            xy=np.array([[v[2].x,v[2].y] for v in d['items']])
            half=(np.median(xy[xy[:,0]<x+8,1])+np.median(xy[xy[:,0]>X-7,1]))/2
            power_step=xy[np.flatnonzero(xy[:,1]<half)[0],0]
    assert len(x_grid)==len(y_grid)==len(power_grid)==6 and len(curves)==3 and power_step is not None
    dx=np.median(np.diff(sorted(x_grid)));dy=np.median(np.diff(sorted(y_grid)))
    power_dx=np.median(np.diff(sorted(power_grid)))
    event_offset=(power_step-min(power_grid))*.2/power_dx
    assert abs(event_offset)<.0001
    # Use the vertical power-step gridline in both panels, with identical event registration.
    traces={}
    for name,xy in curves.items():
        t=(xy[:,0]-min(x_grid))*.2/dx
        baseline=np.median(xy[(t<-.01)&(t>-.08),1])
        hz=-(xy[:,1]-baseline)*.2/dy/(2*np.pi)
        assert np.all(np.diff(t)>=0)
        traces[name]=t,hz
    def slope(name,windows,shift=0.):
        t,hz=traces[name]
        endpoints=windows[:,None]+np.linspace(-.001,.001,31)+shift
        return -np.interp(endpoints,t,hz).mean(axis=1)/windows
    examples=np.array([.02,.05,.10,.20,.50,.80])
    grid=np.arange(20,991)*.001
    summaries=[]
    for shift in [-.0005,0.,.0005]:
        vsg=slope('vsg',grid,shift);droop=slope('droop',grid,shift)
        mask=np.abs(vsg-.16)<=.03
        summaries.append({'event_shift_ms':shift*1e3,'vsg_compatible_window_extrema_s':grid[mask][[0,-1]].tolist(),
             'droop_extrema_over_these_windows_Hz_per_s':[float(droop[mask].min()),float(droop[mask].max())]})
    return {'source':'Accepted manuscript PDF p. 9, Fig. 15(a) frequency and 15(b) active power',
            'source_file_sha256':PDF_SHA256,'x_seconds_per_div':.2,'y_radians_per_second_per_div':.2,
            'power_step_offset_from_first_gridline_ms':float(event_offset*1000),'windows_s':examples.tolist(),
            'vsg_secant_Hz_per_s':slope('vsg',examples).tolist(),'droop_secant_Hz_per_s':slope('droop',examples).tolist(),
            'window_scan':summaries}
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('manuscript',type=Path);ap.add_argument('output',type=Path)
    a=ap.parse_args();a.output.write_text(json.dumps(read(a.manuscript),indent=2,allow_nan=False)+'\n')
