"""
UniBox Universal .ubox Format & Dispatcher
- Packs any Windows (.exe folder), Retro ROM, Android APK, or Linux AppImage into a single .ubox file
- Detects and runs .ubox, .exe, .apk, retro ROMs, .AppImage, .deb, or .sh on double-click!
"""
import hashlib
import json
import os
import shutil
import stat
import subprocess
import zipfile

from core.wine_runner import launch_exe
from core.retro_runner import RETRO_EXTENSIONS, launch_rom
from core.android_runner import AndroidEngine


CACHE_DIR = os.path.expanduser("~/.cache/unibox")


def create_ubox_package(source_path, out_ubox_path, name, kind, entrypoint="", mesa_tweaks=True, notes=""):
    """
    Create a portable .ubox universal game/app package.
    source_path: file or folder containing the game/app
    kind: 'windows' | 'retro' | 'android' | 'linux'
    """
    if not os.path.exists(source_path):
        return False, f"Source not found: {source_path}"

    if not out_ubox_path.lower().endswith(".ubox"):
        out_ubox_path += ".ubox"

    os.makedirs(os.path.dirname(os.path.abspath(out_ubox_path)), exist_ok=True)

    is_dir = os.path.isdir(source_path)
    if not entrypoint:
        if not is_dir:
            entrypoint = os.path.basename(source_path)
        else:
            return False, "Please choose the main executable/ROM file inside the folder."

    manifest = {
        "format": "ubox-v1",
        "name": name or os.path.basename(source_path),
        "kind": kind,
        "entrypoint": entrypoint.replace("\\", "/"),
        "mesa_tweaks": bool(mesa_tweaks),
        "notes": notes,
    }

    with zipfile.ZipFile(out_ubox_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("unibox.json", json.dumps(manifest, indent=2))
        if not is_dir:
            zf.write(source_path, os.path.join("payload", os.path.basename(source_path)))
        else:
            base_dir = os.path.abspath(source_path)
            for root, _, files in os.walk(base_dir):
                for fn in files:
                    full = os.path.join(root, fn)
                    rel = os.path.relpath(full, base_dir)
                    zf.write(full, os.path.join("payload", rel))

    return True, out_ubox_path


def inspect_ubox(ubox_path):
    with zipfile.ZipFile(ubox_path, "r") as zf:
        data = json.loads(zf.read("unibox.json").decode("utf-8"))
    return data


def launch_ubox(ubox_path):
    if not os.path.exists(ubox_path):
        return False, f"File not found: {ubox_path}"

    try:
        manifest = inspect_ubox(ubox_path)
    except Exception as e:
        return False, f"Invalid .ubox package: {e}"

    stat_key = f"{os.path.abspath(ubox_path)}:{os.path.getmtime(ubox_path)}:{os.path.getsize(ubox_path)}"
    pkg_id = hashlib.md5(stat_key.encode()).hexdigest()[:12]
    safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in manifest.get("name", "app"))
    extract_dir = os.path.join(CACHE_DIR, f"{safe_name}_{pkg_id}")
    marker = os.path.join(extract_dir, ".unibox_ready")

    if not os.path.exists(marker):
        os.makedirs(extract_dir, exist_ok=True)
        with zipfile.ZipFile(ubox_path, "r") as zf:
            zf.extractall(extract_dir)
        with open(marker, "w") as f:
            f.write("ok")

    entry_rel = manifest.get("entrypoint", "").lstrip("/")
    target = os.path.join(extract_dir, "payload", entry_rel)
    if not os.path.exists(target):
        return False, f"Entrypoint missing inside package: {entry_rel}"

    kind = manifest.get("kind", "")
    mesa = manifest.get("mesa_tweaks", True)

    if kind == "windows":
        return launch_exe(target, mesa_tweaks=mesa)
    elif kind == "retro":
        return launch_rom(target)
    elif kind == "android":
        ok, msg = AndroidEngine.run_apk_direct_atl(target)
        if not ok and AndroidEngine.check_adb():
            return AndroidEngine.adb_install_apk(target)
        return ok, msg
    elif kind == "linux":
        st = os.stat(target)
        os.chmod(target, st.st_mode | stat.S_IEXEC)
        env = os.environ.copy()
        env["APPIMAGE_EXTRACT_AND_RUN"] = "1"
        subprocess.Popen([target], cwd=os.path.dirname(target), env=env)
        return True, f"Launched Linux app: {manifest.get('name')}"
    return False, f"Unknown .ubox type: {kind}"


def launch_any_file(path, mesa_tweaks=True):
    """Universal launcher for .ubox, .exe, .apk, retro ROMs, .AppImage, .deb, .sh."""
    if not os.path.exists(path):
        return False, f"File not found: {path}"

    ext = os.path.splitext(path)[1].lower()

    if ext == ".ubox":
        return launch_ubox(path)
    if ext == ".exe":
        return launch_exe(path, mesa_tweaks=mesa_tweaks)
    if ext in RETRO_EXTENSIONS:
        return launch_rom(path)
    if ext == ".apk":
        ok, msg = AndroidEngine.run_apk_direct_atl(path)
        if not ok and AndroidEngine.check_adb():
            return AndroidEngine.adb_install_apk(path)
        return ok, msg
    if ext == ".appimage":
        st = os.stat(path)
        os.chmod(path, st.st_mode | stat.S_IEXEC)
        env = os.environ.copy()
        env["APPIMAGE_EXTRACT_AND_RUN"] = "1"
        subprocess.Popen([path], cwd=os.path.dirname(path), env=env)
        return True, f"Launched AppImage: {os.path.basename(path)}"
    if ext == ".deb":
        if shutil.which("gdebi-gtk"):
            subprocess.Popen(["sudo", "gdebi-gtk", path])
            return True, f"Opened in GDebi: {os.path.basename(path)}"
        from core.system_boost import open_in_terminal
        return open_in_terminal(f'sudo apt-get install -y "{path}"')
    if ext == ".sh":
        from core.system_boost import open_in_terminal
        return open_in_terminal(f'bash "{path}"')

    return False, f"Unsupported file format: {ext}"
