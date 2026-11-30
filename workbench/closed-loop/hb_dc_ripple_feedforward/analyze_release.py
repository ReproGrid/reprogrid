"""Read Fig. 5 current curves and numeric Fig. 7 modulation bar heights from the primary PDF."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pymupdf


def current_paths(page):
    paths = page.get_drawings()
    centers = [87.9109, 257.8115, 427.7131]
    time = np.arange(10000) / 10000
    rows = []
    for name, left in zip(("flat", "uncompensated", "normalized"), centers):
        samples = {}
        for channel, red in (("measured", .109), ("reference", .844)):
            points = []
            for drawing in paths:
                rect, color = drawing["rect"], drawing["color"]
                if (
                    color and abs(color[0] - red) < .001 and left-.02 <= rect.x0 < left+99.30
                    and 298.87 < rect.y0 <= rect.y1 < 340.42
                    and 3 <= len(drawing["items"]) <= 49
                ):
                    for kind, start, end in drawing["items"]:
                        if kind != "l":
                            raise ValueError("Changed vector trace format")
                        points.extend(((start.x, start.y), (end.x, end.y)))
            if len(points) < 30000:
                raise ValueError("Incomplete Fig. 5 trace")
            data = np.array(sorted(set(points)))
            phase = (data[:, 0] - left)/99.305
            values = (319.6428-data[:, 1])/(319.6428-303.033)
            samples[channel] = np.interp(time, phase, values)
        peaks = [float(2*abs(np.mean(samples["measured"]*np.exp(-2j*np.pi*h*time)))) for h in (1,2,3)]
        rows.append(dict(condition=name, current_f_2f_3f_peak_pu=peaks,
                         current_displacement_RMS_pu=float(np.sqrt(np.mean((samples["measured"]-samples["reference"])**2))),
                         digitization="One visible period. Gaps from annotations or clipping are interpolated.",
                         measurement_window_ms=[0,20]))
    return rows


def modulation_bars(page):
    base_y, vertical_scale = 277.067, (277.067-219.883)/.5
    raw, normalized = [], []
    for drawing in page.get_drawings():
        r, color = drawing["rect"], drawing["fill"]
        if not (color and 344 < r.x0 < 433 and abs(r.y1-base_y)<.005 and 3.9 < r.width < 4.1):
            continue
        target = raw if color[0]>.8 else normalized
        target.append(((r.x0+r.x1)/2, (base_y-r.y0)/vertical_scale))
    assert len(raw)>=5 and len(normalized)>=5
    return dict(order=list(range(5)),raw_bar_pu=[value for _,value in sorted(raw)[:5]],
                normalized_bar_pu=[value for _,value in sorted(normalized)[:5]])


def modulation_paths(page):
    left, right = 333.318, 526.087
    zero_y, unit_y = 165.356, 112.938
    phase_grid = 2*np.pi*np.arange(20000)/20000
    channels = {}
    for label, red in (("bus", .109), ("raw", .844), ("normalized", .463)):
        points = []
        for drawing in page.get_drawings():
            rect, color = drawing["rect"], drawing["color"]
            if not (
                color and abs(color[0]-red)<.001 and left-.01 <= rect.x0 <= rect.x1 <= right+.01
                and 101 < rect.y0 <= rect.y1 < 165 and 4 <= len(drawing["items"]) <= 25
            ):
                continue
            for kind, start, end in drawing["items"]:
                if kind == "l":
                    points.extend(((start.x,start.y),(end.x,end.y)))
        xy = np.array(sorted(set(points)))
        assert len(xy) > 90
        phase = 2*np.pi*(xy[:, 0]-left)/(right-left)
        ordinate = (zero_y-xy[:, 1])/(zero_y-unit_y)
        fit, _, _, _ = np.linalg.lstsq(
            np.column_stack((np.ones(len(phase)),np.cos(phase),np.sin(phase),np.cos(2*phase),np.sin(2*phase))),
            ordinate,rcond=None)
        y = np.interp(phase_grid,phase,ordinate)
        channels[label] = dict(
            dc_cos1_sin1_cos2_sin2=[float(value) for value in fit],
            fourier_peak=[float(abs(np.mean(y*np.exp(-1j*n*phase_grid)))*(1 if n==0 else 2)) for n in range(5)])
    return channels


def lab_spectrum(page, zero_y):
    """The four plot segments share a 50 Hz bar width but have different x offsets."""
    groups = [(0,0,10), (5000,19,5), (10000,33,5), (15000,47,5)]
    channels = {}
    for drawing in page.get_drawings():
        rect, fill = drawing["rect"], drawing["fill"]
        if not fill or max(fill)-min(fill)<.23 or abs(rect.y1-zero_y)>.008 or abs(rect.width-2.307)>.03:
            continue
        name = "experiment" if fill[0]<.2 else "paper_analytics"
        left = 82.48 if name=="experiment" else 84.79
        slot = round((rect.x0-left)/8.0756)
        for center, index, radius in groups:
            if index-radius<=slot<=index+radius and (index!=0 or slot>=0):
                frequency = center+50*(slot-index)
                entry = channels.setdefault(frequency,{})
                if name in entry:
                    raise ValueError("Duplicate lab spectrum bar")
                entry[name] = float((zero_y-rect.y0)/2.979)
    return {str(f):channels.get(f,{}) for f in
            [0,50,100,150,*[center+50*index for center in (5000,10000,15000) for index in range(-5,6)]]}


def fig5_bus(page):
    fs = {}
    for name,left in (("uncompensated",257.8115),("normalized",427.7131)):
        points = set()
        for stroke in page.get_drawings():
            r,color=stroke["rect"],stroke["color"]
            if color and abs(color[0]-.109)<.001 and left-.01<r.x0<left+99.3 and 219<r.y0<=r.y1<226:
                points.update((p.x,p.y) for kind,a,b in stroke["items"] if kind=="l" for p in (a,b))
        x,y=np.array(sorted(points)).T
        angle=(x-left)*2*np.pi/99.305
        volt=1+(222.761-y)/(250.44-222.761)
        basis=np.column_stack((np.ones(len(x)),np.cos(angle),np.sin(angle),np.cos(2*angle),np.sin(2*angle)))
        v,_,_,_=np.linalg.lstsq(basis,volt,rcond=None)
        fs[name]=[float(k) for k in v]
    return fs


def check(pdf):
    with pymupdf.open(pdf) as doc:
        return dict(doi="10.1109/tpel.2020.2996418", pdf_sha256=sha256(pdf.read_bytes()).hexdigest(),
                    fig5=current_paths(doc[3]),fig5_bus_dc_cos1_sin1_cos2_sin2=fig5_bus(doc[3]),
                    fig7=modulation_bars(doc[5]),fig7_time_paths=modulation_paths(doc[5]),
                    lab_spectra=dict(flat=lab_spectrum(doc[8],691.108),uncompensated=lab_spectrum(doc[9],310.671),
                                     normalized=lab_spectrum(doc[9],623.618)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.paper), indent=2))
