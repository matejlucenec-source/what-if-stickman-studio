# Facts: How a 575-tonne plane stays in the air (2027-01-07, Get New Infos / Naučíme sa long)

Topic: ZASOBNIK.md GNI long #3 ("How a 500-ton plane stays in the air"). No lift / A380 topic in lbank or topics_done.md.
(wbank/003_engine_out is a different nowMation what-if about a twin jet losing ONE engine; BA Flight 9 is not used there.)

Sources
- [AB] Airbus, A380 Facts and Figures (Jan 2022): https://www.airbus.com/sites/g/files/jlcbta136/files/2022-01/EN-Airbus-A380-Facts-and-Figures-January-2022.pdf
- [N-BN] NASA Glenn, Bernoulli and Newton: https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/bernoulli-and-newton
- [N-W] NASA Glenn, Incorrect Lift Theory #1 (equal transit): https://www.grc.nasa.gov/WWW/K-12/VirtualAero/BottleRocket/airplane/wrong1.html
- [N-LE] NASA Glenn, The Lift Equation: https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/lift-equation
- [N-FS] NASA Glenn, Flaps and Slats: https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/flaps-and-slats
- [ASW] Aerospaceweb, Airliner takeoff speeds: https://aerospaceweb.org/question/performance/q0088.shtml
- [FLY] Flying Magazine, How fast do airplanes take off: https://www.flyingmag.com/how-fast-do-airplanes-take-off/
- [ERAU] Embry-Riddle, International Standard Atmosphere: https://eaglepubs.erau.edu/introductiontoaerospaceflightvehicles/chapter/international-standard-atmosphere-isa/
- [PUR] Purdue AAE, U.S. Standard Atmosphere table: https://engineering.purdue.edu/AAE/people/research/propulsion/Info/flow/stdatm/
- [MAE] Military & Aerospace Electronics, Why commercial aircraft cruise around 35,000 feet: https://www.militaryaerospace.com/commercial-aerospace/article/55399427/why-commercial-aircraft-cruise-around-35000-feet
- [NZH] NZ Herald, Why do planes have to fly so high?: https://nzherald.co.nz/travel/why-do-planes-have-to-fly-so-high/G6DMR4KO25WQDWXANULQLK35EM
- [GWR] Guinness World Records, Longest glide by a jumbo jet caused by volcanic ash: https://www.guinnessworldrecords.com/world-records/106678-longest-glide-by-a-jumbo-jet-caused-by-volcanic-ash
- [GS] Geological Society, Flight 9: https://geolsoc.org.uk/flight9
- [WP] Wikipedia, British Airways Flight 009: https://en.wikipedia.org/wiki/British_Airways_Flight_009
- [PH] Primera Hora (2026), "...salvó a 263 personas": https://www.primerahora.com/noticias/mundo/notas/el-avion-que-perdio-cuatro-motores-en-pleno-aire-y-la-calma-del-piloto-que-salvo-a-263-personas/

| Claim | Value | Source |
|---|---|---|
| A380 max takeoff weight | 575 t (560 / 575 t versions) | AB |
| Engine thrust | 4 x ~70,000 lb = 280,000 lb take-off thrust | AB |
| Thrust in tonnes-force | 280,000 lbf x 0.4536 = ~127 t-force; 127/575 = 22 % -> "less than a quarter" | calc from AB |
| Wingspan | 79.8 m ("almost eighty metres") | AB |
| Wing area | 845 m²; tennis doubles court 23.77 x 10.97 m = 261 m² -> 3.2 courts | AB; ITF court size |
| Height | 24.1 m; "about an eight-storey building" (~3 m per storey, rough comparison) | AB |
| Seats / fuel / range | 545 typical (853 max) -> "more than 500"; 320,000 l; 15,000 km | AB |
| Wing loading | 575,000 kg / 845 m² = ~680 kg/m² | calc from AB |
| Biggest passenger plane ever built | widely stated; AB calls it the world's largest passenger aircraft family | AB |
| Equal-transit theory is wrong; top air arrives first; symmetric/flat (paper plane) wings and upside-down flight | yes | N-W |
| Lift = turning of the flow (Newton) and pressure difference (Bernoulli); both correct | yes | N-BN, N-W |
| Lift depends on air density, square of velocity, wing area | L = Cl x rho V²/2 x A; 2x speed -> 4x lift | N-LE |
| Jumbo jet takeoff speed | 747 ~155-160 kt = ~290 km/h | ASW, FLY |
| Flaps aft, slats forward: more area and camber, more lift at low speed, more drag | yes | N-FS |
| Air at 11 km | 0.364 kg/m³ vs 1.225 at sea level = 30 % -> "less than a third"; -56.5 °C | ERAU, PUR |
| Cruise speed | Mach 0.85 x 295 m/s = ~251 m/s = ~900 km/h | AB (M0.85), ERAU (speed of sound) |
| Thin air = less drag = less fuel; lighter plane can climb higher later | yes | MAE, NZH |
| BA Flight 9: 24 June 1982, Boeing 747, over Indonesia (Java), at ~11 km (37,000 ft) | yes | WP, GWR, GS |
| 263 on board (248 passengers + 15 crew), all survived | yes | WP, PH (GS says 249 passengers) |
| St Elmo's fire on the windscreen; sulphur-smelling smoke in cabin | yes | WP, GS |
| All four engines stopped (engine 4 first, others followed) | yes | WP, GS |
| "We have a small problem. All four engines have stopped." (verbatim, Eric Moody) | yes | GS, WP |
| Crew calculated 23 min / 169 km of glide | yes | GWR, WP |
| 169 km / 11 km = ~15 : 1 glide | calc | GWR |
| Cause: ash from Mount Galunggung, West Java | yes | WP |
| Ash melted in the hot engines | GS: engine temperature high enough to melt powdered rock | GS |
| Restart after ~13 min of gliding at ~4,100 m (13,500 ft); others followed | yes | GWR, WP |
| Windscreen sandblasted, pilots could barely see; landed at Jakarta (Halim) | yes | WP |

Notes
- "Nose slightly down, the jet traded height for speed" is general glide physics, not a quote from the report.
- "pilots often climb higher along the way" = step climbs (NZH: optimum altitude rises as fuel burns off).
- The explainer engine has no wing-profile icon: the wing is drawn with the 'pipe' icon (white bar) and arrows show the airflow.
