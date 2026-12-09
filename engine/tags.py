"""YouTube tags and search words for every video (owner's list, 10 Dec 2026), in Hindi and English.

yt_tags(own, text, date): the video's own tags (content file) first, then the owner's core tags, then the planets and
topics this video talks about, then the rest of the owner's list (a different part each day), within YouTube's
500-character limit for tags.  search_block(): the whole list, for the end of the description."""
# (english, hindi) — the owner's list
CORE = [('babajyotish.com', 'बाबा ज्योतिष'), ('9729222224', None), ('astrology', 'ज्योतिष शास्त्र'), ('astrologer', 'ज्योतिषी'),
        ('jyotish', 'ज्योतिष'), ('jyotishi', None), ('kundali milan', 'कुंडली मिलान'), ('gun milan', 'गुण मिलान')]
TOPIC = [('grah chaal', 'ग्रह चाल', ['चाल', 'गोचर']), ('planet movements', 'ग्रहों की चाल', ['गोचर', 'वक्री']),
         ('jyotish vigyan', 'ज्योतिष विज्ञान', []), ('numerology', 'अंक ज्योतिष', ['मूलांक', 'अंक']),
         ('lal kitab', 'लाल किताब', ['उपाय']), ('vedic astrology', 'वैदिक ज्योतिष', []), ('palmistry', 'हस्तरेखा', ['हस्तरेखा']),
         ('hath ki rekhaye', 'हाथ की रेखाएं', ['रेखा']), ('jeewan sathi', 'जीवनसाथी', ['जीवनसाथी', 'साथी', 'विवाह']),
         ('shaadi ka gun milan', 'शादी का गुण मिलान', ['विवाह', 'शादी']),
         ('rahu', 'राहु', ['राहु']), ('ketu', 'केतु', ['केतु']), ('shani', 'शनि', ['शनि']), ('mangal', 'मंगल', ['मंगल']),
         ('surya', 'सूर्य', ['सूर्य']), ('shukar', 'शुक्र', ['शुक्र']), ('budh', 'बुध', ['बुध']), ('chandar', 'चंद्र', ['चंद्र', 'चंदा']),
         ('grah', 'ग्रह', ['ग्रह']), ('manglik', 'मांगलिक', ['मांगलिक', 'मंगल दोष']), ('pitr dosh', 'पितृ दोष', ['पितृ', 'पितरों']),
         ('ashtakvarg', 'अष्टकवर्ग', ['अष्टकवर्ग']), ('grah maitri', 'ग्रह मैत्री', ['मैत्री', 'मित्र ग्रह']),
         ('shadi nahi ho rahi', 'शादी नहीं हो रही', ['विवाह', 'शादी']), ('naukri nahi lag rahi', 'नौकरी नहीं लग रही', ['नौकरी', 'करियर']),
         ('makan nahi ban raha', 'मकान नहीं बन रहा', ['मकान', 'घर']),
         ('bhavishya', 'भविष्य', ['भविष्य', 'राशिफल', 'आने वाले']), ('prediction', 'भविष्यवाणी', ['राशिफल', 'भविष्य', 'गोचर']),
         ('love life', 'प्रेम जीवन', ['प्रेम', 'रिश्त', 'साथी']), ('bhagya', 'भाग्य', ['भाग्य', 'किस्मत']),
         ('bhagyank', 'भाग्यांक', ['भाग्यांक', 'मूलांक', 'अंक'])]
LIMIT = 470


def _cost(tags): return sum(len(t) + (2 if ' ' in t else 0) for t in tags) + max(0, len(tags) - 1)


def yt_tags(own, text='', date=''):
    out, seen = [], set()
    def add(t):
        if not t or t.lower() in seen: return
        if _cost(out + [t]) > LIMIT: return
        out.append(t); seen.add(t.lower())
    for t in own: add(t)
    for en, hi in CORE: add(en); add(hi)
    hit = [x for x in TOPIC if any(k in text for k in x[2])]
    for en, hi, _ in hit: add(hi); add(en)
    rest = [x for x in TOPIC if x not in hit]
    k = int((date or '0').replace('-', '')) % max(1, len(rest))
    for en, hi, _ in rest[k:] + rest[:k]: add(hi); add(en)
    return out


def search_block():
    words = [w for en, hi in CORE for w in (en, hi) if w] + [w for en, hi, _ in TOPIC for w in (hi, en)]
    return '🔎 ' + ', '.join(dict.fromkeys(words))
