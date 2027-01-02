# Orbit Gossip — PLAYBOOK (read fully every run, follow exactly)

> **BIDHAN 2027-01-02 (live): FIND GEMS YOURSELF + ROUTES IN 3-D. READ FIRST**
> 1. A Nepali page with 24K followers gets 1-2 million views by drawing one real road over 3-D land. Space version to test once this week: a rover's real drive on real Mars land, line drawing itself, mile counter, one twist (sources: NASA/JPL rover location data and HiRISE or MOLA height; open them first, never invent a path). Tools: how-on-earth-videos pipeline/route3d.html and example_route3d_047.py.
> 2. Gem hunt every Tuesday and Friday run: same test and table as how-on-earth-videos library/GEMS.md, space formats only. Log "Gem hunt: <found or nothing>". Copy the mechanism, never the title, script or look. 3 videos, then decide on numbers.

> **FONT + BRAND (Bidhan live, 2027-01-02): Orbitron Black everywhere** ("7 is cool, please change in all"): titles, captions, tags, end card. engine.py now uses it by default (brand/fonts, OFL licence); OG_FONT=Poppins only to re-make an old video.
> Brand pictures: latest set = brand/v4/ (giant black hole with really bent light from pipeline/bhray.py, tiny real astronaut for scale; he asked for bigger, more exciting space). Waiting for his yes; until then the end card keeps logo_og.png. No pink microphone, no beak-like bubble. He uploads them himself (Metricool cannot).

> **NATURAL FREE VOICES, US/UK ACCENTS, NO DATING (Bidhan live, 2027-01-01) — NEWEST BOX, OVERRIDES everything below it.**
> His words: the voice sounded "over-excited, fake"; it must match the situation; no Australian accent unless the video is about Australia, use American and British; look at Blender, Omni and all free tools; replace ElevenLabs with a free tool if possible;
> there are tons of Claude credits and few ElevenLabs credits, so use Claude's effort generously; stop tying everything to dating (sports, nature documentary, news, weather and many more exist).
> 1. **VOICE = FREE, by default: `pipeline/tts_qwen.py`** (Qwen3-TTS, code + weights Apache-2.0, commercial OK, runs here, 0 credits, no login). Run `sh pipeline/setup_qwen.sh`, then `say`, `cut`, voice_polish.py, audio2.py. Ready voices in pipeline/voices_qwen/ (voices.json says who each one is);
>    add new ones by writing a direction (age, accent, job, mood, "not a presenter"). Order if it fails: ElevenLabs (max 600 credits, rules in the daily prompt), then kokoro. Log which one was used.
> 2. **DELIVERY FITS THE SCENE.** Act the situation, do not announce it: a tired border officer is dry, a wildlife narrator whispers, a news anchor is measured. Only sports may get loud, and it builds up naturally. Full stops instead of "!", at most ONE "!" a script, no [excited]/[laughs] tags,
>    ElevenLabs stability 0.5 (not 0.0). The joke lives in the words and the pause, never in shouting. This replaces "lively / energetic voice pair" everywhere, including the daily prompt.
> 3. **ACCENTS: American and British only.** Never Charlie (IKne3meq5aSn9XLyUdCD) or another Australian voice unless the topic is Australian. One American + one British voice is a good default: easy to tell apart.
> 4. **NO DATING / relationship angle, ever.** Rotate: sports · nature documentary · evening news · WEATHER FORECAST (new) · border security · true crime · press conference · courtroom · air-traffic control · cooking contest · podcast. Never the same one within 6 videos.
> 5. **BLENDER now works properly:** `uv venv -p 3.11 b && uv pip install -p b/bin/python "bpy==4.5.*" numpy` gives Blender 4.5 WITH a denoiser (the apt 4.0.2 has none). `pipeline/blender_rock.py` = photoreal tumbling asteroid / comet nucleus: ~12 s a frame at 720x1280, 12 samples, so a 3 s shot at 24 fps = ~15 min.
>    Render in the foreground in pieces of under 10 minutes (about 40 frames a call): a background job was stopped halfway on 1 Jan. Use it when no real footage of the thing exists; tag "3D illustration". Real NASA/ESA pictures still come first.
> 6. **OMNI (Google Flow, Gemini Omni video):** free accounts get 50 credits a day (720p = 3 credits a second, so about 16 s a day), but it needs Bidhan's Google login in a browser, so daily runs cannot use it. If he sends clips: AI label ON. Its commercial-use terms and watermark were NOT confirmed (Google's credit page does not say): check before use.
> 7. **YOUTUBE TIME: 19:45 Sydney** (Instagram 11:00, Facebook 13:00 unchanged) until the upload-quota error stops. It hit the 11:00 posts of 30 Dec (031) and 1 Jan (033). Challenger days: Instagram + Facebook 09:00, YouTube stays 19:45.
> 8. **Claude effort: be generous** (more stills, more takes of the free voice with other seeds, re-render until clearly better). ElevenLabs: save it.

> **FREE APPS WITHOUT ASKING + EARNING (READ FIRST)**
> Bidhan 2026-12-30: "use the free apps yourself; ask me only if you need my permission, otherwise do it. I need to earn money soon."
> 1. **Free tools:** use any free tool that works from the workspace without asking (3-D tools, Pixabay, NASA, Commons, kokoro), after opening its licence page and confirming commercial use. Log tool + licence.
>    Ask him only for: a login or new account, accepting terms, or money. Google Flow needs his login in Chrome, so daily runs do not use it; if he sends clips, AI label ON.
> 2. **Money facts (checked 2026-12-30, support.google.com/youtube/answer/12843009):** YouTube fan funding = 500 subscribers + 3M Shorts views in 90 days or 3,000 long-video hours in a year. Ads from 1 Feb 2027 =
>    1,000 subscribers + 20M Shorts views in 90 days or 8,000 hours. Facebook Content Monetization = invite-only, no published follower number. Facebook Stars = 500 followers held 30 days (third-party guides).
> 3. **Every run, log followers vs 500** on Facebook and YouTube and which video brought new ones. Followers are the target now, not only views: one clear reason to follow (the next episode) in every ending.
> 4. Affiliate links: only after he has signed up himself and given the link; always disclosed. Never buy followers, never like/follow-for-follow, never promise him income.
> 5. **Start 29 Dec:** YouTube 28 subscribers (9 on 1 Dec), Facebook 38. YouTube is this channel's strongest place: give its title and first frame the most care.
> 6. **BLENDER, no login needed (Bidhan 2026-12-30: "an option you can run yourself, without asking me").** `apt-get update && apt-get install -y --no-install-recommends blender` (4.0.2, Cycles on CPU, no denoiser).
> Example: pipeline/blender_ocean.py (realistic sea at low sun). Stills tested; a full clip is NOT tested yet. Slow: ~33 s a frame at 540x960, ~85 s at 720x1280, so at most one 3-4 s shot a video, rendered at 540x960 or
> at 15 fps in the background, stills first. Keep the ocean resolution at 17 or lower (22 ran out of memory). What we render ourselves in Blender may be used commercially. If it could pass for real footage, tag it "3D illustration" on screen.
> **Hugging Face free AI video: does NOT work here (tested 30 Dec).** The connector is connected but refuses to run Spaces ("gradio=none"), and LTX-Video and Wan 2.2 both failed without an account. Do not spend time on it. Never use its Jobs, Sandboxes or paid GPUs: they cost money. Never create repos or upload there.

> **PHOTOREAL + NEW FRAMEWORKS (Bidhan 2026-12-29, live) — READ FIRST, OVERRIDES every older look / format rule below. Applies from 034.**
> His words: "Use photo realistic images and videos, learn from the latest how on earth… don't only focus on the dating app thing… it is starting to become
> a little bit irritating and cliche. There are multiple frameworks you can try, like podcast, sports, the National Geographic, and Crime Patrol, and Border Patrol, and politics."
> 1. **PICTURE:** full-frame REAL NASA/ESA video first (images-api.nasa.gov media_type=video), then real photos with a slow camera move, then a photoreal planet from a real
>    surface map. NO cartoon eyes, mouths, faces, gloves, props or stickers on planets. At most ONE graphic on screen besides captions + badge. Hold a strong shot 2.5-4 s and keep it moving.
> 2. **TOOLS (new):** pipeline/cine.py (from How On Earth: dolly, clip, dust, grade, words) and pipeline/photoplanet.py (ray-traced planet from a real map, real lighting,
>    can stretch). Reference shot: pipeline/proof_034.py. Small clean white captions. Slow NASA clips to ~0.6x; recolour a changing Sun clip to one gold.
> 3. **NO DATING:** no dating apps, exes, crushes, breakups, red flags or "relationship" jokes in script, screen or caption.
> 4. **ROTATE FRAMEWORKS, never the same one within 6 videos (log it):** sports commentary · podcast · nature documentary · true-crime investigation · border security
>    · political press conference · courtroom · breaking news · air-traffic control · cooking contest. The framework drives the WHOLE script (its phrases, pacing, sound),
>    it is not just a title card. Parody the genre only: no real show names, logos, catchphrases, presenters, politicians, parties, countries or nationalities. Border = planets and comets only.
> 5. **REALISTIC PEOPLE:** only if they truly look real (eyes, nose, ears, skin, hands, lip movement). Generated with the ElevenLabs connector's image/video tools if connected, original
>    faces only, never a real person. If they look fake: do NOT use them, use real footage. Any video with a realistic AI person or scene has the AI label ON (TikTok isAigc, Instagram
>    isAiGenerated, YouTube isAiGeneratedContent) + "Some scenes are AI-generated." in every caption. A photoplanet shot gets a small "Illustration" tag on screen.
> 6. **CREDITS:** ElevenLabs is shared by THREE pages (Orbit Gossip, How On Earth, Aang Ko Bhaisi): fair share = credits left / days to reset / 3 (replaces the "/ 2" below). Check the live
>    balance first. AI image/video only from what is left after 900 x days-to-reset is kept for voices. Never buy credits.
> 7. **UNCHANGED:** 30-40 s, two ElevenLabs voices with matching energy, every fact verified, posting slots, TikTok pause.
> 8. **MEASURE:** compare 034-039 with 026-033 on IG skip + avg watch and YT views; report to Bidhan after 039.

> **FREE 3-D PHOTO SHOTS, LESS ELEVENLABS (Bidhan 2026-12-30: "don't use too much elevenlabs... use as many Claude credits as possible... make the videos more captivating"):**
> 1. Put the effort into the picture: more test stills, better NASA footage, more checks and re-renders. ElevenLabs: aim ~450 credits a video, hard stop 600, one take, regenerate single lines only, no AI shots.
> 2. `pipeline/depth3d.py` turns one real photo into a moving 3-D shot (free, CPU). Best on rover ground, craters, dunes, rockets, spacecraft: strength 0.6-0.9. Tested on NASA PIA19397 (Mars): clean.
>    Crop out black mosaic borders first. Not for planets, stars or nebulae in black space (depth there is a guess, so it would look wrong): use photoplanet.py or real NASA video. Watch every clip.
> 3. Only Depth Anything V2 SMALL is free for commercial use; never Base/Large. No free-tier Kling/Hailuo/Pika clips (watermark or non-commercial).
> 4. Log which videos use it; compare IG skip + avg watch after 6. Untested so far: don't claim it works.

> **LIBRARY (Bidhan 2026-12-30): every run, after LOG.md:** save the exact scheduled captions as `videos/NNN-captions.json` (instagram/youtube/facebook: post_id, time, title, text,
> first_comment, tags), copy the test stills to `library/renders/NNN/` (half size), add new ideas to `library/concepts/CONCEPTS.md` (status idea/planned/used/dropped, never delete),
> run `python tools/build_library.py`, commit. Read past facts/decisions from library/ + LOG.md files, never from chat memory. See library/README.md.

> **TIKTOK PAUSED (Bidhan, 2026-12-16: "Leave tiktok for now" -> confirmed "Pause posting").** Do NOT schedule any TikTok post (new video or backlog) and don't raise the 0-views
> or 09:00-slot questions again until Bidhan says to resume. Daily videos go to Instagram, YouTube and Facebook only.
> All waiting TikTok posts are DRAFTS in Metricool (ids in LOG, 2026-12-16) — never publish them without his OK. When he resumes: they need new future dates.
> Before the pause the plan was: new video 13:00 Sydney + one older video 09:00 Sydney per day. 004's old draft 446143566 is a duplicate — never publish it.

> **WHAT IF? POV (Bidhan 2026-12-12):** one test POV made (pov001, Jupiter, posts Wed 16 Dec). Make NO more POVs until its numbers are in and Bidhan
> decides (LEARNINGS ACTION: compare ~2–3 days after posting and report to him). Daily runs keep making the normal 30–40 s video.

> **NUANCE LABS SCRAPPED (Bidhan, 2026-12-12: "sound is all over the place, sync issues… scrap this idea completely").** Keep the ElevenLabs two-voice model.
> Never use Nuance personas or tools/orbit_studio.py again unless Bidhan asks.

> **VIEWS-CEILING RULES (Bidhan 2026-12-01: "videos getting stuck at 309… change the rules if need be") — these OVERRIDE older length rules below:**
> - Length **30–40 s total** incl. a **1.5 s** end card (was 50–60 s). Script **~450–550 spoken characters**, 7–9 lines; cut setup/intro lines, never the payoff.
> - **Hook = frame 0:** the real image already on screen, big, with the shocking claim sticker (≤4 words, e.g. "SATURN FLOATS?!") visible at 0.0 s;
>   first visual change by 0.6 s; no slow intro line ("It's Planet Reviews…" goes on screen as a banner, not spoken).
> - **No dead air:** "tail" 0.08, no [laughs] lead-ins longer than 0.3 s, visual change every 1.5–2 s.
> - The series name + tomorrow's promise go in ONE short spoken line near the end; loop line stays.
> - Track per post (LEARNINGS slot table): IG reel skip rate (IGRE30), view rate (IGRE28), avg watch (IGRE24) and avg watch ÷ length;
>   FB avg watch (FBRE13); YT daily views/subs (YTEV02/YTEV01). Goal: IG skip < 30 %, avg watch > 50 % of length.
> - Re-evaluate after 4 videos on the new rules (by ~2026-12-05): if views still stall ~300, test Instagram TRIAL_REEL for a 2nd cut.

**Niche:** space, but make it gossip. Wild TRUE stories about planets, stars, moons, black holes, space missions and
astronauts' daily life, told as a celebrity-gossip show about space objects. 50–60 s Shorts/Reels/TikToks, faceless (Bidhan 2026-11-28; videos 001–003 stay as made).
**Owner:** Bidhan (Sydney time). Sister channel of How On Earth (natural wonders / mega-builds) — never cover Earth
landmarks, geography or mega-builds here.
**Goal:** grow to real income (platform payouts + sponsors/affiliates: telescopes, astronomy apps, learning apps, books).

## Accounts
| Platform | Handle | Link |
|---|---|---|
| YouTube | @orbitgossip | https://www.youtube.com/@orbitgossip (channel UCMAx70rfpCAMxxD13uToIYQ, Brand Account under Bidhan's Google login) |
| Facebook | Orbit Gossip (Page) | https://www.facebook.com/profile.php?id=61597052756928 |
| Instagram | @orbit.gossip | https://www.instagram.com/orbit.gossip |
| TikTok | @orbit.gossip | https://www.tiktok.com/@orbit.gossip |
- Metricool brand **Orbit Gossip, blogId 8377975** (How On Earth is blogId 8221611 — never post Orbit Gossip there).
- Email for IG: orbitgossip@gmail.com (NOT the TikTok login — Bidhan 2026-11-29; TikTok login still to be confirmed). GitHub repo: beedangsb123/orbit-gossip-videos (public; NEVER commit keys).
- Every profile links to the other three (done 2026-11-26). Keep it that way.

## Bidhan's rules
- Never wait for approval to post; DO send him each finished video in the chat (SendUserFile). Push-notify only on problems.
- **ElevenLabs credits:** before generating, check credits. If they are too low for today's script (or the API fails),
  push-notify Bidhan ("ElevenLabs credits low/out — X left") AND tell him in the message; then render with the free
  kokoro voice (pipeline/tts_kok.py) so the day isn't missed. The key is shared with How On Earth (Starter plan,
  40,000 characters/month, resets monthly). Keep scripts ~850–1,000 characters (50–60 s videos).
- Don't spend money, change account settings or run ads without asking.
- **Cross-promotion (Bidhan 2026-11-26):** occasionally (1–2x/week, not daily) Orbit Gossip promotes How On Earth and
  vice versa — **same platform only**: Facebook→Facebook Page, Instagram→**@thehowonearth** (renamed from @howonearth2026 — Bidhan 2026-12-12; the daily task prompt still says the old handle: ignore it), TikTok→@the.how.on.earth,
  YouTube→How On Earth channel. Do it as a pinned/first comment or one line in the caption ("Like Earth's wonders too?
  Follow @…"), never a whole video. Log the date in LOG.md so it stays occasional.

## FUN FIRST (Bidhan's strongest feedback on How On Earth: "there is no fun in this video")
- Format: a gossip show about a space object. F = gossip host who spills the facts; M = the big REACTOR who gets the
  punchlines (sarcasm, disbelief, laughs). ~1 laugh every 8–10 s, callback joke at the end, loop ending back to the hook.
- Never one host explaining for 4+ lines. Jokes about the object/physics/situation — never about people, cultures,
  religions or accents; no real public figures.
- Change the FORMAT every video, keep the brand: tabloid exposé, "real or fake?", star ratings /
  reviews, red-carpet arrivals, breaking-news desk, "who wore it better", horoscope parody, "press the button" what-if.
  NEW IDEA (Bidhan 2026-12-12, "one with corporate jargon, that would be fun"): **corporate-jargon format** — the space object talks like a manager
  (e.g. the Moon "quiet quitting" Earth at 1.5 in/yr, Jupiter "circling back" on Galileo's 58-minute "meeting", Saturn "rightsizing" its rings, a black hole
  "absorbing headcount"). Use it in an upcoming daily 30–40 s video (facts stay exact; jargon only in the jokes). Not a separate extra video.
- Recurring series (subscriber conversion — Shorts series convert far better): "Planet Reviews", "Space Scandals",
  "Real or Fake?". Put the series name on screen; at the end promise tomorrow's topic ("Tomorrow: the planet made of
  diamonds. Follow so you don't miss it.") — never ask to subscribe in the first 3 s.
- Banned lazy openers: "Wait", "Hang on", "Hold on", "No way", "Okay, tell me".

## Voices (ElevenLabs eleven_v3 Text-to-Dialogue, stability 0.0) — pipeline/tts_el.py
- **VOICE POLISH (Bidhan 2026-12-12: some voices sounded crisp, others downgraded/unclear = not professional):** ALWAYS run pipeline/voice_polish.py in the work dir after
  tts_el.py and before audio2.py (same EQ/compression on every line + every line matched to the same speech level), and mux with `-af loudnorm=I=-14:TP=-1.5:LRA=9`.
  After tts_el.py check every line's first word starts at ~0.15 s in meta.json (0.0 = bad cut; v4 cutter fixed 2026-12-16).
  Keep tempo at 1.0 (shorten the script instead of speeding up). Don't re-edit already-made videos.
- Video 001 used Laura (F, FGY2WhTYpPnrIDTdsKH5) + Liam (M, TX3LPaxmHKxFdv7VOQHJ). Use a DIFFERENT lively pair each
  video (premade voices: Jessica cgSgspJ2msm6clMCkdW9, Sarah EXAVITQu4vr4xnSDxMaL, Alice Xb7hH8MSUJpSbSDYk0k2, Matilda
  XrExE9yKIg1WjnnlVkGX, Chris iP95p4xoKVk53GoZ742B, Charlie IKne3meq5aSn9XLyUdCD, George JBFqnCBsd6RMkjVDRZzb, Brian
  nPczCjzI2devNBz1zQrb, Will bIHbv24MWmeRgasZH58o, Eric cjVigY5qzO86Huf0OWal…). Avoid deadpan-only pairs.
- Set "voices": {"F": {"el": id}, "M": {"el": id}} in the script; only real v3 tags via emotions: excited, surprised,
  curious, playful, sarcastic, laughs, mischievous, whispers, sighs.
- Caption words must match spoken words 1:1 (write "Sixty-three light-years" ↔ "63 LIGHT-YEARS"). Numbers spoken as words.
- Fit 50–60 s total (incl. 2.4 s end card; Bidhan 2026-11-28): use "tail": 0.12, "tempo" ≤ 1.08, and "drop" for lines to cut (no extra credits
  with --reuse). Render code must use original line numbers (see render_001.py ORIG/META/ST handling).

## ElevenLabs — what the key can do (checked 2026-12-03, Bidhan: "check the new features… be mindful you are sharing with How On Earth")
- Plan: Starter, 40,000 credits/month, resets on the 21st (~20:53 Sydney); no overage/extension possible; 10 voice slots, instant voice cloning OK.
- **NEW: eleven_v4** ("fastest and most emotive", 94 languages) works with Text-to-Dialogue + /with-timestamps + v3 audio tags. Set
  `"model_id": "eleven_v4"` in the script JSON (tts_el.py reads it; default stays eleven_v3). **eleven_v4_turbo** costs 0.5x credits.
  Test 2026-12-03: two 40-char v4 dialogue calls cost 16 credits total.
- Also reachable on this plan: sound effects (/v1/sound-generation), music (/v1/music), voice design (/v1/text-to-voice/design),
  speech-to-text, audio isolation, dubbing. They spend the SAME shared credits — only use them when they clearly beat the free synth SFX/music.
- **CREDIT SHARING with How On Earth (binding):** before generating, compute fair share = credits_left ÷ days_to_reset ÷ 2. Orbit Gossip may
  use at most that per day (and never more than 400 per video). If a script would exceed it, shorten it or use eleven_v4_turbo.
  If the fair share is under 200/day use eleven_v4_turbo; under 100/day use kokoro and push-notify Bidhan. Log credits used AND left every run.
- Plan to A/B voices: 008 or 009 uses eleven_v4 (same rules otherwise); compare IG skip rate / avg watch vs v3 videos before switching for good.

## Look v1 "tabloid cosmos" (pipeline/render_001.py is the reference render)
- Nebula + parallax stars background (never flat dark — Facebook border check), hot-pink tabloid stickers with yellow
  outline, EXCLUSIVE starbursts, stamps, review/score cards, paparazzi-flash cuts, ORBIT GOSSIP pill badge at top.
- Palette: space #120A2E, purple #3B1C7A, pink #FF3D9A, cyan #3DF5FF, yellow #FFE14D. Caption accent #FF5FB0.
- Real imagery first: NASA images API (images-api.nasa.gov, public domain), NASA/ESA/Hubble/Webb (ESA = CC BY 4.0 → credit
  in caption and on-screen tag), Wikimedia Commons PD/CC. Every fact gets a small on-screen source tag.
- Frame 1 = most striking real image + ≤6 words; voice at 0.0 s; first visual change by 1.5 s; change every 2–3 s;
  visual beats keyed to word times with wt(line, word); captions in safe zone y≈1440.
- Music: audio2.py style "default" transposed +3, 112 bpm (different from How On Earth). Soft SFX only.
- Encode: 1080x1920, 30 fps, -b:v 5200k, < 90 MB; run check_edges.py (must PASS) and listen-check line lengths.

## Posting (Metricool brand 8377975) — 4 single-network posts at the same time
- **Audience focus: USA first, then UK/Canada/Australia/Europe (high-CPM).** Captions in US English (but keep metric +
  imperial where a number matters, e.g. "7,000 km/h (4,300 mph)").
- **Posting-time experiment (Bidhan 2026-11-26: "experiment with the right time", auto-upload, never ask him):** each daily
  run (starts ~15:53 Sydney) schedules its video for the NEXT Sydney day at the next slot in this rotation (track in LOG.md):
  | Slot | Sydney (AEDT) | US East / West | UK |
  |---|---|---|---|
  | A | 11:00 | 7 pm / 4 pm | midnight |
  | B | 13:00 | 9 pm / 6 pm | 2 am |
  | C | 09:00 | 5 pm / 2 pm | 10 pm |
  | D | 07:00 | 3 pm / noon | 8 pm |
  Video 001 = slot A (11:00 Fri 27 Nov = 7 pm ET US Thanksgiving). Rotate A→B→C→D. After 3 videos per slot, compare
  24-hour views AND new followers per platform (Metricool); then keep the best slot per platform (they may differ) and
  keep testing one challenger slot 1 day in 4. Re-check after US/AU daylight-saving changes (US: 8 Mar 2027; AU: 4 Apr 2027).
  Never two main videos on one Sydney day, never in the past.
  **FINAL SLOT PICK (2026-12-08, after 3 videos per slot A–C):** from video 013 on, post each video on the NEXT Sydney day with **Instagram + YouTube at 11:00 (slot A,
  7 pm ET)** and **Facebook at 13:00 (slot B, 9 pm ET)**. Every 4th video (016, 020, …) is the challenger: all three at 09:00 (slot C). Avoid 07:00 (slot D: worst on FB).
  Log per-platform times in LOG.md; re-check the pick every ~8 videos and after the US/AU daylight-saving changes.
  **IG TEST (2026-12-15):** 016 got 1,313 IG views at 09:00 Sydney, so 019 posts on Instagram at 09:00 (YT 11:00, FB 13:00). 020 = all at 09:00 (challenger). Then decide IG's slot from the numbers.
- TikTok: short caption + #fyp, tiktokData.title. Instagram: REEL, caption + #reels, firstCommentText = engagement question.
  Facebook: REEL + title + #facebookreels. YouTube: type short, title with #shorts, tags, category SCIENCE_TECHNOLOGY,
  madeForKids false. Captions open with a question, 1 emoji, the key number, 5–6 hashtags, image credit line.
- AI labels: off (nothing realistic is faked; voices narrate a comedy show). Never make realistic fake footage.
- Video hosted as public raw GitHub URL; confirm it returns 200 before scheduling.

## Facts
- Verify every number against NASA/ESA/JPL or peer-reviewed sources; prefer the exact source you tag on screen.
- No medical/financial advice, no tragedy-as-entertainment, no conspiracy "mysteries".
