"""Read six fractional voltage crossings from Figure 20 in the separately obtained article."""
import argparse
import io
import json
from pathlib import Path

import numpy as np


def read_scope(path):
    import pymupdf
    from PIL import Image

    with pymupdf.open(path) as doc:
        bitmap = doc.extract_image(33)["image"]
    original = Image.open(io.BytesIO(bitmap)).convert("RGB")
    red, green, blue = np.asarray(original, dtype=int).transpose(2,0,1)
    cyan = (blue>red+40) & (green>red+45) & (blue>120) & (green>140)
    # PDF draws this embedded bitmap vertically inverted; rising voltage increases raster y.
    columns = cyan[235:355,160:501].T
    ys = np.array([np.median(np.flatnonzero(column))+235 if column.any() else np.nan for column in columns])
    baseline = np.nanmedian(ys[10:60])
    final = np.nanmedian(ys[303:336])
    edges = {}
    for fraction in (.02,.05,.10,.90,.95,.98):
        y = baseline+fraction*(final-baseline)
        i = int(np.flatnonzero(ys>y)[0])
        edges[str(fraction)] = 160+i-1+(y-ys[i-1])/(ys[i]-ys[i-1])
    return {"cursor_x_px":[229.,452.],"cursor_interval_ns":124.6,
            "baseline_and_final_y_px":[baseline, final],"fractional_crossing_x_px":edges}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf",type=Path)
    print(json.dumps(read_scope(parser.parse_args().pdf),indent=2))
