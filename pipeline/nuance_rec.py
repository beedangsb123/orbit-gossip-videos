"""Record a Nuance Live persona (Nuance Labs, docs.nuancelabs.ai) reading script lines, for a talking-head cut (added 2026-12-11, Bidhan's sample).
Joins the persona's LiveKit room as the 'user' with a silent mic, asks it to say each line with response.create, and records its video
(rawvideo -> persona.mp4 at 25 fps, wall-clock sampled) + audio (persona.wav, 48 kHz mono). Writes lines.json with each line's send/done
wall times (seconds from recording start) and transcript.json (Nuance's timed words).
API key: /home/claude/.nuance_key (NEVER commit it). Beta plan: 10 credits/UTC day, 1 conversation at a time.
STATUS 2026-12-11: the cloud workspace cannot carry the LiveKit media (WebRTC/TURN blocked) -> run it on a normal connection.
usage: python nuance_rec.py <persona_id> <name> <outdir> "line 1" "line 2" ..."""
import asyncio, json, os, sys, time, subprocess, urllib.request, urllib.error
import numpy as np, soundfile as sf
from livekit import rtc

API = "https://api.nuancelabs.ai"
KEY = open("/home/claude/.nuance_key").read().strip()
PERSONA, NAME, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
LINES = sys.argv[4:]
os.makedirs(OUT, exist_ok=True)
FPS = 25


def http(path, token, body=None, method=None, timeout=30):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(API + path, data=data, method=method or ("POST" if body is not None else "GET"),
                                 headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{path} -> {e.code}: {e.read()[:400]!r}")


PROMPT = (f"You are {NAME}, a co-host of Orbit Gossip, a light-hearted comedy show that gossips about true space facts. "
          "Right now you are in a recording booth reading your script lines for a short video. Whenever you are asked to say a line, "
          "say exactly that line, word for word, in English, with big, lively, playful gossip-show energy, then stop. "
          "Never add greetings, comments, questions or extra words, and never speak unless you are asked to say a line.")


async def main():
    tok = http("/session-tokens", KEY, {"end_user_id": "orbitgossip-studio", "personality": {"persona_id": PERSONA, "system_prompt": PROMPT},
                                         "interface_setup": {"video": {"input": {"camera": False}}}, "expressiveness": 1.4})
    st = tok.get("token") or tok.get("session_token") or tok.get("id")
    conv = http("/conversation", st, {"timezone": "America/New_York", "max_session_seconds": 150})
    cid = conv["id"]; print("conversation", cid, flush=True)
    loop = asyncio.get_running_loop()
    q = asyncio.Queue(); state = {"after": 0, "ended": False}

    def poll():
        fails = 0
        while not state["ended"]:
            try:
                r = http(f"/conversation/{cid}/events?after={state['after']}", st, timeout=30); fails = 0
                for e in r.get("events", []):
                    state["after"] = e["id"]; loop.call_soon_threadsafe(q.put_nowait, e)
                    if e["type"] == "ended": state["ended"] = True
            except Exception as ex:
                fails += 1; print("poll error", ex, flush=True); time.sleep(3)
                if fails > 8: state["ended"] = True
    loop.run_in_executor(None, poll)
    while True:
        e = await asyncio.wait_for(q.get(), 120); print("event", e["type"], flush=True)
        if e["type"] == "admitted": break
        if e["type"] == "ended": raise SystemExit("ended before admitted: " + json.dumps(e))

    room = rtc.Room(); T0 = [None]; live = asyncio.Queue()
    vid = {"last": None, "size": None, "proc": None}; aud = []

    async def video_task(track):
        async for ev in rtc.VideoStream(track):
            f = ev.frame.convert(rtc.VideoBufferType.RGBA)
            vid["last"] = bytes(f.data); vid["size"] = (f.width, f.height)

    async def audio_task(track):
        async for ev in rtc.AudioStream(track, sample_rate=48000, num_channels=1):
            if T0[0] is None: continue
            aud.append((time.time() - T0[0], np.frombuffer(bytes(ev.frame.data), np.int16).copy()))

    @room.on("track_subscribed")
    def _sub(track, pub, part):
        print("track", track.kind, part.identity, flush=True)
        if track.kind == rtc.TrackKind.KIND_VIDEO: asyncio.ensure_future(video_task(track))
        else: asyncio.ensure_future(audio_task(track))

    @room.on("data_received")
    def _data(pkt):
        try: msg = json.loads(bytes(pkt.data).decode())
        except Exception: return
        if pkt.topic == "clock-sync" and msg.get("type") == "clock_sync_ping":
            t1 = time.time(); pong = {"type": "clock_sync_pong", "seq": msg.get("seq"), "t0": msg.get("t0"), "t1": t1, "t2": time.time()}
            asyncio.ensure_future(room.local_participant.publish_data(json.dumps(pong).encode(), reliable=True, topic="clock-sync"))
        elif pkt.topic == "nuance_live":
            live.put_nowait(msg)

    # the admitted event carries the room url + token
    await room.connect(e["livekit_url"], e["token"])
    src = rtc.AudioSource(48000, 1); mic = rtc.LocalAudioTrack.create_audio_track("mic", src)
    await room.local_participant.publish_track(mic, rtc.TrackPublishOptions(source=rtc.TrackSource.SOURCE_MICROPHONE))

    async def silence():
        fr = rtc.AudioFrame.create(48000, 1, 480)
        while True: await src.capture_frame(fr); await asyncio.sleep(0.0)
    asyncio.ensure_future(silence())

    async def send(ev): await room.local_participant.publish_data(json.dumps(ev).encode(), reliable=True, topic="nuance_live")

    async def next_live(types, timeout=60):
        end = time.time() + timeout
        while time.time() < end:
            try: m = await asyncio.wait_for(live.get(), max(0.1, end - time.time()))
            except asyncio.TimeoutError: break
            if m.get("type") not in ("session.output_transcript.delta", "session.usage.updated"): print("  live", m.get("type"), str(m)[:160], flush=True)
            if m.get("type") in types: return m
        return None

    if not await next_live({"session.started"}, 90): raise SystemExit("no session.started")
    while vid["last"] is None: await asyncio.sleep(0.05)
    W, H = vid["size"]; print("video size", W, H, flush=True)
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"{OUT}/persona.mp4"], stdin=subprocess.PIPE)
    T0[0] = time.time(); rec = {"on": True}

    async def writer():
        n = 0
        while rec["on"]:
            target = T0[0] + n / FPS
            await asyncio.sleep(max(0, target - time.time()))
            if vid["size"] == (W, H): proc.stdin.write(vid["last"])
            n += 1
    wtask = asyncio.ensure_future(writer())
    await send({"type": "session.floor.hold", "reason": "Wait for the next script line.", "ends_on_speech": False})
    await asyncio.sleep(1.5)
    out = []
    for i, ln in enumerate(LINES):
        t_send = time.time() - T0[0]
        await send({"type": "response.create", "response": {"instructions": f'Say exactly this script line, word for word, and nothing else: "{ln}"'}})
        words = []
        end = time.time() + 40; done = None
        while time.time() < end:
            try: m = await asyncio.wait_for(live.get(), 1.0)
            except asyncio.TimeoutError: continue
            if m.get("type") == "session.output_transcript.delta": words.append(m.get("delta", ""))
            elif m.get("type") == "session.output_audio.done": done = m; break
            elif m.get("type") in ("error", "session.closed"): print("  live", m, flush=True)
        t_done = time.time() - T0[0]
        out.append({"line": ln, "said": "".join(words).strip(), "send": t_send, "done": t_done, "reason": (done or {}).get("reason")})
        print(f"line {i}: {t_send:.2f}-{t_done:.2f} said: {''.join(words).strip()}", flush=True)
        await asyncio.sleep(0.8)
    await asyncio.sleep(0.8)
    rec["on"] = False; await wtask; proc.stdin.close(); proc.wait()
    await send({"type": "session.close"}); await asyncio.sleep(1.5)
    await room.disconnect(); state["ended"] = True
    json.dump(out, open(f"{OUT}/lines.json", "w"), indent=1)
    # audio: place each 10 ms frame at its wall time
    total = max(t for t, _ in aud) + 0.1 if aud else 1
    buf = np.zeros(int(total * 48000) + 48000, np.int16); pos = 0
    for t, a in aud:
        s = max(pos, int(t * 48000) - len(a)); buf[s:s + len(a)] = a; pos = s + len(a)
    sf.write(f"{OUT}/persona.wav", buf[:pos], 48000)
    try: json.dump(http(f"/conversation/{cid}/transcript", KEY), open(f"{OUT}/transcript.json", "w"), indent=1)
    except Exception as ex: print("transcript", ex)
    print("usage", http("/usage", KEY).get("credits"))

asyncio.run(main())
