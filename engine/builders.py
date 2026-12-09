"""Scene lists for every video type. Each builder gets (job, D, C) where job comes from plan.json, D is the
Panchang data (data.json) and C is the text Claude wrote for this video (content/<type>.json).
Returns a spec for engine.video.build plus the YouTube post details."""
RASHI = ['मेष', 'वृषभ', 'मिथुन', 'कर्क', 'सिंह', 'कन्या', 'तुला', 'वृश्चिक', 'धनु', 'मकर', 'कुंभ', 'मीन']
PLANET_ART = {'Sun': 'Sun', 'Moon': 'Moon', 'Mars': 'Mars', 'Mercury': 'Mercury', 'Jupiter': 'Jupiter', 'Venus': 'Venus', 'Saturn': 'Saturn', 'Rahu': 'Rahu', 'Ketu': 'Ketu'}
NEB = {  # nebula colours, so cosmos videos differ from each other
    'rashifal': [[90, 40, 160], [30, 90, 170], [190, 60, 130]], 'weekly': [[30, 70, 160], [20, 140, 150], [120, 60, 170]],
    'Saturn': [[30, 60, 150], [120, 40, 140], [40, 120, 160]], 'Jupiter': [[150, 80, 40], [120, 40, 120], [40, 70, 150]],
    'Mars': [[170, 40, 40], [90, 30, 120], [200, 90, 40]], 'Venus': [[180, 90, 150], [60, 60, 170], [200, 140, 80]],
    'Mercury': [[40, 120, 140], [70, 50, 150], [30, 140, 110]], 'Sun': [[200, 90, 30], [150, 40, 60], [210, 140, 40]],
    'Rahu': [[60, 30, 110], [20, 60, 100], [110, 30, 90]], 'Moon': [[60, 70, 150], [40, 40, 120], [110, 110, 170]],
}
CATEGORY = {'panchang': 'दैनिक पंचांग', 'rashifal': 'दैनिक राशिफल', 'choghadiya': 'आज का चौघड़िया', 'weekly': 'साप्ताहिक राशिफल', 'vrat': 'व्रत और त्योहार', 'festival': 'व्रत और त्योहार',
            'gochar': 'ग्रह गोचर और ग्रहण', 'eclipse': 'ग्रह गोचर और ग्रहण', 'learn': 'ज्योतिष सीखें', 'nakshatra': '27 नक्षत्र', 'numerology': 'अंक ज्योतिष', 'mantra': 'मंत्र', 'remedy': 'ज्योतिष उपाय', 'faq': 'ज्योतिष सवाल-जवाब'}
CONTACT_V = 'कुंडली बनवाने, गुण मिलान और ज्योतिषी से सलाह के लिए, बाबा ज्योतिष डॉट कॉम पर जाएँ, या स्क्रीन पर दिए गए नंबर पर संपर्क करें।'
OUTRO_V = 'वीडियो अच्छा लगा हो तो इसे व्हाट्सऐप, फ़ेसबुक और इंस्टाग्राम पर अपने परिवार और दोस्तों के साथ शेयर करें, और चैनल को सब्सक्राइब करें।'


def outro(heading='वीडियो अच्छा लगा?', voice=OUTRO_V):
    return dict(layout='outro', heading=heading, voice=voice + ' ' + CONTACT_V, min=7)


# ---------- subscribe, contact and "watch next" (owner's wish, 10 Dec 2026) ----------
SUB_EARLY = 'बाबा ज्योतिष चैनल को अभी सब्सक्राइब करें और घंटी दबाएँ, ताकि रोज़ की जानकारी आपसे न छूटे।'
SUB_HOST = 'अगर आप पहली बार आए हैं, तो बाबा ज्योतिष चैनल को सब्सक्राइब कर लीजिए।'
SUB_END = 'अगर आपने अभी तक सब्सक्राइब नहीं किया है, तो अभी बाबा ज्योतिष चैनल को सब्सक्राइब करें और घंटी दबाएँ। वीडियो को परिवार और दोस्तों के साथ शेयर करें।'


def spoken_label(v): return v['label'].replace(':', '').replace(',', '').replace('|', ' ')


def watch_v(rel): return f"हमारे चैनल पर {spoken_label(rel[0])} वाला वीडियो भी ज़रूर देखें।" if rel else ''


def add_cta(spec, rel):
    """Ask to subscribe near the start and again at the end, point to an earlier video, and keep the contact card.
    Baba ji videos: one line after the hook, then the end screen (subscribe button, "यह भी देखें" card, contact card).
    Chanda Mama videos: one spoken line after the intro and new words on the last card (look as approved; the
    subscribe button on the last card now appears while he asks)."""
    S = spec['scenes']
    if spec.get('host'):
        S[0] = dict(S[0], segs=S[0]['segs'][:-1] + [dict(text=SUB_HOST, g=2)] + S[0]['segs'][-1:])
        o = S[-1]
        for g in o['segs']:
            if g.get('g') == 2: g['text'] = SUB_END + (' ' + watch_v(rel) if rel else '')
        return spec
    S[0] = dict(S[0], voice=(S[0].get('voice') or '').rstrip() + ' ' + SUB_EARLY)
    o = S[-1]
    if o.get('layout') == 'outro':
        S[-1] = dict(o, voice=SUB_END + (' ' + watch_v(rel) if rel else '') + ' ' + CONTACT_V,
                     watch=rel[0]['label'] if rel else None, min=9)
    return spec


def seq(arr): a = arr[0]; return (a['name'], f"{a['till']} तक")


def panchang(job, D, C):
    t0, n0, y0, k0 = D['tithi'][0], D['nakshatra'][0], D['yoga'][0], D['karana'][0]
    pk, tn = t0['name'].split(' ', 1); fest = C.get('festivals_hi') or []
    abh = D['abhijit']
    S = [
        dict(layout='title', kicker=f"{D['place']} के अनुसार", title='आज का<br>पंचांग', sub=f"{D['dateHi']} · {D['vara']}", chip=D['paksha'],
             voice=C.get('hook') or f"नमस्कार! आज {D['vara']}, {D['dateHi']} है। जानिए आज का पंचांग, शुभ मुहूर्त और राहु काल।"),
        dict(layout='rows', heading='पंचांग के पाँच अंग', rows=[('तिथि', *seq(D['tithi'])), ('नक्षत्र', *seq(D['nakshatra'])), ('योग', *seq(D['yoga'])), ('करण', *seq(D['karana'])), ('वार', D['vara'], '')],
             voice=f"आज {pk} पक्ष की {tn} तिथि है, जो {t0['till']} तक रहेगी। नक्षत्र {n0['name']}, योग {y0['name']}, और करण {k0['name']} है।"),
        dict(layout='rows', heading='सूर्य · चंद्र · मास', rows=[('सूर्योदय', D['sunrise'], ''), ('सूर्यास्त', D['sunset'], ''), ('चंद्र राशि', D['moonSign'], ''), ('मास', D['month'].split(' / ')[0], D['month'].split(' / ')[1] if ' / ' in D['month'] else ''), ('संवत', D['samvat'], f"{D['shaka']} · {D['ritu']} ऋतु")],
             voice=f"सूर्योदय {D['sunrise']} पर, और सूर्यास्त {D['sunset']} पर होगा। चंद्रमा {D['moonSign']} राशि में हैं।"),
        dict(layout='rows', heading='शुभ और अशुभ समय', rows=[('अभिजित मुहूर्त', abh, '', 'good'), ('ब्रह्म मुहूर्त', D['brahma'], '', 'good'), ('राहु काल', D['rahukaal'], '', 'bad'), ('यमगंड', D['yamaganda'], '', 'bad'), ('गुलिक काल', D['gulika'], '', 'bad')],
             voice=(f"अभिजित मुहूर्त {abh} है। " if ':' in abh else 'आज बुधवार है, इसलिए अभिजित मुहूर्त वर्जित है। ') + f"राहु काल {D['rahukaal']} रहेगा, इस समय नया शुभ काम शुरू न करें।"),
        dict(layout='text', heading='आज का पर्व / व्रत' if fest else 'आज का संदेश', text=(' · '.join(fest) + '\n\n' if fest else '') + C['tip'],
             voice=(f"आज {', '.join(fest)} है। " if fest else '') + C.get('tip_voice', C['tip'])),
        outro(),
    ]
    return dict(name='panchang', theme='dawn', tag='दैनिक पंचांग', art={'seed': hash(D['date']) % 99991}, scenes=S)


def rashifal(job, D, C):
    TL = {'शुभ': 'आज का दिन: शुभ', 'मिश्रित': 'आज का दिन: मिश्रित', 'सावधानी': 'आज का दिन: सावधानी'}
    S = [dict(layout='title', kicker='चंद्र गोचर पर आधारित', title='आज का<br>राशिफल', sub=f"{D['dateHi']} · {D['vara']}", chip=f"चंद्रमा {D['moonSign']} राशि में",
              voice=C.get('intro') or f"आज {D['vara']}, {D['dateHi']} का राशिफल। चंद्रमा आज {D['moonSign']} राशि में हैं। जानिए सभी बारह राशियों का हाल।")]
    for i, rs in enumerate(D['rashis']):
        L = C['lines'][i]
        S.append(dict(layout='rashi', idx=i, name=rs['name'], tone=rs['tone'], toneLabel=TL[rs['tone']], text=L['text'], meta=[f"शुभ रंग: {L['color']}", f"शुभ अंक: {L['number']}"],
                      voice=f"{rs['name']} राशि। {L['text']} शुभ रंग {L['color']}, शुभ अंक {L['number']}।", min=4))
    S.append(outro('अपनी कुंडली से जानें सटीक फल', 'यह सामान्य चंद्र राशिफल है। वीडियो अच्छा लगा हो तो व्हाट्सऐप, फ़ेसबुक और इंस्टाग्राम पर शेयर करें।'))
    return dict(name='rashifal', theme='cosmos', tag='दैनिक राशिफल', art={'planet': 'Moon', 'hue': NEB['rashifal'], 'seed': 11 + hash(D['date']) % 9973}, scenes=S, speed=1.08)


def choghadiya(job, D, C):
    d = job['data']; good = [s for s in d['day'] if s['tone'] in ('best', 'good')]
    best = ', '.join(f"{s['name']} {s['from']} से {s['to']}" for s in good[:3])
    S = [
        dict(layout='title', kicker=f"{D['place']} के अनुसार", title='आज का<br>चौघड़िया', sub=f"{d['dateHi']} · {d['vara']}", chip=f"सूर्योदय {d['sunrise']}",
             voice=f"आज {d['vara']} का चौघड़िया। कोई भी ज़रूरी काम शुरू करने से पहले शुभ समय देख लें।"),
        dict(layout='slots', heading='दिन का चौघड़िया', slots=d['day'], note='हरा = शुभ · लाल = अशुभ',
             voice=f"दिन में शुभ समय हैं: {best}। रोग, काल और उद्वेग के समय नया काम शुरू न करें।"),
        dict(layout='slots', heading='रात का चौघड़िया', slots=d['night'],
             voice='रात के चौघड़िया में भी अमृत, शुभ और लाभ का समय अच्छा माना जाता है।' + (' ' + C['night_voice'] if C.get('night_voice') else '')),
        dict(layout='text', heading='आज की सलाह', text=C['tip'], voice=C.get('tip_voice', C['tip'])),
        outro(),
    ]
    return dict(name='choghadiya', theme='brass', tag='चौघड़िया', art={'seed': 5 + hash(D['date']) % 9973}, scenes=S)


def weekly(job, D, C):
    d = job['data']
    S = [dict(layout='title', kicker='साप्ताहिक राशिफल', title='इस सप्ताह<br>का राशिफल', sub=f"{d['from']} – {d['to']}", chip='सभी 12 राशियाँ', voice=C['intro'])]
    for k in range(0, 12, 2):
        items = [dict(idx=i, name=RASHI[i], text=C['lines'][i]) for i in (k, k + 1)]
        S.append(dict(layout='pairs', items=items, voice=' '.join(f"{RASHI[i]}। {C['lines'][i]}" for i in (k, k + 1)), min=6))
    S.append(outro())
    return dict(name='weekly', theme='cosmos', tag='साप्ताहिक राशिफल', art={'planet': 'Jupiter', 'hue': NEB['weekly'], 'seed': 3 + hash(D['date']) % 9973}, scenes=S, speed=1.05)


def vrat(job, D, C):
    d = job['data']; t0 = d['tithi'][0]
    S = [
        dict(layout='title', kicker='कल का व्रत-त्योहार', title=C['name_hi'], sub=f"{d['dateHi']} · {d['vara']}", chip=' · '.join(C.get('others_hi', [])) or None,
             voice=C.get('hook') or f"कल {d['vara']}, {d['dateHi']} को {C['name_hi']} है।" + (f" साथ ही {', '.join(C['others_hi'])} भी है।" if C.get('others_hi') else '')),
        dict(layout='text', heading='महत्व', text=C['about'], voice=C['about']),
        dict(layout='rows', heading='समय (नई दिल्ली)', rows=[('सूर्योदय', d['sunrise'], ''), ('सूर्यास्त', d['sunset'], ''), ('नक्षत्र', d['nakshatra'], ''), ('राहु काल', d['rahukaal'], '', 'bad'), ('अभिजित', d['abhijit'], '', 'good')],
             voice=C.get('timing_voice') or f"कल सूर्योदय {d['sunrise']} पर होगा। राहु काल {d['rahukaal']} रहेगा, इसलिए पूजा इस समय से पहले या बाद में करें।"),
        dict(layout='list', heading='पूजा विधि', items=C['vidhi'], voice='पूजा विधि। ' + ' '.join(C['vidhi'])),
    ]
    if C.get('dos'): S.append(dict(layout='list', heading='क्या करें, क्या न करें', items=C['dos'], voice=' '.join(C['dos'])))
    S.append(outro())
    return dict(name='vrat', theme='diya', tag='व्रत और त्योहार', art={'seed': 17 + hash(D['date']) % 9973}, scenes=S)


def festival(job, D, C):
    d = job['data']
    S = [
        dict(layout='title', kicker=f"{d['dateHi']} · {d['vara']}", title=C['name_hi'], sub=C.get('sub', 'तिथि, मुहूर्त और पूजा विधि'), chip='3 दिन बाद', voice=C['hook']),
        dict(layout='text', heading='कथा और महत्व', text=C['katha'], voice=C['katha']),
        dict(layout='text', heading='शुभ मुहूर्त', text=C['muhurat'], voice=C.get('muhurat_voice', C['muhurat'])),
        dict(layout='list', heading='पूजा सामग्री', items=C['samagri'], voice='पूजा सामग्री। ' + ', '.join(C['samagri']) + '।'),
        dict(layout='list', heading='पूजा विधि', items=C['vidhi'], voice='पूजा विधि। ' + ' '.join(C['vidhi'])),
        outro('त्योहार की शुभकामनाएँ!'),
    ]
    return dict(name='festival', theme='diya', tag='त्योहार विशेष', art={'seed': 23 + hash(D['date']) % 9973}, scenes=S)


def gochar(job, D, C):
    d = job['data']; pl = d['planet']
    S = [
        dict(layout='title', kicker=f"{d['planetHi']} {d['kindHi']}", title=C['headline'], sub=f"{d['at']['dateHi']}, {d['at']['time']}", chip=f"{d['from']} → {d['to']}" if d['kind'] == 'ingress' else d['to'], voice=C['hook']),
        dict(layout='text', heading='क्या बदलेगा?', text=C['general'], voice=C['general']),
    ]
    for k in range(0, 12, 3):
        items = [dict(idx=i, name=RASHI[i], text=C['lines'][i]) for i in (k, k + 1, k + 2)]
        S.append(dict(layout='pairs', items=items, voice=' '.join(f"{RASHI[i]}। {C['lines'][i]}" for i in (k, k + 1, k + 2)), min=6))
    S.append(dict(layout='text', heading='उपाय', text=C['remedy'], voice=C['remedy']))
    S.append(outro())
    return dict(name='gochar', theme='cosmos', tag='ग्रह गोचर', art={'planet': PLANET_ART.get(pl, 'Moon'), 'hue': NEB.get(pl, NEB['Moon']), 'seed': 31 + hash(D['date']) % 9973}, scenes=S, speed=1.06)


def eclipse(job, D, C):
    d = job['data']
    rows = [('तारीख', d['max']['dateHi'], d['max']['vara']), ('ग्रहण का मध्य', d['max']['time'], ''), ('प्रकार', d['typeHi'], ''), ('राशि · नक्षत्र', f"{d['sign']} · {d['nakshatra']}", '')]
    if d.get('sutakFrom'): rows.append(('सूतक शुरू', f"{d['sutakFrom']['time']}", d['sutakFrom']['dateHi'], 'bad'))
    S = [
        dict(layout='title', kicker='3 दिन बाद', title=f"{d['typeHi']}<br>{d['kindHi']}", sub=f"{d['max']['dateHi']} · {d['max']['vara']}", voice=C['hook']),
        dict(layout='rows', heading='समय (भारतीय समय)', rows=rows, voice=C.get('timing_voice') or f"ग्रहण का मध्य {d['max']['time']} पर होगा।"),
        dict(layout='text', heading='क्या जानना ज़रूरी है', text=C['about'], voice=C['about']),
        dict(layout='list', heading='क्या करें, क्या न करें', items=C['dos'], voice=' '.join(C['dos'])),
        outro(),
    ]
    return dict(name='eclipse', theme='cosmos', tag='ग्रहण', art={'eclipse': d['kind'], 'hue': NEB['Sun'] if d['kind'] == 'Solar' else NEB['Mars'], 'seed': 41}, scenes=S)


def learn(job, D, C):
    tp = job['data']['topic']
    S = [dict(layout='title', kicker='ज्योतिष सीखें', title=tp['title'], sub='60 सेकंड में समझें', voice=C['hook'])]
    for pt in C['points']:
        S.append(dict(layout='text', heading=pt['heading'], text=pt['text'], voice=pt['text']))
    S.append(dict(layout='text', heading='याद रखें', text=C['summary'], voice=C['summary']))
    S.append(outro('हर सोमवार नया पाठ'))
    return dict(name='learn', theme='parchment', tag='ज्योतिष सीखें', art={'seed': 51 + job['data']['index']}, scenes=S)


def nakshatra(job, D, C):
    n = job['data']['topic']
    S = [
        dict(layout='title', kicker=f"27 नक्षत्र · {job['data']['index'] + 1}/27", title=f"{n['name']}<br>नक्षत्र", sub=f"राशि: {n['rashi']}", voice=C['hook']),
        dict(layout='rows', heading='परिचय', rows=[('स्वामी ग्रह', n['lord'], ''), ('देवता', n['deity'], ''), ('प्रतीक', n['symbol'], ''), ('गण', n['gana'], ''), ('राशि', n['rashi'], '')],
             voice=f"{n['name']} नक्षत्र के स्वामी {n['lord']} हैं, देवता {n['deity']}, और प्रतीक {n['symbol']}।"),
        dict(layout='text', heading='स्वभाव', text=C['nature'], voice=C['nature']),
        dict(layout='text', heading='करियर और रुचि', text=C['career'], voice=C['career']),
        dict(layout='text', heading='शुभ सलाह', text=C['tip'], voice=C['tip']),
        outro('हर मंगलवार एक नया नक्षत्र'),
    ]
    return dict(name='nakshatra', theme='cosmos', tag='27 नक्षत्र', art={'planet': 'Moon', 'big': 380, 'px': 900, 'py': 1720, 'hue': NEB['Mercury'], 'seed': 61 + job['data']['index'], 'wheel': None}, scenes=S, music='santoor')


def numerology(job, D, C):
    n = job['data']['topic']
    S = [
        dict(layout='big', kicker='अंक ज्योतिष · मूलांक', big=str(n['number']), heading=f"स्वामी ग्रह: {n['planet']}", text=f"जन्म तारीख: {n['dates']}", voice=C['hook']),
        dict(layout='text', heading='स्वभाव', text=C['nature'], voice=C['nature']),
        dict(layout='text', heading='करियर और धन', text=C['career'], voice=C['career']),
        dict(layout='text', heading='शुभ', text=C['lucky'], voice=C['lucky']),
        dict(layout='text', heading='ध्यान रखें', text=C['caution'], voice=C['caution']),
        outro('हर बुधवार नया मूलांक'),
    ]
    return dict(name='numerology', theme='geometry', tag='अंक ज्योतिष', art={'digit': n['number'], 'seed': 71 + n['number']}, scenes=S)


def mantra(job, D, C):
    m = job['data']['topic']
    S = [
        dict(layout='title', kicker='आज का मंत्र', title=m['title'], sub=m['deity'], voice=C['hook']),
        dict(layout='mantra', heading=m['title'], mantra=m['text'], sub=f"देवता: {m['deity']}", voice=m['text'], min=8),
        dict(layout='text', heading='अर्थ', text=C['meaning'], voice=C['meaning']),
        dict(layout='text', heading='लाभ', text=C['benefit'], voice=C['benefit']),
        dict(layout='list', heading='जप कैसे करें', items=C['how'], voice=' '.join(C['how'])),
        outro('हर गुरुवार एक नया मंत्र'),
    ]
    return dict(name='mantra', theme='temple', tag='मंत्र', art={'seed': 81 + job['data']['index']}, scenes=S)


def remedy(job, D, C):
    r = job['data']['topic']
    S = [dict(layout='title', kicker='ज्योतिष उपाय', title=r['title'], sub=(f"ग्रह: {r['planet']}" + (f" · {r['day']}" if r['day'] else '')), voice=C['hook']),
         dict(layout='text', heading='क्यों ज़रूरी', text=C['intro'], voice=C['intro']),
         dict(layout='list', heading='सरल उपाय', items=C['items'][:3], voice=' '.join(C['items'][:3]))]
    if len(C['items']) > 3: S.append(dict(layout='list', heading='और उपाय', items=C['items'][3:6], voice=' '.join(C['items'][3:6])))
    S += [dict(layout='text', heading='ध्यान दें', text=C['note'], voice=C['note']), outro('हर शुक्रवार नए उपाय')]
    return dict(name='remedy', theme='garden', tag='ज्योतिष उपाय', art={'seed': 91 + job['data']['index']}, scenes=S)


def faq(job, D, C):
    q = job['data']['topic']
    S = [dict(layout='title', kicker='सवाल-जवाब', title=q, voice=C['hook']),
         dict(layout='text', heading='छोटा जवाब', text=C['answer'], voice=C['answer'])]
    for pt in C['points']: S.append(dict(layout='text', heading=pt['heading'], text=pt['text'], voice=pt['text']))
    S += [dict(layout='text', heading='निष्कर्ष', text=C['conclusion'], voice=C['conclusion']), outro('आपका सवाल कमेंट में लिखें')]
    return dict(name='faq', theme='parchment', tag='सवाल-जवाब', art={'seed': 101 + job['data']['index']}, scenes=S)


BUILDERS = dict(panchang=panchang, rashifal=rashifal, choghadiya=choghadiya, weekly=weekly, vrat=vrat, festival=festival, gochar=gochar, eclipse=eclipse,
                learn=learn, nakshatra=nakshatra, numerology=numerology, mantra=mantra, remedy=remedy, faq=faq)


# ---------- Chanda Mama hosts the four rashifal videos (engine/host.py) ----------
from engine import host as HO
ORD = ['पहले', 'दूसरे', 'तीसरे', 'चौथे', 'पाँचवें', 'छठे', 'सातवें', 'आठवें', 'नौवें', 'दसवें', 'ग्यारहवें', 'बारहवें']
CATEGORY.update(monthly='मासिक राशिफल', yearly='वार्षिक राशिफल')
OUTRO_HOST = 'वीडियो अच्छा लगे तो व्हाट्सऐप, फ़ेसबुक और इंस्टाग्राम पर शेयर करें, और चैनल को सब्सक्राइब करें।'

def h_rashifal(job, D, C):
    d, m = D['dateHi'].split(' ')[0], D['dateHi'].split(' ')[1]
    S = [HO.card_title('चंदा मामा के साथ', 'आज का<br>राशिफल', f"{D['dateHi']} · {D['vara']}", f"चंद्रमा {D['moonSign']} राशि में", C['intro'])]
    for i, rs in enumerate(D['rashis']):
        L = C['lines'][i]
        S.append(HO.card_rashi(i, rs['name'], L['text'], sub=f"चंद्रमा {ORD[rs['moonHouse'] - 1]} भाव में", tone=rs['tone'], meta=[('शुभ रंग', L['color']), ('शुभ अंक', L['number'])],
                               spoken_meta=f"शुभ रंग {L['color']}, शुभ अंक {L['number']}।"))
    S.append(HO.card_outro('आज के लिए बस इतना ही!', OUTRO_HOST, C.get('bye', 'आपका दिन शुभ हो। फिर मिलेंगे, बाय बाय!')))
    return dict(name='rashifal', host=True, tag=f'दैनिक राशिफल · {d} {m}', scenes=S, speed=1.08)

def h_weekly(job, D, C):
    d = job['data']
    S = [HO.card_title('चंदा मामा के साथ', 'साप्ताहिक<br>राशिफल', f"{d['from']} – {d['to']}", 'सभी 12 राशियाँ', C['intro'])]
    S += [HO.card_rashi(i, RASHI[i], C['lines'][i], sub='इस सप्ताह') for i in range(12)]
    S.append(HO.card_outro('इस सप्ताह के लिए बस इतना ही!', OUTRO_HOST, C.get('bye', 'आपका सप्ताह शुभ हो। फिर मिलेंगे, बाय बाय!')))
    return dict(name='weekly', host=True, tag='साप्ताहिक राशिफल', scenes=S, speed=1.06)

def h_monthly(job, D, C):
    d = job['data']
    S = [HO.card_title('चंदा मामा के साथ', f"{d['monthHi'].split()[0]}<br>मासिक राशिफल", d['monthHi'], 'सभी 12 राशियाँ', C['intro'])]
    S += [HO.card_rashi(i, RASHI[i], C['lines'][i], sub=d['monthHi']) for i in range(12)]
    S.append(HO.card_outro('इस महीने के लिए बस इतना ही!', OUTRO_HOST, C.get('bye', 'आपका महीना मंगलमय हो। फिर मिलेंगे, बाय बाय!')))
    return dict(name='monthly', host=True, tag=f"मासिक राशिफल · {d['monthHi']}", scenes=S, speed=1.06)

def h_yearly(job, D, C):
    d = job['data']; i = d['idx']; y = d['year']
    S = [HO.card_title('चंदा मामा के साथ', f"{d['rashi']} राशि<br>राशिफल {y}", 'करियर · धन · परिवार · सेहत · उपाय', 'गुरु और शनि का गोचर', C['intro'])]
    for sec in C['sections']:
        S.append(HO.card_rashi(i, sec['label'], sec['text'], sub=f"{d['rashi']} राशि · {y}", spoken_name=sec['label'] + '।'))
    S.append(HO.card_outro(f'{d["rashi"]} राशि को नया साल मुबारक!', OUTRO_HOST, C.get('bye', 'नया साल आपके लिए शुभ हो। फिर मिलेंगे, बाय बाय!')))
    return dict(name='yearly', host=True, tag=f'वार्षिक राशिफल {y}', scenes=S, speed=1.04)

BUILDERS.update(rashifal=h_rashifal, weekly=h_weekly, monthly=h_monthly, yearly=h_yearly)
