#!/bin/bash
# Build a release zip of this kit and its checksum file. It does NOT tag, push or upload anything:
# it prints the commands for that, so a person decides.   Usage: tools/release.sh 1.0.0
set -euo pipefail
cd "$(dirname "$0")/.."
V="${1:?usage: tools/release.sh VERSION (e.g. 1.0.0)}"
if [ -n "$(git status --porcelain)" ]; then echo "Commit or stash your changes first."; exit 1; fi
# the helpers' copies of the skills must match skills/ (python3 tools/sync-skills.py makes them match)
for d in .agents/skills .claude/skills; do
  if [ -L "$d" ] || ! diff -r skills "$d" >/dev/null 2>&1; then echo "Stopped: $d isn't a real copy of skills/. Run python3 tools/sync-skills.py, commit, and try again."; exit 1; fi
done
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

# the pictures' hidden details (camera, place, names): needs exiftool, and it's one more layer of care, not a guarantee
if command -v exiftool >/dev/null; then
  PICS=$(find "$SCAN" -type f \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.webp' -o -iname '*.gif' -o -iname '*.tif' -o -iname '*.tiff' -o -iname '*.heic' \))
  if [ -n "$PICS" ] && exiftool -q -q -a -s -G1 --System:all --File:all --ExifTool:all $PICS | grep -a -i -E "GPS|$WORDS"; then
    echo "Stopped: a picture above carries a place or a word from the list. Clean it (exiftool -all= or mat2) and commit again."; rm -f "dist/$NAME.zip"; exit 1
  fi
else
  echo "Pictures' hidden details not checked: no exiftool (or try mat2)."
fi

# what goes public: this branch and the tags. Pushing other branches too? RELEASE_REFS="HEAD --tags other-branch"
REFS="${RELEASE_REFS:-HEAD --tags}"

# a secret scanner knows hundreds of key formats our word list doesn't: the files going out, then every commit,
# because the history goes public too. Betterleaks if you have it, else Gitleaks; neither sends anything anywhere.
if command -v betterleaks >/dev/null; then LEAKS=betterleaks; FILES=fs; elif command -v gitleaks >/dev/null; then LEAKS=gitleaks; FILES=dir; else LEAKS=; fi
if [ -n "$LEAKS" ]; then
  if ! "$LEAKS" "$FILES" "$SCAN" --redact --no-banner; then echo "Stopped: $LEAKS found something that looks like a key or password (shown above, hidden)."; rm -f "dist/$NAME.zip"; exit 1; fi
  if ! "$LEAKS" git . --log-opts="$REFS" --redact --no-banner; then echo "Stopped: $LEAKS found something in the history. Change that key or password first, then clean the history."; rm -f "dist/$NAME.zip"; exit 1; fi
else
  echo "Not scanned for keys: no gitleaks or betterleaks. Install one before a public release."
fi

# the history goes out with your names in it: every author and email on what you publish, checked against the list
echo "Names and emails in the history you publish (they'll be public):"; git log $REFS --format='  %an <%ae>%n  %cn <%ce>' | sort -u
if git log $REFS --format='%an <%ae>%n%cn <%ce>' | grep -a -i -E "$WORDS"; then echo "Stopped: a name or email above is on your list."; rm -f "dist/$NAME.zip"; exit 1; fi
if git log $REFS -p | grep -a -i -q -E "$WORDS"; then echo "Stopped: an older commit contains a word from the list (git log $REFS -p | grep -i -E ... to find it)."; rm -f "dist/$NAME.zip"; exit 1; fi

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
