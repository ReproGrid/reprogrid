"""Read Figs. 6 and 7 from a user-supplied accepted manuscript. Recompute the ideal electrical response."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pymupdf


def frames(page):
    result=[]
    paths=page.get_drawings()
    for index,path in enumerate(paths[:-1]):
        ticks=path['items']
        if len(ticks)<6 or len(paths[index+1]['items'])!=2 or any(t[0]!='l' for t in ticks):
            continue
        horizontal=[t[1].y for t in ticks if abs(t[1].y-t[2].y)<.001]
        vertical=[t[1].x for t in ticks if abs(t[1].x-t[2].x)<.001]
        if len(vertical)==6 and len(horizontal)>=3:
            result.append((index,paths[index+1]['rect'],np.array(horizontal)))
    return result


def read_art(pdf):
    with pymupdf.open(pdf) as manuscript:
        index,box,_=frames(manuscript[5])[0]
        lines=manuscript[5].get_drawings()[index+2]['items']
        levels=[(box.y1-s[1].y)*10/box.height for s in lines if s[2].x-s[1].x>box.width/60]
        assert len(levels)==30
        curves={}
        panels=frames(manuscript[6])
        assert len(panels)==4
        for (index,box,ticks),label in zip(panels[:2],('upper','lower')):
            y0=ticks[0]
            scale=(y0-ticks[-1])/10
            assert len(ticks)==3 and abs(scale-2.184)<.001
            for offset,name in enumerate(('ideal','raw','observer'),2):
                path=manuscript[6].get_drawings()[index+offset]
                assert sum(path['color'])>0 and len(path['items'])>400
                lines=path['items']
                xy=np.array([tuple(lines[0][1])]+[tuple(line[2]) for line in lines])
                t=60*(xy[:,0]-box.x0)/box.width
                assert np.min(np.diff(t))>=-1e-6
                curves[label+'_'+name]=(t,(y0-xy[:,1])/scale)
    return np.array(levels),curves


def exact_reference(t,steps):
    # Symmetry imposes zero tie current. Each 1 F terminal obeys v''+v'+v=e and i=v'.
    # Each plateau starts at the exact terminal state of its predecessor.
    wd=np.sqrt(3)/2
    v,i=0.,0.
    both=np.zeros((len(t),2))
    for j,e in enumerate(steps):
        a=v-e
        b=(i+.5*a)/wd
        def response(h):
            c=np.cos(wd*h)
            s=np.sin(wd*h)
            g=np.exp(-.5*h)
            return e+g*(a*c+b*s),g*((wd*b-.5*a)*c+(-wd*a-.5*b)*s)
        sel=(t>=2*j)&((t<2*j+2) if j+1<len(steps) else (t<=2*j+2))
        both[sel,0],both[sel,1]=response(t[sel]-2*j)
        v,i=response(2.)
    return both


def compare(pdf,traces):
    levels,curves=read_art(pdf)
    t=np.linspace(0,60,6001)
    exact=exact_reference(t,levels)
    source={label:np.interp(t,*curves[label+'_ideal']) for label in ('upper','lower')}
    def matrix(v,i):
        return {panel:{k:float(np.sqrt(np.mean((y-s)**2))) for k,s in [('voltage',v),('current',i)]} for panel,y in source.items()}
    rows={'exact':matrix(*exact.T)}
    if traces is not None:
        for grid in ('original','half'):
            trace=json.loads((traces/(grid+'.json')).read_bytes())
            values=np.array(trace['rows'])
            def series(k):
                return np.interp(t,values[:,0],values[:,1+trace['names'].index(k+'.y')])
            rows[grid]=matrix(series('FV2'),series('FI2'))
    # This checks which assignment wins for BOTH physical quantities, without fitting an axis scale or offset.
    # The margins are reported, not used as newly chosen original-paper tolerances.
    swap={k:(m['upper']['voltage']<m['upper']['current'] and m['lower']['current']<m['lower']['voltage']) for k,m in rows.items()}
    return dict(doi='10.1109/TIE.2018.2821618',primary_sha256=sha256(pdf.read_bytes()).hexdigest(),
                conditions='Figs. 3, 6, and 7 (blue ideal traces). Table I. Full 0–60 s, sampled at 10 ms, unscaled tick units on both axes. Both ideal states initially zero.',
                matching_cost_RMS=rows,opposite_panel_order_fits_both=swap)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('pdf',type=Path)
    parser.add_argument('--traces',type=Path)
    args=parser.parse_args()
    print(json.dumps(compare(args.pdf,args.traces),indent=2))
