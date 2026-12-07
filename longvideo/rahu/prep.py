"""Voice (owner's Google voice → Rahu cave voice), timings, music and lip-sync for the Rahu long video."""
import os, sys, json, subprocess, wave, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = '/home/claude/babajyotish-videos'
sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import voice
from engine.video import music
from engine.host import whoosh, chime, lipsync
from script import CHAPTERS
SR, FPS = 24000, 24
HOOK_SPIN = 4.4          # Rahu spins in before the first words
CH_GAP = 1.6             # pause at each new chapter (spin + flash + title)
S_GAP = 0.42             # pause between sentences

sents = [b[0] for ch in CHAPTERS for b in ch['beats']]
ok = voice.prefetch(sents, tag='rahu-long', wait=1500)
print('google voice:', ok, flush=True)

def ff(a, af):
    raw = (np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()
    out = subprocess.run(['ffmpeg', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-f', 's16le', '-'], input=raw, capture_output=True).stdout
    return np.frombuffer(out, np.int16).astype(np.float32) / 32767

P = 0.82   # Rahu's pitch
t = HOOK_SPIN; dry = []; TL = []
for ci, ch in enumerate(CHAPTERS):
    if ci > 0: t += CH_GAP
    c0 = t - (CH_GAP if ci > 0 else HOOK_SPIN)
    beats = []
    for k, (s, vis) in enumerate(ch['beats']):
        a = voice.say(s)
        a = ff(a, f'asetrate={int(SR*P)},aresample={SR},atempo={1/P:.4f},bass=g=5')
        d = len(a) / SR
        ws = s.split(); lens = np.array([len(w) + 1.5 + (3 if w[-1] in ',।?' else 0) for w in ws], float)
        st = np.concatenate([[0], np.cumsum(lens)[:-1]]) / lens.sum() * d * 0.97
        beats.append(dict(t0=round(t, 3), t1=round(t + d, 3), text=s, words=ws, wt=[round(t + x, 3) for x in st], vis=vis))
        dry.append((t, a)); t += d + S_GAP
    TL.append(dict(id=ch['id'], kind=ch['kind'], num=ch.get('num'), title=ch.get('title'), sub=ch.get('sub'), t0=round(c0, 3), t1=round(t, 3), beats=beats))
T = t + 2.5
TL[-1]['t1'] = round(T, 3)
N = int(T * SR) + SR
d = np.zeros(N, np.float32)
for t0, a in dry: d[int(t0 * SR):int(t0 * SR) + len(a)] += a
# cave: big echoes on the whole narration (so tails flow across sentences)
cave = ff(d, 'aecho=0.9:0.7:55|120:0.22|0.1')[:N]   # light cave/hall: a short, soft echo only
cave = np.pad(cave, (0, N - len(cave)))
mix = cave / max(1e-6, np.abs(cave).max()) * 0.9
# background music: dark, light, ducked under the voice
tt = np.arange(N) / SR
mus = music(T + 1, 'cosmic', 9, sr=SR)[:N]; mus = np.pad(mus, (0, N - len(mus)))
env = np.convolve((np.abs(d) > .02).astype(np.float32), np.ones(SR // 3) / (SR // 3), 'same')
duck = 1 - .5 * np.clip(env * 3, 0, 1)
drone = (np.sin(2 * np.pi * 55 * tt) * .5 + np.sin(2 * np.pi * 82.4 * tt) * .3 + np.sin(2 * np.pi * 110 * tt + np.sin(tt * .7) * 2) * .12) * (0.75 + .25 * np.sin(tt * .21))
mix = mix + (mus * .42 + drone.astype(np.float32) * .07) * duck
def add(sig, at, g):
    s0 = int(at * SR); n = min(len(sig), N - s0)
    if n > 0 and s0 >= 0: mix[s0:s0 + n] += sig[:n] * g
for k in range(6): add(whoosh(SR, .55), .2 + k * .6, .55)
b = np.arange(int(SR * 2)) / SR; boom = (np.sin(2 * np.pi * (62 - 28 * b) * b) * np.exp(-b * 2.4)).astype(np.float32)
add(boom, HOOK_SPIN - .15, 1.0); add(chime(SR), HOOK_SPIN - .1, 1.0)
for ch in TL[1:]:
    add(whoosh(SR, .8), ch['t0'] + .05, .6); add(boom, ch['t0'] + .75, .55); add(chime(SR), ch['t0'] + .8, .5)
fade = np.clip((T - tt) / 2.5, 0, 1); mix *= fade
mix /= max(1, np.abs(mix).max() / .97)
with wave.open(os.path.join(HERE, 'audio.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32000).astype(np.int16).tobytes())
NF = int(T * FPS)
# mouth opening per video frame (at this video's own frame rate)
hop = SR / FPS; win = int(.05 * SR); op = np.zeros(NF)
for i in range(NF):
    c = int(i * hop); seg = d[max(0, c - win // 2): c + win // 2]; op[i] = np.sqrt(np.mean(seg ** 2)) if len(seg) else 0
ref = np.percentile(op[op > .01], 92); op = np.clip(op / ref - .1, 0, 1)
sm = np.zeros(NF)
for i in range(NF): p = sm[i - 1] if i else 0; sm[i] = p + (op[i] - p) * (.7 if op[i] > p else .45)
op = np.where(sm < .06, 0, np.minimum(sm, 1))
json.dump(dict(T=round(T, 3), NF=NF, FPS=FPS, HOOK=HOOK_SPIN, TL=TL, OPEN=[round(float(x), 3) for x in op]), open(os.path.join(HERE, 'timeline.json'), 'w'), ensure_ascii=False)
print('total', round(T, 1), 's', NF, 'frames;', len(sents), 'sentences')
