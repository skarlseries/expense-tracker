def _base_theme(bg, surface, surface_alt, border, text, text_secondary, text_muted,
                 accent, accent_light, danger, danger_bg, warning, warning_bg,
                 success, success_bg):
    return {
        "bg": bg,
        "surface": surface,
        "surface_alt": surface_alt,
        "border": border,
        "text": text,
        "text_secondary": text_secondary,
        "text_muted": text_muted,
        "accent": accent,
        "accent_light": accent_light,
        "accent_text": accent,
        "danger": danger,
        "danger_bg": danger_bg,
        "warning": warning,
        "warning_bg": warning_bg,
        "success": success,
        "success_bg": success_bg,
    }

THEMES = {
    "light": _base_theme(
        bg="#F4F3EF", surface="#FFFFFF", surface_alt="#F7F6F2", border="#E2E0D8",
        text="#2B2A27", text_secondary="#6F6D64", text_muted="#9B988D",
        accent="#B8860B", accent_light="#FBF1D9",
        danger="#993C1D", danger_bg="#FAECE7",
        warning="#854F0B", warning_bg="#FAEEDA",
        success="#27500A", success_bg="#EAF3DE",
    ),
    "dark": _base_theme(
        bg="#171614", surface="#211F1C", surface_alt="#292620", border="#3A3730",
        text="#F2F1EC", text_secondary="#B8B6AD", text_muted="#83807A",
        accent="#E8C468", accent_light="#3D3116",
        danger="#F0997B", danger_bg="#3D2419",
        warning="#FAC775", warning_bg="#3E2E0F",
        success="#C0DD97", success_bg="#26350F",
    ),
}

THEME_LABELS = {
    "light": "Светлая",
    "dark": "Тёмная",
    "custom": "Своя",
}

THEME_ORDER = ["light", "dark", "custom"]

THEME_SWATCH_COLOR = {
    "light": "#F4F3EF",
    "dark": "#211F1C",
}

def build_custom_theme(accent_hex):
    return _base_theme(
        bg="#1A1A1D", surface="#232326", surface_alt="#2A2A2E", border="#3A3A40",
        text="#F2F1EC", text_secondary="#B8B6AD", text_muted="#83807A",
        accent=accent_hex, accent_light="#2E2A5C",
        danger="#F0997B", danger_bg="#3D2419",
        warning="#FAC775", warning_bg="#3E2E0F",
        success="#C0DD97", success_bg="#26350F",
    )
