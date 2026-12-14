#!/bin/zsh
# prüft jede Adresse: Antwort muss #EXTM3U enthalten
for f in "$@"; do
  while IFS='|' read id name grp url geo; do
    r=$(curl -sgL -m 12 -A "Mozilla/5.0 (Macintosh) AppleWebKit/605.1.15 Safari/605.1.15" "$url" | head -c 300 | grep -c EXTM3U)
    [ "$r" = 1 ] && st=OK || st=FEHLT
    print -r -- "$st $f $name"
  done < $f
done
