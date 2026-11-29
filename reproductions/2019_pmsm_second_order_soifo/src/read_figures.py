"""Read gain and phase of the four Fig. 5 vector traces."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

import pymupdf


ROOT = Path(__file__).resolve().parents[1]
SHA = "2f790bb9cac0445dbd4ab83445f5393ed84c6ff7f14a2d4f9f5160b75b20a2b7"


def points(stroke,zero_y,scale):
    lines = stroke["items"]
    if any(z[0]!="l" for z in lines):
        raise ValueError("Fig. 5 paths differ from the expected polyline.")
    xy = [lines[0][1],*(line[2] for line in lines)]
    return [[10**(-1+7*(p.x-336.7978)/(558.9855-336.7978)),(zero_y-p.y)*scale] for p in xy]


def extract(pdf):
    with pymupdf.open(pdf) as doc:
        drawing = {d["seqno"]:d for d in doc[5].get_drawings()}
        names = ("integrator","lpf","soifo","second_order")
        return {"pdf_sha256":SHA,
                "fig5_magnitude":{name:points(drawing[487+i],421.8193,50/(438.5301-421.8193)) for i,name in enumerate(names)},
                "fig5_phase":{name:points(drawing[757+i],499.6373,45/(506.8655-499.6373)) for i,name in enumerate(names)}}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--pdf",type=Path,default=ROOT/"sources/accepted.pdf")
    cli.add_argument("--out",type=Path,default=ROOT/"results/published_curves.json")
    args = cli.parse_args()
    if sha256(args.pdf.read_bytes()).hexdigest()!=SHA:
        raise ValueError("Published PDF checksum differs from the figure calibration.")
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(extract(args.pdf),indent=2)+"\n")


if __name__=="__main__":
    main()
