# Kirk Case Studies

Frame-level tests of claims made about the killing of Charlie Kirk at Utah
Valley University on 10 September 2025. Each study keeps its question,
finding and limitations together and grades what the footage supports, never
anyone's guilt. Study 05 uses the Bush funeral broadcast as a separate
comparison for interpreting speech from video.

[Public site](https://ejhong.github.io/kirk/) ·
[Erebus case file](https://ejhong.github.io/erebus/cases/kirk-assassination/) ·
[Research conventions](research/)

## Find your way around

| Study | Reading page | Research and reproducibility |
| --- | --- | --- |
| 01 · Two gestures before the shot | [Study page](docs/s1/index.html) | `pipeline/s1_video.py`, `data/s1/`, `inputs/kirkshooting/`; [brief](research/s1/brief.md), [method](research/s1/method.md) |
| 02 · Movement and timing: a second review | [Study page](docs/s2/index.html) | ChatGPT Astra's independent review reproduced with an editor's note; its package in `research/s2/astra-package/`, original deliverable in `inputs/astra/` |
| 03 · Where do the hands go? | [Compare the frames](docs/s3/index.html) | [Alignment and movement](research/s3/README.md), [follow-up angles](research/s4/README.md) |
| 04 · Voices by the stage | [Listen to the clips](docs/s4/index.html) | [Source list and timecodes](research/s4/README.md) |
| 05 · The envelope footage | [Watch and test the sound](docs/s5/index.html) | [Muted predictions](research/s3/visual-pass.md), [test data](data/s3/) |

The [homepage](docs/index.html) lists the studies and the rules they follow.
`research/investigations.json` holds each study's question, finding and
limitations in one place.

## Work on the site

The site uses static HTML, CSS and JavaScript. The new studies use browser-native controls and local media. See [the measurement notes](research/s3/) and [media instructions](research/s4/) to reproduce Studies 03–05.

Reproducing Study 01 needs ffmpeg, Python 3.11+ and the packages in `requirements.txt`.

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
inputs/fetch.sh                                   # ~120 MB from archive.org, verified against SHA256SUMS
P=.venv/bin/python
for c in k1hq k1 k2 k3; do $P pipeline/s1_video.py extract --clip $c; done   # frames + audio + timestamps into data/s1/work
$P pipeline/s1_video.py timing                    # data/s1/timing.json
$P pipeline/s1_video.py audio                     # data/s1/audio.json: impulses around the anchor
$P pipeline/s1_video.py sync                      # data/s1/sync.json: cross-clip lags vs the video anchors
$P pipeline/s1_video.py figures --track           # trajectories, motion series and every strip on the study page
$P pipeline/s1_video.py gifs                      # the looping animations (subject · Kirk · audio timeline)
$P pipeline/s1_video.py keyframes                 # the keyframe comparison for the blue-shirt man's fingers
$P pipeline/s1_video.py web                       # docs/s1/video: H.264 copies of the clips for the page's scrubber
python3 -m http.server 4173 --bind 127.0.0.1 --directory docs
```

Open `http://127.0.0.1:4173/`. Extracting `2.MOV` at 1080p writes about
5.5 GB of PNG frames for the 620-frame window the study uses; set
`KIRK_WORK` to put the work directory elsewhere.

## Repository layout

```text
inputs/                       Original supplied material; preserve untouched
  README.md                   Provenance of each clip and what its container says
  fetch.sh, kirkshooting/     Download script and SHA-256 checksums (the videos are not committed)
pipeline/s1_video.py          extract · timing · audio · sync · track · strip · motion · gridref · figures · gifs · keyframes · web
pipeline/assets/              DejaVu Sans for the animation labels, with its licence
data/s1/                      timing.json, audio.json, traj_*.json, motion_*.csv, motion_summary.json
research/                     investigations.json, per-study brief and method; s2/astra-package is study 02 as delivered
pipeline/s3_*.py              Frame alignment, speech timing, checks and public excerpts
data/s3/                      Clip measurements and reference scores
docs/                         Static site, s1/ through s5/, shared assets in docs/assets/
```

## Conventions

- People in the frames are described by clothing and position only.
- Gesture intervals refer to the selected visible movement in each file.
  Frame indices are zero-based. Longer recordings use their own playback clocks.
- New excerpts avoid visible injury. Full players in Study 01 and external
  sources contain graphic material.
- The pipeline produces the evidence crops from the listed recordings.
  The homepage cover is an editorial illustration and is labeled as such.
