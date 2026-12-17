"""Inspect the exposed part of the fold and pair actual presentation timestamps.

No pressure, hand identity or object classifier. Boxes use the existing s1 tracks.
"""

import argparse
import csv
import json
import subprocess as sp
from pathlib import Path

import cv2
import numpy as np
from s3_sync import ROOT, audio, digest, envelope, match

CONFIG = {
    "plaid": ("2.MOV", "k1tan", 508, (0, 412, 1080, 750)),
    "blue": ("7.mp4", "k3blue", 759, (488, 300, 1024, 610)),
    "side": ("16.mp4", "k2blue", 185, (0, 296, 720, 550)),
}
OTHER = {
    6: (
        "653c1f7b407c8746acdd6b81ff28c64a43579d702e669f71942d20cdd2a753e6",
        0,
        7.15,
        [(18.5, 22), (22, 25.1)],
    ),
    18: (
        "2436bf9385ff08a98ed416c09959171f0773118539fa380c33be23c7f3e56f7d",
        32,
        24,
        [(2, 8), (10, 17), (18, 22), (21, 25.1)],
    ),
}
BOXES = {"tight": (5, 61, 26, 81), "broad": (-12, 35, 48, 100), "background": (-84, 35, -24, 100)}


def clock(path):
    p = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-loglevel",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "packet=pts_time,flags:stream=codec_name,nb_frames",
                "-of",
                "json",
                str(path),
            ]
        )
    )
    a = sorted((float(q["pts_time"]), "K" in q["flags"]) for q in p["packets"])
    assert len(a) == int(p["streams"][0]["nb_frames"]) and np.all(np.diff([x[0] for x in a]) > 0)
    return (
        np.asarray([x[0] for x in a]),
        [i for i, v in enumerate(a) if v[1]],
        p["streams"][0]["codec_name"],
    )


def frames(inputs, traj, name, start, end):
    file, track, _, (x0, y0, w, h) = CONFIG[name]
    tr = json.loads((traj / f"traj_{track}.json").read_text())["frames"]
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(inputs / file),
        "-vf",
        f"select=between(n\\,{start}\\,{end}),crop={w}:{h}:{x0}:{y0},setpts=N/FRAME_RATE/TB",
        "-frames:v",
        str(end - start + 1),
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "bgr24",
        "-f",
        "rawvideo",
        "-",
    ]
    with sp.Popen(cmd, stdout=sp.PIPE) as proc:
        for i in range(start, end + 1):
            raw = proc.stdout.read(w * h * 3)
            im = np.frombuffer(raw, np.uint8).reshape(h, w, 3)
            x, y, _ = tr[str(i)]
            yield i, im, x - x0, y - y0
    if proc.returncode:
        raise ValueError("Video decode failed")


def cut(g, x, y, box):
    a, b, c, d = box
    crop = g[y + b : y + d, x + a : x + c]
    assert crop.shape[:2] == (d - b, c - a)
    return crop


def best_shift(a, b, box, r=4):
    """Return best integer displacement from reference a to b, with correlation."""
    x, y, u, v = box
    arr = cv2.matchTemplate(b[y - r : v + r, x - r : u + r], a[y:v, x:u], cv2.TM_CCOEFF_NORMED)
    _, score, _, (i, j) = cv2.minMaxLoc(arr)
    return i - r, j - r, round(score, 4)


def patch(args, keys):
    series = []
    images = {}
    for i, im, x, y in frames(args.inputs, args.traj, "blue", 560, 765):
        # Decode as grayscale in the same way as OpenCV's PNG reader used for s1.
        area = cut(im, x, y, (-100, 0, 70, 130))
        gray = cv2.imdecode(cv2.imencode(".png", area)[1], cv2.IMREAD_GRAYSCALE)
        row = {"frame": i, "keyframe": int(i in keys)}
        for name, box in BOXES.items():
            roi = cut(gray, 100, 0, box)
            s = round(float(cv2.Laplacian(roi, cv2.CV_64F).var()), 1)
            row[name] = s
            if len(series) >= 3:
                row[name + "_ratio"] = round(s / np.mean([a[name] for a in series[-3:]]), 3)
        if 747 <= i <= 765:
            images[i] = gray
        series.append(row)
    # Compare the visible diagonal strip with an adjacent edge of the forearm.
    # The x-origin of each stored image is 100 pixels left of the tracking origin.
    for row in series:
        i = row["frame"]
        if i not in images:
            continue
        for abbr, box in [("fold", (105, 61, 126, 81)), ("edge", (93, 42, 123, 62))]:
            dx, dy, corr = best_shift(images[752], images[i], box)
            row.update({abbr + "_dx": dx, abbr + "_dy": dy, abbr + "_corr": corr})
        row["relative_dx"] = row["fold_dx"] - row["edge_dx"]
        row["relative_dy"] = row["fold_dy"] - row["edge_dy"]
    dump(args.out / "patch.csv", series)
    # Sensitivity to crop placement and choice of reference. These checks reuse the
    # same video and are correlated. They are not 81 independent samples.
    sensitivity = []
    for ref in (751, 752, 753):
        for x in (-2, 0, 2):
            for y in (-2, 0, 2):
                for e in (-2, 0, 2):
                    point = best_shift(images[ref], images[756], (105 + x, 61 + y, 126 + x, 81 + y))
                    edge = best_shift(images[ref], images[756], (93 + e, 42, 123 + e, 62))
                    sensitivity.append(
                        {
                            "reference": ref,
                            "x": x,
                            "y": y,
                            "edge_x": e,
                            "relative_dx": point[0] - edge[0],
                            "relative_dy": point[1] - edge[1],
                            "fold_corr": point[2],
                            "edge_corr": edge[2],
                        }
                    )
    dump(args.out / "sensitivity.csv", sensitivity)

    return [r for r in series if r["keyframe"] and r["frame"] > 560]


def dump(path, rows):
    keys = list(dict.fromkeys(k for row in rows for k in row))
    with open(path, "w", newline="") as out:
        w = csv.DictWriter(out, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def extra(inputs, path, number):
    sha, t, d, windows = OTHER[number]
    if digest(path) != sha:
        raise ValueError("Unexpected input " + str(path))
    x = envelope(audio(inputs / "7.mp4", 0, 25.28))
    y = envelope(audio(path, t, d))
    out = []
    for a, b in windows:
        idx, r = match(x[round(a * 200) : round(b * 200)], y)
        out.append({"start": a, "end": b, "offset_s": round(t + idx / 200 - a, 3), "r": r})
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--inputs", type=Path, default=ROOT / "inputs/kirkshooting")
    p.add_argument("--traj", type=Path, default=ROOT / "data/s1")
    p.add_argument("--out", type=Path, default=ROOT / "data/s3/work")
    p.add_argument("--angle6", type=Path)
    p.add_argument("--angle18", type=Path)
    args = p.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    for line in (args.inputs / "SHA256SUMS").read_text().splitlines():
        checksum, filename = line.split()
        if digest(args.inputs / filename) != checksum:
            raise ValueError(filename)
    clocks = {k: clock(args.inputs / v[0]) for k, v in CONFIG.items()}
    z = {k: clocks[k][0][v[2]] for k, v in CONFIG.items()}
    meta = {"anchors_s": z, "codec": {k: v[2] for k, v in clocks.items()}}
    for n, path in [(6, args.angle6), (18, args.angle18)]:
        if path:
            meta[f"archive_{n}"] = extra(args.inputs, path, n)
    meta["keyframes"] = patch(args, clocks["blue"][1])
    (args.out / "hands.json").write_text(json.dumps(meta, indent=2) + "\n")
    # The median pre-event speech offsets measured in s3_sync.py.
    shifts = {"plaid": -16.885, "blue": 0.0, "side": -18.985}
    rows = []
    for i in range(744, 765):
        t = clocks["blue"][0][i]
        for method in ["movement", "speech"]:
            row = {
                "blue": i,
                "seconds": t,
                "method": method,
                "rel_ms": round((t - z["blue"]) * 1000, 2),
            }
            for k in ["plaid", "side"]:
                desired = t + (z[k] - z["blue"] if method == "movement" else shifts[k])
                pts = clocks[k][0]
                idx = int(np.argmin(np.abs(pts - desired)))
                row[k] = idx
                row[k + "_s"] = pts[idx]
                row[k + "_rounding_ms"] = round((pts[idx] - desired) * 1000, 2)
            rows.append(row)
    dump(args.out / "paired.csv", rows)


if __name__ == "__main__":
    main()
