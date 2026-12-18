# UniBox — Universal Emulator, Multi-Store & `.ubox` Game Hub for Linux

A clean, lightweight, all-in-one desktop hub (no neon clutter) built for **antiX / Debian Linux** (including **Core 2 Duo + 2 GB RAM**).

---

## Quick Start (1-Click Setup)

```bash
unzip -o UniBox.zip && cd UniBox
chmod +x setup.sh
./setup.sh
```
After setup finishes:
- Double-click the **UniBox** icon on your **Desktop** (or run `python3 main.py`)!

---

## Features Included

1. **Universal Runner & Library (`🏠 Home & Library`)**:
   - Open & pin any **`.ubox`**, Windows **`.exe`**, Android **`.apk`**, Retro ROM (**`.gba`, `.nes`, `.sfc`, `.iso`, `.bin`**), Linux **`.AppImage`**, or **`.deb`** file!
   - Quick launchers for Google Chrome, YouTube, WhatsApp, RetroArch, Android Hub & File Manager.
2. **Multi-Store Hub (`🛍️ Multi-Store Hub`)**:
   - **Linux Apps**: Official Google Chrome (`.deb`), FreeTube (Ad-Free YouTube), VLC, LibreOffice, GIMP, Synaptic Store, GDebi `.deb` installer.
   - **Windows & PC Gaming**: 1-click 32-bit Gaming Wine prefix + DirectX 9 (`d3dx9`, `vcrun2005`, `vcrun2008`, `galliumnine`), Winetricks, 7-Zip/UnRAR.
   - **Android & Play Store**: Aurora Store APK (Play Store client), F-Droid APK, Android Translation Layer (`pkgforge-dev/android_translation_layer-AppImage`), `Genymobile/scrcpy`.
   - **Free Linux & Retro Games**: SuperTuxKart, Minetest, OpenArena, RetroArch.
3. **Android & APK Hub (`📱 Android & APKs`)**:
   - Full Android x86 QEMU/KVM Emulator (Android 4.4 KitKat & 7.1 Nougat from SourceForge + `HWACCEL=0` Core 2 Duo guide).
   - Direct APK Runner (ATL No-VM) + USB Phone Mirror (`scrcpy`) + ADB App Installer & APK Extractor/Share.
4. **Universal `.ubox` Packager (`📦 .ubox Packager`)**:
   - Pack any game folder, ROM, APK, or AppImage into a single portable **`.ubox`** file you can double-click anywhere on Linux!
5. **Turbo Boost (`⚡ Turbo Boost`)**:
   - Live RAM + zRAM + Swap monitor, 1-click Cache Flush, **10 GB Virtual RAM**, **GRUB `mitigations=off`** (+25-30% CPU boost), Intel GMA UXA check & hardware diagnostics.
