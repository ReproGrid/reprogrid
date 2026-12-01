"""Estimate the Fig. 22 fundamental current plateaus using locally supplied scope artwork."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pymupdf


CLIP=pymupdf.Rect(305,113,559,365)
TRIGGER_PX=387
PX_PER_DIV_X=65.5
PX_PER_DIV_Y=35
SCOPE_WINDOWS=[(-.045,-.008),(.013,.047)]


def read_scope(pdf):
    with pymupdf.open(pdf) as doc:
        graph=doc[12].get_pixmap(matrix=pymupdf.Matrix(3,3),clip=CLIP,alpha=False)
    rgb=np.frombuffer(graph.samples,dtype=np.uint8).reshape(graph.height,graph.width,graph.n).astype(float)
    y,x=np.indices(rgb.shape[:2])
    r,g,b=rgb.transpose(2,0,1)
    masks={
        "magenta":(r-g>15)&(b-g>12),
        "cyan":(g-r>17)&(b-r>15),
        "green":(g-r>19)&(g-b>12),
    }
    t=(np.arange(graph.width)-TRIGGER_PX)*.01/PX_PER_DIV_X
    results={}
    for panel,center in (("without_feedforward",302),("with_feedforward",653)):
        estimates=[]
        for color,mask in masks.items():
            # Axis, marker, and label colors have no support in the current trace mask.
            visible=mask&(x>75)&(x<707)&(abs(y-center)<52)
            trace=np.full(graph.width,np.nan)
            for j in np.where(visible.any(axis=0))[0]:
                trace[j]=(center-np.median(y[:,j][visible[:,j]]))*5/PX_PER_DIV_Y
            row=dict(color=color)
            for i,(lo,hi) in enumerate(SCOPE_WINDOWS):
                ok=np.isfinite(trace)&(t>=lo)&(t<hi)
                angles=2*np.pi*50*t[ok]
                model=np.column_stack([np.ones(ok.sum()),np.cos(angles),np.sin(angles)])
                coeff=np.linalg.lstsq(model,trace[ok],rcond=None)[0]
                assert ok.sum()>190
                row["before" if i==0 else "after"]=dict(
                    amplitude_A_peak=float(np.hypot(coeff[1],coeff[2])),
                    residual_RMS_A=float(np.sqrt(np.mean((trace[ok]-model@coeff)**2))),
                    pixels_used=int(ok.sum()))
            estimates.append(row)
        results[panel]=estimates
    return dict(doi="10.1109/tpel.2017.2784685",source_pdf_sha256=sha256(pdf.read_bytes()).hexdigest(),
                locator="Fig. 22 (a) and (b), PDF p. 13. Scope axes 5 A/div and 10 ms/div.",
                printed_step_A=[2.5,5],windows_relative_to_step_s=SCOPE_WINDOWS,
                readback=results, figure_tolerance_A=None,
                limitation="Color segmentation is suitable for the settled fundamental. The file provides a raster scope capture with no numerical transient samples.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf",type=Path)
    a=p.parse_args()
    print(json.dumps(read_scope(a.pdf),indent=2))
