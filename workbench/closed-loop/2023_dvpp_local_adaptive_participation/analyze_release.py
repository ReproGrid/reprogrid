"""Compare power shares independently digitized from two different published figures."""
from pathlib import Path
from hashlib import sha256
import json
import sys
import numpy as np
import pymupdf

def read(source):
    with pymupdf.open(source) as document:
        page=document[10];paths=page.get_drawings();words=page.get_text('words')
    def tick(label,top,bottom):
        hit=[v for v in words if v[4]==label and 325<v[0]<335 and top<v[1]<bottom]
        assert len(hit)==1
        return (hit[0][1]+hit[0][3])/2
    points_per_MW=(tick('0',304,307)-tick('10',271,274))/10
    points_per_Hz=(tick('-0.2',257,260)-tick('0',236,239))/.2
    def endpoints(ids):
        return np.array([[paths[i]['items'][0][1].y,paths[i]['items'][-1][2].y] for i in ids])
    result={}
    for name,bode,step in [('baseline',[273,274,275],[1144,1145,1146]),('reduced_PV',[504,505,506],[1316,1317,1318])]:
        b=endpoints(bode);y0=b[0,1];y1=b[2,1]
        # The plotted low-frequency portion of the battery term is clipped by the
        # axis floor. Its exact DC limit follows from the residual-filter definition.
        nominal=((y0-b[:2,0])/(y0-y1)).tolist()
        e=endpoints(step);change=e[:,0]-e[:,1]
        fids=([1101,1102,1103] if name=='baseline' else [1288,1289,1290])
        fends=endpoints(fids);fmin=np.array([paths[i]['rect'].y1 for i in fids])
        result[name]={'figure9_wind_pv_low_frequency':nominal,'figure10_fractions_of_terminal_increments':(change/change.sum()).tolist(),
            'figure10_terminal_increment_MW':(change/points_per_MW).tolist(),
            'figure10_total_terminal_increment_MW':float(change.sum()/points_per_MW),
            'figure10_nadir_delta_Hz':((fends[:,0]-fmin)/points_per_Hz).tolist(),
            'figure10_terminal_delta_Hz':((fends[:,0]-fends[:,1])/points_per_Hz).tolist(),
            'figure10_wind_pv_fraction_excluding_BESS':(change[:2]/change[:2].sum()).tolist()}
    a=result['baseline']['figure10_wind_pv_fraction_excluding_BESS'][0]
    b=result['reduced_PV']['figure10_wind_pv_fraction_excluding_BESS'][0]
    cap=28*b/(b-a)
    return dict(primary_sha256=sha256(source.read_bytes()).hexdigest(),figures=result,
      inverse_headroom_scenario_MW={'total_before':cap,'wind':a*cap,'PV_before':(1-a)*cap,'PV_after':(1-a)*cap-28},
      interpretation='Figure 10 increments are extracted from an independent panel. If the whole 28 MW dispatch reduction also equals the reduction of the maximum PV capability, and wind capability is fixed, these are the implied limits. The paper gives the dispatch reduction, not a measurement of those limits.')
def meters(tr,event):
    names=tr['names']; rows=np.asarray(tr['rows']);t=rows[:,0]
    def sig(name):return rows[:,1+names.index(name+'.y')]
    sample=float(np.median(np.diff(t)));n=max(2,round(.02/sample))
    post=(t>=event)&(t<=min(event+5,t[-1]))
    local={}
    # Average the sampled frequency command over a nominal cycle; intervals
    # ending before the event are excluded. All quantities are in hertz.
    for label in ['Wind','PV','BESS']:
        f=50*sig(label+'DF');integ=np.r_[0,np.cumsum(f)]
        avg=(integ[n:]-integ[:-n])/n
        local[label]=dict(raw_nadir_Hz=float(min(f[post])),one_cycle_nadir_Hz=float(min(avg[post[n-1:]])))
    v=sig('VPA');hit=np.flatnonzero((v[:-1]<0)&(v[1:]>=0))
    cross=t[hit]-v[hit]*(t[hit+1]-t[hit])/(v[hit+1]-v[hit])
    frequency=1/np.diff(cross);use=(cross[1:]>=event)&(cross[1:]<event+5)
    return dict(sample_interval_s=sample,cycle_samples=n,local=local,
      PCC_zero_crossing_nadir_delta_Hz=float(min(frequency[use])-50),
      scope='One-cycle local angle-rate averages and independent phase-A rising crossings. The manuscript does not specify a display filter.')

if __name__=='__main__':
    from argparse import ArgumentParser
    p=ArgumentParser();p.add_argument('source',type=Path,nargs='?');p.add_argument('--traces',type=Path);p.add_argument('--event',type=float)
    args=p.parse_args()
    if args.traces:
        if args.event is None:p.error('--traces requires --event')
        out={g:meters(json.loads((args.traces/(g+'.json')).read_bytes()),args.event) for g in ('original','half')}
    elif args.source:out=read(args.source)
    else:p.error('provide the source manuscript or exported workbench traces')
    print(json.dumps(out,indent=2))
