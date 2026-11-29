"""Read only aggregate features of Fig. 8 from a user-supplied accepted manuscript."""
import argparse
import hashlib
import io
import json
from pathlib import Path

import numpy as np
from scipy.integrate import cumulative_trapezoid

PDF_SHA256 = "15ff01b40e9bfed0aa186947a4858e1828fd38a8833f0df522ab2cc5f3087528"


def read(pdf):
    from PIL import Image
    import pymupdf
    if hashlib.sha256(pdf.read_bytes()).hexdigest()!=PDF_SHA256:
        raise ValueError("The calibration requires the identified accepted manuscript")
    with pymupdf.open(pdf) as doc:
        image=Image.open(io.BytesIO(doc.extract_image(107)["image"])).convert("RGB")
    assert image.size==(3269,1211)
    r,g,b=np.asarray(image,dtype=int).transpose(2,0,1)
    current=(r-b>65)&(r-g>65)
    voltage=(b-r>65)&(b-g>65)
    out={"source":"Published simulation Fig. 8(a,b), DOI 10.1109/TIA.2021.3135373",
         "source_pdf_sha256":PDF_SHA256,"load_step_s":0.05,"regulation_target_V":300,
         "arrow_ms":{"3":200,"21":35},"frozen_absolute_tolerance_ms":{"3":20,"21":8},
         "panels":{}}
    for mu,x0,x1,iy0,vy300,px_per_volt in [(3,155,961,458,720,91.5/20),(21,1243,2054,462,732.5,110.5/5)]:
        x=np.arange(x0,x1+1)
        t=.3*(x-x0)/(x1-x0)
        def centerline(mask):
            return np.array([np.median(np.flatnonzero(mask[:,k])) for k in x])
        amps=(iy0-centerline(current))*6/356
        volts=300+(vy300-centerline(voltage))/px_per_volt
        def crossing(voltage_band):
            exc=np.flatnonzero((t>=.05)&(np.abs(volts-300)>voltage_band))
            return float((t[exc[-1]+1]-.05)*1000)
        settling={str(percent):{"central_ms":crossing(3*percent),
                                "vertical_2px_bounds_ms":sorted([crossing(3*percent+offset/px_per_volt)
                                                                 for offset in (-2,2)])}
                  for percent in (.5,1,2)}
        panel={"time_resolution_ms":float((t[1]-t[0])*1000),"volts_per_pixel":1/px_per_volt,
               "voltage_band_settling":settling}
        if mu==3:
            # Inverse of Eq. (1) on its low-phase-shift branch, in fractional switching periods.
            duty=(1-np.sqrt(1-8*amps/50))/4
            charge=cumulative_trapezoid(amps-volts/90,t,initial=0.)
            fits=[]
            for lo,hi in [(.0511,.065),(.0511,.061),(.055,.065)]:
                k=(t>=lo)&(t<=hi)
                fits.append({"window_ms":[lo*1000,hi*1000],"columns":int(k.sum()),
                             "first_last_A":[float(amps[k][0]),float(amps[k][-1])],
                             "duty_slope_per_s":float(np.polyfit(t[k],duty[k],1)[0]),
                             "charge_slope_uF":float(np.polyfit(volts[k],charge[k],1)[0]*1e6)})
            panel["ramp_fits"]=fits
        out["panels"][str(mu)]=panel
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("pdf",type=Path);parser.add_argument("json",type=Path)
    args=parser.parse_args()
    args.json.write_text(json.dumps(read(args.pdf),indent=2)+"\n")
