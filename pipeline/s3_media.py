"""Make the new public exhibits from local copies. See research/s4/README.md.
No downloads, inferred frames, voice isolation or audio delay correction.
"""

import argparse
import csv
import json
import subprocess as sp
from pathlib import Path

import cv2
import numpy as np
from s3_hands import clock, cut, frames
from s3_sync import ROOT, digest


def save(path, im):
    params = [cv2.IMWRITE_JPEG_QUALITY, 95] if path.suffix == ".jpg" else []
    if not im.size or not cv2.imwrite(str(path), im, params):
        raise OSError(path)


def between(file, lo, hi, box):
    """Sequential decode. Seeking by assumed FPS can misalign 16.mp4."""
    w, h = box
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-i",
        str(file),
        "-vf",
        f"select=between(n\\,{lo}\\,{hi}),crop={w}:{h}:0:0,setpts=N/FRAME_RATE/TB",
        "-frames:v",
        str(hi - lo + 1),
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "bgr24",
        "-f",
        "rawvideo",
        "-",
    ]
    with sp.Popen(cmd, stdout=sp.PIPE) as p:
        for i in range(lo, hi + 1):
            im = np.frombuffer(p.stdout.read(w * h * 3), np.uint8).reshape(h, w, 3)
            yield i, im
    if p.returncode:
        raise RuntimeError(str(file))


def centered(i, coords):
    """Interpolate only the box location to follow the pan. Return source pixels."""
    return [round(np.interp(i, coords[0], axis)) for axis in coords[1:]]


def hands(src, extras, folder):
    pairs = {"speech": {}, "movement": {}}
    with (ROOT / "data/s3/paired.csv").open() as f:
        for r in csv.DictReader(f):
            pairs[r["method"]][r["blue"]] = r
    required = {
        k: {int(r[k]) for vals in pairs.values() for r in vals.values()}
        for k in ["plaid", "blue", "side"]
    }
    for name, box in [
        ("plaid", (-26, 28, 181, 174)),
        ("blue", (-18, 24, 49, 99)),
        ("side", (-11, 13, 80, 115)),
    ]:
        need = required[name]
        faces = {444, 460, 480, 507} if name == "plaid" else set()
        if name == "side":
            need.add(202)
        for i, im, x, y in frames(
            src, ROOT / "data/s1", name, min(need | faces), max(need | faces)
        ):
            if i in need:
                save(folder / f"{name}{i}.png", cut(im, x, y, box))
            if i in faces:
                save(folder / f"face{i}.png", cut(im, x, y, (0, -108, 182, 72)))
            if name == "blue":
                save(folder / f"pixel{i}.png", cut(im, x, y, (0, 54, 33, 87)))
    for file, i, name, rect in [
        (src / "7.mp4", 110, "old110", (893, 480, 1193, 710)),
        (extras / "angle18.mp4", 1678, "alt1678", (0, 561, 136, 687)),
        (extras / "angle6.mp4", 208, "other208", (100, 464, 217, 570)),
    ]:
        a, b, c, d = rect
        _, im = next(iter(between(file, i, i, (c + c % 2, d + d % 2))))
        save(folder / (name + ".png"), im[b:d, a:c])
    t7, t16 = [clock(src / k)[0] for k in ["7.mp4", "16.mp4"]]
    after = {}
    for i, im in between(src / "16.mp4", 191, 237, (720, 700)):
        x, y = centered(
            i,
            [
                [191, 205, 211, 218, 222, 226, 229, 232, 235, 237],
                [248, 246, 242, 278, 299, 351, 396, 430, 450, 471],
                [557, 553, 546, 513, 470, 399, 337, 248, 174, 125],
            ],
        )
        view = im[y - 120 : y + 120, x - 90 : x + 90]
        assert view.shape[:2] == (240, 180)
        save(folder / f"hip{i}.png", view)
        rel = t16[i] - t16[185]
        j = int(np.argmin(np.abs(t7 - t7[759] - rel)))
        after[i] = [
            round(rel * 1000),
            round(t16[i], 3),
            j if i <= 219 else None,
            round(t7[j], 3) if i <= 219 else None,
        ]
        if i <= 219:
            assert j == i + 574
    for i, im in between(src / "7.mp4", 765, 793, (1240, 750)):
        (x,) = centered(
            i,
            [
                [765, 775, 781, 784, 789, 792, 796],
                [1056, 1058, 1078, 1087, 1115, 1136, 1165],
            ],
        )
        save(folder / f"fore{i}.png", im[524:700, x - 132 : x])
    (folder / "frames.js").write_text(
        "const pairs = "
        + json.dumps(pairs, indent=2)
        + ";\nconst after = "
        + json.dumps(after, indent=2)
        + ";\n"
    )


def stills(file, folder, specs):
    cap = cv2.VideoCapture(str(file))
    for key, t, box in specs:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, im = cap.read()
        assert ok and abs(cap.get(cv2.CAP_PROP_POS_MSEC) - 1000 * t) < 60
        l, u, r, d = box
        save(folder / (key + ".jpg"), im[u:d, l:r])
    cap.release()


def clip(file, folder, key, start, length, box, scale=None):
    x, y, r, b = box
    filt = f"crop={r - x}:{b - y}:{x}:{y}"
    if scale:
        filt += f",scale={scale}:-2:flags=lanczos"
    sp.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-y",
            "-ss",
            str(start),
            "-i",
            str(file),
            "-t",
            str(length),
            "-map",
            "0:v:0",
            "-map",
            "0:a:0",
            "-vf",
            filt,
            "-c:v",
            "libx264",
            "-crf",
            "21",
            "-preset",
            "fast",
            "-pix_fmt",
            "yuv420p",
            "-fps_mode",
            "passthrough",
            "-c:a",
            "aac",
            "-b:a",
            "112k",
            "-ac",
            "1",
            "-map_metadata",
            "-1",
            "-movflags",
            "+faststart",
            str(folder / (key + ".mp4")),
        ],
        check=True,
    )


def exchanges(stands, canopy, folder):
    hands_box = (0, 410, 410, 828)
    stills(
        stands,
        folder,
        [
            (name, t, hands_box)
            for name, t in [
                ("approach", 447.5),
                ("bag", 451.3),
                ("zip", 458.1),
                ("return", 479.3),
                ("folded", 558.7),
                ("palms", 560.02),
                ("part", 560.84),
                ("waist", 563.3),
                ("again", 569.1),
            ]
        ]
        + [
            ("line", 1.24, (1160, 300, 1920, 704)),
            ("line2", 6.02, (1160, 300, 1920, 704)),
        ],
    )
    stills(
        stands,
        folder,
        [
            (f"meet{i}", t, (27, 579, 201, 699))
            for i, t in enumerate([559.85, 560.31, 560.52, 560.68], 1)
        ],
    )
    clip(stands, folder, "bag", 446, 15, hands_box)
    clip(stands, folder, "palms", 558, 11.5, hands_box)
    mount = (150, 200, 1160, 820)
    full = (0, 0, 1920, 1080)
    stills(
        canopy,
        folder,
        [
            ("mounted", 132, mount),
            ("reach", 135.5, mount),
            ("away", 141, full),
            ("back", 148.5, mount),
            ("wide", 134.6, (0, 0, 1776, 1010)),
            ("table", 162.3, (720, 434, 1160, 790)),
            ("conversation", 119.35, (0, 0, 1920, 790)),
            ("cap", 185.9, (742, 216, 1810, 744)),
        ],
    )
    clip(canopy, folder, "voices", 117, 11.7, (0, 0, 1920, 790), 880)
    clip(canopy, folder, "reach", 130, 20, full, 960)
    clip(canopy, folder, "table", 159.5, 7, (704, 416, 1200, 812))
    clip(canopy, folder, "leave", 183, 5.5, (0, 0, 1920, 750), 960)


def funeral(extras, folder):
    a, b = extras / "cspan8095.mp4", extras / "cspan5085.mp4"
    rect = (322, 190, 1002, 666)
    podium = (620, 0, 1660, 668)
    stills(a, folder, [(f"fam{i}", i / 30, rect) for i in [323, 344, 371, 437]])
    stills(b, folder, [("preview", 5159 - 5082 - 2 / 3, podium)])
    clip(a, folder, "family-window", 8099.8 - 8090 - 4 / 30, 8.5, rect)
    clip(b, folder, "reveal", 5159 - 5082 - 2 / 3, 12, podium, 548)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inputs", type=Path, default=ROOT / "inputs/kirkshooting")
    p.add_argument("--extra", type=Path, required=True)
    p.add_argument("--out", type=Path, default=ROOT / "docs/assets")
    opts = p.parse_args()
    src, extra, folder = opts.inputs, opts.extra, opts.out
    folder.mkdir(exist_ok=True, parents=True)
    stands = extra / "further/v16_0.mp4"
    canopy = extra / "further/long1340.mp4"
    for r in json.loads((ROOT / "research/s4/sources.json").read_text()):
        if r.get("local") and digest(extra / r["local"]) != r["sha256"]:
            raise ValueError(r["local"])
    for line in (src / "SHA256SUMS").read_text().splitlines():
        checksum, name = line.split(maxsplit=1)
        if name in {"7.mp4", "16.mp4", "2.MOV"} and digest(src / name) != checksum:
            raise ValueError(name)
    for row in json.loads((ROOT / "research/s3/sources.json").read_text()):
        if row["file"] in {"6.mp4", "18.mp4"}:
            name = "angle" + row["file"]
            if digest(extra / name) != row["sha256"]:
                raise ValueError(name)
    hands(src, extra, folder)
    exchanges(stands, canopy, folder)
    funeral(extra, folder)


if __name__ == "__main__":
    main()
