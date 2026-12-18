"""
UniBox System Boost — RAM, zRAM, 10GB Virtual Swap, CPU & Kernel Diagnostics.
"""
import os
import shutil
import subprocess
import tempfile


def get_memory_stats():
    stats = {"mem_total": 0, "mem_avail": 0, "swap_total": 0, "swap_free": 0, "zram_total": 0}
    try:
        with open("/proc/meminfo", "r") as f:
            avail_kb = 0
            free_kb = 0
            for line in f:
                parts = line.split()
                if len(parts) < 2:
                    continue
                val = int(parts[1])
                if parts[0] == "MemTotal:":
                    stats["mem_total"] = val // 1024
                elif parts[0] == "MemAvailable:":
                    avail_kb = val
                elif parts[0] == "MemFree:":
                    free_kb = val
                elif parts[0] == "SwapTotal:":
                    stats["swap_total"] = val // 1024
                elif parts[0] == "SwapFree:":
                    stats["swap_free"] = val // 1024
            stats["mem_avail"] = (avail_kb if avail_kb > 0 else free_kb) // 1024
    except Exception:
        pass

    try:
        with open("/proc/swaps", "r") as f:
            for line in f:
                if "zram" in line:
                    parts = line.split()
                    if len(parts) >= 3:
                        stats["zram_total"] += int(parts[2]) // 1024
    except Exception:
        pass
    return stats


def sys_ram_mb():
    return get_memory_stats()["mem_total"] or 2048


def sys_cores():
    return os.cpu_count() or 2


def check_mitigations_off():
    try:
        with open("/proc/cmdline", "r") as f:
            return "mitigations=off" in f.read()
    except Exception:
        return False


def check_intel_uxa():
    return os.path.exists("/etc/X11/xorg.conf.d/20-intel-gma.conf")


def detect_gpu_name():
    if not shutil.which("lspci"):
        return "Unknown GPU"
    try:
        out = subprocess.check_output(["lspci"], text=True, timeout=5)
        for line in out.splitlines():
            if any(k in line.lower() for k in ("vga", "3d", "display")):
                return line.split(":", 2)[-1].strip()
    except Exception:
        pass
    return "Standard Display"


def open_in_terminal(command_str):
    """Write command to a temporary bash script (avoids quote-escaping bugs) and run in a terminal."""
    fd, script_path = tempfile.mkstemp(prefix="unibox_task_", suffix=".sh")
    with os.fdopen(fd, "w") as f:
        f.write("#!/bin/bash\n")
        f.write(command_str + "\n")
        f.write('echo ""\n')
        f.write('read -rp "Press Enter to close..."\n')
        f.write('rm -f "$0"\n')
    os.chmod(script_path, 0o755)

    terms = [
        ("roxterm", ["roxterm", "-e", "bash", script_path]),
        ("lxterminal", ["lxterminal", "-e", f"bash {script_path}"]),
        ("xfce4-terminal", ["xfce4-terminal", "-e", f"bash {script_path}"]),
        ("x-terminal-emulator", ["x-terminal-emulator", "-e", "bash", script_path]),
        ("xterm", ["xterm", "-e", "bash", script_path]),
    ]
    for bin_name, argv in terms:
        if shutil.which(bin_name):
            subprocess.Popen(argv)
            return True, f"Opened in {bin_name}"
    return False, f"No graphical terminal found. Run script manually: bash {script_path}"


def flush_ram_cache():
    cmd = "sync && sudo sh -c 'echo 3 > /proc/sys/vm/drop_caches'"
    return open_in_terminal(cmd)


def enable_10gb_swap():
    script = (
        "set -e; "
        "FREE_GB=$(df -BG --output=avail / | tail -n 1 | tr -dc '0-9'); "
        "if [ \"${FREE_GB:-0}\" -lt 14 ]; then echo \"Need >=14GB free on / (found ${FREE_GB}GB)\"; exit 1; fi; "
        "SWAP=/unibox_turbo_swap; "
        "if [ ! -f $SWAP ]; then "
        "  echo 'Creating 10GB Virtual RAM swapfile...'; "
        "  (sudo fallocate -l 10G $SWAP 2>/dev/null && sudo chmod 600 $SWAP && sudo mkswap $SWAP >/dev/null && sudo swapon -p 10 $SWAP 2>/dev/null) || "
        "  (sudo rm -f $SWAP && sudo dd if=/dev/zero of=$SWAP bs=1M count=10240 status=progress && sudo chmod 600 $SWAP && sudo mkswap $SWAP && sudo swapon -p 10 $SWAP); "
        "else "
        "  sudo swapon -p 10 $SWAP 2>/dev/null || true; "
        "fi; "
        "if ! grep -q $SWAP /etc/fstab; then echo \"$SWAP none swap sw,pri=10 0 0\" | sudo tee -a /etc/fstab >/dev/null; fi; "
        "sudo sysctl -w vm.swappiness=20 vm.vfs_cache_pressure=50 >/dev/null; "
        "echo '10GB Virtual RAM Active!'; free -h"
    )
    return open_in_terminal(script)


def enable_grub_cpu_boost():
    script = (
        "set -e; "
        "if [ ! -f /etc/default/grub ]; then echo '/etc/default/grub not found'; exit 1; fi; "
        "[ ! -f /etc/default/grub.unibox.backup ] && sudo cp /etc/default/grub /etc/default/grub.unibox.backup; "
        "if ! grep -q 'mitigations=off' /etc/default/grub; then "
        "  sudo sed -i 's/^GRUB_CMDLINE_LINUX_DEFAULT=\"\\([^\"]*\\)\"/GRUB_CMDLINE_LINUX_DEFAULT=\"\\1 mitigations=off nowatchdog\"/' /etc/default/grub; "
        "  sudo update-grub; "
        "  echo 'GRUB updated! Reboot PC once to activate +25-30% Core 2 Duo speed boost.'; "
        "else "
        "  echo 'mitigations=off already enabled in GRUB!'; "
        "fi"
    )
    return open_in_terminal(script)
