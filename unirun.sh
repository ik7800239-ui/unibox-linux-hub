#!/bin/bash
# ─────────────────────────────────────────────────────────────────
#  unirun — UniBox Universal Command-Line & Double-Click Launcher
#  Supports: .ubox, .exe, .apk, .gba/.nes/.iso, .AppImage, .deb
# ─────────────────────────────────────────────────────────────────
UNIBOX_DIR="__UNIBOX_DIR__"
if [ ! -d "$UNIBOX_DIR" ]; then
    UNIBOX_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fi
exec python3 "$UNIBOX_DIR/main.py" "$@"
