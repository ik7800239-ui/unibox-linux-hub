"""
UniBox Wine Runner — Runs Windows .exe PC Games with DirectX 9 & Mesa Performance Tweaks.
"""
import os
import shutil
import subprocess
from core.system_boost import open_in_terminal


def is_wine_installed():
    return shutil.which("wine") is not None


def is_gaming_prefix_ready():
    return os.path.exists(os.path.expanduser("~/.wine_games"))


def setup_gaming_prefix():
    script = (
        "export WINEPREFIX=\"$HOME/.wine_games\"; "
        "export WINEARCH=win32; "
        "echo '[*] Creating 32-bit Gaming Wine prefix (~/.wine_games)...'; "
        "wineboot -u; "
        "if command -v winetricks >/dev/null 2>&1; then "
        "  echo '[+] Installing DirectX 9 & VC++ runtimes (GTA SA / NFS / Vice City)...'; "
        "  winetricks -q d3dx9 vcrun2005 vcrun2008 || true; "
        "  echo '[+] Checking Gallium Nine (D3D9 Direct Hardware Boost)...'; "
        "  winetricks -q galliumnine || true; "
        "fi; "
        "echo 'Gaming Wine Prefix Ready!'"
    )
    return open_in_terminal(script)


def launch_exe(exe_path, mesa_tweaks=True, color_16bit=False):
    if not os.path.exists(exe_path):
        return False, f"File not found: {exe_path}"
    if not is_wine_installed():
        return False, "Wine is not installed. Run ./setup.sh first."

    env = os.environ.copy()
    if is_gaming_prefix_ready():
        env["WINEPREFIX"] = os.path.expanduser("~/.wine_games")
        env["WINEARCH"] = "win32"

    env["WINEDEBUG"] = "-all"
    env["WINEESYNC"] = "1"

    if mesa_tweaks:
        env["MESA_GL_VERSION_OVERRIDE"] = "3.0"
        env["MESA_GLSL_VERSION_OVERRIDE"] = "130"
        env["MESA_NO_ERROR"] = "1"
        env["mesa_glthread"] = "true"
        env["vblank_mode"] = "0"
        env["force_s3tc_enable"] = "true"
        cache_dir = "/dev/shm/unibox_shader_cache"
        os.makedirs(cache_dir, exist_ok=True)
        env["MESA_SHADER_CACHE_DIR"] = cache_dir

    game_dir = os.path.dirname(os.path.abspath(exe_path))
    game_file = os.path.basename(exe_path)

    cmd = ["wine", game_file]
    if shutil.which("gamemoderun"):
        cmd = ["gamemoderun"] + cmd

    subprocess.Popen(cmd, cwd=game_dir, env=env)
    return True, f"Launched Windows game: {game_file}"
