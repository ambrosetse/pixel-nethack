#!/usr/bin/env bash
# Push the web zip to itch.io with butler.
#
#   tools/web/itch_push.sh ZIP TARGET USERVERSION
#   tools/web/itch_push.sh dist/PixelNethack-v1.0.0-web.zip ambrosetse/pixel-nethack:web v1.0.0
#
# butler reads its key from BUTLER_API_KEY. With no key, or with DRY_RUN=1,
# it only checks the zip and prints the command it would run.
set -euo pipefail

BUTLER_VERSION=15.32.0
BUTLER_URL="https://broth.itch.zone/butler/linux-amd64/$BUTLER_VERSION/archive/default"
BUTLER_SHA256=2335971394ef6596f95ded0833e85ee28755e13761716ef4c91d6b11f69162f5

zip=${1:?zip}
target=${2:?target, e.g. user/game:channel}
userversion=${3:?userversion}

# itch.io's HTML upload needs index.html at the root of the zip.
python3 -I - "$zip" <<'EOF'
import sys, zipfile
names = zipfile.ZipFile(sys.argv[1]).namelist()
missing = [n for n in ("index.html", "index.js", "index.wasm", "index.pck") if n not in names]
if missing:
    sys.exit("%s is not an itch.io web zip, missing at its root: %s" % (sys.argv[1], ", ".join(missing)))
print("%s: %d files, index.html at the root" % (sys.argv[1], len(names)))
EOF

cmd=(butler push "$zip" "$target" --userversion "$userversion")
if [ -z "${BUTLER_API_KEY:-}" ] || [ "${DRY_RUN:-0}" = 1 ]; then
    if [ -z "${BUTLER_API_KEY:-}" ] && [ -n "${GITHUB_ACTIONS:-}" ]; then
        echo "::warning::No itch.io key (BUTLER_API_KEY): not uploading"
    fi
    echo "dry run, would run: BUTLER_API_KEY=*** ${cmd[*]}"
    exit 0
fi

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
curl -sSfL "$BUTLER_URL" -o "$work/butler.zip"
echo "$BUTLER_SHA256  $work/butler.zip" | sha256sum -c --quiet
python3 -I -m zipfile -e "$work/butler.zip" "$work/butler"
chmod +x "$work/butler/butler"
PATH="$work/butler:$PATH"
butler --version
"${cmd[@]}"
