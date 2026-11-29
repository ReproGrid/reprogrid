"""Optional. Extract aggregate scope measurements from a separately obtained paper."""
import argparse
import io
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import label, find_objects


def read_figure(document, ref, y):
    from PIL import Image

    raster = Image.open(io.BytesIO(document.extract_image(ref)["image"])).convert("RGB")
    rgb = np.asarray(raster, dtype=int)
    red, green, blue = rgb.transpose(2, 0, 1)
    trace = (blue > red + 34) & (blue > green + 20) & (red < 145) & (green < 150)
    components, _ = label(trace[y-1:y+2].any(axis=0))
    centers = []
    for (run,) in find_objects(components):
        if run.stop-run.start >= 2 and 40 <= run.start and run.stop <= 1780:
            centers.append(round((run.start+run.stop-1)/2))
    return rgb, centers


def current_statistics(rgb):
    red, green, blue = rgb.transpose(2, 0, 1)
    purple = (red > green+40) & (blue > green+30) & (red > 90) & (green < 160)
    green_trace = (green > red+28) & (green > blue+24) & (green > 70) & (red < 190)
    output = []
    for lower, upper, color in [(670,938,purple),(946,1155,green_trace)]:
        components, _ = label(color[lower:upper,40:1790], np.ones((3,3)))
        longest = 1 + np.argmax(np.bincount(components.ravel())[1:])
        mask = components == longest
        series = [np.median(np.flatnonzero(column))+lower for column in mask.T]
        output.append([float(np.std(series[x-40:x-40+731])) for x in (42,780)])
    return output


def extract(path):
    import pymupdf

    with pymupdf.open(path) as doc:
        edges = []
        for ref, ordinate in [(58,210), (69,150), (66,230), (65,190)]:
            rgb, centers = read_figure(doc, ref, ordinate)
            edges.append(centers)
            if ref == 66:
                current = current_statistics(rgb)
    return {"edge_centers_px": edges, "current_ac_rms_px_two_cycles": current}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    print(json.dumps(extract(parser.parse_args().pdf), indent=2))
