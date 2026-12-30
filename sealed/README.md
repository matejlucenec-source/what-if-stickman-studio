# They Sealed the Door (owner chose the name 2026-12-28; the old StoryBox channel, 2 subscribers, English)
Idea: 100 people are locked in one place; a simulation with real numbers decides who is still standing. New place every week. Not yet in the calendar: waits for the owner's yes to the sample.
- `sim.py` decides the result (never written by hand); state assumptions in the script or description (the 20 t of food is one). `episodes/*.py` = script + shots, `*_sim.json` = result.
- Voice: workflow `sealed.yml` (Algieba, only for this channel) stores clips + word times in `voice/<episode>/`; then run the episode script again with that folder -> `sealed.json` (timed, with captions).
- Picture: `node build3d/render.js <sealed.json> <frames> --page sealed --ss 1` (scene `build3d/js/sealed.js`), sound + encode: `sealed/mix.py`. Brand: `brand.json`, `brand.py`.
- Rules: the hook in the first second; every video has a cause of defeat nobody expects (supermarket = air, not food); no blood, people only fall down; say "standing", never show suffering close up.

## Story rules (owner 2026-12-28 23:35: "make it viral, punchy from the start, great thumbnail, great script")
1. The viewer is IN the story: "you", one hero in an orange hoodie with the YOU arrow. Not a report about 100 people.
2. First frame = the frightened face with the light of the closing door on it; first sentence = the title. No intro.
3. New picture every 1.5-3 s; a turn in every sentence (food -> party -> it costs 10 hours -> candles go out -> airtight).
4. One visible, physical clue the viewer can understand himself (candles go out below about 16 % oxygen).
5. Real payoff with a number, then a last line that hurts ("It was never locked") and leads back to the first shot.
6. Every number comes from the simulation (`sim2.py`); assumptions stand in its header.
7. Thumbnail (`thumb.py`): face with both hands on the head left, people on the floor, full shelves, "DAY n" + yellow plate "n LEFT". Must not give away the reason (air).
Every Short also gets its own 1080x1920 cover (`thumb_short.json`); the 16:9 one is only for the long video.
Files of this version: `sim2.py`, `episodes/supermarket2.py`, `thumb.json`.

## Owner 2026-12-30 on the plane episode: "úplne slabé" (picture, script and thumbnail). Binding from now on
- Before ANY new episode: read kreslene-videa/REPOZITARE.md + VIDEO_MAKER.md + ext/vyral-content-skills (hooks, Shorts) and
  nowmation/NAHLADOVKY.md; write 6-10 hooks in 3+ archetypes and score them; 3 thumbnail variants by the rules above (rule 7) and
  NAHLADOVKY (one huge subject + clear emotion, 1-3 words that open a question).
- The simple clay people of js/sealed.js / js/plane.js are NOT good enough. No more renders in this look. Next look: researched
  engine (real rigged characters, lighting, materials), 2-3 stills + 3 thumbnails to the owner FIRST, render only after his yes.
