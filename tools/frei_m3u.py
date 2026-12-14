#!/usr/bin/env python3
"""Freie Sender: erzeugt frei/<land>.m3u aus frei/<land>.txt (Kennung|Name|Gruppe|Adresse|Sperre).
NUR offizielle, kostenlose Streams vom Server/CDN des Senders selbst. Prüfen: tools/frei_check.sh frei/*.txt"""
import glob, os
BASE = "https://bigpercaso.github.io/lumitvpro/frei/"
# Logos: frei/logo/<Kennung>.png (einmalig aus der iptv-org-Logo-Datenbank geladen, PNG max. 400 px, selbst gehostet)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# TV-Programm: frei/epg.xml (tools/frei_epg.py, alle paar Stunden per GitHub Action). Listen mit mindestens einem
# Sender darin bekommen url-tvg – die App ordnet dann über tvg-id zu.
import re
EPG = set(re.findall(r'<channel id="([^"]+)"', open(os.path.join(ROOT, "frei", "epg.xml"), encoding="utf-8").read())) \
    if os.path.exists(os.path.join(ROOT, "frei", "epg.xml")) else set()
for txt in sorted(glob.glob(os.path.join(ROOT, "frei", "*.txt"))):
    ids = [l.split("|")[0] for l in open(txt, encoding="utf-8").read().splitlines() if l.strip()]
    head = f'#EXTM3U url-tvg="{BASE}epg.xml"' if EPG & set(ids) else "#EXTM3U"
    out = [head, "# Lumi TV Pro – freie Sender. Offizielle, kostenlose Livestreams der Sender selbst."]
    for n, line in enumerate(l for l in open(txt, encoding="utf-8").read().splitlines() if l.strip()):
        tid, name, grp, url, _ = line.split("|")
        logo = f' tvg-logo="{BASE}logo/{tid}.png"' if os.path.exists(os.path.join(ROOT, "frei", "logo", tid + ".png")) else ""
        out.append(f'#EXTINF:-1 tvg-id="{tid}" tvg-chno="{n + 1}" tvg-name="{name}"{logo} group-title="{grp}",{name}')
        out.append(url)
    open(txt[:-4] + ".m3u", "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(os.path.basename(txt)[:-4], n + 1, "Sender")
