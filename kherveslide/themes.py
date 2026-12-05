"""PowerPoint's interface colours (light and dark) — palette colours, tab QSS, editor/status styling.

Each theme is a dict of named colour keys consumed by apply_theme() to
build a QPalette and by the QSS generators to style tabs, the editor
page/desk, and the status bar.
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication


# ------------------------------------------------------------------ #
# Theme definitions                                                    #
# ------------------------------------------------------------------ #

THEMES: dict[str, dict[str, str]] = {
    # PowerPoint's own interface colours, and only those: white ribbon on a
    # light grey window, PowerPoint's orange-red accent, grey hover.
    "PowerPoint": {
        "dark": "0",
        "base":         "#ffffff",
        "surface":      "#f5f5f5",
        "text":         "#242424",
        "text_muted":   "#616161",
        "accent":       "#c43e1c",
        "accent2":      "#b7472a",
        "link":         "#c43e1c",
        "highlight":    "#f4cdbf",
        "highlight_text": "#242424",
        "bright_text":  "#c43e1c",
        "disabled":     "#a6a6a6",
        "placeholder":  "#8a8a8a",
        "alt_base":     "#f7f7f7",
        "tab_active":   "#ffffff",
        "tab_inactive": "#ebebeb",
        "tab_hover":    "#e1e1e1",
        "desk_bg":      "#f5f5f5",
        "page_bg":      "#ffffff",
        "page_border":  "#d1d1d1",
        "status_text":  "#444444",
    },
    # PowerPoint in Office's dark (Black) mode.
    "PowerPoint Dark": {
        "dark": "1",
        "base":         "#292929",
        "surface":      "#1f1f1f",
        "text":         "#f0f0f0",
        "text_muted":   "#ababab",
        "accent":       "#ed6c47",
        "accent2":      "#c43e1c",
        "link":         "#ed6c47",
        "highlight":    "#8a3a24",
        "highlight_text": "#ffffff",
        "bright_text":  "#ff8c6b",
        "disabled":     "#6e6e6e",
        "placeholder":  "#8a8a8a",
        "alt_base":     "#333333",
        "tab_active":   "#292929",
        "tab_inactive": "#1f1f1f",
        "tab_hover":    "#3a3a3a",
        "desk_bg":      "#141414",
        "page_bg":      "#292929",
        "page_border":  "#4a4a4a",
        "status_text":  "#c8c8c8",
    },
}

THEME_NAMES: list[str] = list(THEMES.keys())

# The theme used until the user picks one, and the fallback for a saved
# name that no longer exists (the older colour themes were removed).
DEFAULT_THEME = "PowerPoint"


def resolve(theme_name) -> str:
    """A theme that exists: the saved one, else PowerPoint (or PowerPoint
    Dark for a saved dark theme of old)."""
    if theme_name in THEMES:
        return theme_name
    dark_names = {"Orange Ember", "Dark", "Nord", "Dracula", "Gruvbox Dark",
                  "Monokai", "One Dark", "Catppuccin Mocha"}
    return "PowerPoint Dark" if theme_name in dark_names else DEFAULT_THEME


def is_dark(theme_name: str) -> bool:
    return THEMES.get(theme_name, THEMES[DEFAULT_THEME])["dark"] == "1"


# ------------------------------------------------------------------ #
# QPalette builder                                                     #
# ------------------------------------------------------------------ #

def apply_theme(app: QApplication, theme_name: str) -> dict[str, str]:
    """Set the Fusion style + QPalette for the given theme. Returns the
    theme dict so callers can feed it to the QSS generators."""
    app.setStyle("Fusion")
    t = THEMES.get(theme_name, THEMES[DEFAULT_THEME])
    pal = QPalette()

    pal.setColor(QPalette.Window,          QColor(t["surface"]))
    pal.setColor(QPalette.WindowText,      QColor(t["text"]))
    pal.setColor(QPalette.Base,            QColor(t["base"]))
    pal.setColor(QPalette.AlternateBase,   QColor(t["alt_base"]))
    pal.setColor(QPalette.ToolTipBase,     QColor(t["surface"]))
    pal.setColor(QPalette.ToolTipText,     QColor(t["text"]))
    pal.setColor(QPalette.Text,            QColor(t["text"]))
    pal.setColor(QPalette.Button,          QColor(t["surface"]))
    pal.setColor(QPalette.ButtonText,      QColor(t["text"]))
    pal.setColor(QPalette.BrightText,      QColor(t["bright_text"]))
    pal.setColor(QPalette.Link,            QColor(t["link"]))
    pal.setColor(QPalette.Highlight,       QColor(t["highlight"]))
    pal.setColor(QPalette.HighlightedText, QColor(t["highlight_text"]))
    pal.setColor(QPalette.PlaceholderText, QColor(t["placeholder"]))

    disabled_color = QColor(t["disabled"])
    pal.setColor(QPalette.Disabled, QPalette.WindowText, disabled_color)
    pal.setColor(QPalette.Disabled, QPalette.Text,       disabled_color)
    pal.setColor(QPalette.Disabled, QPalette.ButtonText, disabled_color)
    pal.setColor(QPalette.Disabled, QPalette.Highlight,  disabled_color)

    app.setPalette(pal)
    return t


# ------------------------------------------------------------------ #
# QSS generators                                                      #
# ------------------------------------------------------------------ #

def tab_stylesheet(t: dict[str, str]) -> str:
    """Polished tab bar styling with accent-coloured active indicator."""
    return f"""
        QTabWidget::pane {{
            border-top: 2px solid {t["accent"]};
            background: {t["base"]};
        }}
        QTabBar::tab {{
            background: {t["tab_inactive"]};
            color: {t["text_muted"]};
            padding: 7px 20px;
            border-top-left-radius: 5px;
            border-top-right-radius: 5px;
            margin-right: 2px;
            border: 1px solid transparent;
            border-bottom: none;
        }}
        QTabBar::tab:selected {{
            background: {t["tab_active"]};
            color: {t["text"]};
            border: 1px solid {t["accent"]};
            border-bottom: 2px solid {t["tab_active"]};
            font-weight: bold;
        }}
        QTabBar::tab:hover:!selected {{
            background: {t["tab_hover"]};
            color: {t["text"]};
        }}
    """


def editor_page_stylesheet(t: dict[str, str]) -> str:
    return f"#page {{ background: {t['page_bg']}; border: 1px solid {t['page_border']}; }}"


def editor_desk_stylesheet(t: dict[str, str]) -> str:
    return f"#desk {{ background: {t['desk_bg']}; }}"


def editor_textedit_stylesheet(t: dict[str, str]) -> str:
    return f"QTextEdit {{ background: {t['page_bg']}; color: {t['text']}; border: none; }}"


def latex_view_stylesheet(t: dict[str, str]) -> str:
    return f"QPlainTextEdit {{ background: {t['base']}; color: {t['text']}; }}"


def status_label_stylesheet(t: dict[str, str]) -> str:
    return f"color: {t['status_text']}; padding: 0 6px;"
