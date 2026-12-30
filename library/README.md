# Orbit Gossip library — how it works (Bidhan 2026-12-30)

Everything made for the channel, sorted so it can be pulled out later:

| Folder | What is in it | Made by |
|---|---|---|
| `stories/` | one file per video: the spoken script + its full LOG.md entry (topic, facts, sources, voices, format, post ids, credits) | `tools/build_library.py` (verbatim copy) |
| `prompts/` | one file per video: exactly what was sent to ElevenLabs (model, voices, settings, every line with its emotion tag), on-screen caption text, and the platform captions when `videos/NNN-captions.json` exists | `tools/build_library.py` |
| `renders/NNN/` | `contact.jpg` (4 frames of the finished video) + test stills from the daily run (`st*.jpg`) | build_library.py + the daily run |
| `concepts/CONCEPTS.md` | ideas and formats for later, each with a status: idea / planned / used / dropped | written by hand, never generated |
| `INDEX.md` | one row per video with links to all of the above | `tools/build_library.py` |

## No-hallucination rules
1. The library is **generated from the real files** (LOG.md, `videos/NNN-script.json`, `videos/NNN-captions.json`, the mp4s). Nothing in `stories/` or `prompts/` is retyped or summarised. To fix something, fix the source and re-run `python tools/build_library.py`.
2. Facts, decisions and past choices are read **from these files**, never from chat memory (chat memory gets compressed; files do not).
3. Every fact keeps its source link (in the LOG entry). A fact without a source is not used.
4. Nothing is deleted. Old ideas or rules are marked `dropped` / `superseded` with a date, so the history stays.
5. Older videos (001–033) keep their original files where they were (`videos/`, `pipeline/`, LOG.md); the library links to them instead of moving them, so the daily routine and old render code keep working.

## Daily run (PLAYBOOK step)
After logging the video: save the scheduled captions as `videos/NNN-captions.json`, copy the test stills to `library/renders/NNN/` (half size), add any new idea to `concepts/CONCEPTS.md`, run `python tools/build_library.py`, commit.
