"""narrator + whispering cameraman with the free kokoro voices -> vo/l{i}.wav + vo/meta.json (words timed inside each sentence)
usage (work dir with models/ and script.json): python vo.py"""
import json, os, re, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro('models/kokoro-v1.0.onnx', 'models/voices-v1.0.bin'); S = json.load(open('script.json')); os.makedirs('vo', exist_ok=True)
CH = "highpass=f=75,equalizer=f=240:t=q:w=1:g=-2,equalizer=f=3600:t=q:w=1.4:g=2.5,equalizer=f=9000:t=q:w=1:g=1.5,acompressor=threshold=-22dB:ratio=3:attack=4:release=90:makeup=3"
sp = lambda s: [p for p in re.split(r"(?<=[.!?])\s+", s) if p]


def trim(a, sr):
    e = np.sqrt(np.convolve(a * a, np.ones(240) / 240, 'same')); nz = np.where(e > 0.004)[0]; return a[max(0, nz[0] - int(.03 * sr)):nz[-1] + int(.10 * sr)]


meta = []; pos = 0.0
for i, L in enumerate(S['lines']):
    v = S['voices'][L['who']]; parts = []; ws = []; t = 0.0
    for q, c in zip(sp(L['say']), sp(L['cap'])):
        a, sr = k.create(q, voice=v['voice'], speed=v['speed'] * L.get('speed', 1), lang='en-gb' if v['voice'][0] == 'b' else 'en-us'); a = trim(a, sr); d = len(a) / sr - .08
        w = c.split(); n = [len(x) + 2 + 4 * (x[-1] == ',') for x in w]; x = t + .03
        for y, m in zip(w, n): e = x + d * m / sum(n); ws.append([y, round(x, 3), round(e, 3)]); x = e
        g = .16 if L['who'] == 'N' else .10; parts += [a, np.zeros(int(g * sr))]; t += len(a) / sr + g
    a = np.concatenate(parts[:-1]); sf.write('vo/_r.wav', a, sr); subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', 'vo/_r.wav', '-af', CH, '-ar', '44100', '-ac', '1', f'vo/l{i}.wav'])
    a, sr = sf.read(f'vo/l{i}.wav'); n = 882; r = np.sqrt((a[:len(a) // n * n].reshape(-1, n) ** 2).mean(1)); act = r[r > .25 * r.max()]
    a = a * 10 ** ((-20 + (0.8 if L['who'] == 'C' else 0)) / 20) / np.sqrt((act ** 2).mean()); sf.write(f'vo/l{i}.wav', np.tanh(a * 1.1) / 1.1, 44100)
    meta.append({'who': L['who'], 'cap': L['cap'], 'start': round(pos, 3), 'dur': len(a) / 44100, 'words': ws}); print(i, round(pos, 2), round(len(a) / 44100, 2), L['say']); pos += len(a) / 44100 + L['gap']
json.dump({'lines': meta, 'total': round(pos, 2)}, open('vo/meta.json', 'w'), indent=1); print('total', pos)
