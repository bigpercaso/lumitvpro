#!/usr/bin/env python3
"""Demo-Inhalte für Lumi TV Pro (App-Prüfung durch Apple, Bildschirmfotos): nur frei lizenzierte bzw. öffentliche Testinhalte.

Schreibt demo/lumi-demo.m3u (Sender + Filme) und demo/epg.xml (TV-Programm für 8 Tage ab heute).
Läuft täglich per GitHub-Workflow (.github/workflows/demo-epg.yml), damit das Programm nie abläuft.

Quellen:
- Blender Open Movies (Creative Commons BY): Sintel, Tears of Steel, Elephants Dream, Big Buck Bunny – blender.org
- Öffentliche HLS-Teststreams von Apple (bipbop), Mux und Google Shaka
"""
import datetime as dt, pathlib, xml.sax.saxutils as sx

BASE = "https://bigpercaso.github.io/lumitvpro/demo/"
OUT = pathlib.Path(__file__).resolve().parent.parent / "demo"
W = "https://upload.wikimedia.org/wikipedia/commons/"

CHANNELS = [  # id, Name, Gruppe, Stream, Logo  (Reihenfolge = Sendernummer)
    ("lumi4", "Lumi Cinema", "Animation", "https://test-streams.mux.dev/tos_ismc/main.m3u8", "lumi4.png"),
    ("lumi3", "Lumi Kids", "Animation", "https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8", "lumi3.png"),
    ("lumi1", "Lumi Demo 1", "Demo", "https://devstreaming-cdn.apple.com/videos/streaming/examples/img_bipbop_adv_example_fmp4/master.m3u8", "lumi1.png"),
    ("lumi2", "Lumi Demo 2", "Demo", "https://devstreaming-cdn.apple.com/videos/streaming/examples/bipbop_16x9/bipbop_16x9_variant.m3u8", "lumi2.png"),
]
MOVIES = [  # Name, Gruppe, Datei, Poster
    ("Sintel (2010)", "Open Movies", "https://download.blender.org/demo/movies/Sintel.2010.1080p.mkv", W + "8/8f/Sintel_poster.jpg"),
    ("Tears of Steel (2012)", "Open Movies", "https://download.blender.org/demo/movies/ToS/tears_of_steel_720p.mov", W + "7/70/Tos-poster.png"),
    ("Elephants Dream (2006)", "Open Movies", "https://download.blender.org/ED/ED_1024.avi", W + "e/e8/Elephants_Dream_s5_both.jpg"),
    ("Big Buck Bunny (2008)", "Animation", "https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8", W + "c/c5/Big_buck_bunny_poster_big.jpg"),
    ("Sintel – Trailer", "Trailer", "https://download.blender.org/durian/trailer/sintel_trailer-720p.mp4", W + "8/8f/Sintel_poster.jpg"),
]
SHOWS = {  # Programmtitel je Sender (Titel, Beschreibung), wiederholt sich im Wechsel
    "lumi1": [("Lumi Magazin", "Neues aus der Welt der Technik."), ("Testbild am Morgen", "Farben, Töne und Zahlen."),
              ("Wetter & Verkehr", "Der Überblick für die Region."), ("Lumi Live", "Gespräche und Gäste im Studio.")],
    "lumi2": [("Dokumentation: Die Erde", "Landschaften aus aller Welt."), ("Lumi Nachrichten", "Das Wichtigste des Tages."),
              ("Natur pur", "Unterwegs in Wäldern und Bergen."), ("Reportage", "Menschen und ihre Geschichten.")],
    "lumi3": [("Big Buck Bunny", "Ein großer Hase nimmt es mit drei frechen Nagern auf. (Blender Foundation, CC BY)"),
              ("Kurzfilm-Zeit", "Animierte Kurzfilme für die ganze Familie."), ("Zeichentrick-Klassiker", "Lustige Geschichten zum Mitlachen.")],
    "lumi4": [("Tears of Steel", "Science-Fiction in Amsterdam. (Blender Foundation, CC BY)"),
              ("Sintel", "Ein Mädchen sucht ihren Drachen. (Blender Foundation, CC BY)"),
              ("Elephants Dream", "Der erste offene Animationsfilm. (Blender Foundation, CC BY)")],
}


def m3u():
    lines = [f'#EXTM3U url-tvg="{BASE}epg.xml"']
    for cid, name, grp, url, logo in CHANNELS:
        lines += [f'#EXTINF:-1 tvg-id="{cid}" tvg-name="{name}" tvg-logo="{BASE}{logo}" group-title="{grp}",{name}', url]
    for name, grp, url, poster in MOVIES:
        lines += [f'#EXTINF:-1 tvg-type="movie" tvg-name="{name}" tvg-logo="{poster}" group-title="{grp}",{name}', url]
    (OUT / "lumi-demo.m3u").write_text("\n".join(lines) + "\n", encoding="utf-8")


def epg():
    start = dt.datetime.now(dt.timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0) - dt.timedelta(days=1)
    f = lambda t: t.strftime("%Y%m%d%H%M%S +0000")
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<tv generator-info-name="Lumi TV Pro Demo">']
    for cid, name, *_ in CHANNELS:
        out.append(f'  <channel id="{cid}"><display-name>{sx.escape(name)}</display-name></channel>')
    for cid, *_ in CHANNELS:
        shows, t, i = SHOWS[cid], start, 0
        while t < start + dt.timedelta(days=9):
            title, desc = shows[i % len(shows)]
            mins = 60 if i % 3 else 90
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
