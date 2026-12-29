"""Cut the ElevenLabs takes (voices/g1.mp3 = George, j1/j2.mp3 = Jessica) into vo/l0..l13.wav + vo/meta.json for render.py and mix.py.
usage: python3 el2vo.py <folder with the mp3 takes>   (run in the work folder; writes ./vo)
Each entry: speaker, take, cut in/out (s in the take), caption, start time of each caption word (from ElevenLabs' own word timings), pause after, level trim dB."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
V = sys.argv[1]; SR = 44100
# the channel's voice_polish.py EQ, with a gentler 2:1 squeeze so that the shouts stay louder than the hushed words
CH = 'highpass=f=85,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=3800:t=q:w=1.4:g=3.5,equalizer=f=9000:t=q:w=1:g=1.5,acompressor=threshold=-22dB:ratio=2:attack=4:release=90:makeup=2'
L = [
 ('N','g1', 0.00, 3.62,"On Mars... something is hunting.",[.24,.56,1.76,2.56,2.88],3.48,.20,0),
 ('C','j1', 0.00, 1.70,"Nobody move!",[.80,.96],1.45,.25,1),
 ('N','g1', 4.50,10.25,"A dust devil! 210 feet wide! At least 1,300 feet tall!",[4.64,4.88,5.20,5.92,6.88,7.12,7.84,8.00,8.32,9.28,9.52],10.08,.15,1),
 ('C','j2', 2.70, 4.50,"And we parked HERE?!",[2.85,2.96,3.20,3.76],4.36,.30,1),
 ('N','g1',10.85,16.95,"No legs. No teeth. Just warm ground, rising air... and spin.",[11.04,11.28,12.08,12.32,13.04,13.36,13.68,14.48,14.96,15.80,16.16],16.8,.25,0),
 ('N','g1',17.85,21.65,"Then a little one wanders in. 16 feet across.",[18.0,18.40,18.56,18.88,19.12,19.52,20.16,20.72,20.96],21.52,.15,0),
 ('C','j2', 5.15, 7.95,"Turn around, little buddy! Turn AROUND!",[5.33,5.44,5.92,6.08,6.76,7.12],7.83,.25,1.5),
 ('N','g1',22.40,24.30,"It does not turn around.",[22.56,22.76,22.96,23.36,23.60],24.16,1.90,-.5),
 ('C','j2', 8.25,10.60,"Did it just EAT him?!",[9.04,9.20,9.36,9.84,10.16],10.5,.20,1),
 ('N','g1',24.95,28.35,"It DID! And NASA's rover caught it on camera!",[25.12,25.36,26.0,26.24,26.64,27.12,27.36,27.48,27.68],28.16,.40,1),
 ('N','g1',29.00,34.25,"But dust devils only live about ten minutes. Then the dust joins the sky.",[29.12,29.28,29.52,30.0,30.32,30.60,30.80,31.12,31.92,32.32,32.48,32.96,33.36,33.44],34.05,.30,0),
 ('N','g1',34.85,37.80,"This is a real one, recorded on Mars.",[35.04,35.36,35.52,35.60,35.92,36.52,36.88,37.04],37.62,2.40,0),
 ('C','j1',11.88,14.08,"Still sounds hungry!",[12.80,13.12,13.44],14.0,.25,.5),
 ('N','g1',38.25,39.84,"Follow Orbit Gossip!",[38.50,38.88,39.20],39.75,1.20,.5),
]
os.makedirs('vo', exist_ok=True); T = {}
for t in {l[1] for l in L}:
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{V}/{t}.mp3','-af',CH,'-ar',str(SR),'-ac','1',f'vo/_{t}.wav'], check=True); T[t] = sf.read(f'vo/_{t}.wav')[0]; os.remove(f'vo/_{t}.wav')
out = []; pos = 0.0
for i, (who, t, a, b, cap, st, en, gap, db) in enumerate(L):
    x = T[t][int(a*SR):int(b*SR)].copy(); n = SR//100
    e = np.array([np.sqrt((x[k:k+n]**2).mean()) for k in range(0, len(x)-n, n)]); on = np.where(e > .004)[0]
    k0 = int((st[-1] - a)*SR); tail = x[k0:]; act = x[np.abs(x) > .01]; lt = tail[np.abs(tail) > .01]; lift = np.clip(20*np.log10(np.sqrt((act**2).mean())/np.sqrt((lt**2).mean())) - 3, 0, 4)   # keep a soft last word audible
    x[k0:] *= 10**(lift*np.minimum(1, np.arange(len(tail))/(.04*SR))/20)
    p, q = max(0, on[0]*n - int(.03*SR)), min(len(x), (on[-1]+1)*n + int(.10*SR)); x = x[p:q]; off = a + p/SR
    x *= 10**((-20+db)/20) / np.sqrt((x[np.abs(x) > .01]**2).mean())
    pk = np.abs(x).max(); x = np.tanh(x/.9)*.9 if pk > .85 else x
    f = int(.012*SR); x[:f] *= np.linspace(0,1,f); f = int(.05*SR); x[-f:] *= np.linspace(1,0,f)
    sf.write(f'vo/l{i}.wav', x, SR); c = cap.split(); assert len(c) == len(st), (i, len(c), len(st)); ends = st[1:] + [en]
    d = len(x)/SR; w = [[c[k], round(max(0, st[k]-off), 3), round(min(d, ends[k]-off), 3)] for k in range(len(c))]
    out.append({'who': who, 'cap': cap, 'start': round(pos, 3), 'dur': round(d, 3), 'words': w}); print(i, who, t, round(pos,2), round(d,2), 'peak %.2f' % np.abs(x).max(), cap); pos += d + gap
json.dump({'lines': out, 'total': round(pos, 2)}, open('vo/meta.json', 'w'), indent=1); print('total', round(pos, 2))
