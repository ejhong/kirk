# The two hands, and a test of speech timing

Measurement notes for Studies 03–05 · 17 December 2026 · based on the Kirk repository at 64a63df

I can time one reach to a sleeve. The small exposed strip beneath the blue arm changes appearance during that contact. The pictures do not show two controls being pressed. A squeeze inside the fold could be completely hidden. There is no basis here to assign a function, connect the two people or infer their intentions. I use clothing and position to distinguish people. I could not verify their roles.

The [linked post](https://x.com/TheViciousSnake/status/2133527663138554031) suggests the two subjects. Its [parent](https://x.com/MarioNawfal/status/2133526370424705142) describes a recreation of someone’s interpretation of a different conversation. I used source recordings for the checks below. The original Kirk recordings include disturbing later images.

## What I agree with

The review in [Study 02](../s2/astra-package/report/FINDINGS.md) distinguishes the hidden hand from the later opening of the arms. [Study 01](../s1/method.md) also checked a sudden sharpening at frame 756. The later opening by itself says little about an earlier squeeze. The relevant comparison is between the sleeve contact and the still-folded hand. Here is my manual reading of the displayed frames, counted from zero.

| Recording | Frame or time | Visible detail |
| --- | --- | --- |
| 2.MOV | 487–490 | The right fingers rise into view beside the extended arm. |
| 2.MOV | 493–496, 8.223–8.273 s | The fingers reach the left upper sleeve. By 496 they appear to be against the cloth. |
| 2.MOV | 497–508 | The fingers curl and settle. I see no identifiable button, discrete depression or release. |
| 7.mp4 | 110, 3.67 s | Bent fingers are already visible under the arm about 21.6 s before the reference. |
| 7.mp4 | 751–759 | The exposed strip stays beneath the arm. Its edges sharpen at 756, 25.207 s. |
| 16.mp4 | 199–206, 6.806–7.039 s | The arm position changes. A gap and hand are apparent around 202, about 0.57 s after the marker. I cannot follow a small object out of the fold. |
| 6.mp4 and 18.mp4 | about 7.05 s and 55.94 s | The front views show crossed forearms. The arm hides the palm and people in front block part of the view. |

The three visual markers from Study 01 are 2.MOV #508, 7.mp4 #759 and 16.mp4 #185, at 8.473333, 25.306667 and 6.338911 s. They mark Kirk’s first abrupt movement as selected there. Study 02 chose earlier or later frames by eye, including around 8.35 s in 2.MOV. The ordering within that file survives this difference. The times do not determine when a shot was fired.

I separately aligned the pre-event Q&A in three windows, using band-limited log energy in 5 ms bins and normalized cross-correlation. The offsets from 7.mp4 to 2.MOV were −16.885, −16.880 and −16.885 s. The movement markers give −16.833334 s, a difference of about 47–52 ms. A 5 ms sample grid does not imply 5 ms accuracy. Audio delay, distance, encoding and manual frame selection all matter. In [paired.csv](../../data/s3/paired.csv), 7.mp4 #756 pairs with 2.MOV #502 by movement or #499 by median speech offset. Both fall during contact. There is no second identifiable onset to time. The two estimates are sensitivity checks, without a guarantee that true synchronization lies between them.

## Why the blue patch changes

I reused the Study 01 torso coordinates and decoded the archive files again. In 7.mp4, frames 588, 616, 644, 672, 700, 728 and 756 are flagged as keyframes. A keyframe refreshes the image. A change in compression can change edge sharpness even when a physical edge stays put.

- I measured grayscale Laplacian variance divided by the mean of the prior three measurements. At #756, the ratio was 1.437 in a 21 × 20 pixel box around the strip, 1.445 in the original 60 × 65 box and 1.368 in the separate background box. The large box includes part of the striped shirt and barrier. Its increase at #756 ranks third of the seven, consistent with the prior analysis. The small box sometimes misses the fingers earlier as the man turns or a microphone crosses, so those seven small-box values are not interchangeable observations of the fingers.
- I matched the 21 × 20 box and a neighboring 30 × 20 box on the upper outline of the arm separately, using normalized correlation within ±4 pixels. Relative to #752, both best matches move (0, −1) pixels at #756 in the tracked crop. From #747 through #765, each component of the difference stayed within one pixel. See [patch.csv](../../data/s3/patch.csv). Some background is present even in the edge reference.
- I repeated #756 against #751, #752 and #753, shifting the small box by −2, 0 or +2 pixels in each direction and the edge box horizontally by the same choices. Of [81 settings](../../data/s3/sensitivity.csv), 78 gave (0, 0) and three gave (0, −1). These reuse the same frames. They cannot measure pressure, movement into the image, tiny changes in finger shape, or a hidden object. They are not independent trials.

I agree that the refresh is a good explanation for the change in clarity. I would soften the claim that the fingers are unchanged. A sharpened contour and a small physical movement could coexist. The evidence does not establish two presses or exclude an unseen squeeze. One selected sequence cannot measure how rare the overlap is.

The prior [Study 01 at 64a63df](https://github.com/ejhong/kirk/blob/64a63df/docs/s1/index.html) called the archived 7.mp4 H.264. The file reports HEVC, as in [timing.json](../../data/s1/timing.json). The web copy is H.264. A previous summary gave a precise 50 ms lead over a sound. The page mentioned #493, while [audio.json](../../data/s1/audio.json) includes a peak at 8.2644 s at #495. An onset and a peak can differ. The updated page withdraws the precise lead. [The follow-up](../s4/README.md) also corrects the identification of a foreground arm.

## Speech and the envelope footage

The clearest barrier footage is 2.MOV around 7.41–8.46 s. The checked-shirt man turns and his mouth widens into a sustained smile-like shape. No repeated syllables or isolated voice can be assigned confidently. The close profile at the right edge of 2.MOV around #176–182 is fleeting. In 7.mp4 and 16.mp4 the blue-shirted man is small or turned away. In the longer archive 15 around 8:31–8:41 a pole interrupts the view and crowd and stage audio compete. The camera loses him at the left before the last seconds. The white cap also obscures the face in the barrier view. An unreadable mouth does not establish silence.

| Target | Frames with a face estimate | Median estimated mouth width |
| --- | --- | --- |
| Checked shirt, 2.MOV #185–507 | 273 / 323 | 19.6 px |
| Blue shirt, 7.mp4 #415–758 | 108 / 344 | 5.4 px |
| Blue shirt, 16.mp4 #0–184 | 24 / 185 | 8.9 px |

These are detections in fixed tracked crops. Nearby people or profile views can fool the model. They are not verified lip tracks and I did not interpret them as evidence of speech.

In the [C-SPAN funeral recording](https://www.youtube.com/watch?v=i3savm28aS8&t=8100s), Laura Bush’s mouth is open as she looks down, before she turns toward Jeb Bush and lifts the pages at about 2:15:01.6. The flag and a sailor obscure much of 2:15:02.3–03.4. Jeb looks down. She faces forward again and opens her mouth during the singing. The [order of service, p. 18](https://www.scribd.com/document/394975338/George-H-W-Bush-DC-funeral-service-leaflet) calls for all to sing For All the Saints. The audio contains group singing. A private remark, the words on a page, and the reason for a reaction cannot be established. In the [edited compilation](https://www.youtube.com/watch?v=tv-_007OyDA&t=167s), the Clinton/Carter segment at 2:47–2:56 decoded to silence and the Biden segment at 3:22–3:31 was effectively silent. Replays and zooms supply no independent audio.

## What the real audio validated

For each six-second window I used MediaPipe Face Landmarker to estimate the inner lip area divided by squared forehead-to-chin distance in independent frames. I compared that series to 50 ms RMS sound levels in the 300–3400 Hz band, sampled at frame presentation times. The method measures a timing relationship. It has no language model, word decoder or speaker separator. For background see [Chandrasekaran and colleagues](https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1000436).

For five choices, I compared the matched audio against offsets of ±0.8 and ±1.6 s. For ten choices, I compared each clip against all ten six-second audio passages from its minute. Each candidate got the same ±160 ms search at 20 ms increments. I ranked by maximum Pearson correlation and required a face estimate on at least 80% of frames.

| Sample | Five choices | Ten choices |
| --- | --- | --- |
| [George W. Bush at the lectern](https://www.youtube.com/watch?v=i3savm28aS8&t=5086s), 1:24:46–1:25:46 | 10/10 | 10/10 |
| Kirk on stage in archive 15, 3:03–4:03 | 2/10 | 0/10 |
| Next minute in archive 15, fixed +260 ms | 3/9 | 1/9 |
| Same next minute, fixed zero delay | 4/9 | 0/9 |

At the lectern, best matched sound followed mouth motion by 40–80 ms, median 60 ms. After reducing each image to one eighth the width and height, the five-choice test still worked in all ten windows, with median widths of 8.3–9.5 pixels. These are the same windows. No fixed pixel threshold follows. In the stage pilot at 1:59 the match ranked fifth with very faint audio. At 2:35 only 107/144 frames tracked, so it was excluded. The two later stage minutes include listening, competing speakers and applause. They measure performance in this recording, not just active speech.

Several stage matches hit the +160 ms limit. An exploratory ±600 ms search gave +260 ms on the first five windows and +240 ms on the full first minute. I [fixed the delay](next-minute.md) before scoring the next minute at 4:03–5:03, with no fine adjustment to any choice. Its first window missed coverage at 111/144 frames. Changing the delay did not make the outdoor matches reliable. These are adjacent samples from two recordings. Counts are descriptive and cannot estimate word accuracy.

On [another passage](https://www.youtube.com/watch?v=i3savm28aS8&t=5159s) I wrote down [predictions](visual-pass.md) before listening. Compared with the preceding second, the predicted quiet intervals at 1:26:02.7–04.5 and 1:26:06.0–07.6 fell by 20.19 and 7.63 dB. Speech carried into the second interval. Of three speculative p/b/m guesses only the first, near “But,” sounded compatible. The others near “life” and “loved” were unconvincing. I could not transcribe a phrase. This was one informal self-check with event context, without external blinding.

## Reproduction

The scripts work offline with local files. I used Python 3.12, [these packages](requirements.txt), ffmpeg and ffprobe 9.0.2 on Apple silicon. Use the four checksum-verified files described in [the repository instructions](../../inputs/README.md). Get the additional 6.mp4, 18.mp4 and 15 (at the very end).mp4 from the [same directory](https://archive.org/download/kirkshooting/). SHA-256 values are pinned in the scripts. Use [Face Landmarker float16 v1](https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task) and a 1920 × 1080 30 fps copy of C-SPAN i3savm28aS8 with original synchronized sound.

Run from the repository root. Set EXTRA to a directory holding the additional recordings and the model. Set ZERO to the absolute broadcast time at the start of the C-SPAN file. I used a local extract starting at 5082.6666666667 s through 5181.96 s, with matching audio. File hashes for the local extracts are in [sources.json](sources.json). Minor changes in decode, detector or audio encoding may affect correlations.

```sh
python3.12 -m venv /tmp/kirk-check
P=/tmp/kirk-check/bin/python
"$P" -m pip install -r research/s3/requirements.txt
EXTRA=/path/to/local/media
ZERO=0
set -- --model "$EXTRA/face_landmarker.task" --lectern "$EXTRA/cspan.mp4" --zero "$ZERO" --angle15 "$EXTRA/15 (at the very end).mp4"
"$P" pipeline/s3_sync.py "$@"
"$P" pipeline/s3_checks.py "$@"
"$P" pipeline/s3_delay.py "$@"
"$P" pipeline/s3_hands.py --angle6 "$EXTRA/6.mp4" --angle18 "$EXTRA/18.mp4"
```

Pass --inputs with the existing repository’s inputs/kirkshooting directory to the sync, checks and hands scripts when using a linked worktree without the source videos. The scripts write new results to data/s3/work by default. The reference CSVs and JSON are one directory above it. The optional archive 15 filename in checks.json reflects my local name angle15.mp4. Running s3_hands.py alone requires only the original archive inputs and existing Study 01 tracks. The alternate speech alignment uses the measured median offsets as constants.

The paired viewer crops relative to the upper left of each Study 01 track. Half-open bounds (left, top, right, bottom) are (−26,28,181,174) for k1tan, (−18,24,49,99) and (0,54,33,87) for k3blue, and (−11,13,80,115) for k2blue. The extra stills in 6.mp4 and 18.mp4 use picture coordinates (100,464,217,570) and (0,561,136,687). The family clip uses broadcast 8099.8–8108.3 s and the crop (322,190,1002,666). No generative reconstruction, speech synthesis or intermediate frames were used.
