"""Tests for the script of the book-banner skill. No Chrome, no fonts, no network."""

import contextlib
import importlib.util
import io
import pathlib
import struct
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "skills/book-banner/scripts/banner.py"
spec = importlib.util.spec_from_file_location("banner", SCRIPT)
banner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(banner)

GOOD = """<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="400" viewBox="0 0 1600 400" role="img" aria-label="Liber Novus. Brand new.">
<defs><radialGradient id="g"><stop offset="0" stop-color="#1B2856"/><stop offset="1" stop-color="#060919"/></radialGradient></defs>
<style>@keyframes x{to{opacity:0}}.a{animation:x 12s infinite}@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>
<rect width="1600" height="400" fill="url(#g)"/><path d="M0 0" fill="#1B2856"/>
<path d="M0 0" fill="#ECEAF4"/><path d="M0 0" fill="#FF7D9B"/><path d="M0 0" fill="#A3ACCF"/></svg>"""


class Check(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.book = pathlib.Path(folder.name) / "liber-novus"
        self.assets = self.book / ".github/assets"
        self.assets.mkdir(parents=True)
        self.line = "# ![Liber Novus. Brand new.](.github/assets/banner.svg)\n"

    def found(self, svg=GOOD, size=(2560, 640), line=None):
        (self.assets / "banner.svg").write_text(svg, encoding="utf-8")
        (self.assets / "banner.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"\0\0\0\rIHDR" + struct.pack(">II", *size))
        (self.book / "README.md").write_text(line or self.line, encoding="utf-8")
        return list(banner.check(self.assets / "banner.svg"))

    def test_a_good_banner_passes(self):
        self.assertEqual(self.found(), [])

    def test_each_mistake_is_found(self):
        for what, old, new in [
            ("1600 x 400", 'viewBox="0 0 1600 400"', 'viewBox="0 0 800 200"'),
            ("live text", "</svg>", "<text>Liber</text></svg>"),
            ("outside", "</svg>", '<image href="https://example.org/x.png"/></svg>'),
            ("outside", "</svg>", "<script>1</script></svg>"),
            ("reduced motion", "prefers-reduced-motion", "print"),
            ("contrast", "#FF7D9B", "#8A4060"),
            ("aria-label", "aria-label", "data-label"),
        ]:
            with self.subTest(what):
                self.assertIn(old, GOOD)
                found = self.found(GOOD.replace(old, new))
                self.assertEqual(len(found), 1, found)
                self.assertIn(what, found[0])

    def test_the_book_must_show_it(self):
        self.assertIn("line 1", self.found(line="# Liber Novus\n")[0])
        self.assertIn("2560", self.found(size=(1600, 400))[0])

    def test_the_family_comes_from_the_banners(self):
        self.found()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            banner.family(self.book.parent)
        for part in ["liber-novus", "#060919 to #1B2856", "accent #FF7D9B"]:
            self.assertIn(part, out.getvalue())

    def test_contrast_is_the_wcag_ratio(self):
        self.assertAlmostEqual(banner.contrast("#000000", "#FFFFFF"), 21)
        self.assertAlmostEqual(banner.contrast("#777777", "#FFFFFF"), 4.48, places=2)


if __name__ == "__main__":
    unittest.main()
