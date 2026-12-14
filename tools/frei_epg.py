#!/usr/bin/env python3
"""Freie Sender: TV-Programm (XMLTV) für frei/epg.xml – NUR aus offenen Programmdaten der Sender selbst
(ohne Schlüssel/Anmeldung). Die M3U-Listen verweisen per url-tvg darauf (tools/frei_m3u.py), die App ordnet über tvg-id zu.

Quellen:
- ARD-Programm (programm-api.ard.de): Das Erste, Dritte, ONE, tagesschau24, phoenix, arte, 3sat, KiKA, ARD alpha
- RTVE (rtve.es/play/guia-tve, „Descargar parrilla“ = offizielle Programmvorschau je Sender und Tag, nur Zeit + Titel):
  La 1, La 2, 24 Horas, 24 Horas Catalunya, Teledeporte, Clan
- DW (dw.com, Livestream-Seite): DW English – liefert nur die nächsten ~12 Stunden, darum werden Sendungen aus der
  zuletzt veröffentlichten Datei behalten (Lauf alle paar Stunden, siehe .github/workflows/frei-epg.yml).

Fällt eine Quelle aus, bleibt deren altes Programm (soweit noch nicht vorbei) erhalten."""
import datetime as dt, html, json, os, re, sys, urllib.request
from zoneinfo import ZoneInfo
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "frei", "epg.xml")
UA = "LumiTVPro-EPG/1.0 (+https://bigpercaso.github.io/lumitvpro/)"

# ARD-Sender → tvg-ids in frei/*.txt (Regionalfenster bekommen das Programm der Landesrundfunkanstalt)
ARD = {
    "daserste": ["DasErste.de"], "one": ["ONE.de"], "tagesschau24": ["tagesschau24.de"], "phoenix": ["Phoenix.de"],
    "arte": ["ARTE.de"], "3sat": ["3sat.de"], "kika": ["KiKA.de"], "alpha": ["ARDalpha.de"],
    "br": ["BRFernsehenSued.de", "BRFernsehenNord.de"], "hr": ["HRFernsehen.de"], "mdr": ["MDRSachsen.de"],
    "ndr": ["NDRNiedersachsen.de", "NDRHamburg.de", "NDRMecklenburgVorpommern.de", "NDRSchleswigHolstein.de"],
    "radiobremen": ["RadioBremenTV.de"], "rbb": ["rbbBerlin.de", "rbbBrandenburg.de"], "sr": ["SRFernsehen.de"],
    "swr": ["SWRBadenWuerttemberg.de", "SWRRheinlandPfalz.de"], "wdr": ["WDR.de"],
}
DAYS = range(-1, 4)  # gestern (für die Zeit um Mitternacht) bis in 3 Tagen


RTVE = {"la1": "La1.es", "la2": "La2.es", "24horas": "24Horas.es", "24horas_catalunya": "24HorasCatalunya.es",
        "teledeporte": "Teledeporte.es", "clan": "Clan.es"}
# Wörter, die in den (komplett großgeschriebenen) RTVE-Titeln groß bleiben
CAPS = {"TVE", "RTVE", "UEFA", "FIFA", "NBA", "ACB", "LALIGA", "TV", "TD", "UCI", "ATP", "WTA", "F1", "MOTOGP", "II", "III", "IV", "EEUU", "ONU", "UE"}


def get_text(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def title_case(t):
    """'LA HORA DE LA 1' → 'La hora de la 1' (Akronyme bleiben)"""
    words = t.split()
    out = []
    for i, w in enumerate(words):
        if w.strip(".,:;()\"'¡!¿?") in CAPS: out.append(w)
        else: out.append(w.capitalize() if i == 0 else w.lower())
    return " ".join(out)


def rtve():
    tz = ZoneInfo("Europe/Madrid")
    out = {}
    today = dt.datetime.now(tz).date()
    for slug, tid in RTVE.items():
        items = []
        for d in range(-1, 3):
            day = today + dt.timedelta(days=d)
            try:
                h = get_text(f"https://www.rtve.es/play/guia-tve/{slug}_{day.strftime('%d%m%Y')}/")
            except Exception as e:
                print("RTVE", slug, day, "Fehler:", e, file=sys.stderr); continue
            last = None
            for li in re.findall(r"<li>(.*?)</li>", h, re.S):
                m = re.search(r"<em>\s*(\d{1,2}):(\d{2})\s*</em>\s*(.*?)\s*</strong>", li, re.S)
                if not m: continue
                hh, mm = int(m.group(1)), int(m.group(2))
                start = dt.datetime.combine(day, dt.time(hh % 24, mm), tz)
                if last and start < last: start += dt.timedelta(days=1)  # nach Mitternacht
                last = start
                title = title_case(html.unescape(re.sub(r"<[^>]+>", "", m.group(3))).strip())
                spans = [html.unescape(x).strip() for x in re.findall(r"<span>(.*?)</span>", li, re.S)]
                sub = next((x[8:].strip() for x in spans if x.startswith("Incluye:")), None)
                sub = title_case(sub) if sub and sub.upper() != m.group(3).strip().upper() else None
                items.append({"start": start, "title": title, "sub": sub, "desc": None, "icon": None})
        items.sort(key=lambda p: p["start"])
        by = {}
        for i, p in enumerate(items):
            nxt = items[i + 1]["start"] if i + 1 < len(items) else p["start"] + dt.timedelta(hours=1)
            if nxt <= p["start"]: continue
            p["stop"] = nxt; by[p["start"]] = p
        if by: out[tid] = by
    return out


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def ts(s):
    """ISO-Zeit (auch '...Z' / '+01:00') → aware datetime"""
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def ard():
    out = {}
    today = dt.date.today()
    for d in DAYS:
        day = (today + dt.timedelta(days=d)).isoformat()
        try:
            data = get(f"https://programm-api.ard.de/program/api/program?day={day}")
        except Exception as e:
            print("ARD", day, "Fehler:", e, file=sys.stderr); continue
        for c in data.get("channels", []):
            ids = ARD.get(c.get("id"))
            if not ids: continue
            for slot in c.get("timeSlots", []):
                for p in slot:
                    try:
                        start, stop = ts(p["broadcastedOn"]), ts(p["broadcastEnd"])
                    except Exception:
                        continue
                    img = ((p.get("images") or {}).get("aspect16x9") or {}).get("src")
                    prog = {"start": start, "stop": stop, "title": p.get("coreTitle") or p.get("title") or "",
                            "sub": p.get("subline") or p.get("coreSubline"), "desc": p.get("synopsis"),
                            "icon": img.replace("{width}", "640") if img else None}
                    for i in ids: out.setdefault(i, {})[start] = prog
    return out


def dw():
    try:
        d = get("https://www.dw.com/graph-api/en/livestream/english")
        slots = d["data"]["livestreamChannels"][0]["nextTimeSlots"]
    except Exception as e:
        print("DW Fehler:", e, file=sys.stderr); return {}
    out = {}
    for s in slots:
        try:
            start, stop = ts(s["startDate"]), ts(s["endDate"])
        except Exception:
            continue
        prog, el = s.get("program") or {}, s.get("programElement") or {}
        title = prog.get("name") or el.get("name") or ""
        sub = el.get("name") if el.get("name") and el.get("name") != title else None
        out[start] = {"start": start, "stop": stop, "title": title, "sub": sub, "desc": el.get("teaser"),
                      "icon": prog.get("posterImageUrl")}
    return {"DWEnglish.de": out} if out else {}


def old():
    """zuletzt veröffentlichtes Programm (für Quellen mit kurzem Zeitfenster oder bei Ausfall)"""
    out = {}
    if not os.path.exists(OUT): return out
    try:
        root = ET.parse(OUT).getroot()
    except ET.ParseError:
        return out
    f = lambda s: dt.datetime.strptime(s, "%Y%m%d%H%M%S %z")
    for p in root.iter("programme"):
        try:
            start, stop = f(p.get("start")), f(p.get("stop"))
        except Exception:
            continue
        t = lambda k: (p.find(k).text if p.find(k) is not None else None)
        icon = p.find("icon")
        out.setdefault(p.get("channel"), {})[start] = {"start": start, "stop": stop, "title": t("title") or "",
            "sub": t("sub-title"), "desc": t("desc"), "icon": icon.get("src") if icon is not None else None}
    return out


def names():
    n = {}
    for f in sorted(os.listdir(os.path.join(ROOT, "frei"))):
        if f.endswith(".txt"):
            for line in open(os.path.join(ROOT, "frei", f), encoding="utf-8"):
                if line.strip(): tid, name = line.split("|")[:2]; n.setdefault(tid, name)
    return n


def main():
    now = dt.datetime.now(dt.timezone.utc)
    keep_from = now - dt.timedelta(hours=6)
    progs = old()
    fresh = {}
    for src in (ard(), rtve(), dw()):
        fresh.update(src)
    for ch, by in fresh.items():
        # neue Daten ersetzen alte im selben Zeitraum
        lo, hi = min(by), max(p["stop"] for p in by.values())
        kept = {s: p for s, p in progs.get(ch, {}).items() if p["stop"] <= lo or s >= hi}
        kept.update(by); progs[ch] = kept
    known = names()
    tv = ET.Element("tv", {"generator-info-name": "Lumi TV Pro – freie Sender",
                           "source-info-name": "Programmdaten der Sender (ARD, RTVE, DW)"})
    for ch in sorted(progs):
        if ch not in known: continue
        c = ET.SubElement(tv, "channel", {"id": ch}); ET.SubElement(c, "display-name").text = known[ch]
    count = 0
    fmt = lambda d: d.strftime("%Y%m%d%H%M%S %z")
    for ch in sorted(progs):
        if ch not in known: continue
        for start in sorted(progs[ch]):
            p = progs[ch][start]
            if p["stop"] < keep_from or p["stop"] <= p["start"] or not p["title"]: continue
            e = ET.SubElement(tv, "programme", {"start": fmt(p["start"]), "stop": fmt(p["stop"]), "channel": ch})
            ET.SubElement(e, "title").text = p["title"]
            if p.get("sub"): ET.SubElement(e, "sub-title").text = p["sub"]
            if p.get("desc"): ET.SubElement(e, "desc").text = p["desc"]
            if p.get("icon"): ET.SubElement(e, "icon", {"src": p["icon"]})
            count += 1
    if count == 0:
        sys.exit("kein Programm – alte Datei bleibt")
    ET.indent(tv, space=" ")
    ET.ElementTree(tv).write(OUT, encoding="utf-8", xml_declaration=True)
    print(len([c for c in progs if c in known]), "Sender,", count, "Sendungen →", OUT)


if __name__ == "__main__":
    main()
