"""tts_qwen.py (2027-01-01) - FREE voices that replace ElevenLabs: Qwen3-TTS (code + weights Apache-2.0, commercial use OK), CPU only, no credits, no login.
Two steps: (1) VoiceDesign makes an ORIGINAL voice from a written direction (accent, age, job, mood) -> pipeline/voices_qwen/<name>.wav; (2) Base speaks every line in that same voice and mood.
Only American and British accents (Bidhan 2027-01-01). Never clone a real person's voice.
Setup: pipeline/setup_qwen.sh (makes /home/claude/tts/q). Speed here: ~5-6 s of work per second of speech.
  /home/claude/tts/q/bin/python tts_qwen.py design [name ...]          make the missing (or named) reference voices from voices.json
  /home/claude/tts/q/bin/python tts_qwen.py say script.json [i ...]    write raw q{i}.wav for all (or only the given) lines
  python3 tts_qwen.py cut script.json                                  trim + word times (faster-whisper) -> l{i}.wav + meta.json (same format as tts_el.py)
Script: "voices": {"F": {"qwen": "us_f_officer"}, "M": {"qwen": "uk_m_gentleman"}}, "lines": [[spoken, caption, "F"|"M"], ...], "tail": 0.08, optional "seed": 5, "line_seeds": {"3": 8}
The mood comes from the reference voice and the punctuation: full stops = calm, "!" = push. Then run voice_polish.py and audio2.py as usual."""
import json, os, re, sys, difflib
HERE = os.path.dirname(os.path.abspath(__file__)); VD = HERE + "/voices_qwen/"; VJ = VD + "voices.json"


def load(kind):
    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count()); return torch, Qwen3TTSModel.from_pretrained(f"Qwen/Qwen3-TTS-12Hz-1.7B-{kind}", device_map="cpu", dtype=torch.bfloat16)


def design(names):
    import soundfile as sf
    J = json.load(open(VJ)); names = names or [n for n in J if not os.path.exists(f"{VD}{n}.wav")]
    if not names: return
    torch, m = load("VoiceDesign")
    for n in names:
        torch.manual_seed(J[n]["seed"]); w, sr = m.generate_voice_design(text=J[n]["text"], language="English", instruct=J[n]["design"]); sf.write(f"{VD}{n}.wav", w[0], sr); print(n, round(len(w[0]) / sr, 1), "s", flush=True)


def say(path, only):
    import soundfile as sf
    S = json.load(open(path)); J = json.load(open(VJ)); torch, m = load("Base")
    P = {k: m.create_voice_clone_prompt(ref_audio=f"{VD}{v['qwen']}.wav", ref_text=J[v["qwen"]]["text"]) for k, v in S["voices"].items()}
    for i, l in enumerate(S["lines"]):
        if only and i not in only: continue
        torch.manual_seed(int(S.get("line_seeds", {}).get(str(i), S.get("seed", 5)))); w, sr = m.generate_voice_clone(text=l[0], language="English", voice_clone_prompt=P[l[2]]); sf.write(f"q{i}.wav", w[0], sr); print(i, round(len(w[0]) / sr, 2), flush=True)


def cut(path):
    import numpy as np, soundfile as sf
    from faster_whisper import WhisperModel
    S = json.load(open(path)); W = WhisperModel("small.en", compute_type="int8"); SR = 44100; meta = []; norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    for i, l in enumerate(S["lines"]):
        x, sr = sf.read(f"q{i}.wav"); x = x if x.ndim == 1 else x.mean(1); n = int(len(x) * SR / sr); x = np.interp(np.arange(n) * sr / SR, np.arange(len(x)), x)
        q = SR // 100; r = np.sqrt((x[:len(x) // q * q].reshape(-1, q) ** 2).mean(1)); loud = np.where(r > max(.004, .03 * r.max()))[0]; a, b = max(0, loud[0] - 3), min(len(r), loud[-1] + 4)
        x = x[a * q:b * q]; x = np.concatenate([x, np.zeros(int(S.get("tail", .08) * SR))]); f = int(.01 * SR); x[:f] *= np.linspace(0, 1, f); sp = (b - a) * q / SR
        y = np.interp(np.arange(int(len(x) * 16000 / SR)) * SR / 16000, np.arange(len(x)), x).astype("float32")
        seg, _ = W.transcribe(y, word_timestamps=True, initial_prompt=l[0]); H = [(w.word.strip(), float(w.start), float(w.end)) for s in seg for w in s.words]
        ws = l[0].split(); A, B = [norm(w) for w in ws], [norm(h[0]) for h in H]; T = [None] * len(ws)
        for o in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
            for k in range(o.size): T[o.a + k] = [H[o.b + k][1], H[o.b + k][2]]
        bad = [w for w, t in zip(ws, T) if t is None]; k = 0       # words written differently (numbers, Sun/son): share the free time by length
        while k < len(ws):
            if T[k] is None:
                e = k
                while e < len(ws) and T[e] is None: e += 1
                t0 = T[k - 1][1] if k else 0.0; t1 = T[e][0] if e < len(ws) else sp; L = [len(w) + 1 for w in ws[k:e]]; c = t0
                for z in range(k, e): d = max(0.02, t1 - t0) * L[z - k] / sum(L); T[z] = [c, c + d]; c += d
                k = e
            k += 1
        T[0][0] = min(T[0][0], .03); T[-1][1] = min(max(T[-1][1], T[-1][0] + .1), sp); sf.write(f"l{i}.wav", x, SR)
        meta.append({"text": l[0], "cap": l[1], "dur": len(x) / SR, "sr": SR, "speaker": l[2], "emotion": "neutral", "words": [[w, t[0], t[1]] for w, t in zip(ws, T)]})
        print(i, round(len(x) / SR, 2), "heard:", " ".join(h[0] for h in H), ("| CHECK " + " ".join(bad)) if bad else "")
    json.dump(meta, open("meta.json", "w"), indent=1); print("total", round(sum(m["dur"] for m in meta), 2))


if __name__ == "__main__":
    c, a = sys.argv[1], sys.argv[2:]
    design(a) if c == "design" else say(a[0], [int(v) for v in a[1:]]) if c == "say" else cut(a[0])
