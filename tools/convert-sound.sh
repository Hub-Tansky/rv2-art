#!/bin/sh
# Converts one delivered sound to the pack format: OGG Vorbis, mono, 44100 Hz, no metadata (reproducible).
# Usage: tools/convert-sound.sh <source file> <pack file, e.g. pack/main/sounds/SMG.ogg> [ffmpeg audio filter]
# Any format ffmpeg reads (WAV, FLAC, OGG, MP3). The optional filter trims or fades, e.g. "atrim=0.10:0.55".
# Music (Menu.ogg, Music.ogg) stays stereo: copy it in as delivered instead.
set -eu
src=${1:?usage: tools/convert-sound.sh <source> <pack file> [filter]}
out=${2:?usage: tools/convert-sound.sh <source> <pack file> [filter]}
filter=${3:-anull}
mkdir -p "$(dirname "$out")"
ffmpeg -v error -y -i "$src" -map_metadata -1 -fflags +bitexact -flags:a +bitexact -af "$filter" \
    -ac 1 -ar 44100 -c:a libvorbis -q:a 6 "$out"
