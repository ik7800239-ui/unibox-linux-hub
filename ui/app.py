"""
UniBox Main Window — Clean Sidebar + Dynamic Multi-Page Workspace.
"""
import os
import customtkinter as ctk

from ui.theme import COLORS, DIM, FONTS
from core.config import Config
from core.android_runner import AndroidEngine


class UniBoxApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("UniBox — Universal Emulator, Multi-Store & Game Hub")
        self.geometry(f"{DIM['win_w']}x{DIM['win_h']}")
        self.minsize(880, 560)

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        self.configure(fg_color=COLORS["bg_primary"])

        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.config = Config(os.path.join(root, "data"))
        self.android = AndroidEngine(self.config)

        self.pages = {}
        self.nav_buttons = {}
        self.current_page = None

        self._build()
        self.show_page("home")
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        sb = ctk.CTkFrame(self, width=DIM["sidebar_w"], corner_radius=0, fg_color=COLORS["bg_sidebar"])
        sb.grid(row=0, column=0, sticky="nsw")
        sb.grid_propagate(False)

        brand = ctk.CTkFrame(sb, fg_color="transparent")
        brand.pack(fill="x", padx=20, pady=(22, 8))
        ctk.CTkLabel(brand, text="📦  UniBox", font=("Ubuntu", 20, "bold"),
                     text_color=COLORS["text_white"]).pack(anchor="w")
        ctk.CTkLabel(brand, text="Universal App & Game Hub", font=FONTS["caption"],
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(2, 0))

        ctk.CTkFrame(sb, height=1, fg_color=COLORS["bg_sidebar_hover"]).pack(fill="x", padx=16, pady=(12, 12))

        nav_items = [
            ("home",     "🏠   Home & Library"),
            ("store",    "🛍️   Multi-Store Hub"),
            ("android",  "📱   Android & APKs"),
            ("packager", "📦   .ubox Packager"),
            ("booster",  "⚡   Turbo Boost"),
            ("settings", "⚙️   Settings"),
        ]
        for pid, label in nav_items:
            b = ctk.CTkButton(
                sb, text=label, font=FONTS["body"], anchor="w", height=40,
                corner_radius=8, fg_color="transparent", text_color=COLORS["text_muted"],
                hover_color=COLORS["bg_sidebar_hover"],
                command=lambda p=pid: self.show_page(p),
            )
            b.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[pid] = b

        ctk.CTkFrame(sb, fg_color="transparent").pack(fill="both", expand=True)
        ctk.CTkLabel(sb, text="v1.0 • antiX Linux Edition", font=FONTS["caption"],
                     text_color=COLORS["text_muted"]).pack(pady=(0, 16))

        # Main workspace
        self.content = ctk.CTkFrame(self, fg_color=COLORS["bg_primary"], corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

    def show_page(self, pid):
        for p, btn in self.nav_buttons.items():
            if p == pid:
                btn.configure(fg_color=COLORS["bg_sidebar_active"], text_color=COLORS["text_white"])
            else:
                btn.configure(fg_color="transparent", text_color=COLORS["text_muted"])

        if self.current_page and self.current_page in self.pages:
            self.pages[self.current_page].pack_forget()

        if pid not in self.pages:
            if pid == "home":
                from ui.home_page import HomePage
                self.pages[pid] = HomePage(self.content, self)
            elif pid == "store":
                from ui.store_page import StorePage
                self.pages[pid] = StorePage(self.content, self)
            elif pid == "android":
                from ui.android_page import AndroidPage
                self.pages[pid] = AndroidPage(self.content, self)
            elif pid == "packager":
                from ui.packager_page import PackagerPage
                self.pages[pid] = PackagerPage(self.content, self)
            elif pid == "booster":
                from ui.booster_page import BoosterPage
                self.pages[pid] = BoosterPage(self.content, self)
            elif pid == "settings":
                from ui.settings_page import SettingsPage
                self.pages[pid] = SettingsPage(self.content, self)

        self.pages[pid].pack(fill="both", expand=True)
        self.current_page = pid

    def _on_close(self):
        if self.android.state == "running":
            self.android.stop()
        self.destroy()
