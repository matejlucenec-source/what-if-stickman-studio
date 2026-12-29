# Schorsch (German comedy sample, owner said yes 2026-12-29; "use Panzertape")
Own figure, NOT a copy of "Eene roochen"/Heiko Kretschmar: Schorsch, an old Bavarian caretaker (white moustache, yellow bobble hat, teal dungarees), repairs everything with Panzertape: "Des hoit scho."
Rule of every joke: only the tape holds, everything around it falls apart. Frau Huber (curlers, pink dressing gown) is the voice of reason. HUD of our own: HAUS / PANZERTAPE bars, a verdict at the end.
- `*_lines.json` -> workflow `schorsch.yml` (Gemini TTS, acted dialect, small free quota: finished clips are kept) -> `voice/<episode>/`
- `make.py <voice dir>` times the shots -> `rohr.json`; picture `build3d/render.js ... --page schorsch`; sound + encode `mix.py`.
Not in the calendar yet, no channel name yet: waits for the owner.
