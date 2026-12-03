> **Presunuté:** stickman videá sa teraz vyrábajú v repozitári realistic-cartoon-video-studio (priečinok `stickman/`, návod STICKMAN.md), kde sú všetky kľúče. Tento repozitár už sám nič nevyrába.

# What If? Stickman Studio

Plne animované stickman Shorts (9:16, 1080x1920) typu „Čo ak zješ alobal?“. Bez grafickej karty, všetko beží zadarmo na GitHub Actions.

**Každý deň raz (cca 5:17)** workflow *Make What-If Short*:
1. Cloudflare AI (Llama, zadarmo) vymyslí novú šialenú tému (nikdy nie tú, čo je v `topics_done.txt`) a napíše scenár po anglicky aj po slovensky.
2. Animácia sa nakreslí **raz** (`studio/make_short.py`, stickman z `studio/stick.py`: röntgen brucha, záchod, nemocnica, omdletie, výbuch…).
3. Nadabuje sa **dvakrát**: EN a SK hlas (Google Chirp 3 HD, záloha Edge TTS), hudba, zvukové gagy, titulky s karaoke zvýraznením.
4. Do Telegramu prídu 2 videá + 2 náhľadovky + názov, popis a hashtagy na skopírovanie. Videá sú aj v Actions → Artifacts.

**Vlastná téma:** Actions → Make What-If Short → Run workflow → do poľa *topic* napíš napr. `What if you ate 1 kg of ketchup?`.

**Secrets** (Settings → Secrets and variables → Actions): `GOOGLE_TTS_KEY`, `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`.

Lokálny test bez AI: `python3 studio/make_short.py examples/aluminium_foil.json out/test`

Nikdy nič nezverejňuje, nahrávaš sám. Ikony: Twemoji (CC-BY 4.0). Audio syntéza v `studio/audio` je MIT.
