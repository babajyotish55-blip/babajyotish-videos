# Baba ज्योतिष: daily videos runbook

The scheduled task follows this every morning at about 04:07 IST. Everything on screen and in the voice-over is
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

Every video shows the contact line "📞 कुंडली · गुण मिलान: 9729222224" throughout, and ends with a contact card showing
the number. The number is **not read aloud** (owner's wish, 7 Dec 2026): the voice says "…स्क्रीन पर दिए गए नंबर पर
संपर्क करें।" (engine/builders.py and engine/host.py CONTACT_V). Never write the phone number into spoken text. Every post's text includes it too (make.py).

## Reach rules (10 Dec 2026 — the owner gave full authority to do whatever brings more views, subscribers, likes and comments)
Analytics of 6–10 Dec: on Instagram 50–66 % of viewers swiped away in the first 2 seconds and the average watch was only
7–11 s (videos were 55–170 s). Videos about the day's occasion (भौमवती अमावस्या, शिवरात्रि) got about 10× the views of
plain daily ones. So, from now on (all automatic in the engine except what you write):
- **Hook in the first second.** Baba ji videos no longer open with a 2.6 s dark entrance: the flash is at 0.1 s, the voice
  starts at 0.3 s and **`hook_text`** is shown in huge letters while the first sentence is spoken. Chanda Mama spins for
  1.2 s (was 3 s) while he already speaks, and the title card is on screen from the first frame.
- **Every Baba ji content file needs `hook_text`** (≤ 40 characters, 4–8 words): a concrete promise, number, time or
  warning — "आज 1:31 से 2:49 तक नया काम न करें!", "शनि की साढ़ेसाती? यह मंत्र जपें". Never a greeting, never just the
  video's name. The spoken `hook` must start with the same promise (no "नमस्कार", no "आज का पंचांग" opening).
- **If there is an occasion today** (vrat, festival, amavasya, purnima, ekadashi, gochar, eclipse — data.json
  festivals_en or plan.json), put it first in `hook_text`, the hook and `yt_title`.
- **Every content file has `ask`**: one easy question for the comments ("आपकी राशि क्या है? कमेंट में लिखें।"). It is
  spoken and shown on the end screen, opens the first comment and goes into the description. Defaults are in
  engine/builders.py `ASK`.
- **Shorter.** Subscribe is asked once in the middle (not right after the hook), the end screen is short, the panchang
  has 4 screens instead of 5. Aim for 40–60 s per Baba ji video: keep paragraphs near the low end of the lengths below.
- **The daily rashifal is three videos** of four rashis each (`rashifal-1` मेष–कर्क 06:30, `rashifal-2` सिंह–वृश्चिक
  07:30, `rashifal-3` धनु–मीन 08:30), each titled with its four rashi names (what people search for). Same
  rashifal.json; optional `hooks` [3] (one opening line per part, see examples/rashifal.json). `python3 make.py DATE
  rashifal` renders all three; `BJ_RASHIFAL_FULL=1` makes the old single video.
- **Clean metadata.** No keyword list in descriptions and only tags that fit the video (engine/tags.py); the phone
  number is no longer a tag. Descriptions end with 3 hashtags.
- **No phone bar during Baba ji videos** (it made them look like adverts); the number stays on the end screen, in the
  description, the first comment and the captions. The website pill stays.
- **Evening series at 19:00** (was 18:00).
- **Instagram captions** (step 5): first line = the hook as a question or promise, then "💬 <ask>", then
  "📌 सेव करें और अपनों को भेजें", "🔔 फ़ॉलो करें", the phone line, 4–6 hashtags. No "लिंक बायो में" line on reels.
- **Answer every comment** (step 8): list new comments with Zernio `comments_list_inbox_comments` (YouTube and
  Instagram) and reply to each real comment with `comments_reply_to_inbox_post`: one or two warm Hindi lines that answer
  what was asked (e.g. a rashi → one line for that rashi from today's rashifal), thank them, and for personal questions
  invite them to call the number on screen. No predictions about a person's health, death, money or marriage dates, no
  guarantees, never argue; skip spam. Replies from the channel make YouTube and Instagram show the video to more people.
- **Phone-safe layout (owner, 10 Dec 2026):** on phones the Shorts/Reels title, channel name and buttons cover the
  bottom ~30 % and the right ~13 % of the screen. All text and captions now sit above y≈1340 (Baba ji: the website pill is right under the Baba ज्योतिष logo at the top, owner's choice; Chanda Mama: under the card) and
  left of x≈930 (engine/babavideo.py CSS, engine/host/host.css, Chanda Mama camera in host.html). Keep new layouts
  inside that area.
- **Freedom to experiment (owner, 10 Dec 2026):** you may choose the look per video when it suits the topic or what is
  trending: in a Baba ji content file set `theme` (dawn, brass, diya, temple, cosmos, geometry, parchment, garden — the
  background colours and music) and/or `music` (tanpura, santoor, bells, cosmic). Try new hooks, title styles and
  topics; keep what the numbers show is working and note it in notes.md. Keep the facts, the gentle tone and the voice.
- **problem series (21:00):** content = `hook_text`, `hook` (starts with the viewer's pain in their words), `ask`,
  `sub`, `reasons` [3, kundli reasons, each one sentence], `reasons_voice` (spoken with पहला/दूसरा/तीसरा), `remedies`
  [3–4 simple, safe ones; a gemstone only "कुंडली दिखाकर"], `note` (practical, everyday advice), yt_*, tags. See
  examples/problem.json. For children, health or family topics be extra gentle: practical tips first, no fear.
- **Learn from the numbers** (step 8): look at the last 3 days with Zernio `analytics_get_analytics` (reelsSkipRate,
  igReelsAvgWatchTime, views). Write 3–5 lines in `out/DATE/notes.md`: which hooks/types did best and worst, and use that
  in today's hooks and titles.

## Owner's standing preferences (7 Dec 2026)
- **Two looks only.** Chanda Mama hosts rashifal, weekly, monthly and yearly — no changes to those videos.
  **Baba ji presents every other type** (panchang, choghadiya, learn, nakshatra, numerology, mantra, remedy, faq, vrat,
  festival, gochar, eclipse).
- **Voice:** the Google voice chosen by the owner (voice.py, `hi-IN-Chirp3-HD-Orus`), made by the GitHub `voice` workflow
  with the `GOOGLE_TTS_KEY` secret. The offline voice is only a fallback.
- **Light background music** under every video, quieter while the voice speaks.
- **Baba ji videos** (engine/babavideo.py, character in engine/baba/): Baba ji appears as an **avatar** — on a floating
  pink lotus, golden aura, a halo/chakra that **rotates** behind his head — and his first appearance is a **chamatkaar**:
  darkness, a pillar of light from the sky, a bright flash with a chime and a burst of sparkles. Every **change of screen
  has a white-gold flash** with sparkles and a soft swish. Backgrounds: **planets (navagraha) revolving around the Sun**
  over teal / purple / orange / red (keep this colour combination; no spinning rays), with painted **temples and trees**
  along the bottom; the first and last screens are a dusk sky over the temples. **Rahu's picture** appears wherever Rahu /
  Rahu kaal is mentioned. Captions show the spoken word highlighted; text cards light up word by word. Baba ji's mouth
  moves with the voice, he blinks and changes pose (teaching, pointing, namaste, holding the kundli, blessing).
- **Subscribe, contact and "watch next" (owner's wish, 10 Dec 2026)** — automatic in make.py (engine/builders.py
  `add_cta`, engine/related.py), nothing to write by hand:
  - Baba ji videos: right after the hook Baba ji says "बाबा ज्योतिष चैनल को अभी सब्सक्राइब करें और घंटी दबाएँ…"; a red
    "▶ सब्सक्राइब" badge sits top right all through the video and jumps out whenever "सब्सक्राइब" is spoken; the end screen
    has the big subscribe button, a "▶ चैनल पर यह भी देखें" card naming an earlier video (spoken too), and the contact card.
  - Chanda Mama videos: he asks new viewers to subscribe after the intro, and on the last card asks to subscribe and to
    watch the earlier video (the subscribe button appears while he asks). Their look is otherwise unchanged.
  - Every YouTube description gets a subscribe line, the contact line and "▶ यह भी देखें:" with links to 1–2 earlier
    videos; every YouTube post gets a **first comment** (posts.json `first_comment`) with the same; every Instagram
    caption gets the line in posts.json `ig_line`.
  - The earlier videos come from **videos.json** (see step 5b: keep it up to date).
- **Tags (owner's list, 10 Dec 2026):** make.py adds the owner's must-have tags in Hindi and English (engine/tags.py:
  babajyotish.com, 9729222224, ज्योतिष/astrology, ज्योतिषी/astrologer, कुंडली मिलान, गुण मिलान, ग्रह चाल, अंक ज्योतिष,
  लाल किताब, वैदिक ज्योतिष, हस्तरेखा, जीवनसाथी, राहु…चंद्र, मांगलिक, पितृ दोष, अष्टकवर्ग, ग्रह मैत्री, शादी/नौकरी/मकान…, भविष्य, भविष्यवाणी/prediction, प्रेम जीवन/love life, भाग्य, भाग्यांक)
  after the video's own tags, planets and topics the video talks about first, within YouTube's 500-character limit; the
  whole list goes at the end of every description. Keep writing 5–9 video-specific `tags` in each content file (Hindi and
  English). Every YouTube post sends posts.json `tags` as platformSpecificData.tags and as tags. Instagram captions end
  with 5–8 hashtags: 3–4 about the video plus #ज्योतिष #astrology #kundalimilan #babajyotish.
- **Watermark (owner's wish, 10 Dec 2026):** every video shows "🌐 www.babajyotish.com" all the way through, as a gold
  pill with a moving shine and a soft pulsing glow, under the phone bar (Baba ji: bottom of the screen; Chanda Mama: under
  the card). Automatic in engine/babavideo.py and engine/host/host.html + host.css.
- Content files and their rules (section 2) are the same for both looks; engine/builders.py turns them into scenes.

Baba ji videos render at about 3–4 minutes per minute of video (plus a few minutes for the Google voice to arrive).
`BJ_OLD_LOOK=1 python3 make.py …` brings back the old 3D look for the non-Chanda types, only if the new one fails.

| type | when | look |
|---|---|---|
| panchang | daily 06:00 | Baba ji |
| rashifal | daily, 3 parts: 06:30, 07:30, 08:30 | **Chanda Mama hosts** (see below) |
| choghadiya | daily 07:00 | Baba ji |
| weekly | Sunday 07:30 | **Chanda Mama hosts** |
| monthly | the 1st of every month 07:45 | **Chanda Mama hosts** |
| yearly | 20–31 December 16:00, one rashi a day (मेष on the 20th … मीन on the 31st), for the coming year | **Chanda Mama hosts** |
| learn / nakshatra / numerology / mantra / remedy / faq | Mon–Sat 19:00 | Baba ji |
| promo (Baba ji: "आज ही हमारी वेबसाइट पर विज़िट करें और बाबा ज्योतिष से संपर्क करें", one of 7 services by weekday from topics.json `promo`; no content file to write) | daily 17:00 | Baba ji |
| problem ("क्या आपकी…?" everyday problem + kundli reasons + simple remedies, topics.json `problem` in order of demand) | daily 21:00 | Baba ji |
| vrat | 19:30, the evening before a vrat or festival | Baba ji |
| festival | 12:00, 3 days before a major festival | Baba ji |
| gochar | 12:00, when a planet changes sign or turns retrograde/direct (today 12:00 to tomorrow 12:00) | Baba ji |
| eclipse | 12:30, 3 days before | Baba ji |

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
- **Hooks:** each video starts with a `hook` line that tells the viewer in one breath why to watch, plus `hook_text`
  (the same promise in ≤ 40 characters, shown huge) and `ask` (the comment question). See "Reach rules" above.
- **Rashifal and gochar:** follow `rashis[i].moonHouse` and `tone` (rashifal) or `data.houses` (gochar) for each rashi.
- **No repetition:** don't repeat yesterday's wording. Check `out/<yesterday>/content/`.
- **YouTube text:** `yt_title` must be under 100 characters (best under 70), start with what people search for or the
  day's occasion, include the date where it applies and end with `#shorts`.
  `yt_desc` is 1–3 sentences. `tags` has 5–9 video-specific entries in Hindi and English (the owner's must-have
  tags are added by make.py). The category line, share line and website link are added
  automatically.

Then run `python3 make.py DATE --check`; it must say `missing: none`.

## 3. Check the look, then render
```
python3 make.py DATE --frames     # writes out/DATE/<type>/prev_*.jpg
```
Look at a few previews (Read the JPGs). The text must fit inside its card and nothing may overlap. If something is
too long, shorten it in the content file and run `--frames` again.
```
python3 make.py DATE              # renders every video (then: python3 thumbs.py DATE for the covers) (Baba ji about 3–4, Chanda Mama about 10 minutes per minute of video) and writes out/DATE/posts.json
```
Before rendering, list today's Zernio posts (step 5): a video already scheduled there (same externalId or YouTube title) was made ahead of time, so leave it out of the render (and of posting). Render the morning videos first (`python3 make.py DATE panchang rashifal choghadiya`), then the rest. If a video
fails, fix it and render just that type again.

## 4. Host the files
```
sh publish_media.sh DATE          # pushes out/DATE/*.mp4 to the `media` branch (last 7 days kept) and prints the URLs
git add out/DATE && git commit -m "Videos DATE" && git push origin main
```
File URL: `https://raw.githubusercontent.com/babajyotish55-blip/babajyotish-videos/media/DATE/<type>.mp4`

## 5. Schedule with Zernio (YouTube and Instagram) — owner's choice, 8 Dec 2026
**Metricool is no longer used** (its plan allows only 20 posts a month). **Facebook is left out for now.**
Use the Zernio connector (tools `mcp__Zernio__*`; load with ToolSearch "+Zernio"):
- YouTube account `babajyotish.official` = accountId `6b17061dd4ee0bbfcbcfdfdb`
- Instagram account `babajyotish552026` = accountId `6b1706418d50a374ae0f8479`
(re-check with `accounts_list` if a call says the account is unknown.)

**Covers (owner's wish: the cover must show clearly what the video is about):** after rendering run
`python3 thumbs.py DATE` → `out/DATE/<type>_cover.jpg` (the clearest title frame + a big headline band). `publish_media.sh`
uploads them too: cover URL `https://raw.githubusercontent.com/babajyotish55-blip/babajyotish-videos/media/DATE/<type>_cover.jpg`.
Look at the covers (Read the JPGs) before scheduling.

**Duplicates:** first `call_tool` `posts_list_posts` (or `posts_list`) for today; if a post with the same `externalId`
(`DATE-<type>`) or the same YouTube title exists, skip that video — and don't render it at all.

Make **one post per entry in `out/DATE/posts.json`** with `call_tool` name `posts_create_post` and arguments:
```
content: the entry's description (+ "\n\n#shorts" for YouTube Shorts is already in the title)
media_items: [{type: "video", url: <file URL>, thumbnail: <cover URL>, instagramThumbnail: <cover URL>}]
platforms: [
  {platform: "youtube", accountId: "6b17061dd4ee0bbfcbcfdfdb",
   platformSpecificData: {title: <entry title, ≤100 chars>, visibility: "public", categoryId: "22", madeForKids: false,
                          firstComment: <the entry's first_comment>, tags: <the entry's tags>}},
  {platform: "instagram", accountId: "6b1706418d50a374ae0f8479", customContent: <Instagram caption: the hook line,
   "💬 " + the entry's ask, "📌 सेव करें और अपनों को भेजें", "🔔 फ़ॉलो करें", the phone line, the entry's ig_line (if any),
   4–6 hashtags>,
   platformSpecificData: {shareToFeed: true}}]
scheduled_for: "DATE" + "T" + entry time + ":00+05:30"  (if the time has passed: 10 minutes from now)
timezone: "Asia/Kolkata", tags: the entry's tags, external_id: "DATE-<type>"
```
- Instagram Reels must be 3 minutes or shorter (ours are); a longer video goes to YouTube only.
- Long videos (16:9, longer than 3 minutes) go to YouTube only, with a 1280x720 thumbnail (`thumbs.py image … wide`)
  and categoryId "27" (Education); a vertical ≤90 s cut goes to Instagram as a Reel.
- The AI label does not apply (graphics and text, not realistic people or events).
- If a platform rejects the post, schedule it again without that platform and say so in the report.
- Check a while later with `posts_get` that the status became `published`.

### 5b. Keep videos.json up to date (the list of earlier videos the new ones point to)
At the **start** of every run (before rendering), and again after checking that the morning posts are published:
for every evergreen video of the last days (learn, nakshatra, numerology, mantra, remedy, faq, vrat, festival, gochar,
eclipse, long videos and devotional uploads — not panchang/rashifal/choghadiya/weekly/monthly/yearly) that is published
on YouTube but not yet in `videos.json`, call `call_tool` `posts_get_post` and add
`{date, type, label, youtube: platformPostUrl, instagram: platformPostUrl, keywords}` — `label` is a short Hindi name
that reads well aloud after "हमारे चैनल पर … वाला वीडियो" (e.g. "मूलांक 4", "श्रवण नक्षत्र", "राहु: छाया ग्रह का पूरा रहस्य"),
`keywords` 2–4 Hindi words from its subject. Yesterday's 18:00 video is published only after yesterday's run ended,
so it is added the next morning. Commit videos.json with the day's other files.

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

**Do not share the article as a picture post on Instagram any more** (those posts got 1 view each; 10 Dec 2026).
The old instructions, kept for reference only: one `posts_create_post` at **09:15**
today, platform instagram only, with the cover image as the media item:
- `media_items`: [{type: "image", url: the cover's URL,
  `https://raw.githubusercontent.com/babajyotish55-blip/babajyotish-videos/main/inbox/covers/<the cover file name>`}]
- `content`: the title, a blank line, the excerpt, a blank line, `पूरा लेख पढ़ें: https://www.babajyotish.com/blog/<slug>`, then
  the line `📞 कुंडली बनवाने, गुण मिलान और ज्योतिषी से सलाह के लिए संपर्क करें: 9729222224`, then 3–5 Hindi hashtags. For Instagram add the line `🔗 लिंक बायो में`.
- `platforms`: [{platform: "instagram", accountId: "6b1706418d50a374ae0f8479"}], `scheduled_for`: DATE + "T09:15:00+05:30".

## 7. Report
Send a short message listing each video with its title and time, the article's title, and anything that went wrong. If a video fails to
render, post the others and say which one failed and why.
