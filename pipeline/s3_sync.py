"""Recheck the Kirk lip movement pilot, with optional external video controls.

See research/s3/README.md for inputs. Nothing is downloaded or regenerated.
"""

import argparse
import csv
import hashlib
import json
import subprocess as sp
from pathlib import Path

import cv2
import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
# This set was chosen visually before listening or calculating any correlations.
# Durations and shifts are in seconds. No tuning on either speaker.
TRIALS = {"lectern": list(range(5086, 5146, 6)), "stage": [119, 155]}
# Fixed follow-up with stronger sound and a listening interval. Kept separate.
TRIALS["stage_followup"] = list(range(183, 243, 6))
LENGTH = 6
SHIFTS = [-1.60, -0.80, 0.0, 0.80, 1.60]
FINE = np.arange(-160, 161, 20) / 1000
# Inner contour in MediaPipe's 468-point mesh.
LIPS = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308, 324, 318, 402, 317, 14, 87, 178, 88, 95]
MODEL_SHA256 = "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff"
ANGLE_SHA256 = "c550011d67f510d2d15c51c4a0e97232c0dd2bc96528ab3fd3d81eb1a641e8b8"


def digest(p):
    with open(p, "rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def audio(path, start, duration):
    pcm = sp.check_output(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-ss",
            str(start),
            "-i",
            str(path),
            "-t",
            str(duration),
            "-map",
            "0:a:0",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(pcm, dtype="<f4").astype(float)


def envelope(x):
    """Speech-band RMS in 5 ms bins, log power minus slow changes, for aligning recordings."""
    x = signal.sosfilt(signal.butter(3, [250, 3500], fs=16000, output="sos", btype="bandpass"), x)
    x = np.log(1e-10 + np.mean(x[: len(x) // 80 * 80].reshape(-1, 80) ** 2, axis=-1))
    return x - signal.sosfiltfilt(signal.butter(2, 1, fs=200, output="sos", btype="low"), x)


def match(x, y):
    x = x - x.mean()
    n = len(x)
    vals = signal.correlate(y, x, mode="valid")
    a = np.r_[0, y.cumsum()]
    b = np.r_[0, (y * y).cumsum()]
    scores = vals / np.sqrt((x @ x) * (b[n:] - b[:-n] - (a[n:] - a[:-n]) ** 2 / n))
    i = scores.argmax()
    return int(i), round(float(scores[i]), 4)


def alignment(inputs, angle):
    x = envelope(audio(inputs / "7.mp4", 0, 25.28))
    matches = []
    targets = [
        (inputs / "2.MOV", 0, 8.45, [(17, 20), (20, 23), (23, 25.1)]),
        (inputs / "16.mp4", 0, 6.3, [(19.2, 22), (22, 25.1)]),
    ]
    if angle:
        targets.append((angle, 550, 66, [(0.3, 7.3), (7.5, 14.5), (15, 21), (21, 25.1)]))
    for path, t, d, windows in targets:
        y = envelope(audio(path, t, d))
        for a, b in windows:
            lag, r = match(x[round(a * 200) : round(b * 200)], y)
            matches.append(
                {
                    "target": path.name,
                    "reference_start": a,
                    "reference_end": b,
                    "offset_s": round(t + lag / 200 - a, 3),
                    "r": r,
                }
            )
    return matches


def landmark_model(path):
    import mediapipe as mp

    if digest(path) != MODEL_SHA256:
        raise ValueError("Expected the documented float16 model v1")
    opts = mp.tasks.vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(path)),
        running_mode=mp.tasks.vision.RunningMode.IMAGE,
        num_faces=1,
        min_face_detection_confidence=0.5,
        min_face_presence_confidence=0.5,
    )
    return mp.tasks.vision.FaceLandmarker.create_from_options(opts)


def measure(model, crop):
    """Dimensionless inner-lip area normalized by squared forehead-to-chin length."""
    import mediapipe as mp

    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(crop, cv2.COLOR_BGR2RGB))
    found = model.detect(image).face_landmarks
    if not found:
        return [np.nan] * 4
    p = np.array([(pt.x * crop.shape[1], pt.y * crop.shape[0]) for pt in found[0]], dtype="float32")
    h = np.linalg.norm(p[10] - p[152])
    w = np.linalg.norm(p[61] - p[291])
    area = cv2.contourArea(p[LIPS])
    return [float(area * 10000 / (h * h)), float(w), float(np.linalg.norm(p[13] - p[14])), float(h)]


def sample(cap, model, name, start, zero):
    x1, y1, x2, y2 = {
        "lectern": (550, 0, 1570, 820),
        "stage": (490, 65, 1030, 520),
        "stage_followup": (712, 257, 980, 505),
    }[name]
    fps = cap.get(cv2.CAP_PROP_FPS)
    first = int(np.ceil((start - zero) * fps - 1e-6))
    cap.set(cv2.CAP_PROP_POS_FRAMES, first)
    rows = []
    while True:
        ok, im = cap.read()
        if not ok:
            raise RuntimeError("Short video")
        t = cap.get(cv2.CAP_PROP_POS_MSEC) * 0.001 + zero
        if t >= start + LENGTH - 1e-6:
            break
        if t < start - 1e-6:
            continue
        crop = im[y1:y2, x1:x2]
        rows.append([t, *measure(model, crop)])
    return np.asarray(rows)


def rms(raw):
    a = signal.sosfiltfilt(
        signal.butter(4, [300, 3400], btype="bandpass", fs=16000, output="sos"), raw
    )
    power = np.r_[0.0, (a * a).cumsum()]

    def at(seconds):
        i = np.rint(seconds * 16000).astype(int)
        if np.min(i) < 400 or np.max(i) + 400 > len(a):
            raise ValueError("Insufficient audio margin")
        return np.sqrt(np.maximum(0, (power[i + 400] - power[i - 400]) / 800))

    return at


def score(rows, raw, start):
    """Same motion and the same lag search for every candidate. Positive means later audio."""
    amp = rms(raw)
    keep = np.isfinite(rows[:, 1])
    vals = rows[keep, 1]
    t = rows[keep, 0] - start + 2
    stats = {"start": start, "frames": len(rows), "tracked": int(sum(keep))}
    if keep.mean() < 0.8 or np.std(vals) < 1e-8:
        return dict(**stats, rank=None), [
            [
                round(v, 6) if np.isfinite(v) else ""
                for v in [*row, amp(np.array([row[0] - start + 2]))[0]]
            ]
            for row in rows
        ]
    scores = []
    for shift in SHIFTS:
        corr = [np.corrcoef(vals, amp(t + shift + d))[0, 1] for d in FINE]
        best = int(np.argmax(corr))
        scores.append((float(corr[best]), round(float(FINE[best] + shift), 3)))
    rank = 1 + sum(s[0] >= scores[2][0] for i, s in enumerate(scores) if i != 2)
    trace = []
    for row in rows:
        sound = amp(np.array([row[0] - start + 2]))[0]
        trace.append([round(v, 6) if np.isfinite(v) else "" for v in [*row, sound]])
    return dict(
        **stats,
        rank=rank,
        mouth_px=round(float(np.median(rows[keep, 2])), 1),
        scores=[round(s[0], 4) for s in scores],
        at_s=[s[1] for s in scores],
    ), trace


def controls(path, name, zero, model, out):
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise ValueError(str(path))
    stats = []
    with open(out / (name + ".csv"), "w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            ["window_s", "pts_s", "relative_area", "width_px", "gap_px", "height_px", "audio_rms"]
        )
        for start in TRIALS[name]:
            rows = sample(cap, model, name, start, zero)
            raw = audio(path, start - zero - 2, LENGTH + 4)
            report, trace = score(rows, raw, start)
            stats.append(report)
            print(name, report, flush=True)
            writer.writerows([start, *values] for values in trace)
    cap.release()
    return stats


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--inputs", type=Path, default=ROOT / "inputs/kirkshooting")
    p.add_argument("--angle15", type=Path)
    p.add_argument("--lectern", type=Path)
    p.add_argument(
        "--zero", type=float, default=0, help="C-SPAN time at first frame of the lectern extract"
    )
    p.add_argument("--model", type=Path)
    p.add_argument("--out", type=Path, default=ROOT / "data/s3/work")
    args = p.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    if args.angle15 and digest(args.angle15) != ANGLE_SHA256:
        raise ValueError("Check the source of archive 15")
    for line in (args.inputs / "SHA256SUMS").read_text().splitlines():
        checksum, filename = line.split()
        if digest(args.inputs / filename) != checksum:
            raise ValueError(filename)
    data = {"matches": alignment(args.inputs, args.angle15), "shifts_s": SHIFTS}
    if args.model:
        with landmark_model(args.model) as model:
            if args.lectern:
                data["lectern"] = controls(args.lectern, "lectern", args.zero, model, args.out)
            if args.angle15:
                data["stage"] = controls(args.angle15, "stage", 0, model, args.out)
                data["stage_followup"] = controls(
                    args.angle15, "stage_followup", 0, model, args.out
                )
    (args.out / "checks.json").write_text(json.dumps(data, indent=2) + "\n")
    print(data["matches"])


if __name__ == "__main__":
    main()
