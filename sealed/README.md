# They Sealed the Door (owner chose the name 2026-12-28; the old StoryBox channel, 2 subscribers, English)
Idea: 100 people are locked in one place; a simulation with real numbers decides who is still standing. New place every week. Not yet in the calendar: waits for the owner's yes to the sample.
- `sim.py` decides the result (never written by hand); state assumptions in the script or description (the 20 t of food is one). `episodes/*.py` = script + shots, `*_sim.json` = result.
- Voice: workflow `sealed.yml` (Algieba, only for this channel) stores clips + word times in `voice/<episode>/`; then run the episode script again with that folder -> `sealed.json` (timed, with captions).
- Picture: `node build3d/render.js <sealed.json> <frames> --page sealed --ss 1` (scene `build3d/js/sealed.js`), sound + encode: `sealed/mix.py`. Brand: `brand.json`, `brand.py`.
- Rules: the hook in the first second; every video has a cause of defeat nobody expects (supermarket = air, not food); no blood, people only fall down; say "standing", never show suffering close up.
