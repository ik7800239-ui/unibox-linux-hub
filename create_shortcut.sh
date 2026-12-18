#!/bin/bash
# ─────────────────────────────────────────────────────────────────
#  UniBox — Desktop Shortcut, Start Menu & .ubox File Association
# ─────────────────────────────────────────────────────────────────

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$(which python3)"
ICON="$DIR/assets/icon.svg"
[ ! -f "$ICON" ] && ICON="$DIR/assets/icon.png"

DESKTOP_DIR="$HOME/Desktop"
APPS_DIR="$HOME/.local/share/applications"
MIME_DIR="$HOME/.local/share/mime/packages"

mkdir -p "$DESKTOP_DIR" "$APPS_DIR" "$MIME_DIR"

# 1. Main Desktop & Menu Shortcut
cat > "$DESKTOP_DIR/UniBox.desktop" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=UniBox
GenericName=Universal Game & App Hub
Comment=Run Windows, Android, Retro & Linux Apps with Multi-Store
Exec=$PY $DIR/main.py
Path=$DIR
Icon=$ICON
Terminal=false
Categories=Game;Utility;Emulator;
StartupNotify=true
EOF

chmod +x "$DESKTOP_DIR/UniBox.desktop"
cp "$DESKTOP_DIR/UniBox.desktop" "$APPS_DIR/UniBox.desktop"
chmod +x "$APPS_DIR/UniBox.desktop"

if command -v gio &>/dev/null; then
    gio set "$DESKTOP_DIR/UniBox.desktop" metadata::trusted true 2>/dev/null || true
fi

# 2. Register .ubox MIME type & double-click opener
cat > "$MIME_DIR/unibox.xml" << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<mime-info xmlns="http://www.freedesktop.org/standards/shared-mime-info">
  <mime-type type="application/x-ubox-package">
    <comment>UniBox Universal Game &amp; App Package</comment>
    <glob pattern="*.ubox"/>
  </mime-type>
</mime-info>
EOF

cat > "$APPS_DIR/unibox-runner.desktop" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=UniBox Runner
Exec=$PY $DIR/main.py %f
Icon=$ICON
Terminal=false
NoDisplay=true
MimeType=application/x-ubox-package;
EOF

if command -v update-mime-database &>/dev/null; then
    update-mime-database "$HOME/.local/share/mime" 2>/dev/null || true
fi
if command -v update-desktop-database &>/dev/null; then
    update-desktop-database "$APPS_DIR" 2>/dev/null || true
fi
if command -v xdg-mime &>/dev/null; then
    xdg-mime default unibox-runner.desktop application/x-ubox-package 2>/dev/null || true
fi

echo "✅ Desktop shortcut created: $DESKTOP_DIR/UniBox.desktop"
echo "✅ Start Menu & .ubox double-click association registered!"
