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
