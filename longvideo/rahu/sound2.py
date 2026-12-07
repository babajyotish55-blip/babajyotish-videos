"""New sound for the Rahu long video: studio-style deep voice + cinematic Indian score, mastered for YouTube."""
import os, sys, json, subprocess
import numpy as np
from pedalboard import (Pedalboard, PitchShift, HighpassFilter, LowpassFilter, LowShelfFilter, PeakFilter, HighShelfFilter,
                        Compressor, Reverb, Limiter, Gain, Chorus)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = '/home/claude/babajyotish-videos'
sys.path.insert(0, ROOT)
import voice
J = json.load(open(os.path.join(HERE, 'timeline.json'))); TL = J['TL']; T = J['T']; HOOK = J['HOOK']
SR = 48000; N = int((T + 1) * SR); t = np.arange(N) / SR
rng = np.random.default_rng(4)

def up(a, sr=24000):   # 24 kHz voice → 48 kHz
    raw = (np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()
    out = subprocess.run(['ffmpeg', '-v', 'error', '-f', 's16le', '-ar', str(sr), '-ac', '1', '-i', '-', '-af', f'aresample={SR}:resampler=soxr', '-f', 's16le', '-'], input=raw, capture_output=True).stdout
    return np.frombuffer(out, np.int16).astype(np.float32) / 32767

# ---------- voice: deep, warm, clear, with a soft temple-hall reverb ----------
VCHAIN = Pedalboard([HighpassFilter(70), PitchShift(semitones=-3.0), LowShelfFilter(cutoff_frequency_hz=170, gain_db=4.0), PeakFilter(cutoff_frequency_hz=320, gain_db=-2.0, q=1.0),
                     PeakFilter(cutoff_frequency_hz=3200, gain_db=2.5, q=0.8), HighShelfFilter(cutoff_frequency_hz=9000, gain_db=-3.0),
                     Compressor(threshold_db=-22, ratio=3.0, attack_ms=8, release_ms=120), Gain(4)])
SUB = Pedalboard([PitchShift(semitones=-12), LowpassFilter(500)])          # a faint lower voice underneath, for weight
dry = np.zeros(N, np.float32)
for ch in TL:
    for b in ch['beats']:
        a = up(voice.say(b['text']))
        v = VCHAIN(a[None, :], SR)[0]; s = SUB(a[None, :], SR)[0] * .18
        v = v[:len(s)] + s[:len(v)]
        s0 = int(b['t0'] * SR); n = min(len(v), N - s0); dry[s0:s0 + n] += v[:n]
HALL = Pedalboard([Reverb(room_size=.55, damping=.55, wet_level=.16, dry_level=.92, width=.9), Compressor(threshold_db=-16, ratio=2.0, attack_ms=10, release_ms=200)])
vox = HALL(dry[None, :], SR)[0]
vox /= np.abs(vox).max() + 1e-9

# ---------- score ----------
SA = 146.83   # D
def env_adsr(n, a, r):
    e = np.ones(n, np.float32); ia, ir = int(a * SR), int(r * SR)
    e[:ia] = np.linspace(0, 1, ia); e[-ir:] *= np.linspace(1, 0, ir); return e

# tanpura: Pa Sa Sa Sa(lower), buzzy plucks with long decay, the classic loop
tan = np.zeros(N, np.float32)
pattern = [SA * 0.75, SA, SA, SA / 2]; step = 0.78; k = 0; x = 0.3
while x < T:
    f0 = pattern[k % 4]; n = int(SR * 4.5); tt = np.arange(n) / SR
    tone = sum(np.sin(2 * np.pi * f0 * h * tt * (1 + .0007 * h) + rng.uniform(0, 6)) * (1 / h ** .9) * np.exp(-tt * (0.55 + h * .05)) for h in range(1, 22))
    tone *= (1 + .25 * np.sin(2 * np.pi * 5.5 * tt) * np.exp(-tt))   # jawari shimmer
    s0 = int(x * SR); m = min(n, N - s0); tan[s0:s0 + m] += tone[:m] * .12 * np.exp(-tt[:m] * .05)
    x += step; k += 1

# string pad: slow minor chords (detuned saws), changes with the chapters
def saw(f, n, det=(0, -6, 7)):
    tt = np.arange(n) / SR; out = np.zeros(n, np.float32)
    for c in det:
        ff = f * 2 ** (c / 1200); out += sum(np.sin(2 * np.pi * ff * h * tt + rng.uniform(0, 6)) / h for h in range(1, 14))
    return out / len(det)
CH = {0: [SA / 2, SA * 1.189 / 2, SA * 1.498 / 2], 1: [SA * .89 / 2, SA * 1.06 / 2, SA * 1.335 / 2], 2: [SA * 1.0 / 2, SA * 1.26 / 2, SA * 1.498 / 2], 3: [SA * .84 / 2, SA * 1.0 / 2, SA * 1.26 / 2]}
pad = np.zeros(N, np.float32)
bounds = [c['t0'] for c in TL] + [T]
for i in range(len(TL)):
    a, b = bounds[i], bounds[i + 1]; s0, n = int(a * SR), int((b - a + 2.5) * SR); n = min(n, N - s0)
    chord = CH[i % 4]; seg = sum(saw(f, n) for f in chord) + saw(chord[0] / 2, n) * .6
    pad[s0:s0 + n] += seg * env_adsr(n, 2.5, 2.5) * .05
pad = Pedalboard([LowpassFilter(900), Chorus(rate_hz=.3, depth=.3, mix=.4)])(pad[None, :], SR)[0]

# temple bells and deep drums at chapter changes; a riser into the hook landing
def bell(f, dur=6):
    n = int(dur * SR); tt = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * r * tt) * a * np.exp(-tt * d) for r, a, d in ((1, 1, .5), (2.76, .5, .9), (5.4, .25, 1.6), (8.93, .12, 2.4))).astype(np.float32)
def drum(dur=2.2):
    n = int(dur * SR); tt = np.arange(n) / SR
    body = np.sin(2 * np.pi * (52 + 70 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 3.2)
    skin = rng.normal(0, 1, n) * np.exp(-tt * 30) * .25
    return (body + skin).astype(np.float32)
def whoosh(dur=1.2):
    n = int(dur * SR); tt = np.arange(n) / SR; nz = rng.normal(0, 1, n).astype(np.float32)
    e = np.sin(np.pi * tt / dur) ** 2
    return (Pedalboard([LowpassFilter(1800), HighpassFilter(200)])(nz[None, :], SR)[0] * e * .5).astype(np.float32)
fx = np.zeros(N, np.float32)
def add(sig, at, g):
    s0 = int(at * SR); n = min(len(sig), N - s0)
    if n > 0 and s0 >= 0: fx[s0:s0 + n] += sig[:n] * g
# hook: rising swirl while Rahu spins in, then drum + bell on landing
n = int(HOOK * SR); tt = np.arange(n) / SR
riser = Pedalboard([LowpassFilter(3000)])(((rng.normal(0, 1, n) * (tt / HOOK) ** 2) * .4).astype(np.float32)[None, :], SR)[0]
add(riser, 0, .7)
for k in range(5): add(whoosh(.7), .3 + k * .75, .5)
add(drum(), HOOK - .12, 1.0); add(bell(SA * 2), HOOK - .1, .35)
for c in TL[1:]:
    add(whoosh(1.0), c['t0'] + .1, .45); add(drum(), c['t0'] + .78, .75); add(bell(SA * 2 * (1.5 if TL.index(c) % 2 else 1)), c['t0'] + .8, .25)
# a soft heartbeat drum during the angry moment of the story
for ch in TL:
    for b in ch['beats']:
        if b['vis'].get('anger'):
            for k in range(4): add(drum(1.2) * .6, b['t0'] + k * .9, .5)

music = tan + pad
music = Pedalboard([Reverb(room_size=.85, damping=.5, wet_level=.32, dry_level=.75, width=1.0), HighpassFilter(40)])(music[None, :], SR)[0]
fxr = Pedalboard([Reverb(room_size=.8, wet_level=.3, dry_level=.8)])(fx[None, :], SR)[0]
music /= np.abs(music).max() + 1e-9; fxr /= np.abs(fxr).max() + 1e-9

# duck the music under the voice (smooth side-chain)
lvl = np.abs(vox); win = int(.05 * SR); env = np.convolve(lvl, np.ones(win) / win, 'same')
env = np.clip(env / (np.percentile(env[env > 1e-3], 70) + 1e-9), 0, 1)
sm = np.zeros_like(env); a_up, a_dn = 1 - np.exp(-1 / (.06 * SR)), 1 - np.exp(-1 / (.5 * SR))
# fast one-pole smoothing in blocks
blk = 480; e2 = env[::blk]; s2 = np.zeros_like(e2); p = 0.
for i, v in enumerate(e2): p = p + (v - p) * (.55 if v > p else .08); s2[i] = p
sm = np.repeat(s2, blk)[:N]
duck = 1 - .62 * sm
fade = np.clip((T - t) / 3.0, 0, 1) * np.clip(t / .5, 0, 1)
mix = vox * 1.0 + music * .22 * duck * fade + fxr * .35 * fade
mix = Pedalboard([Compressor(threshold_db=-14, ratio=2.0, attack_ms=20, release_ms=250), Limiter(threshold_db=-1.5)])(mix[None, :].astype(np.float32), SR)[0]
tmp = os.path.join(HERE, 'mix_raw.wav')
import wave
with wave.open(tmp, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32000).astype(np.int16).tobytes())
# loudness for YouTube: -14 LUFS, true peak -1.5 dB, stereo
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), '-ac', '2', os.path.join(HERE, 'audio2.wav')], check=True)
print('sound done', round(T, 1), 's')
