# Photoreal sample 001: the dust devil that ate a dust devil
Framework: nature documentary (hushed narrator + whispering cameraman). Made 2026-12-29 for Bidhan to watch. **Not posted, not scheduled.**
Not one of the planned 034-039 topics, so the daily run's plan is unchanged (036, the black hole nature documentary, is still free).

## Facts and where they were checked
| Line | Fact | Source |
|---|---|---|
| 210 ft wide, at least 1,300 ft tall | 65 m wide, at least 400 m tall | NASA image caption PIA26528 |
| 16 feet across | the small one was roughly 16 ft (5 m) wide | PIA26528 |
| warm ground, rising air, spin | how dust devils form | NASA/JPL news, 3 Apr 2025 |
| caught on camera | 21 navigation camera frames, 25 Jan 2025, about 0.6 mi (1 km) away, rim of Jezero Crater | PIA26528 |
| live about ten minutes | Mark Lemmon, Space Science Institute | NASA/JPL news, 3 Apr 2025 |
| the dust joins the sky | dust devils put roughly half the dust in Mars's air | NASA/JPL news, 3 Apr 2025 |
| a real one, recorded on Mars | first dust devil sound, SuperCam microphone, 27 Sep 2021 | PIA25657 |

"Hunting", "eat" and "hungry" are the documentary joke. NASA's own words are "consuming" and "eating its own".

## What is real and what is made
- REAL footage: NASA's 21-frame time-lapse of the event (PIA26528), and colour dust devil footage from sol 148 in NASA's Mars Report of 22 Jun 2022. Its sky is warmed to match the other shots.
- REAL sound: NASA's recording PIA25657, in the "recorded on Mars" shot only. That shot's picture is from another day and says so on screen.
- REAL photos: rover selfies PIA26574 (with a real dust devil behind it), PIA26344, PIA24542.
- ILLUSTRATION, tagged on screen: the colour dust devils in the wide shots, drawn by pipeline/dustdevil.py over real Mars panoramas PIA24663, PIA25736 and PIA26373, and one behind the rover in PIA24542.
- In every upright frame the sky above the photo is continued upwards, and the ground under the two video clips is continued downwards.
- Voices: free kokoro voices (bm_george, af_nicole). No ElevenLabs credits used. Wind, boom and whoosh come from the How On Earth sound library.

## Credits
NASA/JPL-Caltech (Perseverance) · NASA/JPL-Caltech/ASU/MSSS (panoramas) · NASA/JPL-Caltech/MSSS (selfies) · NASA/JPL-Caltech/SSI (dust devil footage) ·
sound NASA/JPL-Caltech/LANL/CNES/CNRS/INTA-CSIC/Space Science Institute/ISAE-Supaero

## Rebuild
Work dir with im/ (NASA originals by PIA number), rv/ (26528.gif, 25657.wav, wind.mp4 = the Jun 2022 Mars Report), models/ (kokoro) and script.json:
`vo.py`, `render.py plates`, `render.py part k 4` (k = 0-3, side by side), `mix.py`, `render.py join out.mp4`
