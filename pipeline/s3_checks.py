"""Stress checks for s3_sync. Run after s3_sync.py. No online access."""

import argparse
import json
import subprocess as sp
from pathlib import Path

import cv2
import numpy as np
from s3_sync import FINE, ROOT, TRIALS, audio, landmark_model, measure, rms, score


def cross_match(rows, groups, path, zero):
    """Match a sequence to one of ten separate six-second passages from the same video."""
    amps = [rms(audio(path, s - zero - 2, 10)) for s in groups]
    scores, ranks = [], []
    for a in groups:
        clip = rows[(rows[:, 0] == a) & np.isfinite(rows[:, 2])]
        if len(clip) < 0.80 * np.sum(rows[:, 0] == a):
            scores.append(None)
            ranks.append(None)
            continue
        t = clip[:, 1] - a + 2
        vals = [max(float(np.corrcoef(clip[:, 2], amp(t + d))[0, 1]) for d in FINE) for amp in amps]
        correct = vals[groups.index(a)]
        ranks.append(1 + sum(v >= correct for b, v in zip(groups, vals) if b != a))
        scores.append([round(v, 4) for v in vals])
    return {"starts": groups, "ranks": ranks, "matrix": scores}


def resolution(path, zero, model, out):
    cap = cv2.VideoCapture(str(path))
    starts = TRIALS["lectern"]
    cap.set(cv2.CAP_PROP_POS_FRAMES, round((starts[0] - zero) * 30))
    tests = {4: [], 8: []}
    for s in starts:
        samples = {q: [] for q in tests}
        for j in range(180):
            ok, im = cap.read()
            if not ok:
                raise ValueError("Short lectern sequence")
            t = cap.get(cv2.CAP_PROP_POS_MSEC) * 0.001 + zero
            assert abs(t - s - j / 30) < 0.001, (t, s, j)
            for q, series in samples.items():
                low = cv2.resize(
                    im[0:820, 550:1570],
                    (round(1020 / q), round(820 / q)),
                    interpolation=cv2.INTER_AREA,
                )
                series.append([t, *measure(model, low)])
        clip = audio(path, s - zero - 2, 10)
        for q in samples:
            tests[q].append(score(np.asarray(samples[q]), clip, s)[0])
    cap.release()
    return tests


def visibility(inputs, base, model):
    """Apply the same detection to fixed crops. A detection alone does not validate a lip contour."""
    results = {}
    for name, filename, track, first, last, box in [
        ("plaid", "2.MOV", "k1tan", 185, 507, (0, -108, 182, 90)),
        ("blue_side", "16.mp4", "k2blue", 0, 184, (-11, -38, 71, 41)),
        ("blue_wide", "7.mp4", "k3blue", 415, 758, (-22, -59, 75, 40)),
    ]:
        traj = json.loads((base / f"traj_{track}.json").read_text())["frames"]
        # Original auto-rotated frames in decode order. No duplication to fill timestamp gaps.
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(inputs / filename),
            "-vf",
            f"select=between(n\\,{first}\\,{last}),setpts=N/FRAME_RATE/TB",
            "-frames:v",
            str(last - first + 1),
            "-fps_mode",
            "passthrough",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "bgr24",
            "-",
        ]
        w, h = {"2.MOV": (1080, 1920), "16.mp4": (720, 1280), "7.mp4": (1920, 1080)}[filename]
        readings = []
        with sp.Popen(cmd, stdout=sp.PIPE) as proc:
            for i in range(first, last + 1):
                im = np.frombuffer(proc.stdout.read(w * h * 3), "uint8").reshape(h, w, 3)
                x, y, _ = traj[str(i)]
                left, t, r, b = box
                crop = im[y + t : y + b, x + left : x + r]
                readings.append(measure(model, crop))
        if proc.returncode:
            raise ValueError("Video decode failed")
        a = np.array(readings)
        valid = np.isfinite(a[:, 1])
        results[name] = {
            "first": first,
            "last": last,
            "detected": int(valid.sum()),
            "frames": len(a),
            "median_width": round(float(np.nanmedian(a[:, 1])), 2) if any(valid) else None,
        }
    return results


def quiet(path, zero):
    """Recheck the two visual predictions preserved in research/s3/visual-pass.md."""
    from scipy import signal

    v = audio(path, 5159 - zero, 12)
    x = signal.sosfiltfilt(
        signal.butter(4, [300, 3400], btype="bandpass", fs=16000, output="sos"), v
    )
    out = []
    for a, b in [(3.7, 5.5), (7.0, 8.6)]:
        power = np.mean(x[round(a * 16000) : round(b * 16000)] ** 2)
        before = np.mean(x[round((a - 1) * 16000) : round(a * 16000)] ** 2)
        out.append(
            {
                "start": 5159 + a,
                "end": 5159 + b,
                "db": round(float(10 * np.log10(power / before)), 2),
            }
        )
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--inputs", type=Path, default=ROOT / "inputs/kirkshooting")
    p.add_argument("--traj", type=Path, default=ROOT / "data/s1")
    p.add_argument("--lectern", required=True)
    p.add_argument("--zero", type=float, default=0)
    p.add_argument("--angle15", required=True)
    p.add_argument("--model", type=Path, required=True)
    p.add_argument("--out", type=Path, default=ROOT / "data/s3/work")
    args = p.parse_args()
    results = {"quiet": quiet(args.lectern, args.zero)}
    for name, path, z in [
        ("lectern", args.lectern, args.zero),
        ("stage_followup", args.angle15, 0),
    ]:
        rows = np.genfromtxt(args.out / f"{name}.csv", skip_header=1, delimiter=",")
        results[name] = cross_match(rows, TRIALS[name], path, z)
        print(name, results[name]["ranks"], flush=True)
    with landmark_model(args.model) as model:
        results["visibility"] = visibility(args.inputs, args.traj, model)
        print(results["visibility"], flush=True)
        results["reduced"] = resolution(args.lectern, args.zero, model, args.out)
        for k, v in results["reduced"].items():
            print(k, [i["rank"] for i in v], flush=True)
    (args.out / "stress.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
