# What the additional recordings show

17 December 2026 · [Hand comparison](../../docs/s3/index.html) · [Voices](../../docs/s4/index.html) · [Funeral and controls](../../docs/s5/index.html)

The strongest evidence for the waist movement is still the side view in 16.mp4. Additional angles and earlier interactions give context. The overhead camera recording gives good evidence of a change at the mount, with no continuous view of the detachment. No speaker at the mount can be assigned a private sentence.

## Selection and provenance

Some of the following source recordings contain graphic footage. The new public excerpts exclude visible injury. The photographs and videos come from the recordings listed below. No voice was synthesized. There is no image generation, frame interpolation, lip replacement or noise removal in these exhibits.

- The [original archive set](../../inputs/kirkshooting/SHA256SUMS) supplies the three different camera views used for the hand comparison. The low-resolution copy of 2.MOV adds no viewpoint. See [the additional numbered files and funeral extracts](../s3/sources.json) and [timing measurements](../s3/README.md).
- The [screening list](sources.json) records a further 30 files or ranges checked for useful views. It includes repeats, screen recordings and clips taken too late or too far away. Screening used sampled frames and closer inspection where a camera could see the target area. The list is neither an exhaustive survey nor a count of independent angles. The two detailed sources are identified by their use and local file hash.
- The [stands view](https://archive.org/details/charlie-kirk-assasination-uvu-review) is wOmrp9b6QgtHkynD.mov. It includes more time than file 15 in the numbered archive. The two recordings share a camera position and content. The stands file is distinct from the side view called 16.mp4.
- The [canopy view](https://archive.org/details/y10B2GUMiD0) is the archived 1080p recording titled “Raw Footage of Charlie Kirk TPUSA Shooting at Utah Valley University.” Its title does not prove it is a camera original. A shorter [social clip](https://x.com/Uncommonsince76/status/1968907228083053012) was a lead to this view. Its caption supplies no evidence for the conclusions.
- The SHA-1 fields in the new list come from the archive catalog. Complete files were checked against those values. Only a time range of the canopy source was retrieved. For it, the archive SHA-1 describes the *full* file and was not verified locally. The SHA-256 is for the actual local extract. File hashes identify copies and do not establish provenance before upload.

## What changed in the hand review

The old caption treated a fist at 7.mp4 #773 as emerging from the blue shirt. Step from #765 through #778 while following the bare wrist toward the white sleeve. The foreground arm crosses the blue sleeves. In 16.mp4 #199 they still look folded, a gap opens around #202, and both hands lower by #206. At about #212 one hand overlaps the front of the hip. The hands separate again by #230. The picture does not show a discrete object entering a pocket or a reliable path for the hidden hand.

We used sequential decode with FFmpeg and zero-based frame numbers. The after-movement slider takes each presentation time of 16.mp4 #191–237 relative to #185. Up to #219, the nearest 7.mp4 frame by time relative to #759 is the side index plus 574. Those matches are specific to that short interval and use Study 01's markers. Agreement to a frame in that computation does not imply synchronization to a frame in the event. See the [alternative alignment](../../data/s3/paired.csv). Only crop locations follow the camera pan. After #219 the detail panel magnifies the very same 16.mp4 frame.

## Playback log

The clock refers to the named recording, not time of day. Times are approximate to the nearest displayed frame. The camera view and the sound were reviewed together and separately. The listening notes are a single review, without independent transcription or speaker identification. No staff roster is inferred from clothing.

| Recording | Time | Picture | Sound and attribution |
| --- | --- | --- | --- |
| Stands | 0:00–0:22 | People turn near the speaker stand. | Around −100 dBFS at 0:10–0:12, compared with about −21 dBFS at 2:50–2:52. No checkable dialogue in that first sample. |
| Stands | 7:26–7:41 | Woman approaches. Bag comes around. Compare the return at 7:59.3. | Amplified discussion about creation and resurrection, no assignable reply from the pair. |
| Stands | 9:18–9:29.5 | Hands meet at 9:20. A light patch is visible as they separate. A hand goes to hip height behind heads. | The beginning of a question and the crowd dominate. No clear speech from the pair. |
| Canopy | 24:17–24:28.7 | Two men in caps pass. One has a phone at his ear. | A possible request to watch someone’s back around 24:20, then overlapping reports of a shooting. Speakers uncertain. |
| Canopy | 24:30–24:50 | Gray-shirted man reaches up. Camera pans away around 24:36.7. Mount visible again around 24:47. | A voice close to the microphone reports what others said. It cannot be attributed to the man reaching up. The pan is visible in continuous playback. |
| Canopy | 24:59.5–25:06.5 | Men by table, including one looking down. | Calls overlap. Mouths in shadow cannot be matched to a phrase. |
| Canopy | 25:23–25:28.5 | Man in a tan cap turns into profile, then back. | Instruction to leave and an affirmative reply. We cannot establish the participants’ roles or assign both voices. |

The 9:20 hand detail is worth retaining. A small transfer is possible. Bright fingers overlap a similarly bright patch, then a pole blocks the next part of the movement. Neither this contact nor the earlier bag movement shows what was under an arm later. The [later SD-card statement](https://x.com/AndrewKolvet/status/1969146061361926266) describes the author’s account of events. The recording supplies no chain of custody for any card.

## Reproduction

Use the [measurement environment](../s3/README.md) with FFmpeg and ffprobe. The public media builder uses [the same source crops and timestamps](../../pipeline/s3_media.py). Use the repository root, set EXTRA to a directory of local source copies and arrange it as follows.

| Location under EXTRA | Content |
| --- | --- |
| angle6.mp4, angle18.mp4 | Archive 6.mp4 and 18.mp4 |
| further/v16_0.mp4 | Stands file above, renamed without conversion |
| further/long1340.mp4 | Stream copy beginning at 1,340 seconds, 310 seconds long |
| cspan5085.mp4, cspan8095.mp4 | C-SPAN 1080p/30 with original synchronized audio, starting at 5082 + 20/30 s and 8090 + 4/30 s respectively |

For the canopy recording, FILE points to the archive file. A different muxer version can change the extract hash. Verify the presentation times and image content before substituting a different extract. The source manifest refers to the exact extracts used for this publication.

```sh
ffmpeg -nostdin -v error -ss 1340 -i "$FILE" -t 310 -map 0:v:0 -map 0:a:0 -c copy -avoid_negative_ts disabled "$EXTRA/further/long1340.mp4"
python3 pipeline/s3_media.py --inputs inputs/kirkshooting --extra "$EXTRA" --out /tmp/kirk-exhibits
```

For the other recordings, compare checksums with the Study 01 and Study 03 lists. The code reuses Study 01 torso tracks and Study 03 frame pairs. Raw crops of the numbered views are PNG. The longer recordings use high-quality JPEG stills and H.264 excerpts with the source mix downmixed to AAC mono, without adjusting the sound delay. The canopied stage runs on the archive clock, adding 1340 seconds to the extract. Short-clip playback positions can differ by one frame due to the trim and media player. The [speech tests](../s3/README.md) used the original input tracks, independent of the web transcodes.

For a reference sound level, decode two seconds to mono floating point with the same FFmpeg settings as s3_sync.audio. The calculation is ten times the base-10 logarithm of the mean squared sample value. Play the public pages by opening docs/index.html or serving docs with a local HTTP server.
