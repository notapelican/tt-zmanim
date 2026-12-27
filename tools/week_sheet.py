"""Check one week of the emailed times sheet (PDF) against the engine, then make
the tall WhatsApp image and the message text.

    python -m tools.week_sheet sheet.pdf [correction.pdf ...] --week 2026-12-27 --out out

The emailed sheet wins. Its layout changes from sheet to sheet, so nothing here
depends on line positions: every time on the sheet is turned into
"this date, this service, this time" using the nearest date heading, section
heading and day names, and the engine's times are turned into the same thing.
Anything that can't be placed with confidence is printed, never guessed.

Only differences are printed. To settle a printed line by hand:

    --set 12=17:35        change the time on line 12
    --days 12=Mon-Thurs   change the days on line 12
    --drop 12             remove line 12
    --add "2026-09-21 | Yizkor | 12:15"   add a line
    --note "text"         add a note        --drop-note 2   remove note 2
    --list                print every line with its number

Exit codes: 0 made, 2 the sheet doesn't cover that week, 3 bad arguments.
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import namedtuple
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.assemble import expand_day_spec, format_day_spec, generate  # noqa: E402

DAY = timedelta(days=1)
MONTHS = {m: i + 1 for i, m in enumerate(
    "jan feb mar apr may jun jul aug sep oct nov dec".split())}
WEEKDAYS = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sha": 5, "sun": 6}

# One service or zman, whatever the sheet happens to call it. First match wins.
KEYS = (
    ("kezayis", r"kezayis"),
    ("kiddush", r"start kiddush"),
    ("evening shema", r"kerias shema|krias shema \("),
    ("misheyakir", r"sheyakir"),
    ("morning shema", r"morning shema"),
    ("mincha gedolah", r"mincha gedolah"),
    ("plag", r"^plag"),
    ("chanukah", r"chanukah|menorah"),
    ("candles", r"^candle"),
    ("kol nidrei", r"^kol nidrei"),
    ("neilah", r"^neilah"),
    ("yizkor", r"^yizkor"),
    ("goral", r"goral"),
    ("farbrengen", r"^farbrengen"),
    ("kabbolas shabbos", r"kabb[oa]las shabb|l.chu ne"),
    ("selichos", r"^selichos"),
    ("halacha shiur", r"halacha shiur"),
    ("chassidus", r"^chassidus"),
    ("maariv", r"^(motzaei shabbos,? (& )?(motzaei yom tov,? )?|tehillim before maariv.*|yom tov ends; )?maariv"),
    ("tehillim", r"^tehillim"),
    ("shacharis", r"^shacharis"),
    ("mincha", r"^(early )?mincha"),
    ("fast ends", r"^fast end"),
    ("fast starts", r"^(fast start|alos hashachar \(fast)"),
    ("netz", r"^(netz|hanetz|sunrise)"),
    ("shkia", r"^shkia"),
    ("tzeis", r"^tzeis"),
)
# Worked out from the sun, so a big gap means a typo or a misread, not a decision.
CALCULATED = {"morning shema", "misheyakir", "mincha gedolah", "plag", "candles",
              "early candles", "evening shema", "kezayis", "kiddush", "netz",
              "shkia", "tzeis", "fast starts", "fast ends", "kol nidrei"}
EVENING = {"candles", "early candles", "mincha", "early mincha", "maariv", "shkia",
           "tzeis", "plag", "kabbolas shabbos", "early kabbolas shabbos", "neilah",
           "kol nidrei", "evening shema", "kezayis", "kiddush"}
KNOWN = {k for k, _ in KEYS}
FRIDAY_BEFORE = {"mincha", "candles", "kabbolas shabbos"}  # early minyan has its own set
TOLERANCE = 5  # minutes, for CALCULATED

Item = namedtuple("Item", "dates key times line")   # times: [(minutes, qualifier)]


def key_for(label: str, early: bool = False) -> str | None:
    """The service a label means, or its first two words when it's none of KEYS."""
    low = re.sub(r"[’‘`]", "'", label.lower()).strip(" •.:*-–")
    low = re.sub(r"^(minyan|erev shabbos) ", "", low)
    for key, pattern in KEYS:
        if re.search(pattern, low):
            return f"early {key}" if early and key in FRIDAY_BEFORE else key
    words = re.findall(r"[a-z]+", low.replace("'", ""))
    return " ".join(words[:2]) if len(words) > 1 else None


# ------------------------------------------------------------ reading the sheet

def pdf_lines(path: str) -> list[str]:
    from pypdf import PdfReader
    return tidy("\n".join(p.extract_text() or "" for p in PdfReader(path).pages))


def tidy(text: str) -> list[str]:
    lines: list[str] = []
    for raw in text.splitlines():
        s = re.sub(r"[’‘]", "'", raw).replace("\u00a0", " ")
        s = re.sub(r"\.{3,}|…", " ", s)
        s = re.sub(r"(\d)\s*([ap])\.?m\b", r"\1\2m", s)
        s = re.sub(r"\b([A-Z][a-z]{1,4})\.([a-z])\b(?!\.)", r"\1\2.", s)   # "Su.n", "Fr.i"
        s = re.sub(r"\s+", " ", s).strip()
        if not s:
            continue
        # A list of days and times carried over from the line above, or a
        # sentence cut before its times.
        if lines and (
            (re.search(r"[;,&]$", lines[-1]) and TIME.search(lines[-1]))
            or (re.match(rf"{DAYNAME}", s) and TIME.search(s)
                and (TIME.search(lines[-1]) or re.search(r"\bTB[AC]\b", lines[-1]))
                and not re.search(rf"{MONTH}", s) and re.match(rf"[^\d]*{DAYNAME}[^A-Za-z]*(\([^)]*\))?[^A-Za-z]*\d", s))
            or (re.match(r"(starts|begins) ", s, re.I) and re.search(r"fast", lines[-1], re.I))
        ):
            lines[-1] += " " + s
        else:
            lines.append(s)
    return lines


TIME = re.compile(r"\b(\d{1,2})[:.](\d\d)\s*([ap]m)?\b(?!\s*(?:and \d+ (?:chalakim|chelek)))")
DAYNAME = r"\b(?:Sun|Mon|Tues?|Wed|Thurs?|Fri|Sat|Shab)(?:day|sday|nesday|rsday|urday)?\b"
# Spelt out so that "Marcheshvan" is not March.
MONTH = (r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|"
         r"Sept?(?:ember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)")
DASH = r"\s*(?:–|-|—|to)\s*"
DATE_RANGE = re.compile(
    rf"(?<![\d:/'])(\d{{1,2}})\s*({MONTH})?\.?\s*(?:'\d\d\s*)?(?:({DASH})|(\s*&\s*))\s*(?:{DAYNAME}\.?\s*)?(\d{{1,2}})\s*({MONTH})\b", re.I)
DATE_ONE = re.compile(rf"(?<![\d:/–-])(\d{{1,2}})\s*({MONTH})\b", re.I)
QUALIFIER = re.compile(
    r"(not after approx|not before|not after|finish by|or after|before|after|from|approx)\.?\s*$", re.I)


def near(day: int, month: str, around: date) -> date | None:
    """That day and month, in whichever year is closest to the week asked for."""
    found = []
    for year in (around.year - 1, around.year, around.year + 1):
        try:
            found.append(date(year, MONTHS[month[:3].lower()], day))
        except ValueError:
            pass
    return min(found, key=lambda d: abs(d - around)) if found else None


def heading_dates(line: str, around: date, above: str = ""):
    """(dates, exact) for a line that names a civil date, else None. exact is
    False when the heading covers several days without saying which line belongs
    to which, e.g. '1st night and 1st day (Thurs. 21 & Fri. 22 May)'."""
    def is_heading(m):       # not a date in the middle of a sentence
        return "(" in line[:m.start()] or re.fullmatch(r"[.\s]*'?(\d\d)?(\d\d)?\W*", line[m.end():])

    m = DATE_RANGE.search(line)
    if m and is_heading(m):
        d1, m1, dash, _amp, d2, m2 = m.groups()
        end = near(int(d2), m2, around)
        start = near(int(d1), m1 or m2, around)
        if not start or not end:
            return [], False
        # A slip in the first date: "23-31 Oct" for the week to Shabbos the 31st,
        # or "Mon.-Thurs. 21 Sept.-1 Oct." for four days.
        named = day_list(line)
        if len(named) > 2 and named == list(range(named[0], named[-1] + 1)) and named[-1] == (end.weekday() + 1) % 7:
            start = end - DAY * (len(named) - 1)
        elif 7 <= (end - start).days <= 9 and end.weekday() == 5:
            start = end - DAY * 6
        if not 0 < (end - start).days <= 7:
            return [], False
        spread = [start + DAY * i for i in range((end - start).days + 1)]
        return spread, not (len(spread) == 2 and re.search(r"night|erev", f"{above} {line}", re.I))
    m = DATE_ONE.search(line)
    if not m or not is_heading(m):
        return None
    d = near(int(m.group(1)), m.group(2), around)
    if not d:
        return [], False
    named = re.search(rf"({DAYNAME})\.?\s*\d", line)
    if named and WEEKDAYS[named.group(1)[:3].lower()] != d.weekday():
        return [], False        # the heading contradicts itself: leave it to a person
    return [d], True


def day_list(text: str) -> list[int]:
    """Weekday numbers in 'Mon., Wed.–Fri.', Sunday-first."""
    sun_first = lambda wd: (wd + 1) % 7
    out: list[int] = []
    last_end = None
    for m in re.finditer(DAYNAME, text):
        n = sun_first(WEEKDAYS[m.group(0)[:3].lower()])
        between = text[last_end:m.start()] if last_end is not None else ""
        if out and re.fullmatch(r"\.?\s*(?:–|-|—|to)\s*", between) and n > out[-1]:
            out += range(out[-1] + 1, n + 1)
        else:
            out.append(n)
        last_end = m.end()
    return out


def pieces(line: str):
    """(day text, [(minutes, qualifier)]) runs in a line, in order."""
    if re.search(r"\d[:.]\d{3}|\d[:.]\d(?!\d)", line):
        return None             # "8:000am": a person has to say what was meant
    marks = list(TIME.finditer(line))
    runs, current, last = [], None, 0
    for i, m in enumerate(marks):
        gap = line[last:m.start()]
        gap = re.sub(r"\((?![^)]*" + DAYNAME + r")[^)]*\)", " ", gap)
        half = m.group(3) or next((x.group(3) for x in marks[i + 1:] if x.group(3)), None)
        hour, minute = int(m.group(1)), int(m.group(2))
        if not half or hour > 12 or minute > 59:
            return None
        if current and re.fullmatch(r"\s*[–—-]\s*", gap):
            last = m.end()      # "6:00pm–7:00pm": the start is the time
            continue
        q = QUALIFIER.search(gap.strip())
        when = hour % 12 * 60 + minute + (720 if half == "pm" else 0)
        if current is None or re.search(DAYNAME, gap):
            current = [gap, []]
            runs.append(current)
        elif re.search(r"[a-z]{3,}", QUALIFIER.sub("", gap.strip())) and not q:
            return None         # words between two times: more than a list
        current[1].append((when, q.group(1).lower() if q else None))
        last = m.end()
    tail = line[last:]
    if re.search(r"\b(EST|DST)\b|mins? later", tail):
        return None
    return runs


NOISE = re.compile(
    r"^(\(|\*|tzemach tzedek|location:|times for|the week of|davening times|erev shabbos|shabbos (kodesh|day)|"
    r"general times|schedule for|times for the week|note: it is customary|in sydney|page \d|molad|standard time)|"
    r"o\.c\. 271|customary to not make|ב", re.I)


def read_sheet(lines: list[str], week: date):
    """Items, unplaced lines and wordy notes for the seven days from `week`."""
    days = [week + DAY * i for i in range(7)]
    items, unplaced, notes = [], [], []
    lead = ""                    # "Mon.-Thurs." when it starts a line and the next line carries on
    late = False                 # past noon, under a heading that runs from one evening to the next day
    above = ""
    lost = ""                    # a heading whose date can't be right
    scope: list[date] = []       # dates the nearest dated heading covers
    exact = True
    base: date | None = None     # Sunday of the week that heading is in
    section: list[date] | None = None
    early = False
    covered: set[date] = set()

    for line in lines:
        before, above = above, line
        low = line.lower()
        clock = TIME.search(line)
        if re.match(r"\d\.? [A-Z]", line) and len(line) > 60:      # a footnote
            clock = None
            if set(section if section is not None else scope) & set(days):
                notes.append(line)
            continue
        dated = heading_dates(line, week, before) if not clock else None
        if dated is not None:
            scope, exact = dated
            section, early, lead, late = None, False, "", False
            lost = "" if scope else line
            if scope:
                base = scope[0] - DAY * ((scope[0].weekday() + 1) % 7)
                covered.update(scope)
            continue
        if (not clock and len(scope) != 7 and scope and section is None and re.match(r"\d+ [A-Z][a-z]+:.*shabbos", line, re.I)):
            # A Shabbos heading with no civil date: the Friday and Shabbos after the last one.
            fri = scope[-1] + DAY * ((4 - scope[-1].weekday()) % 7)
            scope, exact, late, lead = [fri, fri + DAY], False, False, ""
            base = fri - DAY * 5
            covered.update(scope)
            continue
        if not clock:
            if re.match(r"(general )?times for the week", low) and scope:
                first = scope[-1] if scope[-1].weekday() != 5 or len(scope) == 7 else scope[-1] + DAY
                base = first - DAY * ((first.weekday() + 1) % 7)
                section, exact = [base + DAY * i for i in range(7)], True
                continue
            week_long = len(scope) == 7
            if week_long and base:
                if re.match(r"erev shabbos", low):
                    section, early = [base + DAY * 5], "early" in low
                    continue
                if re.match(r"shabbos day", low):
                    section, early = [base + DAY * 6], False
                    continue
                if re.match(r"davening times|shabbos kodesh", low):
                    section, early = None, False
                    continue
        if lost:
            if clock and base and abs(base - week) <= DAY * 7:
                unplaced.append(f"{line}  (under a heading whose date doesn't add up: {lost})")
            continue
        here = section if section is not None else scope
        if not here or not set(here) & set(days):
            continue
        if not clock:
            if not NOISE.search(line) and len(line) > 6 and key_for(line) not in KNOWN:
                notes.append(line)
            continue
        if re.search(r"customary to not make|o\.c\. 271", low):
            continue
        if re.search(r"\bTB[AC]\b", line) and line not in unplaced:
            unplaced.append(line)
        if re.match(r"erev shabbos", low) and base:
            here = [base + DAY * 5]
        whole = line
        line = re.sub(r"\([^)]*\d[:.]\d\d[^)]*\)\d?", "", line)
        if not TIME.search(line):
            unplaced.append(whole)
            continue
        # "Mon.–Thurs. Selichos 5:50am, Shacharis 6:15am", then "Selichos 7:00am, Shacharis 7:30am"
        split = r"(?<=[ap]m)\.\s+(?=[A-Z])(?!" + DAYNAME + ")"
        m = re.match(rf"((?:{DAYNAME}\.?[\s,&–-]*)+)(?:\([^)]*\)\s*)?(?=[A-Z][a-z])", line)
        several = re.search(r"[ap]m, [A-Z][a-z]+ \d", line)
        if m and key_for(line[m.end():], early):
            lead, line = m.group(1), line[m.end():]
        elif not several:
            lead = ""
        if lead:
            split = r"(?<=[ap]m), (?=[A-Z])"
        for part in re.split(split, line):
            if not TIME.search(part):
                continue
            fast = re.search(r"(?:starts|begins)[a-z. ]*? ([\d:.]+[ap]m).*?(?:ends|finishes)[a-z. ]*? ([\d:.]+[ap]m)", part, re.I)
            named = day_list(part)
            if fast and base and named:
                for key, text, n in (("fast starts", fast[1], named[0]), ("fast ends", fast[2], named[-1])):
                    items.append(Item([base + DAY * n], key, pieces(text)[0][1], part))
                continue
            runs = pieces(part)
            cut = min(m.start() for m in (TIME.search(part), re.search(DAYNAME, part)) if m)
            key = key_for(part[:cut], early)
            if lead and runs and base and key:
                on = [base + DAY * n for n in day_list(lead)]
                same = next((i for i in items if i.key == key and i.line == lead and i.dates == on), None)
                if same:
                    same.times.extend(runs[0][1])
                else:
                    items.append(Item(on, key, runs[0][1], lead))
                continue
            if not runs or not key:
                unplaced.append(part)
                continue
            if re.search(r"end of fast", part, re.I) and len(here) == 1:
                items.append(Item(here, "fast ends", runs[0][1], part))
            ok = []
            for gap, times in runs:
                named = day_list(gap)
                if named and base:
                    on = [base + DAY * n for n in named]
                    if len(here) == 2 and not exact and on[0] == here[1]:
                        exact, scope, here = True, here[1:], here[1:]
                elif len(here) == 1 or (exact and len(here) < 7):
                    on = here
                elif len(here) == 2:
                    # Runs from one evening through the next day: an am time
                    # after a pm one means the day has turned.
                    if late and times[0][0] < 720:
                        exact, scope, here = True, here[1:], here[1:]
                    late = late or times[0][0] >= 720
                    on = here[:1]
                elif len(here) == 7 and key in ("morning shema", "misheyakir", "netz"):
                    on = here[:6]
                else:
                    ok = None
                    break
                ok.append(Item([d for d in on if d in days], key, times, part))
            if ok is None:
                unplaced.append(part)
            else:
                items += [i for i in ok if i.dates]
    return items, unplaced, notes, covered & set(days)


# ------------------------------------------------------------------ the engine

def minutes(hhmm: str) -> int:
    """'17:09', or the engine's '17:09 followed by Kinos'."""
    return int(hhmm[:2]) * 60 + int(hhmm[3:5])


def hhmm(m: int) -> str:
    return f"{m // 60:02d}:{m % 60:02d}"


def show(m: int) -> str:
    return f"{(m // 60 - 1) % 12 + 1}:{m % 60:02d}{'am' if m < 720 else 'pm'}"


def entry_dates(block: dict, entry: dict) -> list[date]:
    if block["type"] == "day":
        return [date.fromisoformat(block["date"])]
    start = date.fromisoformat(block["civil_start"])
    start -= DAY * ((start.weekday() + 1) % 7)
    spec = entry.get("day_spec")
    if spec:
        names = ["Sun.", "Mon.", "Tues.", "Wed.", "Thurs.", "Fri.", "Shabbos"]
        return [start + DAY * names.index(n) for n in expand_day_spec(spec)]
    section = entry.get("section") or ""
    if section.startswith("Erev Shabbos"):
        return [start + DAY * 5]
    if section.startswith("Shabbos"):
        return [start + DAY * 6]
    return [date.fromisoformat(entry["date"])] if entry.get("date") else []


def compare(doc: dict, items: list[Item]):
    """Put the sheet's times into doc. Returns (changed, check, extra, used lines)."""
    # A sheet can give a day twice: in the week's list and under its own
    # heading. The week's lines are held to the first, a Yom Tov block to the second.
    wide: dict[tuple[date, str], tuple[list, str, int]] = {}
    narrow: dict[tuple[date, str], tuple[list, str, int]] = {}
    clash = []
    for it in items:
        for d in it.dates:
            slot, new = (d, it.key), (it.times, it.line, len(it.dates))
            old = narrow.get(slot)
            if old and old[2] == new[2] and [t for t, _ in old[0]] != [t for t, _ in new[0]]:
                clash.append(f"{d:%a %-d %b} {it.line}  (the sheet also says: {old[1]})")
                continue
            if not old or new[2] < old[2]:
                narrow[slot] = new
            if slot not in wide or new[2] > wide[slot][2]:
                wide[slot] = new

    changed, check, seen = [], [], set()
    for block in doc["blocks"]:
        wanted = wide if block["type"] == "week" else narrow
        groups: dict[tuple, list[dict]] = {}
        for e in block["entries"]:
            if not e.get("time"):
                continue
            section = e.get("section") or ""
            key = key_for(e["label"], "early minyan" in section.lower())
            if key:
                groups.setdefault((section, key, e["label"]), []).append(e)
        for (section, key, label), entries in groups.items():
            by_day: dict[date, list] = {}
            for e in entries:
                for d in entry_dates(block, e):
                    by_day.setdefault(d, []).append((minutes(e["time"]), e.get("qualifier"), e["time"][5:]))
            new = dict(by_day)
            for d, ours in by_day.items():
                if (d, key) not in wanted:
                    continue
                theirs, _line, breadth = wanted[(d, key)]
                seen.add((d, key))
                # A week-long zman is the safest value for the whole week, so it
                # says nothing against one worked out for a single day, or the reverse.
                if key in CALCULATED and (breadth > 4) != (len(by_day) > 4):
                    continue
                a, b = sorted(t for t, *_ in ours), sorted(t for t, _ in theirs)
                if a == b:
                    continue
                gap = max((abs(x - y) for x, y in zip(a, b)), default=0)
                if any(tail for *_, tail in ours) or (key in EVENING and min(b) < 720) or (
                        key in CALCULATED and (len(a) != len(b) or gap > TOLERANCE)):
                    check.append((d, key, b, a, (id(block), section, label)))
                    continue
                old = sorted(ours)
                new[d] = [(t, old[i][1] if len(old) == len(b) else q, "")
                          for i, (t, q) in enumerate(sorted(theirs))]
                changed.append((d, key, b, a))
            if new != by_day:
                rewrite(block, entries, new)
    extra = [(d, line) for (d, key), (_t, line, _n) in narrow.items() if (d, key) not in seen]
    merged: dict[str, list[date]] = {}
    for d, line in sorted(extra):
        merged.setdefault(line, []).append(d)
    extra = [(f"{ds[0]:%-d %b}" if len(ds) == 1 else f"{ds[0]:%-d %b} on", format_day_spec(ds), line)
             for line, ds in merged.items()]
    return changed, check, extra, clash, seen


def rewrite(block: dict, entries: list[dict], new: dict[date, list]) -> None:
    """Replace a group of entries with the given times per day, joining days
    that share the same times."""
    at = next(i for i, e in enumerate(block["entries"]) if e is entries[0])
    ids = {id(e) for e in entries}
    first = entries[0]
    patterns: dict[tuple, list[date]] = {}
    for d in sorted(new):
        patterns.setdefault(tuple(new[d]), []).append(d)
    fresh = []
    for times, ds in patterns.items():
        for t, q, tail in times:
            fresh.append(dict(first, time=hhmm(t) + tail, qualifier=q,
                              day_spec=format_day_spec(ds) if first.get("day_spec") else None))
    block["entries"] = [e for e in block["entries"] if id(e) not in ids]
    block["entries"][at:at] = fresh


def stale_notes(doc: dict, changed) -> list[str]:
    """The engine explains a holiday's Shacharis in a note. Once the sheet has
    changed that day's Shacharis, the note is wrong."""
    days = {f"{d:%a}. {d.day} {d:%b} " for d, key, *_ in changed if key == "shacharis"}
    gone = []
    for block in doc["blocks"]:
        keep = []
        for n in block.get("notes") or []:
            (gone if "Shacharis" in n and any(n.startswith(x) for x in days) else keep).append(n)
        block["notes"] = keep
    return gone


def numbered(doc: dict):
    n = 0
    for block in doc["blocks"]:
        for e in block["entries"]:
            n += 1
            yield n, block, e


def describe(n: int, block: dict, e: dict) -> str:
    when = e.get("day_spec") or (block["title"] if block["type"] == "day" else e.get("section") or "")
    time = show(minutes(e["time"])) if e.get("time") else ""
    return " ".join(f"#{n} {when} | {e['label']} {e.get('qualifier') or ''} {time}".split())


# -------------------------------------------------------------------- by hand

def apply_by_hand(doc: dict, args) -> None:
    lines = {n: (b, e) for n, b, e in numbered(doc)}

    def pick(n: str):
        if not n.isdigit() or int(n) not in lines:
            fail(f"There is no line #{n}. Use --list to see the numbers.")
        return lines[int(n)]

    for text in args.set or []:
        m = re.fullmatch(r"#?(\d+)=([01]\d|2[0-3]):([0-5]\d)", text)
        if not m:
            fail(f"--set needs line=HH:MM in 24-hour time, got {text!r}")
        pick(m[1])[1]["time"] = f"{m[2]}:{m[3]}"
    for text in args.days or []:
        n, _, days = text.lstrip("#").partition("=")
        wanted = day_list(days)
        entry = pick(n)[1]
        if not wanted or not entry.get("day_spec"):
            fail(f"--days needs line=days for a line that has days, got {text!r}")
        entry["day_spec"] = format_day_spec([date(2026, 1, 4) + DAY * i for i in wanted])
    for text in args.add or []:
        m = re.fullmatch(r"\s*(\d{4}-\d\d-\d\d)\s*\|\s*(.+?)\s*\|\s*([01]\d|2[0-3]):([0-5]\d)\s*", text)
        if not m:
            fail(f'--add needs "YYYY-MM-DD | label | HH:MM", got {text!r}')
        add_line(doc, date.fromisoformat(m[1]), m[2], f"{m[3]}:{m[4]}")
    for text in args.drop or []:
        block, entry = pick(text.lstrip("#"))
        block["entries"] = [e for e in block["entries"] if e is not entry]
    notes = [(b, n) for b in doc["blocks"] for n in b.get("notes") or []]
    for i in args.drop_note or []:
        if not 1 <= i <= len(notes):
            fail(f"There is no note {i}.")
        block, note = notes[i - 1]
        block["notes"].remove(note)
    week = next((b for b in doc["blocks"] if b["type"] == "week"), doc["blocks"][0])
    for text in args.note or []:
        week["notes"] = (week.get("notes") or []) + [text]


def add_line(doc: dict, d: date, label: str, time: str) -> None:
    day = next((b for b in doc["blocks"] if b["type"] == "day" and b["date"] == d.isoformat()), None)
    block = day or next((b for b in doc["blocks"] if b["type"] == "week"), None)
    if block is None:
        fail(f"Nothing on this sheet covers {d}.")
    new = {"section": None, "label": label, "day_spec": None, "time": time, "kind": "minyan",
           "qualifier": None, "date": d.isoformat(), "rule_id": "by_hand"}
    if not day:
        if d.weekday() == 5:
            new["section"] = "Shabbos Day and Motzaei Shabbos"
        elif d.weekday() == 4 and any((e.get("section") or "").startswith("Erev Shabbos") for e in block["entries"]):
            names = [e["section"] for e in block["entries"] if (e.get("section") or "").startswith("Erev Shabbos")]
            new["section"] = next((s for s in names if "regular" in s or "candle" in s.lower()), names[-1])
        else:
            new["section"], new["day_spec"] = "Davening times during the week", format_day_spec([d])
    peers = [i for i, e in enumerate(block["entries"])
             if day or e.get("section") == new["section"]]
    before = [i for i in peers if block["entries"][i].get("time") and block["entries"][i]["time"] <= time]
    at = (before[-1] + 1) if before and (day or not new["day_spec"]) else (peers[-1] + 1 if peers else len(block["entries"]))
    block["entries"].insert(at, new)


def fail(message: str, code: int = 3):
    print(message, file=sys.stderr)
    raise SystemExit(code)


# ------------------------------------------------------------------------ main

def check(lines_by_pdf: list[list[str]], week: date):
    """The corrected doc and the report lines. A later PDF is a correction, so
    its times replace the earlier ones for any day and service it lists."""
    items, unplaced, notes, covered = [], [], [], set()
    for lines in lines_by_pdf:
        more = read_sheet(lines, week)
        fresh = {(d, i.key) for i in more[0] for d in i.dates}
        kept = [i._replace(dates=[d for d in i.dates if (d, i.key) not in fresh]) for i in items]
        items = [i for i in kept if i.dates] + more[0]
        if more[3] == set(week + DAY * i for i in range(7)):      # the whole week again
            unplaced, notes = [], []
        unplaced, notes, covered = unplaced + more[1], notes + more[2], covered | more[3]
    if not items:
        fail(f"The sheet doesn't cover the week of {week:%-d %B %Y}. Nothing was made.", 2)
    doc = generate(week, week + DAY * 6)
    total = [n for n in numbered(doc) if n[2].get("time")]
    changed, doubtful, extra, clash, seen = compare(doc, items)
    gone = stale_notes(doc, changed)

    out = []
    missing = [week + DAY * i for i in range(7) if week + DAY * i not in covered]
    if missing:
        out.append("NOT ON THIS SHEET AT ALL: " + ", ".join(f"{d:%a %-d %b}" for d in missing))
    grouped: dict[tuple, list[date]] = {}
    for d, key, b, a in changed:
        grouped.setdefault((key, tuple(b), tuple(a)), []).append(d)
    if grouped:
        out.append("CHANGED TO MATCH THE SHEET:")
        for (key, b, a), ds in grouped.items():
            out.append(f"  {format_day_spec(ds)} {key}: {' & '.join(map(show, b))} (was {' & '.join(map(show, a))})")
    if gone:
        out.append("NOTES REMOVED, NO LONGER TRUE:")
        out += [f"  {n}" for n in gone]

    number: dict[tuple, list[int]] = {}
    for n, b, e in numbered(doc):
        number.setdefault((id(b), e.get("section") or "", e["label"]), []).append(n)
    if doubtful:
        out.append("LOOKS WRONG ON THE SHEET, NOT CHANGED:")
        odd: dict[tuple, list] = {}
        for d, key, b, a, group in doubtful:
            odd.setdefault((key, tuple(b), tuple(a)), []).append((d, group))
        for (key, b, a), found in odd.items():
            ds = [d for d, _ in found]
            lines_ = sorted({n for _d, group in found for n in number[group]})
            out.append(f"  {format_day_spec(ds)} {key}: sheet {' & '.join(map(show, b))}, ours "
                       f"{' & '.join(map(show, a))} ({', '.join(f'#{n}' for n in lines_)})")
    unread: list[str] = []
    for text in [f"{names} {first}: {line}" for first, names, line in extra] + clash + unplaced:
        if text not in unread:
            unread.append(text)
    if unread:
        out.append("ON THE SHEET, NOT PLACED:")
        out += [f"  {t}" for t in unread]
    lonely = []
    for n, b, e in numbered(doc):
        if not e.get("time"):
            continue
        key = key_for(e["label"], "early minyan" in (e.get("section") or "").lower())
        if not any((d, key) in seen for d in entry_dates(b, e)):
            lonely.append(describe(n, b, e))
    if lonely:
        out.append("ON OURS, NOT FOUND ON THE SHEET:")
        out += [f"  {t}" for t in lonely]
    if notes:
        out.append("WORDS ON THE SHEET THIS WEEK:")
        out += [f"  {n}" for n in dict.fromkeys(notes)]
    ours = [n for b in doc["blocks"] for n in b.get("notes") or []]
    if ours:
        out.append("NOTES ON OURS:")
        out += [f"  {i}. {n}" for i, n in enumerate(ours, 1)]
    out.insert(0, f"Week of {week:%a %-d %b %Y}: {len(total) - len(lonely)} of {len(total)} lines checked against the sheet.")
    stats = dict(total=len(total), checked=len(total) - len(lonely), changed=len(changed),
                 doubtful=len(doubtful), unread=len(unread), lonely=len(lonely))
    return doc, out, stats


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf", nargs="+", help="the emailed sheet, then any correction to it")
    ap.add_argument("--week", required=True, help="the Sunday, YYYY-MM-DD")
    ap.add_argument("--out", default=".", help="folder for the two files")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--set", action="append")
    ap.add_argument("--days", action="append")
    ap.add_argument("--drop", action="append")
    ap.add_argument("--add", action="append")
    ap.add_argument("--note", action="append")
    ap.add_argument("--drop-note", action="append", type=int)
    args = ap.parse_args(argv)
    try:
        week = date.fromisoformat(args.week)
    except ValueError:
        fail("--week needs a date like 2026-12-27")
    if week.weekday() != 6:
        fail(f"{week} is a {week:%A}. --week needs the Sunday the week starts on.")

    doc, report, _ = check([pdf_lines(p) for p in args.pdf], week)
    apply_by_hand(doc, args)
    print("\n".join(report))
    if args.list:
        print("EVERY LINE:")
        print("\n".join("  " + describe(*x) for x in numbered(doc)))
        return

    from engine.render_html import render_html
    from service.raster import html_to_png
    from service.render_whatsapp import render_whatsapp
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    text = render_whatsapp(doc)
    (out / f"ttcc-times-{week}.txt").write_text(text, encoding="utf-8")
    (out / f"ttcc-times-{week}.png").write_bytes(html_to_png(render_html(doc), variant="portrait"))
    print(f"\nMade {out / f'ttcc-times-{week}.png'} and {out / f'ttcc-times-{week}.txt'}")


if __name__ == "__main__":
    main()
