"""Builds the app stylesheet, following Matugen colors when they exist.

Plain Python (no GTK import), so it is tested headlessly like library.py.

style.css names every color (`@pt_*`) and defines their defaults — the
original dark palette — in its first lines. When Matugen has rendered
~/.cache/matugen/gtk-theme.css (it defines @background, @backgrounds,
@foreground and @color0..15), that file is put in front and THEME_MAPPING
after, so the later @define-color lines win and the app matches the
wallpaper in both light and dark themes. Correct/incorrect green and red
stay fixed.
"""

import os

THEME_MAPPING = """
/* Matugen mapping (pretested/theme.py) */
@define-color pt_bg @backgrounds;
@define-color pt_sidebar mix(@backgrounds, @foreground, 0.04);
@define-color pt_surface mix(@backgrounds, @foreground, 0.08);
@define-color pt_border mix(@backgrounds, @foreground, 0.15);
@define-color pt_text @foreground;
@define-color pt_text_muted mix(@foreground, @backgrounds, 0.4);
@define-color pt_text_dim mix(@foreground, @backgrounds, 0.55);
@define-color pt_highlight mix(@color4, @foreground, 0.4);
@define-color pt_accent @color3;
@define-color pt_accent_soft alpha(@color3, 0.31);
@define-color pt_on_accent @backgrounds;
@define-color pt_on_accent_soft mix(@backgrounds, @color3, 0.25);
"""


def theme_css_path():
    cache = os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache")
    return os.path.join(cache, "matugen", "gtk-theme.css")


def read_theme_css(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def build_css(style_css, theme_css):
    if not theme_css:
        return style_css
    return f"{theme_css}\n{style_css}\n{THEME_MAPPING}"
