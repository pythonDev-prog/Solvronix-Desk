"""Contract coverage for the Arabic / RTL theme layer."""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
CSS = ROOT / "solvronix_desk" / "public" / "css" / "rtl.css"
JS = ROOT / "solvronix_desk" / "public" / "js" / "rtl.js"
HOOKS = ROOT / "solvronix_desk" / "hooks.py"
WORKSPACE_JS = ROOT / "solvronix_desk" / "public" / "js" / "workspace_layout.js"


class RtlSupportTest(unittest.TestCase):
    def setUp(self):
        self.css = CSS.read_text(encoding="utf-8")
        self.js = JS.read_text(encoding="utf-8")
        self.hooks = HOOKS.read_text(encoding="utf-8")

    def test_every_css_block_is_rtl_scoped(self):
        source = re.sub(r"/\*.*?\*/", "", self.css, flags=re.S)
        self.assertEqual(source.count("{"), source.count("}"), "unbalanced braces")

        stack = []
        preludes = []
        buf = []
        for char in source:
            if char == "{":
                preludes.append((len(stack), "".join(buf).strip()))
                stack.append("".join(buf).strip())
                buf = []
            elif char == "}":
                stack.pop()
                buf = []
            else:
                buf.append(char)

        allowed_at = ("@media", "@supports", "@starting-style", "@keyframes")
        for _depth, prelude in preludes:
            if not prelude or prelude.startswith(allowed_at):
                continue
            self.assertIn('html[dir="rtl"', prelude, prelude[:120])

    def test_rtl_layer_covers_physical_theme_surfaces(self):
        expected = [
            'html[dir="rtl"] #st-options-panel',
            'html[dir="rtl"] #st-notif-panel',
            'html[dir="rtl"] body.st-grid-slide-panel-enabled .form-in-grid',
            'html[dir="rtl"] .sl-has-pattern .sl-hero::after',
            'html[dir="rtl"] .sts-controls',
            'html[dir="rtl"][data-st-layout="workspace"] .st-ws-step',
            'html[dir="rtl"] .st-sh-library',
            'html[dir="rtl"] body.sl-split .sl-card .field-icon',
            'html[dir="rtl"] .form-section .section-head',
        ]
        for selector in expected:
            self.assertIn(selector, self.css)

    def test_arabic_typography_uses_system_stack_only(self):
        self.assertIn("--st-rtl-font", self.css)
        rtl_font = self.css.split("--st-rtl-font:", 1)[1].split(";", 1)[0]
        for family in ("Segoe UI", "Noto Sans Arabic", "Geeza Pro"):
            self.assertIn(family, rtl_font)
        self.assertNotIn("fonts.googleapis", self.css)
        self.assertNotIn("fonts.gstatic", self.css)

    def test_runtime_guards_direction_icons_and_clamp(self):
        for symbol in (
            "RTL_LANGS",
            "syncDirection",
            "syncIcons",
            "clampRtl",
            "clampLtr",
            "installClamp",
            "MutationObserver",
        ):
            self.assertIn(symbol, self.js)
        self.assertIn("window.stClampToViewport", self.js)
        self.assertIn("el.style.right = Math.max(g, right)", self.js)

    def test_assets_are_registered_after_theme_assets(self):
        app_css = self.hooks.split("app_include_css = [", 1)[1].split("]", 1)[0]
        app_js = self.hooks.split("app_include_js = [", 1)[1].split("]", 1)[0]
        self.assertTrue(
            app_css.rstrip().endswith('"/assets/solvronix_desk/css/rtl.css?v=1",')
        )
        self.assertTrue(
            app_js.rstrip().endswith('"/assets/solvronix_desk/js/rtl.js?v=1",')
        )
        self.assertIn(
            '"/assets/solvronix_desk/css/login.css?v=12",\n'
            '    "/assets/solvronix_desk/css/rtl.css?v=1",',
            self.hooks,
        )
        self.assertIn(
            '"/assets/solvronix_desk/js/login_theme.js?v=9",\n'
            '    "/assets/solvronix_desk/js/rtl.js?v=1",',
            self.hooks,
        )

    def test_workspace_menu_fit_measures_the_rtl_edge(self):
        source = WORKSPACE_JS.read_text(encoding="utf-8")
        self.assertIn('getAttribute("dir") === "rtl"', source)
        self.assertIn("box.right - host.scrollWidth >= tools.right + 12", source)
        self.assertIn("box.left + host.scrollWidth <= tools.left - 12", source)


if __name__ == "__main__":
    unittest.main()
