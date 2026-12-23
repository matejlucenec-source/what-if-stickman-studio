# Generates house_steps_long.md / house_steps_short.md from one data source and prints word counts.
import re, sys, json
OUT = "/home/claude/what-if-stickman-studio/build3d/episodes/"

# (chapter_key, EN, SK, visual, label_en, label_sk)
LONG = [
# ---------------- HOOK
("hook", "Under the floor of a new house lies a shield against a radioactive gas.",
 "Pod podlahou nového domu leží štít proti rádioaktívnemu plynu.",
 "FRAME 0, mid-action: finished house sliced open at ground level (clean architectural cutaway). Camera already low, inside the floor build-up. Faint glowing particles (radon) rise from the soil and gravel and hit a black membrane under the slab; they spread sideways and stop. Red pulse on the membrane at the impact points. SFX hit at 0.0 s. Camera: fast push-in toward the membrane.",
 "RADIOACTIVE GAS", "RÁDIOAKTÍVNY PLYN"),
("hook", "Inside its walls, a hidden concrete belt holds the whole house together.",
 "V stenách sa skrýva betónový opasok, ktorý drží celý dom pokope.",
 "Whip-pan up the cutaway wall: clay blocks turn semi-transparent, revealing a continuous orange-lit reinforced concrete band (ring beam) running round the top of all walls. The band pulses once, the walls flex slightly outward and the band pulls them back. Camera: orbit 40° around the corner.",
 "HIDDEN BELT", "SKRYTÝ OPASOK"),
("hook", "And once the house is finished, you'll never see either of them.",
 "A v hotovom dome už ani jedno z toho nikdy neuvidíš.",
 "Plaster, facade render and floor tiles slide shut over the cutaway like doors closing; the house is a plain white family house again in afternoon light. Camera: pull back to a 3/4 wide.",
 "", ""),
("hook", "So let's build one, step by step, from an empty plot to the last coat of render.",
 "Tak si jeden postavme, krok za krokom, od prázdneho pozemku až po poslednú vrstvu omietky.",
 "Time-lapse in reverse: the house un-builds layer by layer down to a grassy empty plot with a fence and a site sign. Clouds race. Camera: fixed high 3/4 view.",
 "STEP BY STEP", "KROK ZA KROKOM"),
("hook", "At every step: what goes where, and what goes wrong without it.",
 "Pri každom kroku uvidíš, čo kam patrí a čo sa pokazí, keď to chýba.",
 "Split screen: left a correct wall corner (dry, even), right the same corner with a mould stain and a hairline crack. A small checklist icon ticks on the left. Camera: slow push-in on the split line.",
 "WHERE + WHY", "KDE + PREČO"),
# ---------------- CH1 PLOT AND FOUNDATIONS
("ch1", "Before anyone digs, a surveyor marks the corners of the house on the plot.",
 "Skôr než sa začne kopať, geodet vytýči na pozemku rohy domu.",
 "Close-up: a total station on a yellow tripod, its lens turning; cut to a reflector prism on a pole held over the grass; a red-and-white peg is hammered in at the corner. Camera: tripod-level close-up, then rack focus to the peg.",
 "SETTING OUT", "VYTÝČENIE"),
("ch1", "Wooden batter boards just outside the corners hold strings that show where every wall will stand.",
 "Drevené lavičky kúsok za rohmi držia šnúry, ktoré ukazujú, kde bude stáť každá stena.",
 "Wide: four L-shaped timber batter boards around the plot, taut orange strings stretched between them forming the house outline. Macro: a plumb bob hangs from the crossing of two strings exactly above the corner peg. Camera: crane down from high to string level.",
 "BATTER BOARDS", "LAVIČKY"),
("ch1", "Ideally, a technician also measures radon in the soil air, about eighty centimetres below the surface.",
 "Ideálne technik zmeria aj radón v pôdnom vzduchu, asi osemdesiat centimetrov pod povrchom.",
 "Grid of small flags across the plot; a technician drives a thin steel probe rod into the ground, a syringe draws soil air from the tip. Soil cutaway beside him shows the rod tip at 0.8 m with a dimension arrow. Camera: side cutaway, slow truck right.",
 "0.8 m", "0,8 m"),
("ch1", "Then the excavator digs the trenches for the foundations.",
 "Potom bager vykope ryhy pre základy.",
 "Close-up of an excavator bucket biting into soil right under the orange strings, clods falling; then a top view of the finished trench outline. SFX engine + soil. Camera: low angle at bucket, then top-down.",
 "TRENCHES", "RYHY"),
("ch1", "They must go below the depth where the ground freezes in winter: at least eighty centimetres, and in clay even more.",
 "Musia ísť pod hĺbku, kde v zime zamŕza zem: aspoň osemdesiat centimetrov a v íle ešte hlbšie.",
 "Soil cross-section: a blue icy band from the surface down to a dashed line marked FROST LINE; the trench goes below it. Dimension arrow 0.8 m, a second arrow on a clay layer 1.2 m. Camera: static diagram-like cutaway, slight drift.",
 "FROST LINE · min. 0.8 m", "NEZÁMRZNA HĹBKA · min. 0,8 m"),
("ch1", "Why? Frozen ground can lift the house in winter, and when it settles back, the walls crack.",
 "Prečo? Zamrznutá zem môže dom v zime nadvihnúť a keď si znova sadne, steny popraskajú.",
 "Demonstration with a ghost house on a too-shallow footing: ice crystals grow in the soil under it, the footing rises a few cm (exaggerated), then drops back; a zig-zag crack runs up the wall. Red X over the shallow footing. Camera: medium side view.",
 "FROST HEAVE", "MRAZ DVÍHA DOM"),
("ch1", "The trenches are filled with concrete: these are the foundation strips.",
 "Ryhy sa zalejú betónom: to sú základové pásy.",
 "Macro: grey concrete flowing from a mixer truck chute into the trench, slowly filling it; a worker vibrates it with a poker vibrator, air bubbles pop at the surface. Camera: low macro along the trench.",
 "FOUNDATION STRIPS", "ZÁKLADOVÉ PÁSY"),
("ch1", "On top, a ring of hollow formwork blocks is laid, reinforced with steel and filled with concrete up to floor level.",
 "Na ne sa z debniacich tvárnic vymuruje obvod, vystuží sa oceľou a zaleje betónom až po úroveň podlahy.",
 "Grey hollow shuttering blocks stacked dry on the strips, vertical and horizontal rebar visible through the hollows; concrete pumped in. Cutaway of one block with the steel inside. Camera: orbit around a corner.",
 "FORMWORK BLOCKS", "DEBNIACE TVÁRNICE"),
("ch1", "Inside, gravel is compacted layer by layer, and every pipe that will pass through the floor is laid before any concrete.",
 "Dovnútra sa nasype štrk, zhutní sa po vrstvách a ešte pred betónovaním sa uložia všetky rúry, ktoré budú prechádzať podlahou.",
 "A plate compactor vibrates over gravel (dust, rumble SFX). Then orange drain pipes and grey cable ducts are laid in the gravel and poke up where the bathroom and kitchen will be. Camera: top 3/4, slow push-in on the pipe stubs.",
 "GRAVEL · PIPES", "ŠTRK · RÚRY"),
("ch1", "On top comes steel mesh on little spacers, and a reinforced concrete slab is poured over it.",
 "Navrch príde kari sieť na malých podložkách a na ňu sa vyleje železobetónová doska.",
 "Macro: welded steel mesh sitting on plastic spacer chairs, concrete pump hose sweeping, concrete flowing through the mesh; a worker levels it with a screed bar. Camera: hose-level tracking shot.",
 "STEEL MESH · SLAB", "KARI SIEŤ · DOSKA"),
# ---------------- CH2 WATERPROOFING AND RADON
("ch2", "Now the most underrated layer: waterproofing.",
 "Teraz najviac podceňovaná vrstva: hydroizolácia.",
 "A black roll of bitumen sheet is kicked open and rolls across the clean slab, full width. SFX: heavy roll + thud. Camera: low at slab level, roll comes toward lens.",
 "WATERPROOFING", "HYDROIZOLÁCIA"),
("ch2", "Sheets of bitumen or plastic cover the whole slab and run past the edge, so they can be joined to the waterproofing on the outer face of the base.",
 "Pásy z asfaltu alebo plastu pokryjú celú dosku a presahujú cez okraj, aby sa napojili na izoláciu na vonkajšej strane základu.",
 "Cutaway corner of the slab: the membrane covers the top, a flap continues over the edge and down the outer face of the base; a glowing line shows it is one continuous layer. Camera: orbit to the corner, push-in.",
 "ONE CONTINUOUS LAYER", "JEDNA SÚVISLÁ VRSTVA"),
("ch2", "The overlaps are welded with a flame or hot air, because one open seam is enough for water to get in.",
 "Spoje sa zvaria plameňom alebo horúcim vzduchom, lebo stačí jeden neutesnený spoj a voda si cestu nájde.",
 "Macro: a gas torch flame melts the edge of the bitumen sheet, a bead of molten bitumen squeezes out at the overlap as a roller presses it. Second shot: a water drop finds an unwelded gap (red) vs. a welded seam (green). Camera: macro side angle.",
 "WELDED SEAMS", "ZVARENÉ SPOJE"),
("ch2", "The same layer also guards against radon, a radioactive gas that rises from rock and soil.",
 "Tá istá vrstva chráni aj pred radónom, rádioaktívnym plynom, ktorý stúpa z hornín a pôdy.",
 "Deep cutaway under the house: bedrock and soil, faint glowing particles drift upward through the gravel and stop at the membrane. Camera: slow vertical crane up from the rock to the slab.",
 "RADON", "RADÓN"),
("ch2", "Globally, it's the second leading cause of lung cancer, and it gets in through cracks and gaps around pipes.",
 "Vo svete je druhou najčastejšou príčinou rakoviny pľúc a do domu sa dostáva cez trhliny a škáry okolo rúr.",
 "Close-up of a pipe passing through the slab with an unsealed ring gap; glowing particles squeeze through the gap into a room (no medical imagery). Camera: macro push-in on the gap.",
 "CRACKS · PIPE GAPS", "TRHLINY · ŠKÁRY OKOLO RÚR"),
("ch2", "So every pipe gets a sealing collar that is welded to the membrane.",
 "Preto dostane každá rúra tesniacu manžetu, ktorá sa privarí k fólii.",
 "Macro: a rubber/bitumen collar slides down over the drain pipe, its flange is heated and pressed onto the membrane; particles now bounce off. Camera: top-down macro, then side.",
 "SEALING COLLAR", "TESNIACA MANŽETA"),
("ch2", "Where there's a lot of radon in the ground, the membrane must be made for radon, and pipes under the house can draw the gas away.",
 "Kde je v zemi radónu veľa, fólia musí byť určená proti radónu a rúry pod domom môžu plyn odsávať.",
 "Cutaway: perforated pipes in the gravel under the slab, joined to a vent pipe that rises up through the house to the roof; animated arrows carry the particles out above the roof. Camera: pull back from the gravel to the whole section.",
 "SUB-SLAB VENTING", "ODVETRANIE POD DOMOM"),
("ch2", "In Slovakia, the reference level for homes is three hundred becquerels per cubic metre, averaged over a year.",
 "Na Slovensku je referenčná úroveň v obytných budovách tristo becquerelov na meter kubický v ročnom priemere.",
 "Big number card floating in the cutaway room: 300 Bq/m³ with a small calendar icon (1 year). A simple radon detector (puck) sits on a shelf. Camera: slow push-in on the number.",
 "300 Bq/m³ · YEARLY AVERAGE", "300 Bq/m³ · ROČNÝ PRIEMER"),
("ch2", "Around the foundations, below ground, go boards of extruded polystyrene, called XPS.",
 "Okolo základov, pod zem, prídu dosky z extrudovaného polystyrénu, takzvané XPS.",
 "Coloured XPS boards (smooth skin, no beads) are glued to the outer face of the base, reaching below ground level; backfill soil is then pushed against them. Camera: trench-level view, slow truck along the boards.",
 "XPS", "XPS"),
("ch2", "Not the white foam from the facade: XPS has closed cells, so it barely soaks up water and holds up under the weight of the soil.",
 "Nie biely polystyrén z fasády: XPS má uzavreté bunky, takže takmer nenasiakne vodou a vydrží tlak zeminy.",
 "Macro split: left white EPS beads with tiny gaps, a water drop seeps in between the beads; right XPS with closed cells, the drop beads off. Then a soil-pressure arrow pushes on both: EPS dents slightly, XPS stays. Camera: extreme macro.",
 "CLOSED CELLS", "UZAVRETÉ PÓRY"),
("ch2", "Some new low-energy houses go further: they stand on a slab that lies on a thick layer of insulation, so no cold bridge runs from the ground into the walls.",
 "Niektoré nové nízkoenergetické domy idú ešte ďalej: stoja na doske, ktorá leží na hrubej vrstve izolácie, aby zo zeme do stien neviedol tepelný most.",
 "Comparison cutaway: classic strips (heat arrows leak from the wall base into the ground, red) vs. a slab on a thick insulation layer (heat stays in, the arrows stop). Camera: split-screen dolly.",
 "COLD BRIDGE", "TEPELNÝ MOST"),
# ---------------- CH3 WALLS
("ch3", "Now the walls. Many new houses here are built from large fired-clay blocks full of hollow chambers.",
 "Teraz steny. Veľa nových domov u nás sa stavia z veľkých pálených tehál s množstvom dutín.",
 "Hero macro: one big clay block on the slab, camera flies into its honeycomb of thin clay ribs and air chambers. Warm orange clay texture, visible ground (sanded) top face. Camera: fly-through.",
 "CLAY BLOCK", "TEHLA"),
("ch3", "The air in those chambers is part of the insulation.",
 "Vzduch v tých dutinách je súčasťou izolácie.",
 "Thermal-style overlay: heat arrows pass slowly through the block, zig-zagging around the chambers. Camera: front orthographic close-up.",
 "", ""),
("ch3", "Everything depends on the first row. It's set into levelling mortar at least a centimetre thick, using a laser and a spirit level.",
 "Všetko závisí od prvého radu. Kladie sa do zakladacej malty hrubej aspoň centimeter, s laserom a vodováhou.",
 "Close-ups: a red laser line sweeps across the first course; a mason taps a block with a rubber mallet; macro of a spirit-level bubble centring. Cutaway shows the mortar bed with a 10 mm dimension. Camera: tool-level macros, cut every ~1.5 s.",
 "FIRST ROW · min. 10 mm", "PRVÝ RAD · min. 10 mm"),
("ch3", "Why such precision? The blocks above are ground flat at the factory and glued with a joint of about one millimetre.",
 "Prečo taká presnosť? Tehly nad ním sú vo fabrike zbrúsené do roviny a lepia sa so škárou hrubou asi jeden milimeter.",
 "A mortar roller rolls a thin grey layer over the ribs of a block; the next block is set on it. Macro of the joint with a 1 mm dimension next to a fingernail for scale. Camera: macro tracking the roller.",
 "1 mm JOINT", "ŠKÁRA 1 mm"),
("ch3", "A one-millimetre joint can't hide any mistake. If the first row is crooked, the whole wall is crooked.",
 "Milimetrová škára neskryje žiadnu chybu. Keď je prvý rad krivý, krivá je celá stena.",
 "Ghost demo: the first row tilts 1° (exaggerated), and the wall above grows leaning, a red angle marker; then it snaps back straight. Camera: frontal wide.",
 "", ""),
("ch3", "Instead of mortar, some builders use a special adhesive foam from a can.",
 "Namiesto malty niektorí murári používajú špeciálnu lepiacu penu z dózy.",
 "Macro: a foam gun lays two neat beads along the top of the block; the next block is pressed down. Camera: over-the-shoulder macro.",
 "ADHESIVE FOAM", "LEPIACA PENA"),
("ch3", "The ends of the blocks have no mortar at all: they slot together, tongue and groove.",
 "Bočné strany tehál sú úplne bez malty: zapadnú do seba na pero a drážku.",
 "Top-down: two blocks slide together, their toothed ends interlock with a soft click SFX. Camera: top-down macro.",
 "TONGUE + GROOVE", "PERO + DRÁŽKA"),
("ch3", "Above every window and door, a lintel carries the wall. A short one must rest at least twelve and a half centimetres on each side.",
 "Nad každým oknom a dverami nesie stenu preklad. Krátky musí ležať na murive aspoň dvanásť a pol centimetra na každej strane.",
 "Window opening in the wall; a slim clay-and-steel lintel is lowered and set; dimension arrows on both ends: 125 mm. Cutaway of the lintel shows the steel inside. Camera: frontal, push-in to one bearing end.",
 "LINTEL · min. 125 mm", "PREKLAD · min. 125 mm"),
("ch3", "Longer lintels need even more.",
 "Dlhšie preklady potrebujú ešte viac.",
 "A longer lintel over a wide patio door; the bearing arrows grow to 200 and 250 mm. Camera: wide frontal.",
 "200–250 mm", "200–250 mm"),
# ---------------- CH4 RING BEAM AND CEILING
("ch4", "On top of the walls comes a part few people outside the trade have heard of: the ring beam.",
 "Na vrch stien príde časť, o ktorej mimo stavbárov počul málokto: venček.",
 "Top of the walls: U-shaped edge blocks/forms set along all walls, a glowing outline traces a closed loop around the whole house. Camera: drone orbit above the walls.",
 "RING BEAM", "VENČEK"),
("ch4", "It's a band of reinforced concrete that runs around the whole house, like a belt.",
 "Je to pás zo železobetónu, ktorý obieha celý dom dookola ako opasok.",
 "Cutaway of the ring beam: longitudinal rebars tied with stirrups (the exact number is not stated), concrete flows in around them. Camera: slow push along the beam.",
 "REINFORCED CONCRETE", "ŽELEZOBETÓN"),
("ch4", "Masonry can take a lot of pressure, but on its own it doesn't hold together well.",
 "Murivo vydrží veľký tlak, ale samo osebe nedrží pokope dobre.",
 "Two simple demos side by side: a press pushes down on a block stack (it holds), then side forces pull the stack apart at the joints (it separates). Camera: medium side.",
 "", ""),
("ch4", "The ring beam ties the walls together, passes the forces from the roof into the walls, and helps prevent cracks when the ground settles unevenly.",
 "Venček zviaže steny dokopy, prenesie sily od strechy do stien a pomáha predísť trhlinám, keď zem sadá nerovnomerne.",
 "Animation: without the beam, roof push arrows spread the walls outward and a crack opens; with the glowing beam, the walls stay locked. Camera: 3/4 wide, then compare cut.",
 "TIES · CARRIES · PREVENTS CRACKS", "SPÁJA · PRENÁŠA · CHRÁNI PRED TRHLINAMI"),
("ch4", "But concrete lets heat through much more easily than the clay blocks, so a strip of insulation is set on its outer side.",
 "Betón však púšťa teplo oveľa ľahšie ako tehly, preto sa na jeho vonkajšiu stranu vloží pás izolácie.",
 "Thermal-camera look on the facade: a bright red band at the ring beam; then an insulation strip slides into place on the outside and the band fades to the same colour as the wall. Camera: frontal, wipe.",
 "INSULATION STRIP", "PÁS IZOLÁCIE"),
("ch4", "Then the ceiling. One common way: precast concrete panels, about five to seven centimetres thick, are laid as formwork that stays in place.",
 "Potom strop. Jeden bežný spôsob: prefabrikované filigránové dosky hrubé asi päť až sedem centimetrov sa uložia ako debnenie, ktoré tam už zostane.",
 "Crane hook lowers a thin precast panel with steel lattice girders sticking up; it lands on the walls, supported underneath by a forest of telescopic props. Dimension 5–7 cm. Camera: low angle from below the props, then top.",
 "FILIGREE PANELS · 5–7 cm", "FILIGRÁNOVÉ DOSKY · 5–7 cm"),
("ch4", "More steel goes on top, and concrete is poured over everything.",
 "Navrch príde ďalšia oceľ a všetko sa zaleje betónom.",
 "Top view: mesh tied over the panels, concrete pump hose pours, worker levels; the ceiling becomes one solid slab. Camera: top-down crane.",
 "TOPPING CONCRETE", "NADBETÓNOVANIE"),
("ch4", "The props stay underneath for about two weeks before they're removed.",
 "Stojky zostanú pod stropom asi dva týždne, až potom sa odstránia.",
 "Calendar pages flip to day 14 over the props; then every second prop is removed, then the rest. Camera: room-level wide, time-lapse light.",
 "≈ 14 DAYS", "≈ 14 DNÍ"),
("ch4", "Upstairs, it all repeats: walls, lintels and one more ring beam under the roof.",
 "Na poschodí sa to zopakuje: steny, preklady a pod strechou ďalší venček.",
 "Time-lapse: upper floor walls rise block by block, lintels drop in, the top ring beam glows. Camera: fixed 3/4 wide.",
 "", ""),
# ---------------- MID SUBSCRIBE
("ch4", "Quick thing: if you like seeing how things really work, subscribe. The next build is already on its way.",
 "Rýchlo jedna vec: ak ťa baví vidieť, ako veci naozaj fungujú, daj odber. Ďalšia stavba sa už chystá.",
 "Gag in the channel's own look (no Nori): the crane hook lowers the channel logo and a 3D SUBSCRIBE/ODBERAŤ button onto the fresh ring beam; a gloved hand presses it, bell rings. ~2 s. Camera: medium, slight shake on the press.",
 "SUBSCRIBE", "ODBERAŤ"),
# ---------------- CH5 ROOF
("ch5", "The roof starts with the timber truss: the rafters rest on a wall plate anchored to the top ring beam.",
 "Strecha začína krovom: krokvy ležia na pomúrnici, ktorá je ukotvená do venčeka.",
 "Close-up: threaded anchor bolts sticking out of the ring beam; a timber wall plate is dropped on and nutted down; rafters are placed and nailed one by one up to the ridge. Camera: low macro on the bolt, then wide time-lapse of the truss.",
 "WALL PLATE · RAFTERS", "POMÚRNICA · KROKVY"),
("ch5", "Now the roof layers, from the inside out. And the order matters.",
 "Teraz vrstvy strechy, zvnútra von. A na poradí záleží.",
 "Clean roof cross-section appears, empty; a numbered layer counter 1-6 at the side. Camera: orthographic section view.",
 "INSIDE → OUTSIDE", "ZVNÚTRA → VON"),
("ch5", "First the plasterboard ceiling, and right behind it a vapour barrier: a foil with every joint taped.",
 "Najprv sadrokartón a hneď za ním parozábrana: fólia, ktorá má každý spoj prelepený páskou.",
 "Layer 1 plasterboard snaps on; layer 2 a translucent foil is stapled on, then a tape roller presses the overlap. Macro on the taped joint. Camera: section + macro insert.",
 "VAPOUR BARRIER", "PAROZÁBRANA"),
("ch5", "Then insulation: about twenty centimetres between the rafters, and another layer under them.",
 "Potom izolácia: asi dvadsať centimetrov medzi krokvami a ďalšia vrstva pod nimi.",
 "Mineral wool batts are pressed between rafters (dimension ~20 cm) and a second layer runs under the rafters, so the timber is wrapped too. Camera: section, slow push-in.",
 "≈ 20 cm + MORE", "≈ 20 cm + ĎALŠIA VRSTVA"),
("ch5", "Why is the foil on the warm side? Because warm air from the rooms carries water vapour.",
 "Prečo je fólia na teplej strane? Lebo teplý vzduch z izieb nesie vodnú paru.",
 "Cut into a cosy attic bedroom/bathroom: steam from a shower drifts up toward the ceiling as soft particles. Camera: room interior, tilt up.",
 "WARM SIDE", "TEPLÁ STRANA"),
("ch5", "If that vapour gets into the insulation, it cools, turns to water, and in winter it can even freeze inside the roof.",
 "Keď sa para dostane do izolácie, ochladí sa, zmení sa na vodu a v zime môže v streche dokonca zamrznúť.",
 "Ghost demo without foil: particles enter the wool, droplets form, ice crystals grow on the cold side, then melt and drip. Camera: macro inside the insulation.",
 "CONDENSATION · ICE", "KONDENZÁCIA · ĽAD"),
("ch5", "Wet insulation stops insulating, and the roof timbers can be damaged.",
 "Mokrá izolácia prestane izolovať a drevo krovu sa môže poškodiť.",
 "The rafter darkens and mould spots appear on the plasterboard; red X. Then rewind: foil in place, particles stop at it, everything stays dry (green). Camera: section.",
 "", ""),
("ch5", "Above the rafters lies a diffusion membrane: it lets vapour out, but stops any water that gets under the tiles.",
 "Nad krokvami leží difúzna fólia: paru pustí von, ale zastaví vodu, ktorá sa dostane pod škridly.",
 "Layer 4: a breathable membrane is unrolled over the rafters; vapour particles pass up through it, while a water drop from above slides down its surface to the gutter. Camera: section + macro.",
 "DIFFUSION MEMBRANE", "DIFÚZNA FÓLIA"),
("ch5", "Counter-battens nailed along the rafters leave an air gap, so moisture can be carried away.",
 "Kontralaty pribité pozdĺž krokiev vytvoria vzduchovú medzeru, ktorou môže vlhkosť odchádzať.",
 "Layer 5: counter-battens on the membrane; animated air arrows enter at the eaves and leave at the ridge through the gap. Camera: section, follow the airflow.",
 "COUNTER-BATTENS · AIR GAP", "KONTRALATY · VZDUCHOVÁ MEDZERA"),
("ch5", "Across them run the battens, and the tiles hang on the battens.",
 "Krížom cez ne idú laty a na latách visia škridly.",
 "Layer 6: horizontal battens nailed across; clay tiles hooked onto them row by row from eave to ridge (satisfying clack SFX). Camera: outside, low along the roof slope.",
 "BATTENS · TILES", "LATY · ŠKRIDLY"),
("ch5", "Tight on the inside, open on the outside: that's the rule for the whole house.",
 "Vnútri tesne, vonku otvorene: to je pravidlo pre celý dom.",
 "Summary diagram over the full house section: a solid line on the inner side of roof and walls, a dashed (breathing) line on the outer side; arrows show vapour leaving outward. Camera: pull back to full section.",
 "TIGHT INSIDE · OPEN OUTSIDE", "ZVNÚTRA TESNE · ZVONKA OTVORENE"),
# ---------------- CH6 WINDOWS AND INSTALLATIONS
("ch6", "The same rule decides how the windows go in.",
 "Rovnaké pravidlo platí aj pri osadzovaní okien.",
 "Two workers carry a triple-glazed window frame up to the opening. Camera: medium, follow.",
 "WINDOWS", "OKNÁ"),
("ch6", "In low-energy houses, they're often set not in the middle of the wall, but forward, in line with the future insulation, on special brackets.",
 "V nízkoenergetických domoch sa často neosadzujú do stredu steny, ale dopredu, do roviny budúcej izolácie, na špeciálne konzoly.",
 "Top-down section of the wall: L-shaped brackets fixed to the outer face of the masonry; the window slides from mid-wall position forward onto them; a dashed ghost shows the future facade insulation plane. Camera: plan section.",
 "IN THE INSULATION PLANE", "V ROVINE IZOLÁCIE"),
("ch6", "That way the insulation wraps around the frame, and there's no cold edge where mould could grow.",
 "Izolácia tak obalí rám a nevznikne studený okraj, kde by mohla rásť pleseň.",
 "Thermal overlay: mid-wall window shows a cold blue edge around the inner frame; forward window with insulation over the frame stays warm. Camera: interior view of the reveal, split.",
 "NO COLD EDGE", "BEZ STUDENÉHO OKRAJA"),
("ch6", "The gap around the frame is filled with foam and taped: vapour-tight tape inside, vapour-open tape outside.",
 "Škára okolo rámu sa vyplní penou a prelepí: zvnútra parotesnou páskou, zvonka paropriepustnou.",
 "Macro of the joint: foam gun fills the gap (foam expands), inner tape (dark) pressed on the inside, outer tape (light, breathable) on the outside; three labelled layers. Camera: macro section of the joint.",
 "INSIDE TAPE · FOAM · OUTSIDE TAPE", "VNÚTORNÁ PÁSKA · PENA · VONKAJŠIA PÁSKA"),
("ch6", "Without the inside tape, humid room air gets into the foam and condenses there.",
 "Bez vnútornej pásky sa vlhký vzduch z izby dostane do peny a skondenzuje v nej.",
 "Ghost demo: tape removed, vapour particles enter the foam, droplets form, a dark damp spot spreads on the reveal. Camera: macro.",
 "", ""),
("ch6", "Before any plaster, the electricians and plumbers come: cables, water, drains and heating.",
 "Ešte pred omietkami prídu elektrikári a inštalatéri: káble, voda, odpady aj kúrenie.",
 "Montage of tools: a wall chaser cuts twin grooves (dust), flexible grey conduits are pushed in, socket boxes set, copper/plastic water pipes clipped. Camera: quick macro cuts every ~1.5 s.",
 "BEFORE PLASTER", "PRED OMIETKAMI"),
("ch6", "Pipes and conduits run in grooves cut into the walls, mostly vertical ones, because horizontal grooves weaken the wall more.",
 "Rúry a chráničky vedú v drážkach vyfrézovaných do stien, hlavne zvislých, lebo vodorovné drážky stenu oslabia viac.",
 "Wall elevation: vertical grooves glow green, a horizontal groove glows red with a weakness warning. Camera: frontal wall view.",
 "VERTICAL ✓ HORIZONTAL ✗", "ZVISLO ✓ VODOROVNE ✗"),
("ch6", "The pipes in the floor lie on the waterproofing downstairs, and on the ceiling slab upstairs.",
 "Rozvody v podlahe ležia na prízemí na hydroizolácii a na poschodí na stropnej doske.",
 "Section of both floors: pipes lying on the membrane on the ground floor, and on the concrete slab upstairs. Camera: section, tilt from down to up.",
 "", ""),
("ch6", "Then plaster covers it all. Tip: photograph every wall before it does, so you know where the cables run.",
 "Potom všetko zakryje omietka. Tip: predtým odfoť každú stenu, aby si vedel, kade vedú káble.",
 "Plaster sprayed and levelled with a long aluminium straightedge; just before, a phone camera flashes at the wall full of conduits. Camera: medium, then phone POV.",
 "PHOTO TIP", "TIP: FOTKA"),
# ---------------- CH7 FLOORS
("ch7", "Now the floor, which is much thicker than it looks.",
 "Teraz podlaha. Je oveľa hrubšia, než sa zdá.",
 "Empty room with bare slab; a cutaway column rises up from the slab showing the empty space for the floor layers with a dimension arrow. Camera: low wide.",
 "FLOOR BUILD-UP", "SKLADBA PODLAHY"),
("ch7", "On the ground floor, thermal insulation boards lie on the waterproofing, because a large share of a house's heat can escape downward.",
 "Na prízemí ležia na hydroizolácii dosky tepelnej izolácie, lebo veľká časť tepla môže z domu unikať smerom dole.",
 "White insulation boards are laid tight in a pattern on the black membrane; heat arrows that pointed down into the ground are cut off. Camera: top 3/4.",
 "FLOOR INSULATION", "TEPELNÁ IZOLÁCIA"),
("ch7", "Upstairs, a softer layer goes in instead, against the noise of footsteps.",
 "Na poschodí sa namiesto nej kladie mäkšia kročajová izolácia proti hluku krokov.",
 "Upstairs section: soft impact-sound boards; animated footsteps on the finished floor make sound rings that die out in the soft layer instead of reaching the room below. Camera: section.",
 "IMPACT SOUND", "KROČAJOVÁ IZOLÁCIA"),
("ch7", "Along every wall runs a thin foam edge strip, so the floor doesn't touch the walls anywhere.",
 "Pozdĺž každej steny vedie tenký penový okrajový pás, aby sa podlaha nikde nedotýkala stien.",
 "Macro: a foam edge strip is unrolled along the bottom of the wall, its foil skirt lying on the insulation. Camera: low macro along the wall.",
 "EDGE STRIP", "OKRAJOVÝ PÁS"),
("ch7", "It's a floating floor: it can move as it warms up, and it doesn't pass sound into the walls.",
 "Je to plávajúca podlaha: pri zohriatí sa môže hýbať a zvuk neprenáša do stien.",
 "Section of the screed slab 'floating' on insulation with a small gap at the wall; it expands slightly (exaggerated) without pushing the wall. Camera: section.",
 "FLOATING FLOOR", "PLÁVAJÚCA PODLAHA"),
("ch7", "A foil goes on top, then the underfloor heating pipes, clipped down in loops.",
 "Navrch príde fólia a na ňu rúrky podlahového kúrenia, pripnuté v slučkách.",
 "Top-down: a tacker tool clips red/white pipe onto the foil-covered boards in a spiral loop; the pattern fills the room. Camera: top-down time-lapse.",
 "UNDERFLOOR HEATING", "PODLAHOVÉ KÚRENIE"),
("ch7", "Then the screed covers the pipes: in a typical system at least four and a half centimetres of cement, or three and a half of anhydrite.",
 "Potom rúrky zakryje poter: pri bežnom systéme aspoň štyri a pol centimetra cementového alebo tri a pol anhydritového.",
 "A pump hose pours liquid self-levelling screed that flows over the pipes; a worker sweeps a dappling bar. Cutaway with dimension: 45 mm cement / 35 mm anhydrite over the pipe. Camera: low over the flowing screed.",
 "SCREED: ≥ 45 mm / ≥ 35 mm", "POTER: ≥ 45 mm / ≥ 35 mm"),
("ch7", "A cement screed has to wait about three weeks before the heating is switched on for the first time.",
 "Cementový poter musí čakať asi tri týždne, kým sa prvýkrát zapne kúrenie.",
 "Calendar flips 21 days over the grey screed; then a thermostat dial turns on and the floor glows faintly warm. Camera: medium.",
 "≈ 21 DAYS", "≈ 21 DNÍ"),
("ch7", "Only then do the tiles, wood or vinyl go on top.",
 "Až potom príde navrch dlažba, drevo alebo vinyl.",
 "Tiles pressed into adhesive with a notched trowel; next shot wood planks click together. Full floor section now complete with labels. Camera: macro, then section.",
 "FINISHED FLOOR", "HOTOVÁ PODLAHA"),
# ---------------- CH8 FACADE
("ch8", "And finally, the coat the whole house wears: the facade insulation.",
 "A nakoniec kabát, ktorý nosí celý dom: zateplenie fasády.",
 "Scaffolding around the house; half of one wall already white with insulation boards. Camera: wide drone, slow orbit.",
 "FACADE INSULATION", "ZATEPLENIE"),
("ch8", "Down at the base, where rain splashes, the boards are XPS again.",
 "Dole pri sokli, kam strieka dážď, sú zasa dosky z XPS.",
 "Low shot: rain drops splash off the ground onto the base; the XPS plinth boards are highlighted from below ground up to above the splash zone. Camera: ground-level.",
 "PLINTH · XPS", "SOKEL · XPS"),
("ch8", "Above that go boards of polystyrene or mineral wool, these days usually fifteen to twenty centimetres thick.",
 "Nad ním sú dosky z polystyrénu alebo minerálnej vlny, dnes zvyčajne pätnásť až dvadsať centimetrov hrubé.",
 "Macro: a board held next to the wall with a dimension 15–20 cm; side by side an EPS board (white/grey) and a mineral wool board (yellow-brown fibres). Camera: macro, slow orbit.",
 "15–20 cm", "15–20 cm"),
("ch8", "The adhesive goes on as a strip around the edge plus a few dabs in the middle, never just dabs.",
 "Lepidlo sa nanáša pásom po obvode a niekoľkými terčmi v strede, nikdy nie iba na terče.",
 "Back of a board: a trowel draws the adhesive frame around the edge, three dabs in the middle; then a red-crossed ghost board with dabs only. Camera: top-down macro.",
 "EDGE STRIP + DABS", "PÁS PO OBVODE + TERČE"),
("ch8", "At least about a third of the board's back has to be glued.",
 "Prilepená musí byť aspoň zhruba tretina zadnej strany dosky.",
 "The board is pressed on the wall; an X-ray view shows the glued area squashed flat, a gauge fills to ≥ 30–40 %. Camera: through-the-board view.",
 "≥ 30–40 %", "≥ 30–40 %"),
("ch8", "Then the dowels: usually six per square metre, hammered or screwed into the wall.",
 "Potom kotvy: zvyčajne šesť na meter štvorcový, zatlčené alebo zaskrutkované do steny.",
 "Drill bores through the board into the block; dowels with round plates go in at board corners and centres; a 1 m² grid shows six dots. Camera: medium, macro on one dowel.",
 "6 PER m²", "6 NA m²"),
("ch8", "Fixed badly, they show up on the facade later as spots, like a leopard's coat.",
 "Keď sú osadené zle, neskôr sa na fasáde ukážu ako škvrny, ako na koži leoparda.",
 "Cold, frosty morning on a finished facade: dots of different colour appear at every dowel ('leopard effect'). Red X. Camera: slow pan across the facade.",
 "'LEOPARD' SPOTS", "LEOPARDIE ŠKVRNY"),
("ch8", "Next comes a base coat a few millimetres thick, with fibreglass mesh pressed into it, every strip overlapping by ten centimetres.",
 "Ďalej príde stierka hrubá niekoľko milimetrov a do nej sa vtlačí sklotextilná sieťka, každý pás s presahom desať centimetrov.",
 "Macro: a steel trowel spreads grey base coat, mesh is unrolled and pressed in until it disappears; overlap marked 10 cm. Camera: macro, sideways track.",
 "MESH · 10 cm OVERLAP", "SIEŤKA · PRESAH 10 cm"),
("ch8", "At every window corner, an extra diagonal piece of mesh keeps a crack from running out of the corner.",
 "V každom rohu okna je ešte šikmý kus sieťky, aby z rohu nevybehla trhlina.",
 "Window corner: a rectangular mesh patch at 45° is pressed in; ghost crack line tries to run out of the corner and stops at the patch. Camera: frontal macro.",
 "DIAGONAL MESH", "ŠIKMÁ SIEŤKA"),
("ch8", "Finally a primer, and a thin coloured render: only a few millimetres, and that's the face you see.",
 "Nakoniec penetrácia a tenká farebná omietka, len pár milimetrov. A to je tvár, ktorú vidíš.",
 "Roller with primer, then a float rubs a coloured render into texture; scaffolding drops away, the finished house appears in warm light. Camera: macro float, then pull back to hero wide.",
 "PRIMER · RENDER", "PENETRÁCIA · OMIETKA"),
# ---------------- ENDING
("end", "So, from the ground up: gravel, concrete, waterproofing, insulation, clay blocks, a concrete belt, foils, mesh and render.",
 "Takže odspodu: štrk, betón, hydroizolácia, izolácia, tehly, betónový opasok, fólie, sieťka a omietka.",
 "Full house cutaway; each named layer lights up in order on the word, from gravel to render (synced highlight). Camera: slow crane up the section.",
 "", ""),
("end", "Almost none of it is visible once you move in, and every layer is there for a reason.",
 "Po nasťahovaní z toho takmer nič nevidno a každá vrstva tam má svoj dôvod.",
 "The cutaway closes; evening, lights on inside, a family silhouette at the window. Camera: slow push toward the window.",
 "", ""),
("end", "So which layer would you check first in your own home? Tell me in the comments.",
 "Ktorú vrstvu by si vo svojom dome skontroloval ako prvú? Napíš to do komentárov.",
 "The house opens one more time into its layers, frozen mid-explosion, each layer with a small label, inviting the viewer to choose. Hold 2 s. Camera: slow orbit.",
 "WHICH LAYER?", "KTORÁ VRSTVA?"),
]

CHAPTERS = {
 "hook": ("Hook: what a house hides", "Úvod: čo skrýva dom"),
 "ch1": ("1 Plot and foundations", "1 Pozemok a základy"),
 "ch2": ("2 Waterproofing, radon and XPS", "2 Hydroizolácia, radón a XPS"),
 "ch3": ("3 Walls", "3 Steny"),
 "ch4": ("4 Ring beam and ceiling", "4 Venček a strop"),
 "ch5": ("5 Roof layers", "5 Vrstvy strechy"),
 "ch6": ("6 Windows and installations", "6 Okná a rozvody"),
 "ch7": ("7 Floors", "7 Podlahy"),
 "ch8": ("8 Facade insulation", "8 Zateplenie fasády"),
 "end": ("Ending", "Záver"),
}

SHORT = [
("hook", "Your house hides insulation in six places. Can you name them?",
 "Tvoj dom skrýva izoláciu na šiestich miestach. Vieš ich vymenovať?",
 "FRAME 0, mid-action, 9:16: a modern family house in X-ray cutaway, six spots pulse in yellow at once (foundation base, floor, facade, ring beam, roof, window). Big counter '0/6' top-centre inside the safe zone. SFX hit at 0.0. Camera: fast push-in from wide to the house.",
 "6 HIDDEN PLACES", "6 SKRYTÝCH MIEST"),
("1", "Underground, around the foundations: hard boards that barely soak up water.",
 "Pod zemou okolo základov: tvrdé dosky, ktoré takmer nenasiaknu vodou.",
 "Vertical cutaway down the foundation: XPS boards on the outside of the base below ground; macro of a water drop beading off the closed-cell surface. Counter 1/6. Camera: tilt down into the soil.",
 "1 · XPS", "1 · XPS"),
("2", "In the floor, right on the waterproofing, under the screed.",
 "V podlahe, priamo na hydroizolácii, pod poterom.",
 "Floor section rises like a stack: black membrane, white insulation boards slide in, pipes, screed pours over. Counter 2/6. Camera: low section, push-in.",
 "2 · FLOOR", "2 · PODLAHA"),
("3", "On the facade: boards fifteen to twenty centimetres thick, glued and doweled on.",
 "Na fasáde: dosky hrubé pätnásť až dvadsať centimetrov, prilepené a prikotvené k stene.",
 "A board with a 15–20 cm dimension is pressed on the wall, adhesive frame visible behind it, a dowel driven in. Counter 3/6. Camera: macro then wide.",
 "3 · 15–20 cm", "3 · 15–20 cm"),
("4", "And one you'd never guess: on the outside of the concrete ring beam, because concrete leaks heat.",
 "A jedno by si nečakal: zvonka na betónovom venčeku, lebo betón púšťa teplo.",
 "TURN beat (≈ 18 s): thermal-camera view of the top of the wall, a bright red stripe = ring beam; an insulation strip slides in and the stripe disappears. Counter 4/6. SFX whoosh. Camera: snap zoom.",
 "4 · RING BEAM", "4 · VENČEK"),
("5", "In the roof, between and under the rafters.",
 "V streche, medzi krokvami aj pod nimi.",
 "Roof section: wool batts pushed between rafters, a second layer under them. Counter 5/6. Camera: section tilt.",
 "5 · ROOF", "5 · STRECHA"),
("6", "And around every window: foam in the gap, sealed with tape.",
 "A okolo každého okna: pena v škáre, prelepená páskou.",
 "Macro of the window joint: foam expands, inside tape and outside tape pressed on. Counter 6/6 (ding). Camera: macro.",
 "6 · WINDOWS", "6 · OKNÁ"),
("pay", "But skip the foil on the warm side, and steam from your rooms soaks the roof insulation. In winter, it can freeze inside.",
 "Ale keď chýba fólia na teplej strane, para z izieb navlhčí izoláciu v streche. V zime v nej môže aj zamrznúť.",
 "PAYOFF: steam from a shower rises, no foil, particles enter the wool, droplets, then ice crystals grow (blue frost spreading through the batt); then foil snaps in and the particles stop (green). Camera: macro inside the roof.",
 "NO FOIL = ICE", "BEZ FÓLIE = ĽAD"),
("loop", "So next time you look at a plain white wall, remember:",
 "Takže keď nabudúce uvidíš obyčajnú bielu stenu, spomeň si:",
 "Camera pulls out to the same X-ray house as frame 0 and the six spots start to pulse again (match frame for the loop). No end card.",
 "", ""),
]

def words(s):
    return len(re.findall(r"[\wÀ-ž'’]+", s))

def table(rows, chapters=None, fmt="16:9", rate=2.6):
    out = []
    t = 0.0
    last = None
    n = 0
    for ch, en, sk, vis, len_, lsk in rows:
        if chapters and ch != last:
            out.append(f"\n### {chapters[ch][0]} / {chapters[ch][1]}  (starts ≈ {int(t//60)}:{int(t%60):02d})\n")
            out.append("| # | ≈ t (s) | EN line | SK line | VISUAL for the 3D artist | Label EN | Label SK |")
            out.append("|---|---|---|---|---|---|---|")
            last = ch
        n += 1
        dur = max(2.0, words(en) / rate + 0.35)
        out.append(f"| {n} | {t:.0f} | {en} | {sk} | {vis} | {len_ or '–'} | {lsk or '–'} |")
        t += dur
    return "\n".join(out), t, n

def main():
    en_w = sum(words(r[1]) for r in LONG); sk_w = sum(words(r[2]) for r in LONG)
    body, t, n = table(LONG, CHAPTERS)
    ch_lines = []
    tt = 0.0; last = None
    for ch, en, *_ in LONG:
        if ch != last:
            ch_lines.append(f"- {int(tt//60)}:{int(tt%60):02d} {CHAPTERS[ch][0]} / {CHAPTERS[ch][1]}")
            last = ch
        tt += max(2.0, words(en) / 2.6 + 0.35)
    head = f"""# How a family house is built, step by step (3D) — LONG video script

Channel: nowMation (EN) / Príbehobox (SK). Format 16:9, fully 3D (no 2D mixing). Calm narrator talking to the viewer ("you"), no host character, no Nori look.
Words: EN {en_w}, SK {sk_w}. Scenes: {n}. Estimated EN length at ~2.6 words/s plus breaths: ≈ {int(t//60)}:{int(t%60):02d}.
Facts and sources for every number: house_steps_facts.md. No brand names in the voice; numbers say "typical" where they vary by product.

## Chapters (YouTube timestamps, estimated; re-time after the voice-over)
""" + "\n".join(ch_lines) + """

## Notes for the 3D artist
- Owner's demand: DETAILED close-ups of the masonry, the slab, the membranes and the TOOLS (total station, batter boards, excavator bucket,
  plate compactor, poker vibrator, concrete pump hose, gas torch, laser level, rubber mallet, mortar roller, foam gun, wall chaser, tacker,
  notched trowel, drill + dowels, steel trowel + mesh). A new picture every 2-3 s; tool macros may cut every ~1.5 s.
- One visual language for "ghost demos" (what goes wrong): desaturated semi-transparent copy + red X; the correct state returns in green.
- Radon particles: soft glowing points, never skulls or medical imagery. Thermal views: simple blue→red ramp.
- At most ONE on-screen label besides the captions; labels stay inside the safe area; captions are the series' own style (not Nori's).
- SK TTS: say "becquerelov" as "bekerelov" (tts field), "XPS" as "iks pé es", "m³" written out in the voice text already.
- Mid-video subscribe gag (scene with SUBSCRIBE/ODBERAŤ) sits at ≈ 45-50 % of the runtime, between chapters 4 and 5.

## Scenes
"""
    open(OUT + "house_steps_long.md", "w").write(head + body + "\n")

    s_en = sum(words(r[1]) for r in SHORT); s_sk = sum(words(r[2]) for r in SHORT)
    body2, t2, n2 = table(SHORT, None, rate=2.7)
    head2 = f"""# Where is the insulation in your house? (3D) — SHORT script

Format 9:16 native, fully 3D, 35-45 s target. Channel: nowMation (EN) / Príbehobox (SK).
Words: EN {s_en}, SK {s_sk}. Scenes: {n2}. Estimated EN length ≈ {t2:.0f} s at ~2.7 words/s.
Structure (VIRAL RULES A): 0-3 s hook (picture + line + text "6 HIDDEN PLACES"), 3-12 s escalation 1-3, ≈18 s turn ("one you'd never guess":
ring beam), 5-6, payoff (no foil = ice in the roof), last line LOOPS into the first line ("...remember:" → "Your house hides insulation in six places.").
No subscribe ask, no end card. Bridge option instead of the loop (only if the long video is public first): replace the last line with
EN "The whole build, layer by layer, is in the long video on our channel." / SK "Celú stavbu, vrstvu po vrstve, nájdeš v dlhom videu na kanáli."
On-screen counter 1/6 … 6/6 top-centre inside the safe zone (y 250-1350 px). Captions word by word, series' own style.

## Scenes
"""
    open(OUT + "house_steps_short.md", "w").write(head2 + "| # | ≈ t (s) | EN line | SK line | VISUAL for the 3D artist | Label EN | Label SK |\n|---|---|---|---|---|---|---|\n" + body2 + "\n")
    print("LONG EN", en_w, "SK", sk_w, "scenes", n, "est", t)
    print("SHORT EN", s_en, "SK", s_sk, "scenes", n2, "est", t2)
    print("\n".join(ch_lines))

import importlib.util,sys
sys.path.insert(0,'.')
from house_over import NEW
assert len(NEW)==len(LONG),(len(NEW),len(LONG))
_L=[]
for row,nw in zip(LONG,NEW):
    if nw is None: continue
    _L.append((row[0],nw[0],nw[1])+tuple(row[3:]))
LONG[:]=_L
SHORT[4]=(SHORT[4][0],"And the one you'd never guess: outside the concrete ring beam, because concrete leaks heat.","A jedno miesto by si nečakal: zvonka na betónovom venčeku, lebo betón púšťa teplo.")+SHORT[4][3:]
SHORT[7]=(SHORT[7][0],"Skip the foil on the warm side, and steam from your rooms soaks the roof insulation. In winter, it can freeze.","Keď chýba fólia na teplej strane, para z izieb navlhčí izoláciu v streche. V zime v nej môže aj zamrznúť.")+SHORT[7][3:]
main()
