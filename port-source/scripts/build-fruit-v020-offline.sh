#!/bin/bash
# Rebuild the tested v0.2.0 offline first-install candidate from pinned sources
# and a checksum-verified local December Rapid package. NEVER auto-publish.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

export FRUIT_OFFLINE_RC=1
export FRUIT_DECEMBER_DATA_DIR="${FRUIT_DECEMBER_DATA_DIR:-$HOME/Library/Application Support/Zero-K}"
export ZKMACOS_VERSION=0.2.0
export ZKMACOS_BUILD_NUMBER=2026120102
export ZKMACOS_BUILD_RAW=1
unset SPARKLE_PUBLIC_ED_KEY SPARKLE_PRIVATE_ED_KEY
export CI=true

OUTPUT="$HOME/Desktop/FRUIT-v0.2.0-December-BUNDLED-OFFLINE-RC-from-source.dmg"
test ! -e "$OUTPUT" || { echo "STOP: Output already exists: $OUTPUT" >&2; exit 1; }
test -f "$FRUIT_DECEMBER_DATA_DIR/packages/ea34cf7623f03a43a2ab5f263f00e849.sdp" || {
    echo "STOP: Patched December Rapid archive is missing." >&2; exit 1;
}
if pgrep -fl 'Zero-K.app/Contents/MacOS|Zero-K-Helper' >/dev/null 2>&1; then
    echo "STOP: Quit running Zero-K applications first." >&2; exit 1;
fi
echo "=== RAPID INDEX / BUNDLE REGRESSION TEST ==="
python3 tests/test-fruit-v020-seed.py
echo "=== BUILD OFFLINE CANDIDATE FROM SOURCE ==="
bash scripts/build-app.sh
echo "=== VERIFY BUNDLED GAME PATCHES AND ALL POOL OBJECTS ==="
python3 scripts/check-fruit-v020-bundle.py dist/Zero-K.app --full
echo "=== BUILD DMG ==="
bash scripts/build-dmg.sh
echo "=== VERIFY MOUNTED DMG ==="
MOUNT="$(mktemp -d "$ROOT/build/fruit-mount.XXXXXX")"
cleanup() {
    hdiutil detach "$MOUNT" -quiet >/dev/null 2>&1 || true
    rmdir "$MOUNT" >/dev/null 2>&1 || true
}
trap cleanup EXIT
hdiutil attach -readonly -nobrowse -mountpoint "$MOUNT" "$ROOT/dist/Zero-K-macOS-arm64.dmg" >/dev/null
test -L "$MOUNT/Applications" || { echo 'STOP: DMG missing Applications alias.' >&2; exit 1; }
test -x "$MOUNT/Zero-K.app/Contents/MacOS/Zero-K" || { echo 'STOP: DMG missing application.' >&2; exit 1; }
python3 scripts/check-fruit-v020-bundle.py "$MOUNT/Zero-K.app" --full
codesign --verify --deep --strict "$MOUNT/Zero-K.app"
echo "=== COPY UNIQUE OFFLINE TEST ARTIFACT ==="
ditto "$ROOT/dist/Zero-K-macOS-arm64.dmg" "$OUTPUT"
shasum -a 256 "$OUTPUT"
echo "TEST ONLY: $OUTPUT"
echo "STOP: Offline-only modified Rapid archive; do not upload to a public release or enable multiplayer."
