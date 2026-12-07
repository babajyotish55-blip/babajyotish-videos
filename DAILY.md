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

Every video shows the contact line "📞 कुंडली · गुण मिलान: 9729222224" throughout, and ends with a contact card whose
number is read aloud (engine/video.py PHONE, engine/builders.py CONTACT_V). Every post's text includes it too (make.py).

Every video has an animated **3D world** behind the Hindi text (engine/three/world.js, about 4 minutes per
minute of video). If the 3D step fails, the engine falls back to the painted background by itself; to force the
painted look, run with `BJ_3D=0`.

| type | when | look |
|---|---|---|
| panchang | daily 06:00 | 3D sunrise over riverside temples |
| rashifal | daily 06:30 | **Chanda Mama hosts** (see below) |
| choghadiya | daily 07:00 | 3D turning brass astrolabe |
| weekly | Sunday 07:30 | **Chanda Mama hosts** |
| monthly | the 1st of every month 07:45 | **Chanda Mama hosts** |
| yearly | 20–31 December 16:00, one rashi a day (मेष on the 20th … मीन on the 31st), for the coming year | **Chanda Mama hosts** |
| learn / nakshatra / numerology / mantra / remedy / faq | Mon–Sat 18:00 | parchment / Moon / sacred geometry / temple / garden / parchment |
| vrat | 19:30, the evening before a vrat or festival | diyas and marigolds |
| festival | 12:00, 3 days before a major festival | diyas and marigolds |
| gochar | 12:00, when a planet changes sign or turns retrograde/direct (today 12:00 to tomorrow 12:00) | deep space with that planet |
| eclipse | 12:30, 3 days before | eclipse corona |

**Chanda Mama videos** (rashifal, weekly, monthly, yearly; engine/host.py + engine/host/host.html): he spins in ten
times, speaks every line in first person as the Moon ("मैं आज आपके आठवें भाव में हूँ…") with a lip-synced smiling mouth and
moving hands, planets revolve around him, the text appears on a card under him with a pause before each heading and
sentence, and he waves bye with both hands at the end. Every content file for these has `intro` (spoken first, starting
"नमस्ते दोस्तों! मैं हूँ आपका चंदा मामा।") and `bye` (the last words, ending "फिर मिलेंगे, बाय बाय!"). Rendering takes
about 10 minutes per minute of video.
- **monthly:** `plan.json` gives the month's planet signs, sign changes with dates, eclipses, and for each rashi the house
  of Jupiter, Saturn, Rahu, Ketu and the Sun. One line per rashi, 16–24 words, mentioning the biggest change for that rashi.
- **yearly:** one rashi per video (`data.idx`, `data.rashi`), with the year's Jupiter/Saturn/Rahu/Ketu sign changes and
  the house each falls in from that rashi, the eclipses and `sadeSati`. `sections`: exactly 5 — साल कैसा रहेगा,
  करियर और काम, धन और निवेश, परिवार और सेहत, उपाय — 20–32 words each. The `bye` names tomorrow's rashi.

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
- **Already written?** If `out/DATE/content/<type>.json` is already in the repo (written ahead of time), keep it as it is.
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
python3 make.py DATE              # renders every video (about 6–8 minutes per minute of video) and writes out/DATE/posts.json
```
Before rendering, call Metricool `getScheduledPosts` for today: a video whose YouTube title is already scheduled was made ahead of time, so leave it out of the render (and of posting). Render the morning videos first (`python3 make.py DATE panchang rashifal choghadiya`), then the rest. If a video
fails, fix it and render just that type again.

## 4. Host the files
```
sh publish_media.sh DATE          # pushes out/DATE/*.mp4 to the `media` branch (last 7 days kept) and prints the URLs
git add out/DATE && git commit -m "Videos DATE" && git push origin main
```
File URL: `https://raw.githubusercontent.com/babajyotish55-blip/babajyotish-videos/media/DATE/<type>.mp4`

## 5. Schedule with Metricool (YouTube, plus Facebook and Instagram when connected)
First call `getBrandSettings`. Under `networksData`:
- `youtubeData`: post to YouTube.
- `facebookData` (a Facebook Page) and/or `instagramData` (an Instagram professional account): also post there.

Make **one `createScheduledPost` per entry in `out/DATE/posts.json`**, with every connected network in `providers`:
- **Common settings:**
  - blogId `8575300`, timezone `Asia/Calcutta`, `autoPublish: true`
  - date: the entry's `time` today; if that time has already passed, use 10 minutes from now
  - `text` = the entry's `description`, `media` = [the file URL]
- **YouTube:** `youtubeData`: `{title, type: "short", privacy: "public", madeForKids: false, isAiGeneratedContent: false,
  category: "PEOPLE_BLOGS", tags}`.
- **Facebook:** `facebookData`: `{type: "REEL"}` if the entry's `seconds` ≤ 90; otherwise
  `{type: "POST", title: <the title without #shorts>}`, because Facebook Reels must be 90 seconds or shorter.
- **Instagram:** `instagramData`: `{type: "REEL", showReelOnFeed: true, isAiGenerated: false}`. Instagram links are not
  clickable, so the description already says to look for the link in the bio.
- **AI labels:** the videos are graphics and text, not realistic people or events, so the AI / "altered or synthetic
  content" labels do not apply.
- **Duplicates:** first call `getScheduledPosts` for today (extendedRange true). If a post with the same YouTube title
  already exists, skip it — and don't render that video at all (it was made and scheduled ahead of time).
- **If a network rejects the post** (e.g. Instagram is not a professional account), schedule it again without that
  network and say so in the report.

The website picks up new YouTube videos and sorts them into playlists by itself.

## 6. Today's article (one a day, published on the website at 09:00 IST)
`plan.json` → `blog.basedOn` names the subject: the day's most important video (festival, gochar, eclipse or vrat
first, then the evening series topic, the weekly rashifal on Sundays, or the Panchang).

Write `out/DATE/content/blog.json`, using `examples/blog.json` as the model:
- **Length and style:** 600–1000 words of helpful Hindi in Markdown. Use `##` headings, lists and **bold**. No HTML
  and no images in the body. Make it richer than the video: background, meaning, step-by-step guidance and simple
  remedies, with the same facts from data.json and plan.json.
- **slug:** lowercase English words joined by `-`, unique, with the year (e.g. `ravi-pradosh-vrat-2026-12-06`).
- **title, kicker, excerpt, meta_description, share_tagline, category, tags:**
  - title: up to 160 characters
  - excerpt: up to 320 characters
  - meta_description: up to 170 characters
  - category: one English word such as Festivals, Transits, Panchang, Learn, Remedies, Mantra, Numerology or Horoscope
- **Contact:** the last line of every article is
  `📞 कुंडली बनवाने, गुण मिलान और ज्योतिषी से सलाह के लिए संपर्क करें: **9729222224** या [babajyotish.com](/)`.
- **Links:** end with a short "अपनी कुंडली में देखें" section linking to the site, e.g. `[मुफ़्त जन्म कुंडली](/kundli)`,
  `[पंचांग](/panchang)` or `[राशिफल](/horoscope)`.
- **Same rules as the videos:** no invented facts, gentle tone, no guarantees.
```
python3 blog.py DATE        # draws the cover (same painted style as the video), writes inbox/ and inbox/index.json
git add inbox && git commit -m "Article DATE" && git push origin main
```
Look at the cover (Read the JPG in inbox/covers/). The website imports the article at 09:00 IST, publishes it, and
sends a phone notification. It also notifies people about every new video by itself.

**Share the article on Facebook and Instagram** (only the networks connected in Metricool; skip if none): one
`createScheduledPost` at **09:15** today with providers facebook and/or instagram:
- `media`: [the cover's URL,
  `https://raw.githubusercontent.com/babajyotish55-blip/babajyotish-videos/main/inbox/covers/<the cover file name>`]
- `text`: the title, a blank line, the excerpt, a blank line, `पूरा लेख पढ़ें: https://www.babajyotish.com/blog/<slug>`, then
  the line `📞 कुंडली बनवाने, गुण मिलान और ज्योतिषी से सलाह के लिए संपर्क करें: 9729222224`, then 3–5 Hindi hashtags. For Instagram add the line `🔗 लिंक बायो में`.
- `facebookData`: `{type: "POST"}`; `instagramData`: `{type: "POST", isAiGenerated: false}`.

## 7. Report
Send a short message listing each video with its title and time, the article's title, and anything that went wrong. If a video fails to
render, post the others and say which one failed and why.
