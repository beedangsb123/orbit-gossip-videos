"""Voice polish (Bidhan 2026-12-12: "some voices are crispier, some seem downgraded or unclear -> not professional").
Run in the work dir AFTER tts_el.py / tts_kok.py and BEFORE audio2.py. Keeps the untouched lines in raw_lines/ (re-runnable).
Every line l{i}.wav gets the same broadcast chain (high-pass 85 Hz, -2 dB mud cut at 220 Hz, +3.5 dB presence at 3.8 kHz, +1.5 dB air
at 9 kHz, 3:1 compression) and is then matched to the same speech level (-20 dBFS RMS on active frames), so the two hosts and every
line sound equally close and clear. Then mux with -af "loudnorm=I=-14:TP=-1.5:LRA=9" (platform loudness).
usage: python voice_polish.py"""
import glob, json, os, shutil, subprocess, numpy as np, soundfile as sf

CH = ("highpass=f=85,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=3800:t=q:w=1.4:g=3.5,equalizer=f=9000:t=q:w=1:g=1.5,"
      "acompressor=threshold=-22dB:ratio=3:attack=4:release=90:makeup=4")
meta = json.load(open("meta.json"))
os.makedirs("raw_lines", exist_ok=True)
for i in range(len(meta)):
    if not os.path.exists(f"raw_lines/l{i}.wav"): shutil.copy(f"l{i}.wav", f"raw_lines/l{i}.wav")
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", f"raw_lines/l{i}.wav", "-af", CH, "-ar", "44100", "-ac", "1", f"_c{i}.wav"])
    x, sr = sf.read(f"_c{i}.wav")
    # 2026-12-17: lift the soft ending of the LAST word (up to +5 dB, towards 9 dB under the line's loudness) so "comment", "dust", "Earth" stay audible over the music
    ws = meta[i].get("words") or []
    if ws:
        q = int(0.01 * sr); n = len(x) // q; e = np.sqrt(np.convolve((x[:n * q].reshape(n, q) ** 2).mean(1), np.ones(6) / 6, mode="same")); ref = np.sqrt((e[e > 10 ** (-40 / 20)] ** 2).mean()) * 10 ** (-9 / 20)
        a0 = int(max(0, ws[-1][1]) * 100); gdb = np.zeros(n)
        for k in range(a0, n):
            if e[k] > 10 ** (-54 / 20): gdb[k] = np.clip(20 * np.log10(ref / e[k]), 0, 5)
        gdb = np.convolve(gdb, np.ones(7) / 7, mode="same"); x = x.copy(); x[:n * q] *= 10 ** (np.interp(np.arange(n * q) / q, np.arange(n) + .5, gdb) / 20)
    w = int(0.02 * sr); fr = x[:len(x) // w * w].reshape(-1, w); r = np.sqrt((fr ** 2).mean(1)); act = r[r > 10 ** (-45 / 20)]
    rms = np.sqrt((act ** 2).mean()) if len(act) else 1e-3; g = 10 ** (-20 / 20) / rms
    sf.write(f"l{i}.wav", np.clip(x * g, -0.98, 0.98), sr); os.remove(f"_c{i}.wav")
    print(i, meta[i].get("speaker"), f"{20 * np.log10(rms):.1f} dB -> -20.0 dB")
