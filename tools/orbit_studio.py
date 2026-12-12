#!/usr/bin/env python3
"""Orbit Gossip Studio: records two Nuance Labs personas (nuancelabs.ai) reading an Orbit Gossip script, for a talking-head cut.

Run it on your own computer (Python 3.8+, no extra installs):
    python3 orbit_studio.py
It asks for your Nuance API key (nk_..., kept only in memory, never saved) and opens http://localhost:8765 in your browser.
Click "Record Sonia", wait until it finishes, then "Record Mira". Each one downloads a video (.webm) plus a .json with
the lines and timings. Send those 4 files back to Claude in the chat.

Why a local program: Nuance wants the API key on a server, never inside a web page, and the persona arrives as a live
video call. This script is that tiny server; your browser does the call and records it.
Beta plan: 10 free credits a day, one call at a time; each recording is one short call (2.5 minutes at most)."""
import getpass, json, os, sys, threading, urllib.request, urllib.error, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

API = "https://api.nuancelabs.ai"
PORT = 8765
KEY = os.environ.get("NUANCE_API_KEY") or getpass.getpass("Nuance API key (nk_...): ").strip()

PROMPT = ("You are {name}, a co-host of Orbit Gossip, a light-hearted comedy show that gossips about true space facts. "
          "Right now you are in a recording booth reading your script lines for a short video. Whenever you are asked to say a line, "
          "say exactly that line, word for word, in English, like you are chatting with your best friend on a video call: natural, warm, very expressive face and voice, "
          "real emotion (laugh, gasp, eye-rolls, smiles), then stop. "
          "Never add greetings, comments, questions or extra words, and never speak unless you are asked to say a line.")


def call(path, token, body=None, method=None, timeout=40):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(API + path, data=data, method=method or ("POST" if body is not None else "GET"),
                                 headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: return r.status, r.read()
    except urllib.error.HTTPError as e: return e.code, e.read()


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def send(self, code, body, ctype="application/json"):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
        self.end_headers(); self.wfile.write(body)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}") if n else None

    def do_GET(self):
        if self.path == "/": return self.send(200, PAGE.encode(), "text/html; charset=utf-8")
        if self.path == "/usage": return self.send(*call("/usage", KEY))
        if self.path.startswith("/transcript/"):   # timed words, ready shortly after the call ends
            return self.send(*call("/conversation/" + self.path.split("/")[2] + "/transcript", KEY))
        if self.path.startswith("/nuance/"):   # session-token calls, e.g. /nuance/conversation/{id}/events?after=0
            return self.send(*call(self.path[len("/nuance"):], self.headers.get("X-Session", ""), timeout=40))
        self.send(404, b"{}")

    def do_POST(self):
        b = self.body() or {}
        if self.path == "/token":
            pid, name = b.get("persona", "sonia"), b.get("name", "Sonia")
            return self.send(*call("/session-tokens", KEY, {"end_user_id": "orbitgossip-studio", "expressiveness": 2.0,
                                                            "personality": {"persona_id": pid, "system_prompt": PROMPT.format(name=name)},
                                                            "interface_setup": {"video": {"input": {"camera": False}}}}))
        if self.path.startswith("/nuance/"):
            return self.send(*call(self.path[len("/nuance"):], self.headers.get("X-Session", ""), b if b else {}))
        self.send(404, b"{}")


PAGE = r"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Orbit Gossip Studio</title>
<style>
body{margin:0;background:#120A2E;color:#fff;font:16px/1.5 system-ui,sans-serif}
main{max-width:1100px;margin:auto;padding:24px}
h1{margin:0 0 4px;font-size:34px;color:#FFE14D}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:20px;margin-top:18px}
.card{background:#3B1C7A;border:3px solid #FF3D9A;border-radius:18px;padding:16px}
textarea{width:100%;min-height:190px;box-sizing:border-box;border-radius:10px;border:0;padding:10px;font:15px/1.45 system-ui}
button{background:#FF3D9A;color:#fff;border:3px solid #FFE14D;border-radius:12px;padding:12px 18px;font-weight:700;font-size:16px;cursor:pointer;margin-top:10px}
button:disabled{opacity:.45;cursor:default}
video{width:100%;aspect-ratio:1;background:#000;border-radius:12px;margin-top:10px;object-fit:cover}
.log{font:13px/1.4 ui-monospace,monospace;background:#0b0620;border-radius:10px;padding:10px;height:150px;overflow:auto;margin-top:10px;white-space:pre-wrap}
small{color:#cdbfff}
</style></head><body><main>
<h1>Orbit Gossip Studio</h1>
<small>One line per row; [words in brackets] say how to deliver it and are not spoken. Record one persona at a time (your plan allows one call at a time). <span id="usage"></span></small>
<div class="grid">
 <div class="card"><b>Sonia — answers (the host)</b>
  <textarea id="t_sonia">[excited, spilling big news] This black hole sings. And NASA turned it into sound.
[mischievous, leaning in] Its outbursts send ripples through the hot gas around it.
[playful, proud] B-flat. Fifty-seven octaves below middle C.
[laughing a little] Way too deep for us. So NASA cranked it up fifty-seven octaves.
[offended, then laughing it off] Rude! Tomorrow on Space Scandals: the planet where a day beats a year. Meanwhile, Perseus? Still humming.</textarea>
  <button id="b_sonia">Record Sonia</button><video id="v_sonia" autoplay playsinline></video><div class="log" id="l_sonia"></div></div>
 <div class="card"><b>Mira — the curious one</b>
  <textarea id="t_mira">[shocked, laughing] Black holes eat stuff! Since when do they do karaoke? Is this a cartoon thing?
[teasing, curious] Okay, diva. What note?
[disbelief, laughing] Fifty-seven?! A piano only has about seven!
[deadpan, then grinning] Deepest voice in the universe, and nobody can hear it. Still more real than your face.</textarea>
  <button id="b_mira">Record Mira</button><video id="v_mira" autoplay playsinline></video><div class="log" id="l_mira"></div></div>
</div></main>
<script src="https://cdn.jsdelivr.net/npm/livekit-client@2.25.0/dist/livekit-client.umd.js"></script>
<script>
{
const LK = window.LivekitClient, enc = new TextEncoder(), dec = new TextDecoder();
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function usage(){ try{ const u = await (await fetch('/usage')).json(); document.getElementById('usage').textContent = 'Credits left today: ' + u.available_credits + ' of ' + u.limits.daily_credits + '.'; }catch(e){} }
usage();

async function record(pid, name){
  const btns = document.querySelectorAll('button'); btns.forEach(b => b.disabled = true);
  const logEl = document.getElementById('l_' + pid), vid = document.getElementById('v_' + pid);
  const log = s => { logEl.textContent += s + '\n'; logEl.scrollTop = 1e9; };
  const lines = document.getElementById('t_' + pid).value.split('\n').map(s => s.trim()).filter(Boolean);
  let room, rec;
  try {
    const tk = await (await fetch('/token', {method:'POST', body: JSON.stringify({persona: pid, name})})).json();
    if (!tk.token) throw new Error('token: ' + JSON.stringify(tk));
    const H = {'X-Session': tk.token, 'Content-Type': 'application/json'};
    const conv = await (await fetch('/nuance/conversation', {method:'POST', headers:H, body: JSON.stringify({timezone: Intl.DateTimeFormat().resolvedOptions().timeZone, max_session_seconds: 150})})).json();
    if (!conv.id) throw new Error('conversation: ' + JSON.stringify(conv));
    log('conversation ' + conv.id + ' — waiting for the persona…');
    let after = 0, ended = false, admitted = null;
    (async () => { while (!ended) { try {
        const r = await (await fetch('/nuance/conversation/' + conv.id + '/events?after=' + after, {headers:H})).json();
        for (const e of (r.events || [])) { after = e.id; if (e.type === 'admitted') admitted = e; if (e.type === 'ended') { ended = true; log('ended: ' + (e.reason || '')); } else log('· ' + e.type); }
      } catch (e) { await sleep(3000); } } })();
    for (let i = 0; !admitted; i++) { if (ended || i > 900) throw new Error('not admitted'); await sleep(100); }

    room = new LK.Room(); const live = []; let parts = [];
    const tracks = {};
    room.on(LK.RoomEvent.DataReceived, (payload, p, k, topic) => {
      if (topic === 'clock-sync') { const t1 = Date.now()/1000, m = JSON.parse(dec.decode(payload));
        if (m.type === 'clock_sync_ping') room.localParticipant.publishData(enc.encode(JSON.stringify({type:'clock_sync_pong', seq:m.seq, t0:m.t0, t1, t2:Date.now()/1000})), {reliable:true, topic:'clock-sync'});
        return; }
      if (topic !== 'nuance_live') return;
      const e = JSON.parse(dec.decode(payload));
      if (e.type !== 'message.part') { live.push(e); return; }
      if (e.index !== parts.length) { parts = []; if (e.index !== 0) return; }
      parts.push(String(e.text)); if (e.index === Number(e.count) - 1) { live.push(JSON.parse(parts.join(''))); parts = []; }
    });
    room.on(LK.RoomEvent.TrackSubscribed, (track) => {
      tracks[track.kind] = track.mediaStreamTrack;
      if (track.kind === 'video') track.attach(vid); else { const a = track.attach(); a.style.display = 'none'; document.body.append(a); }
    });
    await room.connect(String(admitted.livekit_url), String(admitted.token));
    // a silent "microphone": the persona needs one to start, and we don't want it to hear the room
    const ac = new AudioContext(); const dst = ac.createMediaStreamDestination(); const g = ac.createGain(); g.gain.value = 0;
    const osc = ac.createOscillator(); osc.connect(g); g.connect(dst); osc.start();
    await room.localParticipant.publishTrack(dst.stream.getAudioTracks()[0], {source: LK.Track.Source.Microphone});
    const send = ev => room.localParticipant.publishData(enc.encode(JSON.stringify(ev)), {reliable:true, topic:'nuance_live'});
    const waitLive = async (type, ms) => { const end = Date.now() + ms; while (Date.now() < end) { const i = live.findIndex(e => e.type === type); if (i >= 0) return live.splice(0, i + 1)[i]; await sleep(50); } return null; };
    if (!await waitLive('session.started', 90000)) throw new Error('the persona did not start');
    for (let i = 0; !(tracks.video && tracks.audio); i++) { if (i > 200) throw new Error('no video/audio from the persona'); await sleep(100); }
    log('recording…');
    const stream = new MediaStream([tracks.video, tracks.audio]);
    const mime = ['video/webm;codecs=vp9,opus', 'video/webm;codecs=vp8,opus', 'video/webm', 'video/mp4'].find(m => MediaRecorder.isTypeSupported(m));
    const chunks = []; rec = new MediaRecorder(stream, {mimeType: mime, videoBitsPerSecond: 6000000}); rec.ondataavailable = e => e.data.size && chunks.push(e.data);
    const T0 = performance.now(); rec.start(1000);
    await send({type:'session.floor.hold', reason:'Wait for the next script line.', ends_on_speech:false});
    await sleep(1500);
    const out = [];
    for (const raw of lines) {
      const m = raw.match(/^\[([^\]]*)\]\s*(.*)$/); const how = m ? m[1] : 'lively'; const ln = m ? m[2] : raw;
      live.length = 0; const t_send = (performance.now() - T0) / 1000;
      await send({type:'response.create', response:{instructions: 'Delivery: ' + how + '. Say exactly this script line, word for word, and nothing else (the delivery note is not spoken): "' + ln + '"'}});
      let said = '', done = null; const end = Date.now() + 40000;
      while (Date.now() < end && !done) { while (live.length) { const e = live.shift();
          if (e.type === 'session.output_transcript.delta') said += e.delta || '';
          else if (e.type === 'session.output_audio.done') { done = e; break; }
          else if (e.type === 'error' || e.type === 'session.closed') log('! ' + JSON.stringify(e).slice(0, 200)); }
        await sleep(40); }
      const t_done = (performance.now() - T0) / 1000;
      out.push({line: ln, said: said.trim(), send: +t_send.toFixed(3), done: +t_done.toFixed(3), reason: done && done.reason});
      log('✓ ' + said.trim());
      await sleep(2500);   // quiet "listening" footage between lines
    }
    log('recording 10 s of listening…'); await sleep(10000); rec.stop(); await new Promise(r => rec.onstop = r);
    await send({type:'session.close'}); await sleep(1200); await room.disconnect(); ended = true;
    let words = null; for (let i = 0; i < 10 && !words; i++) { await sleep(2000); try { const r = await (await fetch('/transcript/' + conv.id)).json(); if (r && (r.turns || r.transcript || r.items)) words = r; } catch (e) {} }
    const ext = mime.includes('mp4') ? 'mp4' : 'webm';
    dl(new Blob(chunks, {type: mime}), pid + '.' + ext);
    await sleep(1500);   // browsers block a 2nd instant download; space them out
    dl(new Blob([JSON.stringify({persona: pid, name, mime, lines: out, transcript: words}, null, 1)], {type:'application/json'}), pid + '-lines.json');
    log('done — saved ' + pid + '.' + ext + ' and ' + pid + '-lines.json to your Downloads.');
  } catch (e) {
    log('ERROR: ' + (e && e.message || e));
    try { if (rec && rec.state !== 'inactive') rec.stop(); if (room) await room.disconnect(); } catch (_) {}
  }
  btns.forEach(b => b.disabled = false); usage();
}
function dl(blob, name){ const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.append(a); a.click(); a.remove(); }
document.getElementById('b_sonia').onclick = () => record('sonia', 'Sonia');
document.getElementById('b_mira').onclick = () => record('mira', 'Mira');
}
</script></body></html>"""

if __name__ == "__main__":
    st, b = call("/usage", KEY)
    if st != 200: sys.exit(f"That key didn't work ({st}): {b[:200]!r}")
    print("Key OK. Credits left today:", json.loads(b).get("available_credits"))
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    url = f"http://localhost:{PORT}"
    print("Studio running at", url, "— leave this window open; press Ctrl+C to stop.")
    threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
