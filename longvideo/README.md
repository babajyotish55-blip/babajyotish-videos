# Long videos (YouTube, 16:9)

Owner's choices (7 Dec 2026), keep them for every long video:
- **Look:** widescreen 1920x1080, 24 fps. The graha (e.g. Rahu) is a *living portrait* made from the owner's own
  ChatGPT image (assets/rahu.png): hair and cobra move, eyes glow, the orb burns, the zodiac wheel glints.
  **No lip-sync / mouth movement** (owner's wish). The graha **spins in (revolving) at the hook** and turns once at
  every chapter, with a flash. Chapter visuals and captions sit on the right.
- **Voice:** the owner's Google voice (Orus), spoken by the graha in the first person, processed in sound2.py:
  pitch −3 semitones (pedalboard), warm EQ, compression, a soft temple-hall reverb — **no heavy echo**.
- **Music:** cinematic Indian score from sound2.py — tanpura drone, dark string pads, temple bells and deep drums at
  chapter changes — ducked under the voice; mastered to −14 LUFS stereo.
- Never use other people's images; only images the owner made himself.
- The phone number is shown on screen and said as "स्क्रीन पर दिए गए नंबर पर संपर्क करें", never read aloud.

Make one (Rahu as the example):
```
cd longvideo/rahu
python3 prep.py          # Google voice for every sentence, timeline.json
python3 sound2.py        # audio2.wav (final sound)
python3 render.py part 0 2 & python3 render.py part 1 2   # about 30 minutes in total for 5 minutes of video
# join part0/part1 with audio2.wav; for hosting re-encode under 100 MB (2-pass, ~2.2 Mbit/s)
```
Hosting: media branch, folder `long/`. Post on YouTube as `type: video` (with chapter timestamps in the
description) and a vertical ≤90 s cut as a Facebook Reel. A new playlist has to be made in YouTube Studio.
