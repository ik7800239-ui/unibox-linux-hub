"""
UniBox Multi-Store Catalog
Real, verified installers across Linux Apps, Windows Gaming Tools, Android Stores, & Free Games.
"""
import os
import shutil
import subprocess
from core.system_boost import open_in_terminal


STORE_ITEMS = {
    "Linux Apps": [
        {
            "name": "Google Chrome (Official .deb)",
            "desc": "Official 64-bit Google Chrome browser for Linux",
            "badge": "Browser",
            "cmd": (
                "curl -L --fail --progress-bar -o /tmp/chrome.deb "
                "'https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb' && "
                "sudo apt-get update && sudo apt-get install -y /tmp/chrome.deb && rm -f /tmp/chrome.deb"
            ),
        },
        {
            "name": "FreeTube (Ad-Free YouTube)",
            "desc": "Lightweight desktop YouTube app from FreeTubeApp/FreeTube",
            "badge": "YouTube",
            "cmd": (
                "URL=$(python3 -c \"import json,urllib.request; "
                "d=json.load(urllib.request.urlopen(urllib.request.Request('https://api.github.com/repos/FreeTubeApp/FreeTube/releases/latest',headers={'User-Agent':'UniBox'}))); "
                "print(next(a['browser_download_url'] for a in d['assets'] if a['name'].endswith(('amd64.deb'))))\"); "
                "curl -L --fail --progress-bar -o /tmp/ft.deb \"$URL\" && "
                "sudo apt-get update && sudo apt-get install -y /tmp/ft.deb && rm -f /tmp/ft.deb"
            ),
        },
        {
            "name": "VLC Media Player",
            "desc": "Play any video, movie, or audio format offline",
            "badge": "Media",
            "cmd": "sudo apt-get update && sudo apt-get install -y vlc",
        },
        {
            "name": "LibreOffice Suite",
            "desc": "Word, Excel & PowerPoint compatible office apps",
            "badge": "Office",
            "cmd": "sudo apt-get update && sudo apt-get install -y libreoffice",
        },
        {
            "name": "GIMP Image Editor",
            "desc": "Open-source Photoshop alternative for image editing",
            "badge": "Design",
            "cmd": "sudo apt-get update && sudo apt-get install -y gimp",
        },
        {
            "name": "Full Debian App Store (Synaptic)",
            "desc": "Browse & install 50,000+ Linux packages graphically",
            "badge": "Store",
            "cmd": "sudo synaptic",
            "gui": True,
        },
    ],
    "Windows & PC Gaming": [
        {
            "name": "32-bit Gaming Wine + DirectX 9",
            "desc": "Setup ~/.wine_games + d3dx9 + vcrun2005/2008 + Gallium Nine (GTA SA Ready)",
            "badge": "Required",
            "cmd": (
                "export WINEPREFIX=\"$HOME/.wine_games\" WINEARCH=win32; "
                "wineboot -u && "
                "winetricks -q d3dx9 vcrun2005 vcrun2008 || true; "
                "winetricks -q galliumnine || true"
            ),
        },
        {
            "name": "Winetricks Visual Manager",
            "desc": "Install custom Windows DLLs, fonts & DirectX components easily",
            "badge": "Tool",
            "cmd": "WINEPREFIX=\"$HOME/.wine_games\" winetricks --gui || winetricks --gui",
            "gui": True,
        },
        {
            "name": "7-Zip & UnRAR Archive Tools",
            "desc": "Extract compressed Windows game .zip / .rar / .7z packs",
            "badge": "Utility",
            "cmd": "sudo apt-get update && sudo apt-get install -y p7zip-full unrar-free",
        },
    ],
    "Android & Play Store": [
        {
            "name": "Aurora Store (Play Store Client APK)",
            "desc": "Download official Play Store apps & games APK directly into ~/Downloads/APKs",
            "badge": "Play Store",
            "cmd": (
                "mkdir -p \"$HOME/Downloads/APKs\" && "
                "URL=$(python3 -c \"import re,urllib.request; "
                "b='https://auroraoss.com/downloads/AuroraStore/Release/'; "
                "h=urllib.request.urlopen(urllib.request.Request(b,headers={'User-Agent':'UniBox'})).read().decode(); "
                "apks=sorted(set(re.findall(r'href=\\\"([^\\\"]+\\.apk)\\\"', h))); "
                "print(apks[-1] if apks[-1].startswith('http') else b+apks[-1].lstrip('./'))\"); "
                "curl -L --fail --progress-bar -o \"$HOME/Downloads/APKs/AuroraStore.apk\" \"$URL\" && "
                "echo 'Saved to ~/Downloads/APKs/AuroraStore.apk'"
            ),
        },
        {
            "name": "F-Droid App Store APK",
            "desc": "Open-source Android App Store saved into ~/Downloads/APKs",
            "badge": "Store APK",
            "cmd": (
                "mkdir -p \"$HOME/Downloads/APKs\" && "
                "curl -L --fail --progress-bar -o \"$HOME/Downloads/APKs/F-Droid.apk\" 'https://f-droid.org/F-Droid.apk' && "
                "echo 'Saved to ~/Downloads/APKs/F-Droid.apk'"
            ),
        },
        {
            "name": "Android Translation Layer (No-VM)",
            "desc": "Install latest ATL AppImage from GitHub for direct lightweight APKs",
            "badge": "Direct APK",
            "cmd": (
                "mkdir -p \"$HOME/.local/share/unibox-atl\" && "
                "URL=$(python3 -c \"import json,urllib.request; "
                "d=json.load(urllib.request.urlopen(urllib.request.Request('https://api.github.com/repos/pkgforge-dev/android_translation_layer-AppImage/releases/latest',headers={'User-Agent':'UniBox'}))); "
                "print(next(a['browser_download_url'] for a in d['assets'] if a['name'].lower().endswith('.appimage') and ('x86_64' in a['name'].lower() or 'amd64' in a['name'].lower())))\"); "
                "curl -L --fail --progress-bar -o \"$HOME/.local/share/unibox-atl/android-translation-layer.AppImage\" \"$URL\" && "
                "chmod +x \"$HOME/.local/share/unibox-atl/android-translation-layer.AppImage\" && "
                "echo 'ATL installed!'"
            ),
        },
        {
            "name": "Genymobile scrcpy (Latest)",
            "desc": "Mirror & control your USB Android phone at 60 FPS",
            "badge": "USB Mirror",
            "cmd": (
                "URL=$(python3 -c \"import json,urllib.request; "
                "d=json.load(urllib.request.urlopen(urllib.request.Request('https://api.github.com/repos/Genymobile/scrcpy/releases/latest',headers={'User-Agent':'UniBox'}))); "
                "print(next(a['browser_download_url'] for a in d['assets'] if 'linux-x86_64' in a['name'].lower() and a['name'].lower().endswith('.tar.gz')))\"); "
                "curl -L --fail --progress-bar -o /tmp/scrcpy.tar.gz \"$URL\" && "
                "sudo mkdir -p /opt/scrcpy && sudo tar -xzf /tmp/scrcpy.tar.gz -C /opt/scrcpy --strip-components=1 && "
                "sudo ln -sf /opt/scrcpy/scrcpy /usr/local/bin/scrcpy && rm -f /tmp/scrcpy.tar.gz && echo 'scrcpy ready!'"
            ),
        },
    ],
    "Free Linux & Retro Games": [
        {
            "name": "SuperTuxKart (3D Kart Racing)",
            "desc": "Smooth open-source Mario Kart style 3D racing game",
            "badge": "Racing",
            "cmd": "sudo apt-get update && sudo apt-get install -y supertuxkart",
        },
        {
            "name": "Minetest / Luanti (Minecraft-style)",
            "desc": "Ultra-light block building & survival game (runs smoothly on 2GB RAM)",
            "badge": "Sandbox",
            "cmd": "sudo apt-get update && sudo apt-get install -y minetest",
        },
        {
            "name": "OpenArena (Fast FPS Shooter)",
            "desc": "Classic arena shooter — super fast 60 FPS on Core 2 Duo",
            "badge": "Action FPS",
            "cmd": "sudo apt-get update && sudo apt-get install -y openarena",
        },
        {
            "name": "RetroArch + Console Cores",
            "desc": "Play PS1 (Tekken 3), GBA (Pokemon), NES (Mario/Contra) at 60 FPS",
            "badge": "Emulator",
            "cmd": "sudo apt-get update && sudo apt-get install -y retroarch && retroarch",
        },
    ],
}


def run_store_item(item):
    if item.get("gui"):
        subprocess.Popen(["bash", "-c", item["cmd"]])
        return True, f"Opened {item['name']}"
    return open_in_terminal(item["cmd"])


def launch_web_app(name, url):
    for browser in ("google-chrome", "chromium", "firefox-esr"):
        if shutil.which(browser):
            if browser == "firefox-esr":
                subprocess.Popen([browser, url])
            else:
                subprocess.Popen([
                    browser, "--enable-low-res-tiling",
                    "--disable-dev-shm-usage", f"--app={url}"
                ])
            return True, f"Launched {name} in {browser}"
    return False, "No browser installed (install Google Chrome from Store tab)."
