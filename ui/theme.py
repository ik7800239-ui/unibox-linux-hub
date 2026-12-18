"""
UniBox Theme — Clean, modern, professional light palette.
Zero neon black junk — crisp white cards on soft gray canvas.
"""
import sys

COLORS = {
    "bg_primary":        "#f0f2f5",
    "bg_card":           "#ffffff",
    "bg_input":          "#f8fafc",
    "bg_sidebar":        "#1a1d23",
    "bg_sidebar_hover":  "#2a2f3a",
    "bg_sidebar_active": "#2563eb",

    "accent":            "#2563eb",
    "accent_hover":      "#1d4ed8",
    "indigo":            "#4f46e5",
    "indigo_hover":      "#4338ca",
    "success":           "#059669",
    "success_hover":     "#047857",
    "success_bg":        "#d1fae5",
    "warning":           "#d97706",
    "warning_hover":     "#b45309",
    "warning_bg":        "#fef3c7",
    "error":             "#dc2626",
    "error_hover":       "#b91c1c",
    "error_bg":          "#fee2e2",
    "info":              "#0284c7",
    "info_hover":        "#0369a1",
    "info_bg":           "#e0f2fe",

    "text_primary":      "#0f172a",
    "text_secondary":    "#475569",
    "text_muted":        "#94a3b8",
    "text_white":        "#ffffff",
    "border":            "#e2e8f0",
}

_BASE = "Ubuntu" if sys.platform == "linux" else "Segoe UI"
_MONO = "DejaVu Sans Mono" if sys.platform == "linux" else "Consolas"

FONTS = {
    "heading_lg":   (_BASE, 22, "bold"),
    "heading_md":   (_BASE, 17, "bold"),
    "heading_sm":   (_BASE, 14, "bold"),
    "body":         (_BASE, 13),
    "body_bold":    (_BASE, 13, "bold"),
    "body_sm":      (_BASE, 11),
    "body_sm_bold": (_BASE, 11, "bold"),
    "caption":      (_BASE, 10),
    "mono_sm":      (_MONO, 10),
}

DIM = {
    "win_w": 1020, "win_h": 660,
    "sidebar_w": 225,
    "card_pad": 18, "card_r": 12,
    "btn_r": 8, "btn_h": 38,
}
