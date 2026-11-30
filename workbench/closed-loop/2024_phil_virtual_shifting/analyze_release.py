"""Read Fig. 6 magnitude points directly from the archived PDF paths."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from math import log10
from pathlib import Path
from statistics import median

import pymupdf


ROOT = Path(__file__).resolve().parents[1]
SHA = "07510a872e39bdd83d34f25805d79af5aaa9de60fcb240c04624dcfd2c0e605e"

AXES = {
    ("1","fbf"):(71.813,176.885,57.948,132.583,0.,5.5),
    ("1","vsi"):(197.077,302.150,58.351,132.986,0.,5.5),
    ("2","fbf"):(322.778,427.851,58.061,132.696,0.,1.5),
    ("2","vsi"):(448.288,553.361,57.974,132.609,.2,1.6),
}
COLORS = {"blue":(0.,.447,.741),"orange":(.851,.325,.098),
          "purple":(.494,.184,.557),"cyan":(.302,.745,.933)}
CURVES = (
    ("1","fbf",200,"blue"),("1","fbf",300,"orange"),("1","vsi",0,"blue"),("1","vsi",.9,"cyan"),
    ("2","fbf",400,"blue"),("2","fbf",1950,"cyan"),("2","vsi",0,"blue"),("2","vsi",.32,"purple"),
)


def points(page):
    drawings = page.get_drawings()
    rows = []
    for setting,method,value,color in CURVES:
        left,right,top,bottom,lo,hi = AXES[(setting,method)]
        segments = []
        for path in drawings:
            stroke = path.get("color")
            if stroke is None or max(abs(a-b) for a,b in zip(stroke,COLORS[color]))>.002:
                continue
            for item in path["items"]:
                if item[0]!="l":
                    continue
                _,a,b = item
                if all(left-.01<=p.x<=right+.01 and top-.01<=p.y<=bottom+.01 for p in (a,b)):
                    segments.append((a,b))
        for frequency in (20,500,2000,5000):
            x = left+(right-left)*(log10(frequency)-1)/3
            values = [a.y+(b.y-a.y)*(x-a.x)/(b.x-a.x) for a,b in segments if min(a.x,b.x)<=x<max(a.x,b.x)]
            if not values:
                raise ValueError(f"No Fig. 6 stroke at {setting} {method} {value} {frequency} Hz")
            rows.append({"set":setting,"method":method,"setting":value,"hz":frequency,
                         "magnitude":lo+(hi-lo)*(bottom-median(values))/(bottom-top)})
    return rows


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--pdf",type=Path,default=ROOT/"sources/accepted.pdf")
    cli.add_argument("--out",type=Path,default=ROOT/"results/published_curves.json")
    args = cli.parse_args()
    if sha256(args.pdf.read_bytes()).hexdigest()!=SHA:
        raise ValueError("Expected the archived source PDF.")
    with pymupdf.open(args.pdf) as doc:
        data = {"pdf_sha256":SHA,"fig6":points(doc[4]),
                "table_i_set2_printed_impedance_ratio":1.2,
                "table_ii_percent":{"fbf_1800":[1.64,11.35],"vsi_0.32":[1.25,8.79],"vsi_0.9":[1.51,10.68]}}
    args.out.parent.mkdir(exist_ok=True,parents=True)
    args.out.write_text(json.dumps(data,indent=2)+"\n")


if __name__=="__main__":
    main()
