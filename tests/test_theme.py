import os
import re

from pretested import theme

STYLE = os.path.join(os.path.dirname(theme.__file__), "style.css")


def read_style():
    with open(STYLE, encoding="utf-8") as f:
        return f.read()


def rules_part(css):
    """Everything after the palette block (the @define-color lines)."""
    return "\n".join(l for l in css.splitlines() if not l.startswith("@define-color"))


def test_rules_use_named_colors_only():
    # Fixed hex colors live only in the palette block, so a theme can swap them.
    assert re.findall(r"#[0-9a-fA-F]{3,8}\b", rules_part(read_style())) == []
    assert not re.search(r"\b(white|black)\b", rules_part(read_style()))


def test_every_used_name_has_a_default_and_a_theme_mapping():
    css = read_style()
    used = set(re.findall(r"@(pt_[a-z_]+)", rules_part(css)))
    defaults = set(re.findall(r"^@define-color (pt_[a-z_]+) ", css, re.M))
    mapped = set(re.findall(r"^@define-color (pt_[a-z_]+) ", theme.THEME_MAPPING, re.M))
    assert used and used <= defaults
    assert used <= mapped | {"pt_good", "pt_bad"}


def test_without_matugen_the_stylesheet_is_unchanged():
    css = read_style()
    assert theme.build_css(css, None) == css


def test_with_matugen_colors_come_first_and_mapping_last():
    css = read_style()
    out = theme.build_css(css, "@define-color background #ffffff;")
    assert out.startswith("@define-color background #ffffff;")
    assert out.rstrip().endswith(theme.THEME_MAPPING.rstrip())
    assert css in out


def test_theme_css_path_follows_xdg_cache_home(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
    assert theme.theme_css_path() == os.path.join(str(tmp_path), "matugen", "gtk-theme.css")
    monkeypatch.delenv("XDG_CACHE_HOME")
    assert theme.theme_css_path() == os.path.expanduser("~/.cache/matugen/gtk-theme.css")


def test_read_theme_css_missing_file_is_none(tmp_path):
    assert theme.read_theme_css(str(tmp_path / "nope.css")) is None
    p = tmp_path / "gtk-theme.css"
    p.write_text("@define-color foreground #000000;")
    assert theme.read_theme_css(str(p)) == "@define-color foreground #000000;"
