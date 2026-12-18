"""
UniBox Turbo Boost — 10GB Virtual RAM, zRAM, Cache Flush, GRUB CPU Boost & Hardware Checks.
"""
import customtkinter as ctk

from ui.theme import COLORS, DIM, FONTS
from core.system_boost import (
    get_memory_stats, sys_cores, detect_gpu_name,
    check_mitigations_off, check_intel_uxa,
    flush_ram_cache, enable_10gb_swap, enable_grub_cpu_boost,
)
from core.wine_runner import is_wine_installed, is_gaming_prefix_ready, setup_gaming_prefix
from core.retro_runner import is_retroarch_installed
from core.android_runner import AndroidEngine


class BoosterPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self._build()
        self._refresh()

    def _build(self):
        sc = ctk.CTkScrollableFrame(self, fg_color="transparent")
        sc.pack(fill="both", expand=True, padx=22, pady=20)

        ctk.CTkLabel(sc, text="Turbo Boost & System Health", font=FONTS["heading_lg"],
                     text_color=COLORS["text_primary"]).pack(anchor="w")
        ctk.CTkLabel(sc, text="Optimize RAM, Virtual Memory, CPU speed & Graphics for Core 2 Duo + 2GB RAM",
                     font=FONTS["body_sm"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(2, 16))

        # ── Card 1: Memory & Boost Actions ──
        c1 = self._card(sc, "Live Memory & 1-Click Boosters")
        self.lbl_mem = ctk.CTkLabel(c1, text="RAM: checking...", font=FONTS["body_bold"], text_color=COLORS["text_primary"])
        self.lbl_mem.pack(anchor="w")
        self.lbl_swap = ctk.CTkLabel(c1, text="Swap + zRAM: checking...", font=FONTS["body_sm"], text_color=COLORS["text_secondary"])
        self.lbl_swap.pack(anchor="w", pady=(2, 12))

        r1 = ctk.CTkFrame(c1, fg_color="transparent")
        r1.pack(fill="x")
        ctk.CTkButton(r1, text="🧹  Flush RAM Cache", height=38, font=FONTS["body_bold"],
                      fg_color=COLORS["accent"], command=lambda: self._act(flush_ram_cache())).pack(side="left")
        ctk.CTkButton(r1, text="💾  Enable 10GB Virtual RAM", height=38, font=FONTS["body_bold"],
                      fg_color=COLORS["indigo"], command=lambda: self._act(enable_10gb_swap())).pack(side="left", padx=(8, 0))
        ctk.CTkButton(r1, text="🚀  GRUB CPU Boost (+30%)", height=38, font=FONTS["body_bold"],
                      fg_color=COLORS["success"], command=lambda: self._act(enable_grub_cpu_boost())).pack(side="left", padx=(8, 0))
        ctk.CTkButton(r1, text="🔄 Refresh", height=38, width=90, font=FONTS["body_sm_bold"],
                      fg_color="#475569", command=self._refresh).pack(side="right")

        self.act_lbl = ctk.CTkLabel(c1, text="", font=FONTS["body_sm"], text_color=COLORS["text_secondary"])
        self.act_lbl.pack(anchor="w", pady=(8, 0))

        # ── Card 2: Hardware & Engines Diagnostics ──
        c2 = self._card(sc, "Installed Engines & Hardware Diagnostics", top_pad=14)
        self.diag_frame = ctk.CTkFrame(c2, fg_color=COLORS["bg_input"], corner_radius=8)
        self.diag_frame.pack(fill="x", pady=(0, 10))

        ctk.CTkButton(
            c2, text="🍷  Setup 32-bit Gaming Wine + DirectX 9 (GTA SA Ready)",
            height=38, font=FONTS["body_bold"], fg_color=COLORS["accent"],
            command=lambda: self._act(setup_gaming_prefix()),
        ).pack(anchor="w")

    def _card(self, parent, title, top_pad=0):
        outer = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=DIM["card_r"],
                             border_width=1, border_color=COLORS["border"])
        outer.pack(fill="x", pady=(top_pad, 0))
        inner = ctk.CTkFrame(outer, fg_color="transparent")
        inner.pack(fill="x", padx=DIM["card_pad"], pady=DIM["card_pad"])
        ctk.CTkLabel(inner, text=title, font=FONTS["heading_sm"],
                     text_color=COLORS["text_primary"]).pack(anchor="w", pady=(0, 8))
        return inner

    def _act(self, res):
        ok, msg = res
        self.act_lbl.configure(text=("✅ " if ok else "❌ ") + msg,
                               text_color=COLORS["success"] if ok else COLORS["error"])
        self.after(1500, self._refresh)

    def _refresh(self):
        m = get_memory_stats()
        used = max(0, m["mem_total"] - m["mem_avail"])
        sused = max(0, m["swap_total"] - m["swap_free"])
        self.lbl_mem.configure(text=f"Physical RAM:  {used} MB used / {m['mem_total']} MB total ({m['mem_avail']} MB free)")
        self.lbl_swap.configure(text=f"Virtual Memory (Swap + zRAM):  {sused} MB used / {m['swap_total']} MB active (zRAM: {m['zram_total']} MB)")

        for w in self.diag_frame.winfo_children():
            w.destroy()

        rows = [
            ("CPU Cores", f"{sys_cores()} cores", True),
            ("GPU Detected", detect_gpu_name(), True),
            ("GRUB CPU Boost (mitigations=off)", "Active ✓" if check_mitigations_off() else "Inactive (Click button above)", check_mitigations_off()),
            ("Intel GMA UXA Config", "Active ✓" if check_intel_uxa() else "Default X11", check_intel_uxa()),
            ("Wine (Windows .exe)", "Installed ✓" if is_wine_installed() else "Not Installed", is_wine_installed()),
            ("32-bit Gaming Prefix (~/.wine_games)", "Ready ✓" if is_gaming_prefix_ready() else "Not Configured", is_gaming_prefix_ready()),
            ("RetroArch (60 FPS Console)", "Installed ✓" if is_retroarch_installed() else "Not Installed", is_retroarch_installed()),
            ("QEMU + KVM (Android VM)", f"QEMU: {'Yes' if AndroidEngine.check_qemu() else 'No'} / KVM: {'Yes' if AndroidEngine.check_kvm() else 'No'}", AndroidEngine.check_qemu()),
            ("ATL Direct APK Runner", "Installed ✓" if AndroidEngine.find_atl() else "Install from Multi-Store", bool(AndroidEngine.find_atl())),
            ("USB Phone Mirror (scrcpy)", "Installed ✓" if AndroidEngine.check_scrcpy() else "Install from Multi-Store", AndroidEngine.check_scrcpy()),
        ]
        for k, v, ok in rows:
            r = ctk.CTkFrame(self.diag_frame, fg_color="transparent")
            r.pack(fill="x", padx=12, pady=3)
            ctk.CTkLabel(r, text=k, font=FONTS["body_sm_bold"], text_color=COLORS["text_primary"]).pack(side="left")
            ctk.CTkLabel(r, text=v, font=FONTS["body_sm"],
                         text_color=COLORS["success"] if ok else COLORS["warning"]).pack(side="right")
