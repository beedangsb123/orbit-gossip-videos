"""after pipeline/tts_el.py script_el.json + voice_polish.py: turn its l*.wav + meta.json into vo/ for render.py and mix.py (picture and captions retime themselves)"""
import json, os, shutil, soundfile as sf
S = json.load(open('script_el.json')); M = json.load(open('meta.json')); os.makedirs('vo', exist_ok=True); pos = 0.0; out = []
for i, (m, g) in enumerate(zip(M, S['gaps'])):
    shutil.copy(f'l{i}.wav', f'vo/l{i}.wav'); d = sf.info(f'vo/l{i}.wav').duration; cap = S['lines'][i][1].split(); w = m['words']
    ws = [[c, x[1], x[2]] for c, x in zip(cap, w)] if len(cap) == len(w) else [[c, w[0][1] + (w[-1][2] - w[0][1]) * k / len(cap), w[0][1] + (w[-1][2] - w[0][1]) * (k + 1) / len(cap)] for k, c in enumerate(cap)]
    out.append({'who': 'N' if S['lines'][i][2] == 'M' else 'C', 'cap': S['lines'][i][1], 'start': round(pos, 3), 'dur': d, 'words': ws}); pos += d + g
json.dump({'lines': out, 'total': round(pos, 2)}, open('vo/meta.json', 'w'), indent=1); print('total', round(pos, 2))
