"""
UniBox Android Runner — Manages:
  1. Direct APK Runner (Android Translation Layer AppImage — No VM)
  2. Full Android x86 Emulator (QEMU/KVM + SourceForge ISOs + ADB + HWACCEL=0 Guide)
  3. USB Phone Screen Mirroring (Genymobile scrcpy)
"""
import os
import shutil
import subprocess
import threading
import time
from core.system_boost import sys_cores


ANDROID_VERSIONS = {
    "Android 4.4 KitKat (Fastest)": {
        "url": "https://sourceforge.net/projects/android-x86/files/Release%204.4/android-x86-4.4-r5.iso/download",
        "file": "android-x86-4.4-r5.iso",
        "min_ram": 512,
        "desc": "Best for Core 2 Duo + Intel GMA (No black screen, runs on 512MB RAM)",
    },
    "Android 7.1 Nougat (64-bit)": {
        "url": "https://sourceforge.net/projects/android-x86/files/Release%207.1/android-x86_64-7.1-r5.iso/download",
        "file": "android-x86_64-7.1-r5.iso",
        "min_ram": 768,
        "desc": "Play Store & modern APKs (Press 'e' in GRUB & add HWACCEL=0 nomodeset xforcevesa if black screen)",
    },
}


class AndroidEngine:
    def __init__(self, config):
        self.config = config
        self.proc = None
        self.state = "stopped"
        self.error = ""
        self._cbs = []

    def on_state_change(self, cb):
        self._cbs.append(cb)

    def _set_state(self, s, err=""):
        self.state = s
        self.error = err
        for cb in self._cbs:
            try:
                cb(s, err)
            except Exception:
                pass

    @staticmethod
    def check_qemu():
        return shutil.which("qemu-system-x86_64") is not None

    @staticmethod
    def check_kvm():
        return os.path.exists("/dev/kvm") and os.access("/dev/kvm", os.W_OK)

    @staticmethod
    def check_adb():
        return shutil.which("adb") is not None

    @staticmethod
    def check_scrcpy():
        return shutil.which("scrcpy") is not None

    @staticmethod
    def find_atl():
        if shutil.which("android-translation-layer"):
            return "android-translation-layer"
        p = "/opt/atl/android-translation-layer.AppImage"
        if os.path.exists(p):
            return p
        p2 = os.path.expanduser("~/.local/share/unibox-atl/android-translation-layer.AppImage")
        if os.path.exists(p2):
            return p2
        return None

    def create_disk(self, size_gb=8):
        if not shutil.which("qemu-img"):
            raise RuntimeError("qemu-img not installed. Run ./setup.sh first.")
        disk_path = os.path.join(self.config.get("data_dir"), "android_storage.qcow2")
        subprocess.run(
            ["qemu-img", "create", "-f", "qcow2", disk_path, f"{size_gb}G"],
            check=True, capture_output=True, text=True,
        )
        self.config.set("disk_path", disk_path)
        return disk_path

    def start(self, install_mode=False):
        if self.state in ("running", "starting"):
            return
        if not self.check_qemu():
            self._set_state("error", "QEMU not installed. Run ./setup.sh")
            return

        disk = self.config.get("disk_path", "")
        if not disk or not os.path.exists(disk):
            try:
                disk = self.create_disk()
            except Exception as e:
                self._set_state("error", str(e))
                return

        cmd = ["qemu-system-x86_64"]
        if self.config.get("kvm_enabled", True) and self.check_kvm():
            cmd += ["-enable-kvm", "-cpu", "host"]
        else:
            cmd += ["-cpu", "qemu64"]

        cmd += ["-m", f"{self.config.get('ram_mb', 768)}M"]
        cmd += ["-smp", str(min(self.config.get("cpu_cores", 2), sys_cores()))]
        cmd += ["-drive", f"file={disk},if=virtio,format=qcow2"]

        if install_mode:
            iso = self.config.get("iso_path", "")
            if not iso or not os.path.exists(iso):
                self._set_state("error", "Android ISO not found. Download or select ISO first.")
                return
            cmd += ["-boot", "d", "-cdrom", iso]
        else:
            cmd += ["-boot", "c"]

        cmd += ["-vga", "std"]
        if self.config.get("fullscreen", False):
            cmd += ["-full-screen"]

        cmd += ["-net", "nic,model=virtio", "-net", "user,hostfwd=tcp::5555-:5555"]
        cmd += ["-device", "AC97", "-name", "UniBox Android Emulator"]

        self._set_state("installing" if install_mode else "starting")

        def _run():
            try:
                self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                self._set_state("running")
                self.proc.wait()
                if self.state != "stopping" and self.proc.returncode != 0:
                    err = self.proc.stderr.read().decode(errors="replace")[:300]
                    self._set_state("error", f"QEMU exited ({self.proc.returncode}): {err}")
                else:
                    self._set_state("stopped")
            except Exception as e:
                self._set_state("error", str(e))
            finally:
                self.proc = None

        threading.Thread(target=_run, daemon=True).start()

    def stop(self):
        if self.proc and self.state == "running":
            self._set_state("stopping")
            try:
                self.proc.terminate()
                self.proc.wait(timeout=4)
            except Exception:
                try:
                    self.proc.kill()
                except Exception:
                    pass

    @staticmethod
    def run_apk_direct_atl(apk_path):
        atl = AndroidEngine.find_atl()
        if not atl:
            return False, "Android Translation Layer not installed. Install it from Store tab."
        if not os.path.exists(apk_path):
            return False, f"APK not found: {apk_path}"
        env = os.environ.copy()
        env["APPIMAGE_EXTRACT_AND_RUN"] = "1"
        subprocess.Popen([atl, apk_path], env=env)
        return True, f"Launched via ATL (No-VM): {os.path.basename(apk_path)}"

    @staticmethod
    def launch_usb_scrcpy():
        if not AndroidEngine.check_scrcpy():
            return False, "scrcpy not installed. Run ./setup.sh first."
        subprocess.Popen(["scrcpy", "--window-title", "UniBox — Android Phone", "--max-size", "1024"])
        return True, "Launched USB Phone screen (scrcpy)."

    @staticmethod
    def adb_connect_vm():
        if not AndroidEngine.check_adb():
            return False, "ADB not installed."
        r = subprocess.run(["adb", "connect", "127.0.0.1:5555"], capture_output=True, text=True, timeout=8)
        ok = "connected" in r.stdout.lower()
        return ok, r.stdout.strip() or r.stderr.strip()

    @staticmethod
    def adb_install_apk(apk_path):
        if not AndroidEngine.check_adb():
            return False, "ADB not installed."
        r = subprocess.run(["adb", "install", "-r", apk_path], capture_output=True, text=True, timeout=120)
        ok = r.returncode == 0 and "success" in r.stdout.lower()
        return ok, r.stdout.strip() or r.stderr.strip()

    @staticmethod
    def adb_list_apps():
        if not AndroidEngine.check_adb():
            return []
        r = subprocess.run(["adb", "shell", "pm", "list", "packages", "-3"], capture_output=True, text=True, timeout=10)
        pkgs = [l.replace("package:", "").strip() for l in r.stdout.splitlines() if l.startswith("package:")]
        return sorted(pkgs)

    @staticmethod
    def adb_extract_apk(package_name, dest_dir=None):
        if dest_dir is None:
            dest_dir = os.path.expanduser("~/UniBox_Shared/extracted_apks")
        os.makedirs(dest_dir, exist_ok=True)
        r = subprocess.run(["adb", "shell", "pm", "path", package_name], capture_output=True, text=True, timeout=10)
        lines = [l.strip() for l in r.stdout.splitlines() if l.startswith("package:")]
        if not lines:
            return False, "App path not found on Android."
        remote_apk = lines[0].replace("package:", "").strip()
        local_apk = os.path.join(dest_dir, f"{package_name}.apk")
        p = subprocess.run(["adb", "pull", remote_apk, local_apk], capture_output=True, text=True, timeout=60)
        return (p.returncode == 0), (local_apk if p.returncode == 0 else p.stderr.strip())
