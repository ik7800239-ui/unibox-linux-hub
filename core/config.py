"""
UniBox Configuration Manager
Stores user settings & registered game/app library in JSON.
"""
import json
import os


class Config:
    DEFAULTS = {
        "android_version": "Android 4.4 KitKat (Fastest)",
        "iso_path": "",
        "disk_path": "",
        "ram_mb": 768,
        "cpu_cores": 2,
        "resolution": "1024x600",
        "fullscreen": False,
        "kvm_enabled": True,
        "hwaccel_safe": True,
        "mesa_tweaks": True,
        "data_dir": "",
        "library": [],
    }

    def __init__(self, data_dir=None):
        if data_dir is None:
            data_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"
            )
        self.data_dir = data_dir
        self.config_file = os.path.join(data_dir, "config.json")
        self._d = {}
        os.makedirs(data_dir, exist_ok=True)
        self.load()

    def load(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r") as f:
                    self._d = json.load(f)
            except (json.JSONDecodeError, IOError):
                self._d = {}
        for k, v in self.DEFAULTS.items():
            self._d.setdefault(k, v)
        if not self._d["data_dir"]:
            self._d["data_dir"] = self.data_dir

    def save(self):
        with open(self.config_file, "w") as f:
            json.dump(self._d, f, indent=2)

    def get(self, key, default=None):
        return self._d.get(key, default if default is not None else self.DEFAULTS.get(key))

    def set(self, key, value):
        self._d[key] = value
        self.save()

    def add_library_item(self, name, path, kind):
        lib = list(self._d.get("library", []))
        lib = [item for item in lib if item.get("path") != path]
        lib.insert(0, {"name": name, "path": path, "kind": kind})
        self._d["library"] = lib[:50]
        self.save()

    def remove_library_item(self, path):
        lib = [item for item in self._d.get("library", []) if item.get("path") != path]
        self._d["library"] = lib
        self.save()
