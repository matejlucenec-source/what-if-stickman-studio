#!/usr/bin/env python3
"""Prototype films (owner 2026-12-31: "Sprav nejaké prototypy videa pre každý kanál"): one xv style per channel, the style's own
picture kept (PICTURE = WORDS: the narration says exactly what the demo shows), our narration in the channel's language and voice.
Writes films/<name>/index.html (demo + text replacements) and films/<name>/lines.json (voice lines at their picture time).
    python3 xv/proto/films.py"""
import json, os
X = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

F = {
 'tsd_radar': dict(style='aviation-blackbox-radar', ch='They Sealed the Door', lang='en', voice='en-US-Chirp3-HD-Algieba', col='#FFC21A', lines=[
   (0, 4.5, "Your plane just vanished from radar."),
   (4.5, 8, "One sweep ago, it was still turning."),
   (8, 10, "Then the dot froze."),
   (10, 14, "But two orange boxes kept listening."),
   (14, 20, "One records every word in the cockpit. The other records height, speed and every switch."),
   (20, 24, "That's how investigators hear what radar never saw.")], rep=[]),
 '3dversteht_kabel': dict(style='civic-infra-exploded', ch='3D Versteht', lang='de', voice='de-DE-Chirp3-HD-Charon', col='#FFB347', lines=[
   (0.18, 4.0, "Wie kommt ein Video über den Ozean?"),
   (4.08, 6.31, "Alles beginnt mit einem Lichtpuls."),
   (6.36, 9.0, "Ein Kabel unter der Straße bringt ihn zur Küste."),
   (9.10, 11.5, "Stahldraht schützt das Kabel."),
   (11.55, 14.0, "Glasfasern tragen das Licht."),
   (14.08, 16.45, "Das Kabel liegt auf dem Meeresboden,"),
   (16.48, 19.0, "quer über den Atlantik."),
   (19.08, 21.45, "Am anderen Ufer übernimmt ein lokales Netz"),
   (21.46, 24.0, "und bringt das Video auf deinen Bildschirm.")],
   rep=[('["HOW IT","WORKS"]', '["SO","GEHT\'S"]'), ('["YOUR","SCREEN"]', '["DEIN","BILDSCHIRM"]'), ('["LOCAL","NETWORK"]', '["LOKALES","NETZ"]'),
        ('["BURIED","LINES"]', '["KABEL IM","BODEN"]'), ('["STEEL","ARMOR"]', '["STAHL","PANZER"]'), ('["GLASS","FIBERS"]', '["GLAS","FASERN"]'),
        ('["OCEAN","CROSSING"]', '["QUER DURCHS","MEER"]'), ('"How it works"', '"So geht\'s"'), ('"Under the street"', '"Unter der Straße"'),
        ('"Inside the cable"', '"Im Kabel"'), ('"Across the Atlantic"', '"Über den Atlantik"'), ('"Back on land"', '"Wieder an Land"'), ('if(cap) st.drawText', 'if(false&&cap) st.drawText')]),
 'gni_pankreas': dict(style='bio-cellular-micro', ch='Get New Infos', lang='en', voice='en-US-Chirp3-HD-Charon', col='#1FD5FF', lines=[
   (0, 4.5, "Every bite you eat wakes up an organ you've never seen."),
   (4.5, 8.5, "Your pancreas, hiding behind your stomach."),
   (8.5, 13.5, "Tiny clusters of cells pump out digestive juice."),
   (13.5, 18.5, "It all drains into one small duct,"),
   (18.5, 21.5, "straight into your small intestine,"),
   (21.5, 24, "where it takes your food apart.")], rep=[]),
 'naucimesa_duha': dict(style='kurzgesagt-cosmos', ch='Naučíme sa', lang='sk', voice='sk-SK-Chirp3-HD-Puck', col='#FFBE0B', lines=[
   (0, 4.5, "Dokáže jeden kryštál urobiť dúhu?"),
   (4.5, 9, "Pošleme cezeň lúč bieleho svetla."),
   (9, 13, "Keď svetlo vojde do kryštálu šikmo, zlomí sa."),
   (13, 18.5, "Fialová sa láme viac ako červená, a tak sa farby rozídu."),
   (18.5, 24, "Všetky tie farby boli v bielom svetle od začiatku.")],
   rep=[('"The find"', '"Nález"'), ('"The test"', '"Pokus"'), ('"Refraction"', '"Lom svetla"'), ('"Dispersion"', '"Rozklad"'), ('"The spectrum"', '"Spektrum"')]),
 'nowmation_klobuk': dict(style='cgpgrey-stick-logic', ch='Nowmation', lang='en', voice='en-US-Chirp3-HD-Algenib', col='#FFFFFF', lines=[
   (0, 4.5, "The captain's hat is free. Nine pirates get one vote each."),
   (4.5, 9, "Three names. Everyone picks one."),
   (9, 14, "The count: four, three, two. Most votes wins."),
   (14, 19, "But five pirates wanted someone else."),
   (19, 24, "So most of the crew never chose their new captain. Would you call that fair?")], rep=[]),
 'pribehobox_klobuk': dict(style='cgpgrey-stick-logic', ch='Príbehobox', lang='sk', voice='sk-SK-Chirp3-HD-Charon', col='#FFFFFF', lines=[
   (0, 4.5, "Kapitánsky klobúk je voľný. Deväť pirátov má po jednom hlase."),
   (4.5, 9, "Tri mená. Každý vyberie jedno."),
   (9, 14, "Sčítanie: štyri, tri, dva. Vyhráva ten, kto má najviac."),
   (14, 19, "Lenže piati piráti chceli niekoho iného."),
   (19, 24, "Väčšina posádky si teda nového kapitána nevybrala. Je to podľa teba férové?")],
   rep=[('"Five of us picked someone else!"', '"Piati z nás chceli niekoho iného!"'), ('"Who Gets the Hat?"', '"Kto dostane klobúk?"'),
        ('balloon(st,"Who gets the hat?"', 'balloon(st,"Kto dostane klobúk?"'), ('"One pirate, one vote."', '"Jeden pirát, jeden hlas."'),
        ('"Now row."', '"Teraz veslujte."'), ('"Four picked me."', '"Mňa vybrali štyria."')]),
 'atlas_filistinci': dict(style='ancient-civ-mapboard', ch='Atlas Geography', lang='en', voice='en-US-Chirp3-HD-Fenrir', col='#E8B04B', lines=[
   (0, 4.2, "Who were the Philistines?"),
   (4.2, 7.8, "Around 1200 BC, newcomers sailed across the eastern Mediterranean."),
   (7.8, 12, "Some settled on the southern coast of Canaan."),
   (12, 15.7, "Three of their cities stood right by the sea."),
   (15.7, 19, "Ekron and Gath lay farther inland."),
   (19, 24, "And their potters painted clay in a style from the Aegean.")], rep=[('    caption(t, st);', '    /* our karaoke captions */')]),
 'ql_cip': dict(style='coldfusion-empire', ch='Quietly Legendary', lang='en', voice='en-US-Chirp3-HD-Orus', col='#F3E6C8', lines=None, rep=[]),
}

def main():
    for name, f in F.items():
        src = open(os.path.join(X, 'styles', f['style'], 'demo', 'index.html'), encoding='utf-8').read()
        for a, b in f['rep']:
            assert a in src, (name, a); src = src.replace(a, b)
        d = os.path.join(X, 'films', name); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(src)
        lines = f['lines']
        if lines is None:   # coldfusion: its own voice lines are already the story (true, neutral)
            import re
            st = [(float(a), float(b), v) for a, b, v in re.findall(r'start:\s*([\d.]+),\s*end:\s*([\d.]+).*?voice:"([^"]+)"', src, re.S)]
            lines = st
        json.dump(dict(channel=f['ch'], lang=f['lang'], voice=f['voice'], color=f['col'], style=f['style'],
                       lines=[dict(t0=a, t1=b, text=t) for a, b, t in lines]), open(os.path.join(d, 'lines.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(name, len(lines), 'lines')

if __name__ == '__main__':
    main()
