> **NAJPRV: povinné pravidlá a kontrola v ../week/README.md, časť Náhľadovky.** Každá náhľadovka musí prejsť `python3 week/thumbguard.py`. Pravý dolný roh pri 16:9 je dĺžka videa, tam nesmie byť nič. Pri 9:16 slová len medzi 6 % a 72 % výšky.

# Návod na náhľadovku (majiteľ, 24. 12. 2026) – platí pre všetky kanály
Zdroje: vidIQ (500 najúspešnejších náhľadoviek, jún 2026), GitHub: sergebulaev/youtube-skills, Jakeschincariol/youtube-agent-skill, charlie947/social-media-skills.
1. **Jeden nápad.** Cudzí človek ho pochopí za pol sekundy. Jedna obrovská vec alebo tvár, nič navyše.
2. **Obraz vyvolá otázku**, slová ju položia, názov ju doplní. Náhľadovka nikdy neopakuje názov.
3. **2–4 slová**, také, aké by pri tom obrázku vykríkol kamarát. Jedno úderné slovo je zvýraznené. Žiadne „vysvetlenie“, „tajomstvo“, „šok“.
4. **Tvár alebo silný kontrast** (najlepšie oboje).
5. Musí sa dať prečítať **vo veľkosti 120 px**. Slová nikdy nezakrývajú tvár ani hlavnú vec.
6. Vpravo dole nič dôležité (YouTube tam dáva čas).
7. **Pravda:** video musí dať presne to, čo náhľadovka sľúbi.
8. Najprv názov a náhľadovka, až potom scenár. Dlhé video má 3 varianty na Test a porovnanie.

| Kanál | Štýl (thumbpro.py) | Podľa čoho ho spoznáš |
|---|---|---|
| Get New Infos / Naučíme sa | `wow` | jasná fotka obrej veci, šikmé bielo-žlté písmo, červená šípka; Nori iba na Naučíme sa |
| nowMation / Príbehobox | `story` | tmavá kreslená tvár zblízka, knižné písmo, jedno červené slovo |
| Atlas | `map` | satelitná mapa, vysoké úzke písmo, žltý pás, červený krúžok fixkou |
| Quietly Legendary | `legend` | čiernobiela archívna fotka, zlaté písmo, červený roztrhnutý pás, pečiatka s dátumom |
| 3D kanály | `build` | svetlé štúdio, rozrezaná vec, čierno-oranžové štítky |

Ručný zápis v epizóde (má prednosť pred Gemini): `"thumb3": {"prompt": "anglický opis obrazu", "en": "WHO LIFTS|*THIS?*", "sk": "KTO TOTO|*ZDVIHNE?*", "nori": "wow|sad|smug|happy", "target": [x, y]}` (`|` = nový riadok, `*slovo*` = úderné slovo). Každé nové dlhé video ho musí mať.

## Majiteľ 25. 12. 2026: „náhľadovky sú slabé“ – nové záväzné pravidlo
Náhľadovka dlhého videa NIKDY nie je záber z videa s nápisom. Je to samostatne poskladaný obraz s JEDNOU myšlienkou, ktorú pochopíš za pol sekundy aj bez textu:
- jedna obrovská vec, ktorá tam nemá čo robiť (zátka z vane v Gibraltári), alebo tvár s jasnou emóciou (nahnevaná čajka nad vydeseným červíkom)
- 2–4 slová, ktoré spolu s obrazom tvoria otázku (WHERE IS THE SEA? / IT'S LYING), nikdy nie názov videa
- text nikdy nezakrýva hlavu, oči ani hlavnú vec a nikdy netečie von z obrazu; najviac tri hlavné prvky, výrazné farby, veľké oči
- vzory: nature/thumb_gull.py, atlas-geography-studio/geo3d/thumb_med.py. Hotový obrázok vždy najprv pozri zmenšený na 320 px.

## Majiteľ 27. 12. 2026: „zase si prestal robiť tie dobré náhľadovky“ – záväzný štýl pre VŠETKY kreslené kanály
Vzor je Quietly Legendary „ONE MAN SAID NO“: **červený obraz udalosti v pozadí, JEDEN obrovský vystrihnutý predmet alebo postava s hrubým bielym okrajom,
2–4 obrie slová, jedno na roztrhnutom zlatom papieri.** Nikdy plochý záber z miestnosti s malými vecami.
- Nástroj: `nowmation/poster_kit.py` (red_bg, glow, sticker, words, save). Pri kreslených kanáloch je predmet vykreslená vrstva (Nori, vták, zlatá tehla) namiesto fotky.
- Vzory: `nori/examples/poster_svajci.py` (Naučíme sa: fotka bane Merkers v pozadí, Nori + zlato), `nowmation/nature/poster_magpie.py` (nowMation: strom s hniezdom v pozadí, straka zblízka).
- Postava len hlava a hruď, keď by ju chvost alebo nohy zmenšili. Predmet zaberá aspoň polovicu výšky. `save()` hneď spustí thumbguard.
