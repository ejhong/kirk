"""Explore lags on the previous data and test a fixed 260 ms offset on a different minute."""

import argparse
import csv
import json
from pathlib import Path

import cv2
import numpy as np
from s3_sync import (
    ANGLE_SHA256,
    ROOT,
    SHIFTS,
    TRIALS,
    audio,
    digest,
    landmark_model,
    rms,
    sample,
)

NEXT = list(range(243, 303, 6))


def load_clip(rows, start):
    clip = rows[rows[:, 0] == start]
    return clip[np.isfinite(clip[:, 2])]


def explore(rows, path, zero, groups):
    trials = np.arange(-600, 601, 20)
    curves = []
    for start in groups:
        clip = load_clip(rows, start)
        amp = rms(audio(path, start - zero - 2, 10))
        curves.append(
            [np.corrcoef(clip[:, 2], amp(clip[:, 1] - start + 2 + d / 1000))[0, 1] for d in trials]
        )
    c = np.array(curves)
    return {
        "lags_ms": trials.tolist(),
        "curves": c.round(4).tolist(),
        "first_half_ms": int(trials[c[:5].mean(axis=0).argmax()]),
        "whole_ms": int(trials[c.mean(axis=0).argmax()]),
    }


def evaluate(rows, path, lag):
    envs = [rms(audio(path, s - 2, 10)) for s in NEXT]
    results = []
    for i, s in enumerate(NEXT):
        clip = load_clip(rows, s)
        n = int(np.sum(rows[:, 0] == s))
        row = {"start": s, "frames": n, "tracked": len(clip)}
        if len(clip) < 0.8 * n or np.std(clip[:, 2]) < 1e-8:
            results.append(dict(**row, rank10=None, rank5=None))
            continue
        t = clip[:, 1] - s + 2 + lag
        a = np.array([np.corrcoef(clip[:, 2], fn(t))[0, 1] for fn in envs])
        b = np.array([np.corrcoef(clip[:, 2], envs[i](t + d))[0, 1] for d in SHIFTS])
        if not np.isfinite(np.r_[a, b]).all():
            raise ValueError("Undefined correlation")
        results.append(
            dict(
                **row,
                rank10=int(sum(a >= a[i])),
                rank5=int(sum(b >= b[2])),
                scores10=a.round(4).tolist(),
                scores5=b.round(4).tolist(),
            )
        )
    return results


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--lectern", type=Path, required=True)
    p.add_argument("--zero", type=float, default=0)
    p.add_argument("--angle15", type=Path, required=True)
    p.add_argument("--model", type=Path, required=True)
    p.add_argument("--out", type=Path, default=ROOT / "data/s3/work")
    args = p.parse_args()
    if digest(args.angle15) != ANGLE_SHA256:
        raise ValueError("Unexpected stage clip")
    data = {}
    for name, path, z in [
        ("lectern", args.lectern, args.zero),
        ("stage_followup", args.angle15, 0),
    ]:
        rows = np.genfromtxt(args.out / f"{name}.csv", skip_header=1, delimiter=",")
        data[name] = explore(rows, path, z, TRIALS[name])
    cap = cv2.VideoCapture(str(args.angle15))
    with landmark_model(args.model) as model, open(args.out / "next.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["window_s", "pts_s", "relative_area", "width_px", "gap_px", "height_px"])
        for start in NEXT:
            for row in sample(cap, model, "stage_followup", start, 0):
                writer.writerow(
                    [start, *[round(val, 6) if np.isfinite(val) else "" for val in row]]
                )
    cap.release()
    rows = np.genfromtxt(args.out / "next.csv", skip_header=1, delimiter=",")
    for lag in (0, 260):
        data[f"next_{lag}"] = evaluate(rows, args.angle15, lag / 1000)
        print(lag, [(x["start"], x["rank10"], x["rank5"]) for x in data[f"next_{lag}"]])
    (args.out / "delay.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
