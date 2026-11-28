#!/bin/bash
# Build a release zip of this kit and its checksum file. It does NOT tag, push or upload anything:
# it prints the commands for that, so a person decides.   Usage: tools/release.sh 1.0.0
set -euo pipefail
cd "$(dirname "$0")/.."
V="${1:?usage: tools/release.sh VERSION (e.g. 1.0.0)}"
if [ -n "$(git status --porcelain)" ]; then echo "Commit or stash your changes first."; exit 1; fi
mkdir -p dist
NAME="lyric-video-kit-$V"
rm -f "dist/$NAME.zip" "dist/$NAME.zip.minisig" dist/SHA256SUMS
# only files tracked in git: nothing from out/ or build/
git archive --format=zip --prefix="$NAME/" -o "dist/$NAME.zip" HEAD

# look inside every file going out, media tags included, for things that shouldn't: home paths, keys, tokens,
# music-tool song links. Add your own name or handle with LEAK_WORDS="name|handle" tools/release.sh 1.0.0
WORDS="/hom[e]/|/User[s]/|BEGIN [A-Z ]*PRIVAT[E]|gh[p]_|sk-[A-Za-z0-9]{20}|AKIA[0-9A-Z]{16}|suno\.com/song|udio\.com/songs${LEAK_WORDS:+|$LEAK_WORDS}"
SCAN=$(mktemp -d); trap 'rm -rf "$SCAN"' EXIT
unzip -q "dist/$NAME.zip" -d "$SCAN"
if grep -r -a -i -l -E "$WORDS" "$SCAN"; then echo "Stopped: the files above contain something that shouldn't go out."; rm -f "dist/$NAME.zip"; exit 1; fi
for m in $(find "$SCAN" -type f \( -name '*.mp3' -o -name '*.mp4' -o -name '*.m4a' -o -name '*.wav' -o -name '*.flac' \)); do
  if ffprobe -v error -show_entries format_tags -of default=nw=1 "$m" | grep -a -i -E "$WORDS"; then echo "Stopped: tags in $m"; rm -f "dist/$NAME.zip"; exit 1; fi
done

# sign it (minisign asks for the key's password), then the checksums last, so they match what goes up
KEY="${MINISIGN_KEY:-$HOME/.minisign/makenotmolt.key}"
if [ -f "$KEY" ] && command -v minisign >/dev/null; then
  minisign -Sm "dist/$NAME.zip" -s "$KEY" -t "$NAME"
  minisign -Vm "dist/$NAME.zip" -p minisign.pub
else
  echo "Not signed: no minisign or no key at $KEY (set MINISIGN_KEY). Signed releases are the ones we publish."
fi
( cd dist && sha256sum "$NAME.zip" $( [ -f "$NAME.zip.minisig" ] && echo "$NAME.zip.minisig") > SHA256SUMS )
echo "Built in dist/:"; ls dist; cat dist/SHA256SUMS
echo "Next, when you're ready:  git tag -a v$V -m \"v$V\"  and add the CHANGELOG notes to the release."
