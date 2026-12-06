#!/usr/bin/env python3
"""Runs on GitHub (see .github/workflows/voice.yml). Reads voice/requests/*.json:
  {"voice": "hi-IN-Chirp3-HD-Charon", "rate": 1.0, "lines": [{"id": "<sha1>", "text": "..."}]}
and writes voice_out/<id>.mp3 for every line, keeping the files from the last 3 days already on the voice branch."""
import base64, json, os, glob, subprocess, time, urllib.request, urllib.error
KEY = os.environ.get('GOOGLE_TTS_KEY', '')
os.makedirs('voice_out', exist_ok=True)
# keep earlier files (fetched from the voice branch) that are less than 3 days old
r = subprocess.run(['git', 'fetch', '--depth', '1', 'origin', 'voice'], capture_output=True)
if r.returncode == 0:
    subprocess.run('git archive FETCH_HEAD | tar -x -C voice_out', shell=True)
    now = time.time(); idx = {}
    if os.path.exists('voice_out/index.json'): idx = json.load(open('voice_out/index.json'))
    for k, t in list(idx.items()):
        if now - t > 3 * 86400:
            idx.pop(k, None)
            if os.path.exists(f'voice_out/{k}.mp3'): os.remove(f'voice_out/{k}.mp3')
else: idx = {}
def speak(text, voice, rate):
    body = {'input': {'text': text}, 'voice': {'languageCode': voice[:5], 'name': voice}, 'audioConfig': {'audioEncoding': 'MP3', 'sampleRateHertz': 24000}}
    if rate and abs(rate - 1) > 1e-3 and 'Chirp3' not in voice: body['audioConfig']['speakingRate'] = rate
    req = urllib.request.Request(f'https://texttospeech.googleapis.com/v1/text:synthesize?key={KEY}', data=json.dumps(body).encode(), headers={'content-type': 'application/json'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp: return base64.b64decode(json.load(resp)['audioContent'])
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            if e.code in (429, 500, 503) and attempt < 3: time.sleep(3 * (attempt + 1)); continue
            raise SystemExit(f'Google TTS error {e.code}: {msg}')
made = 0
for f in sorted(glob.glob('voice/requests/*.json')):
    rq = json.load(open(f)); voice = rq.get('voice', 'hi-IN-Chirp3-HD-Charon')
    for ln in rq['lines']:
        out = f"voice_out/{ln['id']}.mp3"
        if os.path.exists(out): continue
        if not KEY: raise SystemExit('Add the repository secret GOOGLE_TTS_KEY')
        open(out, 'wb').write(speak(ln['text'], ln.get('voice', voice), rq.get('rate', 1.0))); idx[ln['id']] = time.time(); made += 1
json.dump(idx, open('voice_out/index.json', 'w'))
print('made', made, 'voice files')
