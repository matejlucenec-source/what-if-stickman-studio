# YouTube prístup (majiteľ 27. 12. 2026: „zmaž kľúče youtube“)
V repozitári už **nie sú žiadne kľúče k YouTube kanálom**. Staré zašifrované tokeny (yt/tokens) s plným právom boli zmazané,
skript na ich vytváranie (yt/auth.py, yt-auth.yml) a skúšobné nahrávanie (ytup.py, yt-test.yml) tiež. Videá nahráva majiteľ ručne.

Čo urobiť v Google účte (raz, aby staré tokeny prestali platiť aj v histórii gitu):
1. Na každom Google účte s kanálom: https://myaccount.google.com/permissions -> aplikácia, ktorej si dal prístup k YouTube -> „Odstrániť prístup“.
2. Google Cloud Console -> APIs & Services -> Credentials -> OAuth klient -> pridať nový „client secret“, starý zmazať a nový uložiť do GitHub secretu YT_CLIENT_SECRET (len ak ho chceš ešte používať).

Štatistiky (yt-stats.yml) odteraz:
- **YT_API_KEY** (GitHub secret): obyčajný API kľúč s povoleným „YouTube Data API v3“. Číta len verejné čísla, ku kanálom sa nedostane.
- Neskôr pre súkromné štatistiky (udržanie, CTR): token len na čítanie (youtube.readonly + yt-analytics.readonly) v secrete YT_REFRESH_TOKENS
  ako JSON {"id_kanála": "token"}. Nikdy nie do súborov v repozitári.
