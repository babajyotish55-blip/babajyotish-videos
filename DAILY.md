# Baba ज्योतिष: daily videos runbook

The scheduled task follows this every morning (about 04:40 IST). Everything is in Hindi.

## 0. First run on a fresh machine
```
sh setup.sh      # Python packages + the Kokoro Hindi voice model from npm (about 90 MB, about 1 minute)
```

## 1. Make the day's data
```
cd <repo>
node data.js            # today in IST; or: node data.js YYYY-MM-DD
```
This writes `out/DATE/data.json`, which holds the Panchang for New Delhi and the Moon's house from each rashi
(`rashis[i].moonHouse`, `tone`), plus `festivals_en` and `planets_en`. These numbers come from the website's own
engine (`astro.js`), so they match www.babajyotish.com.

## 2. Write `out/DATE/content.json` (Claude writes this)
Use `out/2026-12-05/content.json` as the model for its shape:
- `panchang.festivals_hi`: today's `festivals_en` in Hindi. Leave it empty if there are none.
- `panchang.tip`: one short, practical line for the day (at most 30 words). Base it on the vara, tithi or festival.
  Mention the Rahu Kaal time from data.json.
- `rashifal.lines[12]`: Mesha to Meena. For each: `text` (14–20 words: it is spoken, and the whole video must stay under 3 minutes), `color`, `number`.
  - The text must follow that rashi's `moonHouse` and `tone`. You can also use the Saturn and Jupiter houses.
  - Keep it varied from day to day, and don't repeat yesterday's wording (check `out/<yesterday>/content.json`).
  - Be gentle and practical. Make no frightening predictions and no health or money guarantees.
- Voice-over: `render.py` speaks every scene. The Panchang narration is built from data.json, so the times
  are exact. The horoscope is spoken as "<rashi> राशि। <text> शुभ रंग …, शुभ अंक …".
  - Optional `panchang.tip_voice`: a spoken version of the tip, if the written tip reads awkwardly aloud.
  - Times and numbers in any text are turned into Hindi words automatically (09:35 → सुबह नौ बजकर पैंतीस मिनट).
  - Write Hindi only: no English words, emoji or abbreviations in text that will be spoken.
- `yt_title` (under 100 characters, ending with `#shorts`), `yt_desc` (must include https://www.babajyotish.com) and
  `tags`, for both videos.
- Check every time and name you write against data.json. Never invent a festival.

## 3. Render
```
python3 render.py DATE --frames   # look at panchang/s01.png and rashifal/s01.png: text must fit inside the cards
python3 render.py DATE            # about 8 minutes (the voice is made here); writes out/DATE/panchang.mp4 and out/DATE/rashifal.mp4
```
If a card overflows, shorten that text and render again.

## 4. Host the files (the `media` branch; its raw URLs are public)
Release uploads are blocked in Claude sessions, so the MP4s go on an orphan branch `media` that keeps only the last 7 days.
```
sh publish_media.sh DATE        # pushes out/DATE/*.mp4 to the media branch and prints the two URLs
git add out/DATE/data.json out/DATE/content.json && git commit -m "Daily videos DATE" && git push origin main
```
The URLs are `https://raw.githubusercontent.com/babajyotish55-blip/babajyotish-videos/media/DATE/panchang.mp4`
and the same with `rashifal.mp4`. Metricool copies each file to its own storage as soon as the post is created.

## 5. Schedule on YouTube with Metricool
Use `createScheduledPost` with blogId `8575300`, timezone `Asia/Calcutta`, provider `youtube`, `autoPublish: true`.
- Panchang: 06:00 IST. Rashifal: 06:30 IST. If that time has already passed, post 10 minutes from now.
- `youtubeData`: `{title, type: "short", privacy: "public", madeForKids: false, isAiGeneratedContent: false,
  category: "PEOPLE_BLOGS", tags}`. The videos are text graphics, not realistic synthetic people or events, so
  YouTube's "altered or synthetic content" flag does not apply.
- `text` = yt_desc, and `media` = [the release URL].

Afterwards, check `getScheduledPosts` for today. The website's home page picks the new videos up from YouTube by itself
(`/api/videos/daily`).

## 6. Report
Send a short message: the two titles, the scheduled times and any problem. If something fails, do not post half a set.
Report the problem instead.
