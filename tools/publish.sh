#!/bin/sh
# Publishes a built pack as a GitHub release: checks its SHA-256, asks for the title (also the release notes) and to submit.
set -eu
file=${1:?usage: tools/publish.sh <path to rv2-art-<n>.tar.gz> <sha256>}
sha=${2:?usage: tools/publish.sh <path to rv2-art-<n>.tar.gz> <sha256>}
tag=$(basename "$file" .tar.gz)
echo "$sha  $file" | shasum -a 256 -c
title=
while [ -z "$title" ]; do printf 'Title: '; read -r title; done
printf 'Submit %s "%s"? [y/N] ' "$tag" "$title"
read -r answer
case $answer in [yY]*) ;; *) echo "Not published"; exit 1 ;; esac
GH_TOKEN=$(gh auth token --user Hub-Tansky) gh release create "$tag" "$file" --repo Hub-Tansky/rv2-art --title "$title" --notes "$title"
