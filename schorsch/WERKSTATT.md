# Schorsch: the workshop (valid from 31 December 2026, wins over everything older in README.md)

## The owner's requirements
- One figure that is always the same and can become popular: Schorsch, car mechanic, own small garage in a Berlin back yard.
- He is a complete know-it-all (Besserwisser): thinks he knows everything and is the best. In truth he is clumsy and wrong. All other mechanics are "Stuemper". He never apologises and is always proud of himself.
- Pattern: a customer comes with something small. He "repairs" it. "So. Dit waer's." - "Ist er repariert?" - "Nee. Jetzt isser richtig kaputt."
- Humour for adults: people talk dead serious, no props for children (no rubber duck, no taped mirror cabinet, no slapstick piles). Tape is only a detail in the background now.
- The strongest scene is the hook in the first seconds; it is broken off and gets its punch line at the end.
- Script first, the owner approves it, only then voices and picture. He judges the voice from a short sample before a whole video is made.
- No music, no silly sounds, no "Ick" ("ich" stays), Berlin dialect g -> j. Never a robotic voice. Never use the words "jut/juten" for "gut" next to a noun: the voice says it like "Jud-".
- Every customer opens with a sentence everybody knows. End on the last line, then black.

## Voices
- Schorsch = designed voice **S4b** in `voices.json` (chosen by the owner 31 Dec 01:15, "B"). Ben = Puck or a designed one. Customers: designed voices, one each.
- Models gemini-3.8-flash-tts (10 requests a day), then gemini-3.8-flash-lite-tts; `design.py`, one direction per line.

## The set (never changes)
- Back yard, open gate to the street on the left, brick garage with roll door, lift, work bench. Sign over the door: "KFZ-MEISTERBETRIEB SCHORSCH", below smaller "Der Beste in Berlin", and in tiny letters "(laut Schorsch)".
- Wall inside: twelve frames "Mitarbeiter des Monats", in every one of them Schorsch. Price board: "Reparatur 80 Euro/h, wenn Sie zuschauen 100, wenn Sie mithelfen 150". Calendar that stopped in 2019. Three customer cars that never left, weeds growing round the wheels.
- Cast: Schorsch (blue dungarees, mustard cap), Ben the apprentice (coffee, dry, sees everything), one new customer per episode.

## Episodes
1. "Im Arsch" (approved 31 Dec 01:36, `werk1_lines.json`): hook = driver, "Motor? Im Arsch." in jump cuts, "Ich wollte nur fragen, wo die Post ist." - "Die Post? Ooch im Arsch."; middle = squeaking car, Stuemper, under the car; end = "Aber der ist NEU!" - "Denn is er neu im Arsch." Pauses neither long nor extremely short.
Channel name: **Schorsch weiss Bescheid** (with sharp s: weiß).
2. "Nicht mein Auto": he lists proudly what he changed; "Das ist nicht mein Auto." - "Da ham Se aber Glueck jehabt." (liked by the owner)
Ideas kept: motorway phone call, left-over parts, guarantee up to the gate.

- Episode 1 done 31 Dec 02:10: genw.py + shotsw.js write page werkstatt; cut9 EP werk1 (first 'Stuemper' = the one from m10), makew.py, mixw.py, artw.py (channel art, covers). Handle free on YouTube 31 Dec: @schorschweissbescheid.
3. "Probefahrt" = episode 2 on air (approved 31 Dec 14:36): `werk2_story.json`, `makew2.py`, `mixw2.py`, cut9 EP werk2; song = own parody line "Bremsenlos durch die Stadt, weil der Schorsch keene Bremsen hat" (no foreign melody or lyrics). The owner wants good effects: smoke, sparks, flying boxes, police light, crash (pools in genw.py).
4. "Autodiagnose" = episode 3 (approved 31 Dec 20:52): `werk3_story.json`, `makew3.py`, `mixw3.py`. He smokes ("Erst ma eene roochen", owner wants it), calls others Stümper in every episode. Ben the apprentice is clever and dry, never stupid. No hitting things with a hammer or fist as a joke. The slow push-in on Schorsch + Ben (shots merk, drauch) is a favourite of the owner: he lays his own music over it on Instagram, so keep some seconds without much talk.
- In EVERY episode Schorsch gives Ben one piece of "wisdom" that is complete nonsense ("Merk dir dit, Junge ..."), with the slow push-in and a cigarette; Ben answers in one dry sentence (owner, 31 Dec 21:28).
- The first two seconds must be a strong moving picture with a reason to stay (owner about a blinking lamp: everybody swipes on). Every "Stuemper" needs a person it is aimed at.
- Episode 4 NEW CUT (owner 1 Jan 2027, REZIA.md rules): voice B = designed S5kalt (Schorsch speaks naturally, explaining, emotion changes per line; never flat), new lines: bucket of screws ("Dit sind nur die unwichtijen..." pays off in the last line), the steering wheel as Ben's sausage tray (dashboard insert with a bare column), "Soll ick die Würstchen etwa in der Hand halten?", horn "Hupe jeht noch." Files: werk4m/erklaer/werk4n voices, `cut9.py <dir> werk4n`, `makew4n.py <dir>` -> werk4n.json, page werkstatt, `mixw4n.py`. build3d/people/mat/foto.png (the employee-of-the-month portrait) is now in git.
- Episode 4 on air = "Kuehlergrill" (approved 31 Dec 22:53): `werk4_story.json`, `makew4.py`, `mixw4.py`; the owner asked "do you find it funny yourself?" - judge every script honestly before showing it; what works: a tiny wish of the customer against total destruction, taking a word literally, dry politeness in a catastrophe, a last line that ties two earlier gags together.
- VOICES, hard rule after the owner's anger of 31 Dec 22:00: every speaker = ONE take of ONE model for the whole episode (no mixing of takes, never gemini-lite for Schorsch); directions are loud emotions ("outraged", "triumphant", "boasting"), never "dry", "slow", "smug" (they turn into whispering); run `takecheck.py` and look at EVERY line on its own (a file average hid a whispered "Stuemper"); reference requests: `werk3v_lines.json`, `werk3w_lines.json`. Hands and brows must play the emotion too.
- NO WHISPERING (owner, 31 Dec 07:24: everybody has to talk completely normally). Direction for every line starts with "normal full speaking voice, clear chest voice, loud enough for a noisy workshop, never whispering"; words like quiet, small, conspiratorial, shocked make the model whisper. Every cut line goes through `voiced.py`: below .5 it is recorded again.
