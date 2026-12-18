"""
UniBox Retro Runner — Runs PS1, GBA, NES, SNES, Arcade ROMs at 60 FPS via RetroArch.
"""
import os
import shutil
import subprocess

RETRO_EXTENSIONS = {
    ".gba", ".gbc", ".gb", ".nes", ".sfc", ".smc",
    ".n64", ".z64", ".bin", ".cue", ".chd", ".iso", ".md", ".gen",
}


def is_retroarch_installed():
    return shutil.which("retroarch") is not None


def launch_rom(rom_path=None):
    if not is_retroarch_installed():
        return False, "RetroArch is not installed. Run ./setup.sh first."

    env = os.environ.copy()
    env["SDL_AUDIODRIVER"] = "alsa"
    env["vblank_mode"] = "0"

    cmd = ["retroarch"]
    if rom_path:
        if not os.path.exists(rom_path):
            return False, f"ROM not found: {rom_path}"
        cmd.append(rom_path)

    if shutil.which("gamemoderun"):
        cmd = ["gamemoderun"] + cmd

    subprocess.Popen(cmd, env=env)
    return True, f"Launched RetroArch{(': ' + os.path.basename(rom_path)) if rom_path else ''}"
