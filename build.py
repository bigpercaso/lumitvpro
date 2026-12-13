# Baut die Seiten aus Kopf + Inhalt + Fuß:  python3 build.py
import pathlib

HERE = pathlib.Path(__file__).parent
PAGES = [
    ("index.html", "Support", "Lumi TV Pro – Support"),
    ("datenschutz.html", "Datenschutz", "Lumi TV Pro – Datenschutz / Privacy"),
    ("agb.html", "Nutzungsbedingungen", "Lumi TV Pro – Nutzungsbedingungen / Terms"),
    ("impressum.html", "Impressum", "Lumi TV Pro – Impressum / Legal notice"),
    ("launcher-datenschutz.html", "Datenschutz Launcher", "Lumi Launcher – Datenschutz / Privacy"),
]


def head(title, current):
    links = "".join(
        f'<a href="{f}"{" class=on" if f == current else ""}>{n}</a>' for f, n, _ in PAGES
    )
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
<header><div class="wrap">
<a class="logo" href="index.html"><span>▶</span>Lumi TV Pro</a>
<nav>{links}</nav>
</div></header>
<main><div class="wrap">
"""


FOOT = """</div></main>
<footer><div class="wrap">
<a href="impressum.html">Impressum</a><a href="datenschutz.html">Datenschutz</a><a href="agb.html">Nutzungsbedingungen</a><a href="mailto:lumitv.support@gmail.com">lumitv.support@gmail.com</a>
</div></footer>
</body>
</html>
"""

for file, _, title in PAGES:
    body = (HERE / "inhalt" / file).read_text(encoding="utf-8")
    (HERE / file).write_text(head(title, file) + body + FOOT, encoding="utf-8")
    print("gebaut:", file)
