"""Hindi voice-over for the daily videos: Kokoro-82M (Apache-2.0), run offline with kokoro-onnx.
Run setup.sh once per machine to fetch the model and voices (from npm) into ./tts."""
import os, re, numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
TTS = os.path.join(ROOT, 'tts')
SR = 24000
VOICE = os.environ.get('BJ_VOICE', 'hm_omega')   # hm_omega, hm_psi (male) · hf_alpha, hf_beta (female)
SPEED = float(os.environ.get('BJ_SPEED', '1.0'))

N = ('शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस '
     'चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस '
     'इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन '
     'सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर '
     'पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे '
     'इक्यानबे बानबे तिरानबे चौरानबे पचानबे छियानबे सत्तानबे अट्ठानबे निन्यानबे').split()
assert len(N) == 100


def num(n):
    n = int(n)
    if n < 100: return N[n]
    if n < 1000: return (N[n // 100] + ' सौ' + (' ' + N[n % 100] if n % 100 else ''))
    if n < 100000:
        h = n // 1000; r = n % 1000
        return N[h] + ' हज़ार' + (' ' + num(r) if r else '')
    return str(n)


def clock(h, m):
    h, m = int(h), int(m)
    part = 'सुबह' if 4 <= h < 12 else 'दोपहर' if 12 <= h < 16 else 'शाम' if 16 <= h < 20 else 'रात'
    h12 = h % 12 or 12
    return f'{part} {N[h12]} बजे' if m == 0 else f'{part} {N[h12]} बजकर {N[m]} मिनट'


def speakable(t):
    """Turn times, ranges, dates and numbers into Hindi words; drop symbols the voice should not read."""
    t = re.sub(r',\s*\d{1,2}\s+\S{2,4}(?=[\s)]|$)', '', t)                        # "00:55, 6 दिस" → "00:55"
    t = re.sub(r'(\d{1,2}):(\d{2})\s*[–-]\s*(\d{1,2}):(\d{2})', lambda m: f'{clock(m[1], m[2])} से {clock(m[3], m[4])} तक', t)
    t = re.sub(r'तक\s+तक', 'तक', t)
    t = re.sub(r'(\d{1,2}):(\d{2})', lambda m: clock(m[1], m[2]), t)
    t = re.sub(r'\d+', lambda m: num(m[0]), t)
    t = t.replace('·', ',').replace('/', ' और ').replace('(', ', ').replace(')', ', ').replace('#', '')
    t = re.sub(r'[☀-➿\U0001F300-\U0001FAFF]', '', t)                    # emoji and symbols
    t = re.sub(r'\s*,\s*,+', ',', t); t = re.sub(r'\s+,', ',', t)
    t = re.sub(r'\s+', ' ', t).strip(' ,')
    return t


# ---------- Google Cloud voice (made on GitHub, see .github/workflows/voice.yml) ----------
import hashlib, json as _json, subprocess as _sp, time as _time
ENGINE = os.environ.get('BJ_VOICE_ENGINE', 'google')          # google | kokoro
GVOICE = os.environ.get('BJ_GOOGLE_VOICE', 'hi-IN-Chirp3-HD-Orus')   # chosen by the owner on 7 Dec 2026
GCACHE = os.path.join(ROOT, 'cache', 'voice')
def _gid(text): return hashlib.sha1((GVOICE + '|' + speakable(text)).encode()).hexdigest()[:20]
def _git(*a): return _sp.run(['git', '-C', ROOT, *a], capture_output=True, text=True)
def _pull_voice():
    os.makedirs(GCACHE, exist_ok=True)
    if _git('fetch', '-q', '--depth', '1', 'origin', 'voice').returncode == 0:
        _sp.run(f'git -C "{ROOT}" archive FETCH_HEAD | tar -x -C "{GCACHE}"', shell=True, capture_output=True)
def prefetch(texts, tag='day', wait=720):
    """Ask GitHub for Google voice files for all these lines; wait until they are here. Returns True if all arrived."""
    if ENGINE != 'google': return False
    texts = [t for t in dict.fromkeys(texts) if t]
    _pull_voice(); miss = [t for t in texts if not os.path.exists(os.path.join(GCACHE, _gid(t) + '.mp3'))]
    if not miss: return True
    os.makedirs(os.path.join(ROOT, 'voice', 'requests'), exist_ok=True)
    rq = os.path.join(ROOT, 'voice', 'requests', f'{tag}-{int(_time.time())}.json')
    _json.dump({'voice': GVOICE, 'lines': [{'id': _gid(t), 'text': speakable(t)} for t in miss]}, open(rq, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    # only the newest few requests are kept, so the folder stays small
    for old in sorted(os.listdir(os.path.dirname(rq)), key=lambda n: os.path.getmtime(os.path.join(os.path.dirname(rq), n)))[:-6]: _git('rm', '-q', '--cached', os.path.join('voice', 'requests', old)); os.remove(os.path.join(os.path.dirname(rq), old))
    _git('add', 'voice/requests'); _git('-c', 'user.name=Baba Jyotish', '-c', 'user.email=noreply@babajyotish.com', 'commit', '-qm', f'voice request {tag}')
    if _git('-c', 'push.negotiate=true', 'push', '-q', 'origin', 'HEAD:main').returncode != 0:
        _git('pull', '-q', '--rebase', 'origin', 'main'); _git('-c', 'push.negotiate=true', 'push', '-q', 'origin', 'HEAD:main')
    t0 = _time.time()
    while _time.time() - t0 < wait:
        _time.sleep(15); _pull_voice()
        if all(os.path.exists(os.path.join(GCACHE, _gid(t) + '.mp3')) for t in miss): print(f'google voice: {len(miss)} lines ready'); return True
    print('google voice did not arrive in time; using the offline voice for missing lines'); return False
def _google(text, speed):
    f = os.path.join(GCACHE, _gid(text) + '.mp3')
    if not os.path.exists(f): return None
    af = f'atempo={speed:.3f},' if speed and abs(speed - 1) > 1e-3 else ''
    raw = _sp.run(['ffmpeg', '-v', 'error', '-i', f, '-af', af + 'aresample=24000', '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

_k = None


def say(text, speed=None):
    """Return mono float32 audio at 24 kHz for the Hindi text (Google voice when available, otherwise offline)."""
    a = _google(text, speed or SPEED) if ENGINE == 'google' else None
    if a is not None and len(a):
        nz = np.flatnonzero(np.abs(a) > 0.01)
        if len(nz): a = a[max(0, nz[0] - 1200):nz[-1] + 2400]
        return a / max(1e-6, np.max(np.abs(a))) * 0.9
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(os.path.join(TTS, 'kokoro-q8.onnx'), os.path.join(TTS, 'voices-hi.npz'))
    a, sr = _k.create(speakable(text), voice=VOICE, speed=speed or SPEED, lang='hi')
    assert sr == SR
    a = np.asarray(a, dtype=np.float32)
    nz = np.flatnonzero(np.abs(a) > 0.01)                                          # trim silence at the ends
    if len(nz): a = a[max(0, nz[0] - 1200):nz[-1] + 2400]
    return a / max(1e-6, np.max(np.abs(a))) * 0.9


if __name__ == '__main__':
    import sys
    for s in sys.argv[1:] or ['राहु काल 09:35 – 10:53 तक, 5 दिसंबर 2026', 'कृष्ण द्वादशी 00:55, 6 दिस तक']:
        print(speakable(s))
