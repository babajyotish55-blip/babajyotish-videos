"""Point viewers to videos already on the channel (owner's wish, 10 Dec 2026).

pick(type, date, text) → up to 2 entries from videos.json:
  1st (spoken in the video and shown on the end screen): the previous episode of the same series, otherwise the
      newest evergreen video (learn / nakshatra / numerology / mantra / remedy / faq / festival / vrat / gochar / long);
  2nd (description and first comment only): a video whose keywords appear in this video's text, otherwise one of the
      long / devotional videos, taking a different one each day.
Daily videos (panchang, rashifal, choghadiya, weekly, monthly, yearly) are never suggested: they go out of date."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DAILY = {'panchang', 'rashifal', 'choghadiya', 'weekly', 'monthly', 'yearly'}


def load():
    p = os.path.join(ROOT, 'videos.json')
    if not os.path.exists(p): return []
    return [v for v in json.load(open(p, encoding='utf-8')).get('videos', []) if v.get('youtube') and v.get('type') not in DAILY]


def pick(typ, date, text=''):
    vs = [v for v in load() if v['date'] < date]
    if not vs: return []
    vs.sort(key=lambda v: v['date'])
    same = [v for v in vs if v['type'] == typ]
    first = same[-1] if same else ([v for v in vs if v['type'] not in ('devotional',)] or vs)[-1]
    rest = [v for v in vs if v is not first]
    hit = [v for v in rest if any(k in text for k in v.get('keywords', []))]
    day = int(date.replace('-', ''))
    if hit: second = hit[day % len(hit)]
    else:
        pool = [v for v in rest if v['type'] in ('long', 'devotional')] or rest
        second = pool[day % len(pool)] if pool else None
    return [first] + ([second] if second else [])
