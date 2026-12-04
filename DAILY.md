# Baba ज्योतिष: daily videos runbook

The scheduled task follows this every morning at about 04:37 IST. Everything on screen and in the voice-over is
Hindi. The date (DATE) is today's date in IST, written YYYY-MM-DD.

## 0. Setup (fresh machine)
```
sh setup.sh          # Python packages + the Kokoro Hindi voice model (from npm), about 1 minute
```

## 1. Facts for today
```
node data.js DATE    # Panchang (New Delhi) and the Moon's house from each rashi → out/DATE/data.json
node plan.js DATE    # which videos to make today, and the facts for each → out/DATE/plan.json
```
`plan.json` lists `jobs`, each with a `type`, a posting time (`post`) and its facts (`data`).

| type | when | look |
|---|---|---|
| panchang | daily 06:00 | dawn over a riverside temple |
| rashifal | daily 06:30 | deep space with the Moon |
| choghadiya | daily 07:00 | velvet with a brass astrolabe |
| weekly | Sunday 07:30 | deep space with Jupiter |
| learn / nakshatra / numerology / mantra / remedy / faq | Mon–Sat 18:00 | parchment / Moon / sacred geometry / temple / garden / parchment |
| vrat | 19:30, the evening before a vrat or festival | diyas and marigolds |
| festival | 12:00, 3 days before a major festival | diyas and marigolds |
| gochar | 12:00, when a planet changes sign or turns retrograde/direct (today 12:00 to tomorrow 12:00) | deep space with that planet |
| eclipse | 12:30, 3 days before | eclipse corona |

## 2. Write the text: `out/DATE/content/<type>.json`, one file per job
Use the file of the same name in `examples/` as the model for its fields; every field shown there is needed.
- **Hindi only**, in simple everyday words. No English words, emoji or abbreviations in anything that will be spoken.
  - Times and numbers are turned into Hindi words automatically (09:35 → सुबह नौ बजकर पैंतीस मिनट).
  - Where a field has a `_voice` partner (`tip_voice`, `timing_voice`, `muhurat_voice`, `night_voice`), the `_voice`
    text is what is spoken. Use it when the written text contains a web address or reads awkwardly aloud.
- **Every fact comes from `data.json` or `plan.json`**: dates, times, tithi, nakshatra, signs, houses, the festival
  name. Never invent a festival, a time or a mantra.
  - Mantra texts come from `topics.json` only.
  - Translate festival names into their usual Hindi names (e.g. "Pradosh Vrat" on a Sunday → "रवि प्रदोष व्रत").
- **Lengths** (they are spoken, and every video must stay under 3 minutes):
  - rashifal lines: 14–20 words
  - weekly and gochar lines: 12–18 words
  - other paragraphs: 20–40 words
  - list items: up to 14 words each, 3–5 items
- **Tone:** gentle, practical and hopeful. No frightening predictions and no guarantees about health or money. For
  remedies, add "kundli dekhkar" advice where a gemstone or a big step is involved.
- **Hooks:** each video starts with a `hook` line that tells the viewer in one breath why to watch.
- **Rashifal and gochar:** follow `rashis[i].moonHouse` and `tone` (rashifal) or `data.houses` (gochar) for each rashi.
- **No repetition:** don't repeat yesterday's wording. Check `out/<yesterday>/content/`.
- **YouTube text:** `yt_title` must be under 100 characters, include the date where it applies and end with `#shorts`.
  `yt_desc` is 1–3 sentences. `tags` has 5–9 entries. The category line, share line and website link are added
  automatically.

Then run `python3 make.py DATE --check`; it must say `missing: none`.

## 3. Check the look, then render
```
python3 make.py DATE --frames     # writes out/DATE/<type>/prev_*.jpg
```
Look at a few previews (Read the JPGs). The text must fit inside its card and nothing may overlap. If something is
too long, shorten it in the content file and run `--frames` again.
```
python3 make.py DATE              # renders every video (about 4 minutes each) and writes out/DATE/posts.json
```
Render the morning videos first (`python3 make.py DATE panchang rashifal choghadiya`), then the rest. If a video
fails, fix it and render just that type again.

## 4. Host the files
```
sh publish_media.sh DATE          # pushes out/DATE/*.mp4 to the `media` branch (last 7 days kept) and prints the URLs
git add out/DATE && git commit -m "Videos DATE" && git push origin main
```
File URL: `https://raw.githubusercontent.com/babajyotish55-blip/babajyotish-videos/media/DATE/<type>.mp4`

## 5. Schedule on YouTube with Metricool
Make one `createScheduledPost` per entry in `out/DATE/posts.json`:
- blogId `8575300`, timezone `Asia/Calcutta`, provider `youtube`, `autoPublish: true`.
- date: the entry's `time` today. If that time has already passed, use 10 minutes from now.
- `text` = description, `media` = [the file URL].
- `youtubeData`: `{title, type: "short", privacy: "public", madeForKids: false, isAiGeneratedContent: false,
  category: "PEOPLE_BLOGS", tags}`.
  - The videos are graphics and text, not realistic people or events, so YouTube's "altered or synthetic content"
    flag does not apply.

First call `getScheduledPosts` for today (extendedRange true). If a post with the same title already exists, skip
it. The website picks up new videos and sorts them into playlists by itself.

## 6. Report
Send a short message listing each video with its title, its time and anything that went wrong. If a video fails to
render, post the others and say which one failed and why.
