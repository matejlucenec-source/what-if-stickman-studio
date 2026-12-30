# Schorsch (German comedy sample, owner said yes 2026-12-29; "use Panzertape")
Own figure, NOT a copy of "Eene roochen"/Heiko Kretschmar: Schorsch, an old Bavarian caretaker (white moustache, yellow bobble hat, teal dungarees), repairs everything with Panzertape: "Des hoit scho."
Rule of every joke: only the tape holds, everything around it falls apart. Frau Huber (curlers, pink dressing gown) is the voice of reason. HUD of our own: HAUS / PANZERTAPE bars, a verdict at the end.
- `*_lines.json` -> workflow `schorsch.yml` (Gemini TTS, acted dialect, small free quota: finished clips are kept) -> `voice/<episode>/`
- `make.py <voice dir>` times the shots -> `rohr.json`; picture `build3d/render.js ... --page schorsch`; sound + encode `mix.py`.
Not in the calendar yet, no channel name yet: waits for the owner.

## Look, version 2 (owner 2026-12-29 18:16: "like those channels, real facial features for every figure")
World of a game of about 2002: few polygons, small photo-like textures, 540x960 picture enlarged without smoothing. Everything is our own: figures, place, HUD, jokes. Never build Heiko, his van or his props.
- Figures: `people/build.py <makehuman/data>` + `people/cast.py` (shape + painted skin, hair, cloth) -> `build3d/people/<name>.json/.png`. Base mesh, shapes, rig: MakeHuman, CC0 (clone github.com/makehumancommunity/makehuman). A new figure = one `build(...)` call in cast.py with its own face.
- Materials: `people/materials.py`. Loader + poses: `build3d/js/people.js` (`arm`, `rot`, `face`). Episode: `build3d/js/schorsch2.js`, page `--page schorsch2` (about 5 minutes for 27 s).

## Humour rules (owner 2026-12-29 18:37: "a much funnier scene")
1. A dull German routine (inspection, office, neighbour) taken dead seriously; Schorsch never notices that anything is odd.
2. Short dry sentences and silence. No music until the last third; the pause before the answer is the joke.
3. Escalate: every answer makes it worse, and an early detail pays off later (brakes "always" -> the inspector sticks -> he flies along).
4. One small sad visual gag in the middle (the nodding dachshund: "War."), one absurd picture at the end, a stamp as the last word.
Episode 2 "Hauptuntersuchung": `pruef_lines.json`, `make2.py`, `build3d/js/schorsch3.js` (page schorsch3), `mix2.py`. Inspector Kniesel is a figure of our own.

## Channel "Des hoit scho" (handle @DesHoitScho was free on YouTube and TikTok on 2026-12-29)
Opener = Schorsch's own cheap TV spot (`werbung_lines.json`, `make3.py`, page schorsch4, `mix3.py`): who he is, that he only owns tape, three before/after jokes, the two "happy customers" of the first episodes. No word "Werbung" on screen (looks like a paid-ad label). Pictures: `brand_*.json` + `brand.py`.
Order of upload: 1 opener (pinned, channel trailer), 2 Rohr, 3 Hauptuntersuchung.

## Look v3 + dialogue (owner 2026-12-29 20:38, example meisterbetrieb.hinners): the valid style
Sharp 1080x1920 picture, real skin photos (`people/skins`, MakeHuman CC0, from npm ara3d-data), faceted cloth, close faces from the side, a cut on every line (1-2 s), white captions with one orange word, light Berlin German everybody understands, no Bavarian. Schorsch is always the caretaker; tape at most 2-3 times per episode and only as a punchline ("too much tape", 20:36). Never use their figures, names or jokes.
Episode "Der Statiker": `statik_lines.json` (`"block": true` = one voice request per figure), `make5.py`, `build3d/js/schorsch5.js`, `mix5.py`. New figures: Ben the apprentice, Wendt the engineer. Teeth are hidden in this look (they poked through the lips).

## Valid concept (owner, 2026-12-29 evening)
First proposals, then production: never build an episode before he says yes to its script. He found "Der Statiker" not funny. What he liked: the misunderstanding with the legs, "vom Reiten" / "Is dit noch vom Pferd?", literal answers, tape in the leading part, short dry endings (no big catastrophe). Models: Leslie Nielsen (clumsy, dead serious) and the German work-site clips.
**Catchphrase in every episode: "Erst ma eene kleben."** (tape / slap: double meaning). Same figure, same job, his white van "SCHORSCH Hausmeisterservice, Klebt seit 1987".
Episode "Beim Waxing": `beene_lines.json`, `make6.py`, `build3d/js/schorsch6.js`, `mix6.py`. Tape material = `TAPE` in schorsch6.js (use this one). Photo surfaces: Poly Haven CC0 (npm fitout-assets). Cars: Polyfork, CC BY 4.0 -> description needs the line: "Car models: Polyfork (polyfork.dev), CC BY 4.0".

## Sound and voice (owner 2026-12-29 22:52, very angry about the first mix): binding
- NO music, no jingles, no cartoon noises, no alarms. Only what the scene itself makes; recordings in `sfx/` (CC0, npm game-sound-effects, @fastmotion/sfx, media-cut-workbench-sounds-sfx). Voices get the reverb of their room.
- VOICE CHOSEN BY THE OWNER (2026-12-30, sample 10 of 10): Schorsch = Gemini voice Algenib with the style text of `beene_lines.json` (light Berlin German, dry), NOT slowed, NOT lowered, NOT Saxon (the slowed Saxon version sounded like an idiot to him). Everybody in the episode speaks the same light Berlin German.
- `"judge": true` lets a listening model describe the voices (it also sees the text, so its dialect score is too kind).
- Real hairs, cloth band etc.: things must be recognisable at once.

## State 2026-12-30, 00:45 (owner: voice sample 10, "but an older man", "make the whole thing new and funnier, then part two")
- Episode 1 v3: `schorsch1_lines.json` -> workflow -> `voice/schorsch1` -> `make6.py voice` -> `waxing.json` -> page schorsch6 -> `mix6.py`. Picture ready.
- Episode 2 "Vorstellungsgespraech": `schorsch2_lines.json` -> `voice/schorsch2` -> `make7.py` -> `stelle.json` -> page schorsch7 -> `mix7.py`. Picture ready. (`build7.py` generated schorsch7.js once; edit the js directly now.)
- Schorsch is 74, white hair (cast.py). Only acted voices count (`"acted": true`): when the daily quota is empty the lines stay open, run the workflow again.

## Rules from 30 December (these win over older ones above)
- Schorsch is a worker of about 57 (60 at most). Voice: Gemini Algenib, light Berlin German, acted with emotions. Never a robotic voice: a missing line stays missing until the quota is back (9:00 Zurich).
- Every episode opens like a report: "Montag, elf Uhr. Wir wechseln 'ne Gluehbirne im Kosmetiksalon." with something absurd in the picture.
- He never makes mistakes ("Ick mach keene Fehler."). It was always the apprentice (Ben, "der Junge") or somebody else.
- A mix-up must be clear from the picture alone: she lifts HER leg, he points at the leg of the COUCH.
- No music, no silly sounds. Last words: "Erst ma eene kleben."
- `python3 schorsch/tight.py <voice dir> <out dir> .28` cuts dead air inside the lines; then make6/mix6 with the out dir.
- No red-white-black stripes on clothes.
- 30 Dec, second round ("Ick" is out): plain colloquial German, no dialect at all ("Ich mach keine Fehler.", "Erst mal eine kleben."). Scenes are recorded as real two-person dialogue (`"dialog": true` + `scenes` in the lines file), then cut by hand at the pauses (`cut8.py`).
- Look v4 (`schorsch8.js`): faceted low-poly bodies, cloth in big square texels (`px=9` in cast.py), sharp photo face, even cool light, surfaces reduced to 144 px. Schorsch = mustard knitted cap, blue dungarees, grey shirt. Files: salon_lines.json, make8.py, mix8.py.
- Voice chosen 30 Dec 10:55: sample 17 = Gemini **Zubenelgenubi**, more natural and with an accent -> clearly North German (Hamburg/coast), no "Ick", no dialect words nobody understands. Lines: salon3_lines.json, stelle3_lines.json. Quota for it is back every day at 9:00 Zurich.
- 30 Dec 15:30, the owner's word (wins over the North German note): clearly **Berlin dialect** (G -> J: janz, jrade, Jlühbirne; dit, wat, keene, eene, druff), but "ich", never "Ick". Voice Zubenelgenubi, recorded in ONE single take per episode (`salon4_lines.json`, `stelle4_lines.json`, scene "alles"), otherwise the voice changes from scene to scene. Cut with cut9.py.
- No couch rolling down the street. The couch collapses inside and the lamp falls on her head. The phone call goes to an old customer (Frau Krause, taped balcony, taped postman), not to his wife.
- Files: salon4 = make9/mix9/schorsch9.js, stelle4 = make10/mix10/schorsch10.js.
- Channel name chosen 30 Dec: **Schorsch klebt** (@schorschklebt), YouTube + Instagram + TikTok. Art: `art.py` (orange ground, headline = strips of silver tape, Anton). Stills: episode json with `"cover": "a"|"p"|"b"` (schorsch9) or `"k"` (schorsch10), no caps, mouth open.

## Rules from 30 December, evening (new salon episode, approved script "Wo Sie schon mal da sind")
- Structure he likes (eene_roochen): everyday job, tired dry narrator looking back ("Mein Fehler war: Ich hab mich umjedreht."), short lines, ONE sentence that comes back and flips ("Wo Sie schon mal da sind." / "Fuenf Minuten."). No gag piling, no inspecting the woman like a machine.
- The mix-up is SEEN: her leg and the crooked bed leg hang side by side in one picture, he holds the wrong one.
- Files: salon5_lines (Schorsch + customer, one take) + salon5b_lines (cosmetician, Ben), salon5_story, `cut9.py <dir> salon5`, `make11.py <dir>`, page schorsch11, `mix11.py <voice dir> <frames> <out>`. render.js skips frames that exist: delete them before a shot is rendered again. Always look at a dense sheet (every 18th frame), not only at single stills: faceTo follows the head and can run through the bed.
- people.js: Schorsch's left eye has its own lid (the reduced mesh has none there).

## Rules from 30 December, night (episode "Ach du Scheisse", salon6; replaces salon5, which the owner rejected)
- Core of the joke: she talks about HER leg, he about the leg of the little table; both stay dead serious. "Ach du Scheisse." is his line when he sees damage and it comes back at the end with the next customer. "Das hab ich vom Reiten." and "Sind die vom Pferd?" must stay.
- Comic cutting (rules read in github.com/2boysfromtown/claude-cuts, MIT, skill comedy-editing-timing): enter late, leave on the biggest laugh; every line of a dialogue one step closer, then a hard cut to a wide, silent shot; reaction right after the absurd line; nothing sounds on top of a punch line; scream cut off into silence; no caption hangs over into the next shot or shows the punch word early.
- Files: salon6_lines (take used: voice/salon6d), salon6b_lines (cosmetician, old man = Charon), `cut9.py <dir> salon6`, `make12.py <dir>`, page schorsch12, `mix12.py <voice dir> <frames> <out>`. Hand saw: sfx/saw1.mp3 (CC0, game-sound-effects). Check every take with f0: the model sometimes gives a line to the wrong speaker.

## 30 December, 23:30: what really works (research) and episode "idiot" (in work)
- The owner rejected salon6 after five seconds. eene_roochen works because the stories are situations every German knows, nobody tries to be funny, 15 to 30 seconds are enough, the phrase is one every customer or craftsman has said. No constructed mix-ups any more.
- Measured voice of the reference (his screen recording): median 138-165 Hz, melody 4.5-5 semitones, open and raspy (presence -7 dB, cepstral peak 13.5). Ours was deeper, duller, smoother and got extra bass in the mix: no bass boost any more (mix13). Closest Gemini voices: Rasalgethi, then Schedar, Orus, Umbriel, Algenib. We look for the same TYPE of voice, we never clone theirs.
- `takes.py` (workflow schorsch.yml when the json has "casts"): whole takes by several pairs of voices + ranking by a listening model (`urteil.txt`). Quota comes back at 9:00 Zurich.
- Episode: idiot_lines (casting), idiot_story, `gen13.py` writes page schorsch13 from schorsch12, `make13.py <voice dir>`, `mix13.py <voice dir> <frames> <out>`, `shots.sh <shot:fraction>` = test sheet.
- VOICES NOW (30 Dec, night): newest models gemini-3.8-flash-tts / -lite have their own quota (the old three were used up, so always look at ALL models first). Own designed voices in `voices.json`: Schorsch = **S1**, Frau Krause = **K2**; `design.py` with direction per line (`style`) and tags like <sigh>; several takes, cut with cut9 (EP 'idiot').
