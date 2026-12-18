#!/bin/bash
# ─────────────────────────────────────────────────────────────────
#  UniBox — 1-Click All-in-One Setup Installer for antiX / Debian
#  Installs: Python UI, Wine32/DX9, RetroArch, QEMU/KVM/ADB,
#            GDebi/Synaptic, zRAM, nohang, scrcpy, ATL & Shortcuts
# ─────────────────────────────────────────────────────────────────
set -e

B='\033[1m'; G='\033[0;32m'; Y='\033[1;33m'; R='\033[0;31m'; C='\033[0;36m'; N='\033[0m'
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo -e "${C}${B}┌──────────────────────────────────────────────────────────┐${N}"
echo -e "${C}${B}│       UniBox — Universal Emulator & Store Installer      │${N}"
echo -e "${C}${B}└──────────────────────────────────────────────────────────┘${N}"
echo ""

sudo -v

echo -e "${B}[1/7] Enabling 32-bit multiarch & updating package lists...${N}"
sudo dpkg --add-architecture i386
sudo apt-get update

echo -e "${B}[2/7] Installing Python GUI, Stores & Essential Tools...${N}"
sudo apt-get install -y --no-install-recommends \
    python3 python3-pip python3-tk python3-pil python3-pil.imagetk python3-requests \
    curl wget unzip zenity mesa-utils

echo -e "${B}[2b/7] Installing Game Engines, Emulator & Boost Packages...${N}"
for pkg in wine wine32 wine64 winetricks retroarch qemu-system-x86 qemu-system-gui qemu-utils adb \
           gdebi synaptic p7zip-full unrar-free libfuse2 cpufrequtils zram-tools nohang earlyoom \
           libd3dadapter9-mesa libd3dadapter9-mesa:i386 gamemode aapt; do
    sudo apt-get install -y --no-install-recommends "$pkg" >/dev/null 2>&1 \
        && echo -e "  ${G}✓${N} $pkg" \
        || echo -e "  ${Y}! Skipped/unavailable: $pkg${N}"
done

echo -e "${B}[3/7] Installing CustomTkinter UI library...${N}"
pip3 install --user --break-system-packages -r "$DIR/requirements.txt" -q 2>/dev/null || \
    pip3 install --user -r "$DIR/requirements.txt" -q
python3 -c "import tkinter, customtkinter, PIL, requests; print('  Python UI modules OK!')"

echo -e "${B}[4/7] Downloading GitHub Add-ons (scrcpy & Android Translation Layer)...${N}"
SCRCPY_URL=$(python3 - << 'PY_SC' || true
import json, urllib.request
req = urllib.request.Request("https://api.github.com/repos/Genymobile/scrcpy/releases/latest", headers={"User-Agent": "UniBox"})
data = json.load(urllib.request.urlopen(req, timeout=20))
for a in data.get("assets", []):
    n = a.get("name", "").lower()
    if "linux-x86_64" in n and n.endswith(".tar.gz"):
        print(a["browser_download_url"])
        break
PY_SC
)
if [ -n "$SCRCPY_URL" ] && curl -L --fail --connect-timeout 20 -o /tmp/scrcpy.tar.gz "$SCRCPY_URL"; then
    sudo mkdir -p /opt/scrcpy
    sudo tar -xzf /tmp/scrcpy.tar.gz -C /opt/scrcpy --strip-components=1
    [ -x /opt/scrcpy/scrcpy ] && sudo ln -sf /opt/scrcpy/scrcpy /usr/local/bin/scrcpy
    rm -f /tmp/scrcpy.tar.gz
    echo -e "  ${G}✓${N} Genymobile/scrcpy installed"
else
    echo -e "  ${Y}! scrcpy download skipped (can install anytime from Multi-Store tab)${N}"
fi

ATL_URL=$(python3 - << 'PY_ATL' || true
import json, urllib.request
req = urllib.request.Request("https://api.github.com/repos/pkgforge-dev/android_translation_layer-AppImage/releases/latest", headers={"User-Agent": "UniBox"})
data = json.load(urllib.request.urlopen(req, timeout=20))
for a in data.get("assets", []):
    n = a.get("name", "").lower()
    if n.endswith(".appimage") and ("x86_64" in n or "amd64" in n):
        print(a["browser_download_url"])
        break
PY_ATL
)
if [ -n "$ATL_URL" ] && curl -L --fail --connect-timeout 20 -o /tmp/atl.AppImage "$ATL_URL"; then
    sudo mkdir -p /opt/atl
    sudo mv /tmp/atl.AppImage /opt/atl/android-translation-layer.AppImage
    sudo chmod 0755 /opt/atl/android-translation-layer.AppImage
    sudo ln -sf /opt/atl/android-translation-layer.AppImage /usr/local/bin/android-translation-layer
    echo -e "  ${G}✓${N} Android Translation Layer installed"
else
    echo -e "  ${Y}! ATL download skipped (can install anytime from Multi-Store tab)${N}"
fi

echo -e "${B}[5/7] Configuring zRAM, Anti-Freeze (nohang) & Low-RAM Kernel Tuning...${N}"
sudo tee /etc/default/zramswap > /dev/null << 'EOF'
ALGO=lz4
PERCENT=60
PRIORITY=100
EOF
[ -x /etc/init.d/zramswap ] && (sudo service zramswap restart 2>/dev/null || true)
[ -x /etc/init.d/nohang ] && (sudo service nohang restart 2>/dev/null || true)

sudo tee /etc/sysctl.d/99-unibox-performance.conf > /dev/null << 'EOF'
vm.swappiness=20
vm.vfs_cache_pressure=50
vm.dirty_background_ratio=5
vm.dirty_ratio=10
EOF
sudo sysctl -p /etc/sysctl.d/99-unibox-performance.conf >/dev/null 2>&1 || true

# Intel GMA UXA optimization (only if Intel GPU detected)
if lspci 2>/dev/null | grep -iE "vga|3d|display" | grep -qi "intel"; then
    sudo mkdir -p /etc/X11/xorg.conf.d
    sudo tee /etc/X11/xorg.conf.d/20-intel-gma.conf > /dev/null << 'EOF'
Section "Device"
    Identifier  "Intel Graphics"
    Driver      "intel"
    Option      "AccelMethod" "uxa"
    Option      "TearFree" "false"
    Option      "TripleBuffer" "false"
EndSection
EOF
    echo -e "  ${G}✓${N} Intel GMA low-latency UXA config applied"
fi

echo -e "${B}[6/7] Configuring KVM permissions & installing 'unirun' CLI...${N}"
if [ -e /dev/kvm ]; then
    groups | grep -q kvm || { sudo usermod -aG kvm "$USER"; echo -e "  ${Y}! Log out & back in once for KVM group.${N}"; }
fi

sed "s|__UNIBOX_DIR__|$DIR|g" "$DIR/unirun.sh" | sudo tee /usr/local/bin/unirun > /dev/null
sudo chmod 755 /usr/local/bin/unirun

echo -e "${B}[7/7] Creating Desktop Shortcut & .ubox File Association...${N}"
chmod +x "$DIR/create_shortcut.sh" "$DIR/main.py" "$DIR/unirun.sh"
bash "$DIR/create_shortcut.sh"

echo ""
echo -e "${G}${B}════════════════════════════════════════════════════════════${N}"
echo -e "${G}${B}✅ UniBox Setup Complete!${N}"
echo -e "${G}${B}════════════════════════════════════════════════════════════${N}"
echo -e "• Double-click the ${B}UniBox${N} icon on your Desktop, OR run: ${B}python3 main.py${N}"
echo -e "• Double-click any ${B}.ubox${N} package to play/launch directly!"
