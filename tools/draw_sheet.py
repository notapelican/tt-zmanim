"""Draw one week's sheet as the tall 2160x2880 image, without a browser.

Same content, order and house style as engine/render_html.py: it draws the very
items that module lays out (week_group_items), so the two can't disagree on a
time or a label. Layout only.
"""
from __future__ import annotations

import io
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from engine.render_docx import _group_blocks  # noqa: E402
from engine.render_html import week_group_items  # noqa: E402

W, H = 2160, 2880
LEFT, RIGHT = 228, 1930
TOP, BOTTOM = 190, 2690
BLUE, PURPLE, BLACK = "#0000ff", "#800080", "#000000"
FONTS = Path(__file__).parent / "fonts"


@lru_cache(maxsize=None)
def font(style: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / f"LiberationSerif-{style}.ttf"), size,
                              layout_engine=ImageFont.Layout.BASIC)


def wide(text: str, f) -> float:
    return f.getlength(text)


def wrap(text: str, f, room: float) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and wide(trial, f) > room:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line] if line else lines


class Pen:
    """Lays items down the page. With draw=None it only measures."""

    def __init__(self, draw, size: int, air: float):
        self.d, self.size, self.air, self.y = draw, size, air, float(TOP)
        self.pitch = size * 1.15
        self.wrapped = False

    def gap(self, ems: float):
        self.y += ems * self.size * self.air

    def text(self, x, s, f, fill=BLACK, right=False, centre=False):
        """One line whose baseline sits on the current row."""
        if self.d:
            anchor = "rs" if right else "ms" if centre else "ls"
            self.d.text((x, self.y + self.pitch * 0.79), s, font=f, fill=fill, anchor=anchor)

    def block(self, s, f, *, x=LEFT, room=None, fill=BLACK, centre=False, hang=0.0):
        room = room or RIGHT - x
        for i, line in enumerate(wrap(s, f, room - hang)):
            at = x + room / 2 if centre else x + (hang if i else 0)
            self.text(at, line, f, fill, centre=centre)
            self.y += self.pitch

    def dots(self, a, b):
        if self.d:
            y = self.y + self.pitch * 0.79 - self.size * 0.1
            x = a
            while x < b:
                self.d.rectangle((x, y, x + 1.5, y + 1.5), fill=BLACK)
                x += 5

    def row(self, label, value, *, bullet=False, bar=None, bold=False):
        s = self.size
        lf = font("BoldItalic" if bar else "Regular", s)
        vf = font("Bold" if bold else "Regular", s)
        self.gap(0.08)
        x = LEFT
        if bar:
            x = self.bar_box(bar, BLUE) + s * 0.6
        label = f"• {label}" if bullet else label
        end = x + wide(label, lf)
        room = RIGHT - end - s
        if wide(value, vf) <= room:
            values = [value]
        else:
            self.wrapped = True
            # Too long to share the label's line at any useful width: go below it.
            if room < s * 8 or wide(label, lf) > RIGHT - x:
                self.block(label, lf, x=x)
                end = None
                values = wrap(value, vf, RIGHT - LEFT)
            else:
                values = wrap(value, vf, room)
        for i, v in enumerate(values):
            if i == 0 and end is not None:
                self.text(x, label, lf)
                self.dots(end + s * 0.2, RIGHT - wide(v, vf) - s * 0.2)
            self.text(RIGHT, v, vf, right=True)
            self.y += self.pitch
        self.gap(0.08)

    def bar_box(self, s, colour):
        f = font("Bold", self.size)
        end = LEFT + wide(s, f) + self.size * 0.7
        if self.d:
            self.d.rectangle((LEFT, self.y, end, self.y + self.pitch), fill=colour)
        self.text(LEFT + self.size * 0.35, s, f, "#ffffff")
        return end

    def box(self, s, style, *, border, fill, inset=0.0, centre=False):
        f, pad = font(style, self.size), self.size * 0.35
        a, b = LEFT + inset, RIGHT - inset
        lines = wrap(s, f, b - a - 2 * pad)
        self.gap(0.35)
        if self.d:
            self.d.rectangle((a, self.y, b, self.y + len(lines) * self.pitch + pad), fill=fill,
                             outline=border, width=5)
        self.y += pad / 2
        self.block(s, f, x=a + pad, room=b - a - 2 * pad, centre=centre)
        self.y += pad / 2
        self.gap(0.35)

    def rule(self, thick=3):
        if self.d:
            self.d.rectangle((LEFT, self.y, RIGHT, self.y + thick - 1), fill=BLACK)
        self.y += thick

    def header(self):
        name, url = "Tzemach Tzedek Community Centre", "www.ttcc.org.au"
        where = ("Location: 1 Penkivil St, Bondi, NSW.  "
                 "Mailing address: PO Box 477 Waverley NSW 2024")
        big, mid, sub = font("Bold", 68), font("Bold", 49), font("Bold", 44)
        if self.d:
            base = self.y + 56
            self.d.text((LEFT, base), name, font=big, fill=BLUE, anchor="ls")
            x = LEFT + wide(name, big) + 58
            self.d.text((x, base), url, font=mid, fill=BLUE, anchor="ls")
            self.d.rectangle((x, base + 6, x + wide(url, mid), base + 9), fill=BLUE)
            # Drawn left to right, so the Hebrew letters go in reversed.
            self.d.text((RIGHT, self.y + 20), "ד״סב", font=font("Bold", 22), fill=BLACK, anchor="rs")
            self.d.text(((LEFT + RIGHT) / 2, base + 63), where, font=sub, fill=BLUE, anchor="ms")
        self.y += 140
        self.rule()
        self.y += 3
        self.rule()
        self.y += 18

    def item(self, it):
        kind, s = it[0], self.size
        if kind in ("zman", "line"):
            self.row(it[1], it[2], bullet=len(it) > 3 and it[3])
        elif kind == "barline":
            self.gap(0.35)
            self.row(it[2], it[3], bar=it[1], bold=True)
            self.gap(0.1)
        elif kind == "bar":
            self.gap(0.38)
            f = font("Bold", s)
            if wide(it[1], f) > RIGHT - LEFT - s:
                self.wrapped = True
            for line in wrap(it[1], f, RIGHT - LEFT - s):
                self.bar_box(line, PURPLE if it[2] == "purple" else BLUE)
                self.y += self.pitch
            self.gap(0.12)
        elif kind in ("title", "subtitle"):
            self.block(it[1], font("Bold", s), fill=BLUE)
            if kind == "subtitle":
                self.gap(0.3)
        elif kind == "subhead":
            self.gap(0.15)
            self.block(it[1], font("Bold", s))
            self.gap(0.08)
        elif kind == "freeline":
            self.gap(0.08)
            bullet = len(it) > 2 and it[2]
            self.block(("• " if bullet else "") + it[1], font("Bold", s), hang=s * 0.85 if bullet else 0)
            self.gap(0.08)
        elif kind == "note":
            self.block(it[1], font("Italic", s))
        elif kind == "molad":
            self.block(it[1], font("Italic", s), x=LEFT + s)
        elif kind == "fastbox":
            self.box(it[1], "BoldItalic", border="#ee0000", fill="#fff2cc",
                     inset=(RIGHT - LEFT) * 0.06, centre=True)
        elif kind == "noticebox":
            self.box(it[1], "Bold", border="#22aa44", fill="#ffff00")
        else:
            raise ValueError(f"draw_sheet doesn't know how to draw {kind!r}")

    def page(self, items, notes):
        self.header()
        for it in items:
            self.item(it)
        small = Pen(self.d, max(12, round(self.size * 0.92)), self.air)
        small.y = self.y
        for n in notes:
            small.gap(0.55)
            small.rule(2)
            small.gap(0.2)
            small.block(n, font("Regular", small.size), centre=True)
        self.y = small.y
        return self.y


def draw_png(doc: dict) -> bytes:
    groups = _group_blocks(doc["blocks"])
    items, notes = [], []
    for g in groups:
        items += week_group_items(g, notes_inline=False)
        notes += [n for n in g["week"].get("notes") or [] if n not in notes]

    def fits(size, air=1.0):
        pen = Pen(None, size, air)
        return pen.page(items, notes) <= BOTTOM, pen.wrapped

    # The largest type that fits the page. A little smaller is worth it to keep
    # every row on one line; much smaller is not.
    size = next((s for s in range(44, 17, -1) if fits(s)[0]), 18)
    size = next((s for s in range(size, int(size * 0.88), -1) if not fits(s)[1]), size)
    # Whatever height is left goes between the rows.
    air = max((a / 10 for a in range(10, 26) if fits(size, a / 10)[0]), default=1.0)

    image = Image.new("RGB", (W, H), "white")
    end = Pen(ImageDraw.Draw(image), size, air).page(items, notes)
    if end > BOTTOM + 60:
        raise ValueError("This week has too much on it for one image.")
    out = io.BytesIO()
    image.save(out, "PNG")
    return out.getvalue()
