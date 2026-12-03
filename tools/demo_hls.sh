#!/bin/bash
# Erzeugt kurze HLS-Sender-Streams (2 Min., 720p) aus Blender Open Movies (Creative Commons BY) für die Demo-Sender.
# Läuft in GitHub (.github/workflows/demo-hls.yml, braucht ffmpeg). Ergebnis: demo/hls/<name>/index.m3u8
set -euo pipefail
cd "$(dirname "$0")/.."
IA=https://archive.org/download
clip() { # name, quelle, start-sekunde
  local out=demo/hls/$1; rm -rf "$out"; mkdir -p "$out"
  ffmpeg -hide_banner -loglevel error -ss "$3" -i "$2" -t 120 -map 0:v:0 -map 0:a:0? \
    -vf "scale=-2:720" -c:v libx264 -preset veryfast -b:v 1400k -maxrate 1600k -bufsize 3000k -g 48 -keyint_min 48 -sc_threshold 0 \
    -c:a aac -b:a 96k -ac 2 -f hls -hls_time 6 -hls_playlist_type vod -hls_segment_filename "$out/s%03d.ts" "$out/index.m3u8"
  echo "$1: $(du -sh "$out" | cut -f1)"
}
clip sintel https://download.blender.org/demo/movies/Sintel.2010.1080p.mkv 150
clip spring "$IA/spring_blenderopenmovie/Spring%20-%20Blender%20Open%20Movie%20-%20YouTube.mp4" 70
clip cosmos "$IA/CosmosLaundromatFirstCycle/Cosmos%20Laundromat%20-%20First%20Cycle%20%281080p%29.mp4" 40
clip caminandes "$IA/Caminandes1LlamaDrama/01_llama_drama_1080p.mp4" 0
clip elephants https://download.blender.org/ED/ED_1024.avi 60
