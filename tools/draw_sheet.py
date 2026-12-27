"""Draw one week's sheet as the tall 2160x2880 image, without a browser.

The lines, their order and their wording are the ones engine/render_html.py lays
out (week_group_items), so the two can't disagree on a time or a label. This
module only decides how they look: one fact to a line, dots leading to the time,
a pale band across the page for each section and a solid one for Shabbos, and
bold for davening and candle-lighting times.
"""
from __future__ import annotations

import io
import re
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PIL import Image, ImageDraw, ImageFont, features  # noqa: E402

from engine.render_docx import _group_blocks  # noqa: E402
from engine.render_html import week_group_items  # noqa: E402

W, H = 2160, 2880
LEFT, RIGHT = 120, 2040      # the text
BAND = 18                    # bands and rules reach this much further out
TOP, BOTTOM = 88, 2804
INK, NAVY, DEEP, PALE = "#14161c", "#1f3a93", "#172d75", "#dfe7f7"
DOT, RULE = "#6c7690", "#9aa3ba"
FONTS = Path(__file__).parent / "fonts"
SEAL = Path(__file__).parent / "seal.png"
SEAL_SIZE = 226
NAME = "Tzemach Tzedek Community Centre"
ADDRESS = ("1 Penkivil St, Bondi, NSW", "PO Box 477 Waverley NSW 2024", "www.ttcc.org.au")

# Raqm kerns; without it the sheet still draws, a hair looser.
_LAYOUT = ImageFont.Layout.RAQM if features.check("raqm") else ImageFont.Layout.BASIC

# Times people come for. The rest are zmanim and stay regular.
_DAVENING = re.compile(r"(shacharis|(early )?mincha(?! gedolah)|maariv|motzaei|kabbolas|candle|"
                       r"neilah|kol nidrei|selichos)", re.I)
_TIME = re.compile(r"(\d{1,2}:\d\d)([ap]m)")


@lru_cache(maxsize=None)
def font(style: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / f"SourceSans3-{style}.ttf"), size, layout_engine=_LAYOUT)


def curly(text: str) -> str:
    return text.replace("'", "’")


def runs_of(text: str, size: int, *, bold_times: bool = False, style: str = "Regular") -> list[tuple]:
    """[(text, font)]: times in bold if asked, with a slightly smaller am/pm."""
    out, at = [], 0
    strong = "Bold" if bold_times else style
    for m in _TIME.finditer(text):
        if m.start() > at:
            out.append((text[at:m.start()], font(style, size)))
        out.append((m[1], font(strong, size)))
        out.append((m[2], font(strong, round(size * 0.9))))
        at = m.end()
    if at < len(text):
        out.append((text[at:], font(style, size)))
    return out


def wide(runs: list[tuple]) -> float:
    return sum(f.getlength(t) for t, f in runs)


def wrap(text: str, room: float, make) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and wide(make(trial)) > room:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line] if line else lines


class Pen:
    """Lays lines down the page. With draw=None it only measures."""

    def __init__(self, draw, size: int, air: float = 1.0):
        self.d, self.size, self.air, self.y = draw, size, air, float(TOP)
        self.pitch = size * 1.13
        self.wrapped = False

    def gap(self, ems: float):
        self.y += ems * self.size * self.air

    def put(self, x: float, runs: list[tuple], fill=INK, *, base: float | None = None) -> float:
        """Runs from x along the current line. Returns where they end."""
        y = self.y + self.pitch * 0.79 if base is None else base
        for text, f in runs:
            if self.d:
                self.d.text((x, y), text, font=f, fill=fill, anchor="ls")
            x += f.getlength(text)
        return x

    def dots(self, a: float, b: float):
        if not self.d:
            return
        y, x = self.y + self.pitch * 0.79 - 3, b - 3
        while x > a:
            self.d.ellipse((x - 2.2, y - 2.2, x + 2.2, y + 2.2), fill=DOT)
            x -= 14

    def row(self, label: str, value: str, *, bullet=False, band=None):
        s = self.size
        self.gap(0.065)
        x = float(LEFT)
        if band:
            head = [(curly(band), font("Bold", s))]
            end = x + wide(head) + BAND
            if self.d:
                self.d.rectangle((LEFT - BAND, self.y - s * 0.03, end, self.y + self.pitch + s * 0.03), fill=PALE)
            self.put(x, head, DEEP)
            x = end + s * 0.25
            left = runs_of(curly(label), round(s * 0.92), style="Italic")
        else:
            left = [(("• " if bullet else "") + curly(label), font("Regular", s))]
        bold = bool(band) or bool(_DAVENING.match(label))
        make = lambda t: runs_of(t, s, bold_times=bold)  # noqa: E731
        value = curly(value)
        room = RIGHT - x - wide(left) - s * 0.9
        lines = [value]
        if wide(make(value)) > room:
            self.wrapped = True
            if room < s * 9:         # no useful width beside the label: go below it
                for line in wrap(left[0][0], RIGHT - x, lambda t: [(t, left[0][1])]):
                    self.put(x, [(line, left[0][1])])
                    self.y += self.pitch
                left, room = [], RIGHT - LEFT
            lines = wrap(value, room, make)
        for i, line in enumerate(lines):
            start = RIGHT - wide(make(line))
            if i == 0 and left:
                self.dots(self.put(x, left) + s * 0.2, start - s * 0.24)
            self.put(start, make(line))
            self.y += self.pitch
        self.gap(0.065)

    def band(self, text: str, shabbos: bool):
        s, f = self.size, font("Bold", self.size)
        self.gap(0.5 if shabbos else 0.33)
        lines = wrap(curly(text), RIGHT - LEFT, lambda t: [(t, f)])
        self.wrapped |= len(lines) > 1
        tall = len(lines) * self.pitch + s * 0.17
        if self.d:
            self.d.rectangle((LEFT - BAND, self.y, RIGHT + BAND, self.y + tall), fill=NAVY if shabbos else PALE)
        self.y += s * 0.07
        for line in lines:
            self.put(LEFT, [(line, f)], "#ffffff" if shabbos else DEEP)
            self.y += self.pitch
        self.y += s * 0.1
        self.gap(0.16)

    def words(self, text: str, style: str, *, indent=0.0, hang=0.0, size=None):
        f = font(style, size or self.size)
        self.gap(0.05)
        for i, line in enumerate(wrap(curly(text), RIGHT - LEFT - indent - hang, lambda t: [(t, f)])):
            self.put(LEFT + indent + (hang if i else 0), [(line, f)])
            self.y += self.pitch * (size or self.size) / self.size
        self.gap(0.05)

    def box(self, text: str):
        f, pad = font("Bold", self.size), self.size * 0.2
        lines = wrap(curly(text), RIGHT - LEFT, lambda t: [(t, f)])
        self.gap(0.22)
        if self.d:
            self.d.rectangle((LEFT - BAND, self.y, RIGHT + BAND, self.y + len(lines) * self.pitch + 2 * pad),
                             fill="#fff3b8", outline="#b98a00", width=4)
        self.y += pad
        for line in lines:
            self.put(LEFT, [(line, f)])
            self.y += self.pitch
        self.y += pad
        self.gap(0.12)

    def header(self, title: str, dates: str):
        self.put(LEFT, [(NAME, font("SemiBold", 60))], base=self.y + 60)
        if self.d:
            # Drawn left to right, so the Hebrew letters go in reversed.
            he = ImageFont.truetype(str(FONTS / "Assistant-Hebrew.ttf"), 32, layout_engine=ImageFont.Layout.BASIC)
            self.d.text((RIGHT, self.y - 18), "ד״סב", font=he, fill=INK, anchor="rs")
        big = next(f for f in (font("Bold", n) for n in range(84, 40, -2)) if f.getlength(title) <= RIGHT - LEFT - SEAL_SIZE - 40)
        self.put(LEFT, [(title, big)], NAVY, base=self.y + 156)
        self.put(LEFT, [(dates, font("Regular", 56))], base=self.y + 232)
        self.y += 268

    def item(self, it: tuple):
        kind = it[0]
        if kind in ("zman", "line"):
            self.row(it[1], it[2], bullet=len(it) > 3 and it[3])
        elif kind == "barline":
            self.gap(0.3)
            self.row(it[2], it[3], band=it[1])
        elif kind == "bar":
            self.band(it[1], it[2] == "purple")
        elif kind == "subhead":
            self.words(it[1], "Bold")
        elif kind == "freeline":
            bullet = len(it) > 2 and it[2]
            self.words(("• " if bullet else "") + it[1], "Bold", hang=self.size * 0.45 if bullet else 0)
        elif kind in ("note", "molad"):
            self.words(it[1], "Italic", indent=self.size * 0.95, size=round(self.size * 0.94))
        elif kind in ("fastbox", "noticebox"):
            self.box(it[1])
        elif kind not in ("title", "subtitle"):
            raise ValueError(f"draw_sheet doesn't know how to draw {kind!r}")


def footer(draw, notes: list[str]) -> float:
    """Notes and address, standing on the bottom margin. Returns their top."""
    f, step = font("Regular", 37), 46
    blocks = [wrap(curly(n), RIGHT - LEFT, lambda t: [(t, f)]) for n in notes]
    y = top = BOTTOM - sum(len(b) * step + 32 for b in blocks) - step - 14
    for lines in blocks + [None]:
        if draw:
            draw.rectangle((LEFT - BAND, y, RIGHT + BAND, y + 1), fill=RULE)
        y += 14
        if lines is None:
            if draw:
                for x, text, a in zip((LEFT, (LEFT + RIGHT) / 2, RIGHT), ADDRESS, ("ls", "ms", "rs")):
                    draw.text((x, y + 35), text, font=f, fill=INK, anchor=a)
            break
        for line in lines:
            if draw:
                draw.text(((LEFT + RIGHT) / 2, y + 35), line, font=f, fill=INK, anchor="ms")
            y += step
        y += 18
    return top


def draw_png(doc: dict) -> bytes:
    items, notes = [], []
    for g in _group_blocks(doc["blocks"]):
        items += week_group_items(g, notes_inline=False)
        notes += [n for n in g["week"].get("notes") or [] if n not in notes]
    title = curly(next((i[1] for i in items if i[0] == "title"), "")).rstrip(":")
    dates = " ".join(curly(next((i[1] for i in items if i[0] == "subtitle"), "")).split())
    floor = footer(None, notes) - 16

    def lay(draw, size, air=1.0):
        pen = Pen(draw, size, air)
        pen.header(title, dates)
        for it in items:
            pen.item(it)
        return pen

    # The largest type that fits. A little smaller is worth it to keep every row
    # on one line; much smaller is not.
    size = next((s for s in range(52, 23, -1) if lay(None, s).y <= floor), None)
    if size is None:
        raise ValueError("This week has too much on it for one image.")
    size = next((s for s in range(size, int(size * 0.88), -1) if not lay(None, s).wrapped), size)
    # Whatever height is left goes between the lines.
    air = max((a / 20 for a in range(20, 60) if lay(None, size, a / 20).y <= floor), default=1.0)

    image = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(image)
    lay(draw, size, air)
    footer(draw, notes)
    seal = Image.open(SEAL).convert("RGBA").resize((SEAL_SIZE, SEAL_SIZE), Image.LANCZOS)
    image.paste(seal, (RIGHT - SEAL_SIZE, TOP + 8), seal)
    out = io.BytesIO()
    image.save(out, "PNG")
    return out.getvalue()
