#!/usr/bin/env python3
"""The parts of making a banner that are the same every time.

    python3 banner.py family [<workspace>]               the colours of every banner there is
    python3 banner.py check <banner.svg>                 what GitHub or a reader would trip over
    python3 banner.py shots <banner.svg> <out.png> [<second>...]    one sheet to look at
    python3 banner.py png <banner.svg>                   the still version, beside the SVG
    uv run --no-project --with fonttools python banner.py letters <text colour> <accent> \\
        <muted> "<Latin >|<name>" "<tagline >|<joke word>|<rest>"    title and tagline as paths

It draws no emblem: that is the work. `shots` and `png` need Chrome, and `letters` needs the
fonts of macOS. Exit codes: 0 when done, 1 when `check` found something, 2 for a problem.
"""

import colorsys
import html
import os
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
FONTS = Path("/System/Library/Fonts/Supplemental")
ENOUGH = 4.5  # the contrast that text and accent need on the lighter end of the background


class Problem(Exception):
    pass


# --- Colours ----------------------------------------------------------------


def light(colour):
    parts = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    parts = [part / 12.92 if part <= .03928 else ((part + .055) / 1.055) ** 2.4 for part in parts]
    return .2126 * parts[0] + .7152 * parts[1] + .0722 * parts[2]


def contrast(one, other):
    high, low = sorted([light(one), light(other)], reverse=True)
    return (high + .05) / (low + .05)


def colours(svg):
    """Return (dark base, light base, {colour of letters: contrast}, accent)."""
    background = re.search(r'<(linear|radial)Gradient id="g".*?</\1Gradient>', svg, re.DOTALL)
    stops = re.findall(r'stop-color="(#[0-9A-Fa-f]{6})"', background[0]) if background else []
    if len(stops) < 2:
        raise Problem('no background with id="g"')
    dark, *_, bright = sorted(stops, key=light)
    # The title and the tagline are the last paths of a banner. What is nearly as dark as the
    # background there is a part of the emblem, and nobody has to read it.
    letters = [colour for colour in re.findall(r'<path [^>]*?fill="(#[0-9A-Fa-f]{6})"', svg)[-30:]
               if contrast(colour, bright) > 2]
    if not letters:
        raise Problem("no letters as paths")

    def strength(colour):
        return colorsys.rgb_to_hsv(*(int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)))[1]

    accent = max(letters, key=strength)
    return dark, bright, {letter: contrast(letter, bright) for letter in dict.fromkeys(letters)}, accent


def family(workspace):
    for path in sorted(workspace.glob("*/.github/assets/banner.svg")):
        book = path.parents[2].name
        try:
            dark, bright, _, accent = colours(path.read_text(encoding="utf-8"))
            hue = colorsys.rgb_to_hsv(*(int(accent[i:i + 2], 16) / 255 for i in (1, 3, 5)))[0]
            print(f"{book:24} base {dark} to {bright}   accent {accent}, hue {round(hue * 360)}")
        except Problem as problem:
            print(f"{book:24} {problem}")
    for path in sorted(workspace.glob("*/.github/assets/banner.png")):
        if not path.with_suffix(".svg").exists():
            print(f"{path.parents[2].name:24} only a PNG: look at it")


# --- Checking ---------------------------------------------------------------


def check(path):
    """Yield what is wrong with a banner."""
    svg = path.read_text(encoding="utf-8")
    if 'width="1600" height="400" viewBox="0 0 1600 400"' not in svg:
        yield "it is not 1600 x 400"
    if re.search(r"<text\b|font-family", svg):
        yield "it has live text: GitHub loads no fonts, so make paths of it"
    if re.search(r'<script|<image|href="(?!#)|url\((?!#)|@import', svg):
        yield "it loads something from outside, or runs a script: GitHub blocks both"
    if re.search(r"@keyframes|<animate", svg) and "prefers-reduced-motion" not in svg:
        yield "it keeps moving for people who asked for reduced motion"
    if len(svg) > 100_000:
        yield f"it is {len(svg) // 1000} kB: the others stay under 45"
    for colour, ratio in colours(svg)[2].items():
        if ratio < ENOUGH:
            yield f"{colour} has a contrast of {ratio:.1f}:1 on the lighter base, and needs {ENOUGH}:1"

    label = re.search(r'role="img" aria-label="([^"]+)"', svg)
    if not label:
        yield "it has no aria-label"
    if path.parent.name == "assets":  # in a book, and not still in a scratch folder
        first = ((path.parents[2] / "README.md").read_text(encoding="utf-8").splitlines() or [""])[0]
        if label and first != f"# ![{label[1]}](.github/assets/banner.svg)":
            yield f"line 1 of the README is not `# ![{label[1]}](.github/assets/banner.svg)`"
        still = path.with_suffix(".png")
        head = still.read_bytes()[:24] if still.is_file() else b""
        if len(head) < 24 or struct.unpack(">II", head[16:24]) != (2560, 640):
            yield "there is no banner.png of 2560 x 640 beside it"


# --- Pictures ---------------------------------------------------------------


def shoot(body, target, width, height):
    """Let Chrome take one picture of a page. Every start takes seconds, so do it once."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work:
        page = Path(work) / "page.html"
        page.write_text(f"<!doctype html><meta charset=utf-8><style>body{{margin:0}}"
                        f"iframe{{border:0;display:block;float:left}}</style>{body}", encoding="utf-8")
        try:
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                            f"--user-data-dir={work}/profile", f"--window-size={width},{height}",
                            f"--screenshot={target.resolve()}", page.as_uri()],
                           capture_output=True, timeout=60, check=True)
        except (OSError, subprocess.SubprocessError) as error:
            raise Problem(f"Chrome made no picture: {error}")
    if not target.is_file():
        raise Problem(f"Chrome made no picture: {target}")
    return target


def frame(svg, width, second=None):
    """The banner in a frame of its own: at one moment of the loop, or without animation."""
    if second is None:
        style = "*{animation:none!important}"
    else:
        style = f"*{{animation-play-state:paused!important;animation-delay:-{second}s!important}}"
    page = (f"<style>body{{margin:0}}svg{{display:block;width:{width}px;height:auto}}</style>"
            f"{svg}<style>{style}</style>")
    return f'<iframe width="{width}" height="{width // 4}" srcdoc="{html.escape(page)}"></iframe>'


def shots(path, target, seconds):
    """The still version on top, then two in a row at the width of a README: still, and moments."""
    svg = path.read_text(encoding="utf-8")
    small = [frame(svg, 800), *(frame(svg, 800, second) for second in seconds)]
    return shoot(frame(svg, 1600) + "".join(small), target, 1600, 400 + 200 * ((len(small) + 1) // 2))


# --- Letters ----------------------------------------------------------------


def letters(text, accent, muted, title, tagline):
    """Print the title and the tagline where the siblings have them."""
    try:
        from fontTools.pens.svgPathPen import SVGPathPen
        from fontTools.pens.transformPen import TransformPen
        from fontTools.ttLib import TTCollection, TTFont
    except ImportError:
        raise Problem("run it with `uv run --no-project --with fonttools python`")
    try:
        serif = {font["name"].getDebugName(2): font for font in TTCollection(FONTS / "Baskerville.ttc").fonts}
        mono, bold = TTFont(FONTS / "Courier New.ttf"), TTFont(FONTS / "Courier New Bold Italic.ttf")
    except OSError as error:
        raise Problem(f"a font is missing: {error}")

    def draw(words, font, x, y, size, space, colour):
        glyphs, names, scale = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
        pen = SVGPathPen(glyphs, ntos=lambda value: f"{value:.1f}".rstrip("0").rstrip("."))
        for letter in words:
            glyph = glyphs[names[ord(letter)]]
            glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
            x += glyph.width * scale + space
        if words.strip():
            print(f'<path d="{pen.getCommands()}" fill="{colour}"/>')
        return x

    first, _, second = title.partition("|")
    x = draw(first, serif["Regular"], 416, 202, 150, 0, text)
    end = draw(second, serif["Italic"], x, 202, 150, 0, accent)
    x = 416
    for number, part in enumerate(tagline.split("|")):
        x = draw(part, bold if number == 1 else mono, x, 288, 50.2, 1.3, accent if number == 1 else muted)
    if max(end, x) > 1540:
        raise Problem(f"it ends at {max(end, x):.0f} of 1600: too wide")


def main(arguments):
    try:
        command, rest = arguments[0], arguments[1:]
        if command == "family" and len(rest) < 2:
            # .github/skills/book-banner/scripts/banner.py is four folders below the root.
            family(Path(rest[0]) if rest else Path(__file__).resolve().parents[4])
        elif command == "check" and len(rest) == 1:
            found = list(check(Path(rest[0])))
            print("\n".join(f"FAIL  {what}" for what in found) or "ok    nothing found: now look at it")
            return 1 if found else 0
        elif command == "shots" and len(rest) >= 2:
            print(shots(Path(rest[0]), Path(rest[1]), [float(second) for second in rest[2:]]))
        elif command == "png" and len(rest) == 1:
            svg = Path(rest[0])
            text = svg.read_text(encoding="utf-8")
            print(shoot(frame(text, 2560), svg.with_suffix(".png"), 2560, 640))
        elif command == "letters" and len(rest) == 5:
            letters(*rest)
        else:
            raise IndexError
        return 0
    except (IndexError, ValueError):
        print(__doc__, file=sys.stderr)
    except (Problem, OSError) as problem:
        print(f"Problem: {problem}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
