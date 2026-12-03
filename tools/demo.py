#!/usr/bin/env python3
"""Demo-Inhalte für Lumi TV Pro (App-Prüfung durch Apple, Bildschirmfotos): nur frei lizenzierte bzw. öffentliche Testinhalte.

Schreibt demo/lumi-demo.m3u (Sender + Filme) und demo/epg.xml (TV-Programm für 8 Tage ab heute).
Läuft täglich per GitHub-Workflow (.github/workflows/demo-epg.yml), damit das Programm nie abläuft.

Quellen:
- 24 frei erfundene Sender („Lumi …“) mit eigenen Logos (tools/logos.swift → demo/logo/), Programm frei erfunden
- Filme: Blender Open Movies (Creative Commons BY) und gemeinfreie Stummfilme (archive.org), Plakate von Wikimedia Commons (demo/poster/)
- Öffentliche HLS-Teststreams von Apple (bipbop), Mux und Unified Streaming
"""
import datetime as dt, pathlib, xml.sax.saxutils as sx

BASE = "https://bigpercaso.github.io/lumitvpro/demo/"
OUT = pathlib.Path(__file__).resolve().parent.parent / "demo"
IA = "https://archive.org/download/"

# Öffentliche HLS-Teststreams (Apple, Mux, Unified Streaming) – Inhalte: Tears of Steel / Big Buck Bunny (Blender, CC BY), Apple-Testbilder
HLS = {
    "tos": "https://test-streams.mux.dev/tos_ismc/main.m3u8",
    "tos2": "https://demo.unified-streaming.com/k8s/features/stable/video/tears-of-steel/tears-of-steel.ism/.m3u8",
    "bbb": "https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8",
    "bip": "https://devstreaming-cdn.apple.com/videos/streaming/examples/img_bipbop_adv_example_fmp4/master.m3u8",
    "bip16": "https://devstreaming-cdn.apple.com/videos/streaming/examples/bipbop_16x9/bipbop_16x9_variant.m3u8",
    "bip43": "https://devstreaming-cdn.apple.com/videos/streaming/examples/bipbop_4x3/bipbop_4x3_variant.m3u8",
    "bipts": "https://devstreaming-cdn.apple.com/videos/streaming/examples/img_bipbop_adv_example_ts/master.m3u8",
}
# eigene 2-Minuten-Streams aus Blender-Filmen (CC BY), erzeugt von tools/demo_hls.sh
for _n in ("sintel", "spring", "cosmos", "caminandes", "elephants"):
    HLS[_n] = f"{BASE}hls/{_n}/index.m3u8"

CHANNELS = [  # id (= Logo logo/<id>.png), Name, Gruppe, Stream  (Reihenfolge = Sendernummer; alle Sender frei erfunden)
    ("eins", "Lumi 1", "Vollprogramm", "tos"),
    ("zwei", "Lumi 2", "Vollprogramm", "bbb"),
    ("news", "Lumi News", "Nachrichten", "tos2"),
    ("info24", "Lumi 24", "Nachrichten", "bip"),
    ("wetter", "Lumi Wetter", "Nachrichten", "bip16"),
    ("cinema", "Lumi Cinema", "Filme & Serien", "sintel"),
    ("action", "Lumi Action", "Filme & Serien", "tos2"),
    ("krimi", "Lumi Krimi", "Filme & Serien", "elephants"),
    ("serien", "Lumi Serien", "Filme & Serien", "cosmos"),
    ("retro", "Lumi Retro", "Filme & Serien", "elephants"),
    ("comedy", "Lumi Comedy", "Unterhaltung", "bbb"),
    ("show", "Lumi Show", "Unterhaltung", "bip"),
    ("sport", "Lumi Sport", "Sport", "bipts"),
    ("sport2", "Lumi Sport 2", "Sport", "bip16"),
    ("motor", "Lumi Motor", "Sport", "bip43"),
    ("doku", "Lumi Doku", "Doku & Wissen", "cosmos"),
    ("natur", "Lumi Natur", "Doku & Wissen", "spring"),
    ("wissen", "Lumi Wissen", "Doku & Wissen", "bip"),
    ("reise", "Lumi Reise", "Doku & Wissen", "spring"),
    ("kueche", "Lumi Küche", "Doku & Wissen", "bip16"),
    ("kids", "Lumi Kids", "Kinder", "caminandes"),
    ("junior", "Lumi Junior", "Kinder", "bbb"),
    ("musik", "Lumi Musik", "Musik", "bip"),
    ("hits", "Lumi Hits", "Musik", "bip43"),
]

# Filme: Blender Open Movies (Creative Commons BY) und Stummfilm-Klassiker, die in der EU und den USA gemeinfrei sind
# (alle Urheber vor 1956 gestorben). Videos: blender.org / archive.org, Plakate: Wikimedia Commons (lokal in poster/).
MOVIES = [  # Name, Gruppe, Video, Plakat
    ("Sintel (2010)", "Animation", "https://download.blender.org/demo/movies/Sintel.2010.1080p.mkv", "sintel"),
    ("Spring (2019)", "Animation", IA + "spring_blenderopenmovie/Spring%20-%20Blender%20Open%20Movie%20-%20YouTube.mp4", "spring"),
    ("Big Buck Bunny (2008)", "Animation", HLS["bbb"], "bbb"),
    ("Cosmos Laundromat (2015)", "Animation", IA + "CosmosLaundromatFirstCycle/Cosmos%20Laundromat%20-%20First%20Cycle%20%281080p%29.mp4", "cosmos"),
    ("Elephants Dream (2006)", "Animation", "https://download.blender.org/ED/ED_1024.avi", "elephants"),
    ("Caminandes: Llama Drama (2013)", "Animation", IA + "Caminandes1LlamaDrama/01_llama_drama_1080p.mp4", "caminandes"),
    ("Tears of Steel (2012)", "Science-Fiction", "https://download.blender.org/demo/movies/ToS/tears_of_steel_720p.mov", "tos"),
    ("Die Reise zum Mond (1902)", "Science-Fiction", IA + "ATripToTheMoonGeorgeMelies/A%20Trip%20to%20the%20Moon-George%20M%C3%A9li%C3%A8s.mp4", "mond"),
    ("Das Cabinet des Dr. Caligari (1920)", "Horror & Fantasy", IA + "DasKabinettdesDoktorCaligariTheCabinetofDrCaligari/The_Cabinet_of_Dr._Caligari_512kb.mp4", "caligari"),
    ("Der Golem, wie er in die Welt kam (1920)", "Horror & Fantasy", IA + "the-golem-1920/The%20Golem%20%281920%29.mp4", "golem"),
    ("Faust – eine deutsche Volkssage (1926)", "Horror & Fantasy", IA + "FaustF.W.MurnauSilentFilm/Faust2.mp4", "faust"),
    ("Das Wachsfigurenkabinett (1924)", "Horror & Fantasy", IA + "waxworks-1924-restored-movie-720p-hd/waxworks-1924-restored%20movie-720p-hd.mp4", "wachsfiguren"),
    ("Sunrise – Lied von zwei Menschen (1927)", "Drama", IA + "sunrise-a-song-of-two-humans-f.-w.-murnau-1927/Sunrise%20A%20Song%20of%20Two%20Humans%20-%20F.W.%20Murnau%20%281927%29.mp4", "sunrise"),
    ("Panzerkreuzer Potemkin (1925)", "Drama", IA + "BattleshipPotemkin/Battleship_Potemkin_512kb.mp4", "potemkin"),
    ("Intoleranz (1916)", "Drama", IA + "INTOLERANCE_201407/Intolerance-v2.mp4", "intolerance"),
    ("Das Zeichen des Zorro (1920)", "Abenteuer", IA + "vidzo/The-Mark-of-Zorro-v2.mp4", "zorro"),
    ("Der große Eisenbahnraub (1903)", "Abenteuer", IA + "TheGreatTrainRobbery_555/TheGreatTrainRobbery.mp4", "eisenbahnraub"),
    ("Die Austernprinzessin (1919)", "Komödie", IA + "silent-the-oyster-princess/The%20Oyster%20Princess.mp4", "austernprinzessin"),
    ("Nanuk, der Eskimo (1922)", "Dokumentation", IA + "nanookOfTheNorth1922/NanookOfTheNorth1922.mp4", "nanook"),
    ("Der Mann mit der Kamera (1929)", "Dokumentation", IA + "ChelovekskinoapparatomManWithAMovieCamera/Chelovek_s_kino-apparatom_512kb.mp4", "kamera"),
]

S = lambda *pairs: list(pairs)
SHOWS = {  # erfundene Sendungen je Sender (Titel, Beschreibung, Minuten), laufen im Wechsel
    "eins": S(("Guten Morgen Lumi", "Das Frühstücksfernsehen mit Nachrichten, Wetter und Gästen.", 120), ("Lumi Nachrichten", "Das Wichtigste aus aller Welt.", 15),
              ("Tears of Steel", "Science-Fiction in Amsterdam: Eine Gruppe Wissenschaftler will die Welt vor Robotern retten. (Blender Foundation, CC BY)", 75),
              ("Quiz am Abend", "Drei Kandidaten, zehn Fragen, ein Gewinner.", 45), ("Der große Samstagabend", "Musik, Spiele und Überraschungsgäste.", 135), ("Lumi Spätnachrichten", "Der Tag im Überblick.", 30)),
    "zwei": S(("Mittagsmagazin", "Aktuelles aus Politik, Wirtschaft und Kultur.", 60), ("Big Buck Bunny", "Ein großer Hase nimmt es mit drei frechen Nagern auf. (Blender Foundation, CC BY)", 30),
              ("Kommissarin Lind", "Krimireihe: Ein Toter am Hafen gibt Rätsel auf.", 90), ("Natur im Fokus", "Unterwegs im Nationalpark.", 45), ("Kulturzeit", "Theater, Bücher, Ausstellungen.", 45)),
    "news": S(("Lumi News", "Nachrichten im Überblick.", 30), ("Lumi News Spezial", "Hintergründe zum Thema des Tages.", 30), ("Börse am Abend", "Märkte, Kurse, Analysen.", 15),
              ("Das Interview", "Ein Gast, viele Fragen.", 45)),
    "info24": S(("Lumi 24 Live", "Nachrichten rund um die Uhr.", 60), ("Wirtschaft kompakt", "Unternehmen und Märkte.", 30), ("Reportage", "Menschen und ihre Geschichten.", 45)),
    "wetter": S(("Das Wetter", "Aussichten für die nächsten Tage.", 15), ("Wetter-Magazin", "Hitze, Sturm, Schnee – Wetter erklärt.", 30), ("Reisewetter", "So wird das Wetter am Urlaubsort.", 15)),
    "cinema": S(("Sintel", "Ein Mädchen sucht ihren Drachen. (Blender Foundation, CC BY)", 90), ("Spring", "Eine junge Hirtin und ihr Hund stellen sich uralten Geistern. (Blender Studio, CC BY)", 75),
                ("Cosmos Laundromat", "Ein lebensmüdes Schaf erhält ein seltsames Angebot. (Blender Institute, CC BY)", 60), ("Elephants Dream", "Der erste offene Animationsfilm. (Blender Foundation, CC BY)", 60)),
    "action": S(("Tears of Steel", "Science-Fiction-Action. (Blender Foundation, CC BY)", 75), ("Das Zeichen des Zorro", "Douglas Fairbanks als maskierter Held (1920).", 120), ("Action-Nacht", "Explosive Filme am laufenden Band.", 90)),
    "krimi": S(("Kommissarin Lind", "Der stille Zeuge.", 90), ("Tatort Hafenstadt", "Ein Fall für zwei.", 90), ("Cold Case", "Ungelöste Fälle neu aufgerollt.", 45)),
    "serien": S(("Die Nachbarn – Folge 12", "Familienserie.", 45), ("Die Nachbarn – Folge 13", "Familienserie.", 45), ("Station 7", "Krankenhausserie.", 45), ("Kanzlei Berger", "Anwaltsserie.", 45)),
    "retro": S(("Das Cabinet des Dr. Caligari", "Stummfilmklassiker des Expressionismus (1920).", 75), ("Die Reise zum Mond", "Georges Méliès' Pionierfilm (1902).", 30), ("Nosferatu-Abend", "Filmgeschichte zum Gruseln.", 90), ("Sunrise", "F. W. Murnaus Meisterwerk (1927).", 95)),
    "comedy": S(("Stand-up Night", "Die besten Comedians live.", 60), ("Lach mal wieder", "Sketche und Pointen.", 30), ("Big Buck Bunny", "Animationsspaß. (Blender Foundation, CC BY)", 30)),
    "show": S(("Die Lumi Show", "Talk, Musik und Spiele.", 60), ("Promi-Kochduell", "Zwei Promis, ein Menü.", 60), ("Late Night Lumi", "Der Tag mit Augenzwinkern.", 45)),
    "sport": S(("Sport am Morgen", "Ergebnisse und Highlights.", 30), ("Fußball: Das Magazin", "Analysen und Interviews.", 60), ("Tennis live", "Turnierübertragung.", 120), ("Sport kompakt", "Alle Ergebnisse des Tages.", 30)),
    "sport2": S(("Basketball", "Spiel des Tages.", 120), ("Eishockey", "Highlights.", 60), ("Radsport", "Die Bergetappe.", 90)),
    "motor": S(("Motor-Magazin", "Neue Autos im Test.", 60), ("Rallye-Highlights", "Staub, Schotter, Spannung.", 45), ("Oldtimer-Träume", "Klassiker auf vier Rädern.", 45)),
    "doku": S(("Die Erde von oben", "Landschaften aus aller Welt.", 45), ("Geschichte erleben", "Das alte Rom.", 45), ("Mega-Bauwerke", "Brücken, Türme, Tunnel.", 60)),
    "natur": S(("Wildes Europa", "Tiere in Wald und Gebirge.", 45), ("Unter Wasser", "Leben im Korallenriff.", 45), ("Big Buck Bunny", "Ein Hase im Wald. (Blender Foundation, CC BY)", 30)),
    "wissen": S(("Wissen kompakt", "Warum ist der Himmel blau?", 30), ("Das Universum", "Reise zu den Sternen.", 45), ("Erfinder", "Ideen, die die Welt verändert haben.", 45)),
    "reise": S(("Traumziele", "Inseln im Mittelmeer.", 45), ("Städtetrip", "Ein Wochenende in Rom.", 45), ("Mit dem Zug durch Europa", "Von Berlin nach Lissabon.", 60)),
    "kueche": S(("Einfach lecker", "Pasta in 20 Minuten.", 30), ("Backen mit Lumi", "Der perfekte Hefezopf.", 30), ("Grillmeister", "Alles vom Rost.", 45)),
    "kids": S(("Big Buck Bunny", "Ein großer Hase nimmt es mit drei frechen Nagern auf. (Blender Foundation, CC BY)", 30), ("Caminandes", "Ein Lama und ein Zaun. (Blender, CC BY)", 15),
              ("Kurzfilm-Zeit", "Animierte Kurzfilme für die ganze Familie.", 30), ("Zeichentrick-Klassiker", "Lustige Geschichten zum Mitlachen.", 30)),
    "junior": S(("Lumi Junior Morgen", "Spielen, singen, lernen.", 60), ("Bastelstunde", "Heute: Papierflieger.", 30), ("Gute-Nacht-Geschichte", "Zum Einschlafen.", 15)),
    "musik": S(("Charts", "Die Top 20 der Woche.", 60), ("Live im Studio", "Konzert-Session.", 60), ("Klassik am Abend", "Orchesterkonzert.", 90)),
    "hits": S(("Hits nonstop", "Musikvideos am laufenden Band.", 120), ("90er-Party", "Die größten Hits der 90er.", 60), ("Neu & Heiß", "Die neuesten Videos.", 60)),
}


def m3u():
    lines = [f'#EXTM3U url-tvg="{BASE}epg.xml"']
    for n, (cid, name, grp, stream) in enumerate(CHANNELS, 1):
        lines += [f'#EXTINF:-1 tvg-id="{cid}" tvg-chno="{n}" tvg-name="{name}" tvg-logo="{BASE}logo/{cid}.png" group-title="{grp}",{name}', f"{HLS[stream]}?ch={cid}"]
    for name, grp, url, poster in MOVIES:
        lines += [f'#EXTINF:-1 tvg-type="movie" tvg-name="{name}" tvg-logo="{BASE}poster/{poster}.jpg" group-title="{grp}",{name}', url]
    (OUT / "lumi-demo.m3u").write_text("\n".join(lines) + "\n", encoding="utf-8")


def epg():
    start = dt.datetime.now(dt.timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0) - dt.timedelta(days=1)
    f = lambda t: t.strftime("%Y%m%d%H%M%S +0000")
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<tv generator-info-name="Lumi TV Pro Demo">']
    for cid, name, *_ in CHANNELS:  # noqa
        out.append(f'  <channel id="{cid}"><display-name>{sx.escape(name)}</display-name></channel>')
    for cid, *_ in CHANNELS:
        shows, t, i = SHOWS[cid], start, 0
        while t < start + dt.timedelta(days=9):
            title, desc, mins = shows[i % len(shows)]
            end = t + dt.timedelta(minutes=mins)
            out.append(f'  <programme start="{f(t)}" stop="{f(end)}" channel="{cid}"><title lang="de">{sx.escape(title)}</title>'
                       f'<desc lang="de">{sx.escape(desc)}</desc></programme>')
            t, i = end, i + 1
    out.append("</tv>")
    (OUT / "epg.xml").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    m3u(); epg()
    print("geschrieben:", OUT / "lumi-demo.m3u", OUT / "epg.xml")
