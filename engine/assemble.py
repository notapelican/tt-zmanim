"""Block assembly (warplan module 4, data half): combine zmanim + luach +
schedule rules into the final sheet content as PLAIN DATA.

`generate(start, end)` returns a JSON-serializable dict of week blocks (and
day blocks for yom tov / fast days in range) whose shape mirrors the fixture
JSON: typed lines with label / kind / day_spec / time / qualifier / section,
plus luach-triggered notes. No layout, no styling, no docx — the renderer
contract for this structure is RENDERER-CONTRACT.md.
"""
from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from typing import Any

from . import chanukah
from . import luach
from . import special_days
from .hebcal import molad_announcement, to_hebrew
from .rules import (DEFAULT_NOTES, DEFAULT_PROFILES, EREV_SHABBOS,
                    EREV_SHABBOS_EARLY, LATE_SHACHARIS, SHABBOS_DAY, WEEKDAY,
                    WeekContext, active_profiles, apply_overrides,
                    davening_lines)
from .zmanim import ZmanimEngine

# Printed section headings for the rule-section keys (renderer may restyle).
SECTION_TITLES = {
    WEEKDAY: "Davening times during the week",
    EREV_SHABBOS: "Erev Shabbos candle lighting and davening",
    EREV_SHABBOS_EARLY: "Erev Shabbos early minyan (and essential halachic details)",
    SHABBOS_DAY: "Shabbos Day and Motzaei Shabbos",
}
KEY_TIMES = "Erev Shabbos key times"

# Days on which melacha is prohibited (full yom tov); these leave the weekday
# davening lines and get their own day blocks. Values are the short name used
# when this Yom Tov coincides with Shabbos (e.g. the Erev Shabbos section
# title becomes "Erev Shabbos & Rosh Hashana candle lighting & davening").
_YOM_TOV = {
    "Rosh Hashana Day 1": "Rosh Hashana", "Rosh Hashana Day 2": "Rosh Hashana",
    "Yom Kippur": "Yom Kippur",
    "Succos day 1": "Succos", "Succos day 2": "Succos",
    "Shemini Atzeres": "Shemini Atzeres", "Simchas Torah": "Simchas Torah",
    "Pesach day 1": "Pesach", "Pesach day 2": "Pesach",
    "Shevi'i Shel Pesach": "Shevi'i Shel Pesach",
    "Acharon Shel Pesach": "Acharon Shel Pesach",
    "Shavuos day 1": "Shavuos", "Shavuos day 2": "Shavuos",
}

_WD_ABBR = ["Mon.", "Tues.", "Wed.", "Thurs.", "Fri.", "Shabbos", "Sun."]
_YOM_NAMES = ["yom sheini", "yom shlishi", "yom revi'i", "yom chamishi",
              "erev Shabbos", "Shabbos kodesh", "yom rishon"]


def _fmt(dt: datetime) -> str:
    return f"{dt.hour:02d}:{dt.minute:02d}"


# Reserved override key carrying the week's school-holiday days. Not a line:
# no entry has this rule_id, so apply_overrides passes over it. Scoped like any
# other override — "week:<sunday ISO>|school_holidays" — which is what lets a
# saved sheet's setting reach the public generator and the display screens by
# the same road its line edits already travel.
#     {"week:2026-12-06|school_holidays": {"days": ["Fri."]}}
SCHOOL_HOLIDAYS_KEY = "school_holidays"


def school_holiday_days(setting: Any, sunday: date) -> list[date]:
    """The Mon.–Fri. dates of the week of `sunday` an operator marked as
    school holidays. `setting` is the override value ({"days": [...]}); each
    day is a printed abbreviation ("Mon.", "Tues." …) or an ISO date. Anything
    else — a Sunday, a Shabbos, a day of another week, junk — is ignored
    rather than raised on: this arrives from a browser."""
    raw = setting.get("days") if isinstance(setting, dict) else None
    if not isinstance(raw, (list, tuple)):
        return []
    out: set[date] = set()
    for item in raw:
        if not isinstance(item, str):
            continue
        if item in _SUN_FIRST_ABBR:
            d = sunday + timedelta(days=_SUN_FIRST_ABBR.index(item))
        else:
            try:
                d = date.fromisoformat(item)
            except ValueError:
                continue
        if d.weekday() < 5 and sunday < d < sunday + timedelta(days=6):
            out.add(d)
    return sorted(out)


def _is_late_shacharis_season(d: date) -> bool:
    """Days the late Shacharis runs by the calendar alone: Chol HaMoed (Pesach
    and Succos), and the whole of 11–21 Tishrei — Yom Kippur to Hoshana
    Rabbah — which the Tishrei sheets print it across."""
    if any(l.startswith("Chol HaMoed") for l in luach.day_labels(d)):
        return True
    h = to_hebrew(d)
    return h.month_name == "Tishrei" and 11 <= h.day <= 21


def _late_shacharis_days(plain_weekdays: list[date], school: list[date]) -> list[date]:
    """Which ordinary weekdays (Mon.–Fri., already less Yom Tov and public
    holidays) get the 9:15am Shacharis as well as 6:15 and 7:30.

    Sundays and public holidays are not here because they are not ordinary
    weekdays: they daven the Sunday set, which has a 9:15 of its own. What is
    left is the days people are home on a weekday — Chol HaMoed, the Tishrei
    stretch, and school holidays, which only the operator knows."""
    return [d for d in plain_weekdays
            if d in school or _is_late_shacharis_season(d)]


def _is_yom_tov(d: date) -> bool:
    return any(l in _YOM_TOV for l in luach.day_labels(d))


def _is_erev_yom_kippur(d: date) -> bool:
    return "Yom Kippur" in luach.day_labels(d + timedelta(days=1))


def _yom_tov_name(d: date) -> str | None:
    return next((_YOM_TOV[l] for l in luach.day_labels(d) if l in _YOM_TOV), None)


def format_day_spec(days: list[date]) -> str | None:
    """'Sun.', 'Mon.–Fri.', 'Sun. & Mon.', 'Mon., Wed.–Fri.' from a date list
    (all within one week, ordered)."""
    if not days:
        return None
    # Sheet order: Sunday first.
    order = sorted(days, key=lambda d: (d.weekday() + 1) % 7)
    runs: list[list[date]] = [[order[0]]]
    for d in order[1:]:
        if (d - runs[-1][-1]).days == 1:
            runs[-1].append(d)
        else:
            runs.append([d])
    parts = []
    for run in runs:
        a, b = _WD_ABBR[run[0].weekday()], _WD_ABBR[run[-1].weekday()]
        if len(run) == 1:
            parts.append(a)
        elif len(run) == 2:
            parts.append(f"{a} & {b}")
        else:
            parts.append(f"{a}–{b}")
    return ", ".join(parts)


# Sunday-first order, matching format_day_spec's own run construction
# (`sorted(days, key=lambda d: (d.weekday() + 1) % 7)`).
_SUN_FIRST_ABBR = ["Sun.", "Mon.", "Tues.", "Wed.", "Thurs.", "Fri.", "Shabbos"]


def expand_day_spec(day_spec: str | None) -> list[str]:
    """Every day abbreviation a printed day_spec covers, Sunday-first.

    The enumerating counterpart to `day_spec_includes` (which answers the same
    question for one date), kept beside `format_day_spec` for the same reason:
    one place decides the day_spec grammar. Used by the renderers to regroup a
    week's ranged weekday lines BY DAY — a line covering Mon.–Fri. belongs to
    more than one such group, which is why this returns the days rather than a
    yes/no.
    """
    if not day_spec:
        return []
    out: list[str] = []
    for part in day_spec.split(", "):
        if " & " in part:
            out += [p for p in part.split(" & ") if p in _SUN_FIRST_ABBR]
        elif "–" in part:
            a, b = part.split("–")
            if a in _SUN_FIRST_ABBR and b in _SUN_FIRST_ABBR:
                i, j = _SUN_FIRST_ABBR.index(a), _SUN_FIRST_ABBR.index(b)
                out += _SUN_FIRST_ABBR[i:j + 1]
        elif part in _SUN_FIRST_ABBR:
            out.append(part)
    return out


def collapse_day_names(names) -> str | None:
    """`format_day_spec`'s grammar, driven by day ABBREVIATIONS rather than
    dates — for callers that only have printed day names to put back together
    (see `expand_day_spec`). Duplicates and order in `names` do not matter."""
    idx = sorted({_SUN_FIRST_ABBR.index(n) for n in names if n in _SUN_FIRST_ABBR})
    if not idx:
        return None
    runs: list[list[int]] = [[idx[0]]]
    for i in idx[1:]:
        if i == runs[-1][-1] + 1:
            runs[-1].append(i)
        else:
            runs.append([i])
    parts = []
    for run in runs:
        a, b = _SUN_FIRST_ABBR[run[0]], _SUN_FIRST_ABBR[run[-1]]
        parts.append(a if len(run) == 1
                     else (f"{a} & {b}" if len(run) == 2 else f"{a}–{b}"))
    return ", ".join(parts)


def day_spec_includes(day_spec: str | None, d: date) -> bool:
    """Inverse of `format_day_spec`: does the printed day_spec text cover civil
    date `d`? Exact inverse of that function's own grammar (comma-separated
    parts, each a single abbreviation, an "A & B" pair, or an "A–B" run) —
    lives beside the encoder so a grammar change updates both, rather than a
    second parser elsewhere silently drifting out of sync.

    Used by `day_minyanim` to pick out, from a week's ranged weekday lines
    (one line covering several days), which lines actually apply to one
    civil date — without re-deriving the shul's schedule logic, just reading
    back what the rules engine already decided for this specific week.
    """
    if not day_spec:
        return False
    abbr = _WD_ABBR[d.weekday()]
    for part in day_spec.split(", "):
        if " & " in part:
            a, b = part.split(" & ")
            if abbr in (a, b):
                return True
        elif "–" in part:
            a, b = part.split("–")
            i, j = _SUN_FIRST_ABBR.index(a), _SUN_FIRST_ABBR.index(b)
            if abbr in _SUN_FIRST_ABBR[i:j + 1]:
                return True
        elif abbr == part:
            return True
    return False


# The three weekday tefillos a special day's own block can replace. Matched by
# name inside the label, because a day-block line names what it is and then
# says what is special about it — "Early Mincha followed by lekach", "Mincha
# followed by a drosha", "Maariv and end of Fast".
_TEFILLOS = ("Shacharis", "Mincha", "Maariv")


def _overridden_by_day_block(entry: dict, day_lines: list[dict]) -> bool:
    """True when this day's own block already provides the tefilla a ranged
    weekday line would otherwise contribute.

    Erev Yom Kippur is the case that forces this. It is a chol day, so the
    week's "Mincha Sun.-Thurs. 5:40pm" range covers it, and it is also an erev
    Yom Tov with its own block carrying "Early Mincha followed by lekach" at
    3:15 — so the screen showed both, and the wall told people to come to a
    Mincha the shul was not davening. The shul's own sheet prints the day's
    Mincha only.

    Deliberately per-tefilla rather than dropping the whole day from the
    weekday ranges. Erev Yom Kippur's block has no Shacharis of its own: the
    8:00 and 9:15 come from the weekday range and must stay. Excluding the day
    wholesale removes them and leaves a screen with no Shacharis at all, which
    is a worse wrong than the one being fixed.
    """
    label = entry.get("label") or ""
    for tefilla in _TEFILLOS:
        if tefilla not in label:
            continue
        if any(tefilla in (line.get("label") or "") for line in day_lines):
            return True
    return False


def day_minyanim(d: date, *, engine: ZmanimEngine | None = None,
                 profiles=DEFAULT_PROFILES,
                 overrides: dict[str, dict] | None = None) -> list[dict]:
    """Minyan lines applicable to civil date `d`, resolved by the exact same
    rules engine and profile set `generate()` uses for the printed sheets —
    so a screen can never disagree with the sheet on the wall beside it
    (this is the reason this function calls `generate`, rather than
    `davening_lines` directly: every public-holiday swap, mevorchim
    condition, fast-day Mincha split and other special-day mutation is
    already handled there, and duplicating any of that here would be a
    second place for the shul's schedule to silently drift from the sheets').

    `overrides` (same shape and scoping as `generate`) is applied inside
    `generate`, so a dashboard edit to a week's time reaches the screen and
    the luach exactly as it reaches the printed sheet.

    Every returned entry carries `date` = d.isoformat() and a `time_iso`
    absolute instant (a signage player may not run the shul's timezone — see
    dayview.py's `zmanim_iso` for the same reasoning), even for lines that
    print as a range on the sheet (one "Mincha Sun.–Thurs." line becomes,
    for one specific `d`, one dated entry).

    Returns the day's own block whole — its zmanim and its timeless lines as
    well as its minyanim — because on a day like Erev Yom Kippur those carry
    most of what makes the day what it is: the candle lighting that is also
    the fast beginning, the shkia that is the men's fast beginning, and
    "Maariv after the drosha.", which has no time at all.

    A ranged weekday line is dropped when the day's own block already provides
    that tefilla (see `_overridden_by_day_block`). This function used to keep
    both, on the reasoning that two Minchas on an Erev Yom Tov is what the
    sheet itself prints and hiding one would be deciding the sheet is wrong.
    The shul's Yom Kippur sheet settles it the other way: Erev Yom Kippur
    prints its Early Mincha and no 5:40 weekday Mincha, and a wall telling
    people to come to a minyan the shul is not davening is the more expensive
    mistake.
    """
    engine = engine or ZmanimEngine()
    doc = generate(d, d, engine=engine, profiles=profiles, overrides=overrides,
                   clip_start=False)
    weekday_title = SECTION_TITLES[WEEKDAY]

    # The day's own block is read FIRST, in its own pass: the week block can
    # come before it in document order, and the weekday lines cannot be
    # filtered against a day block that has not been seen yet.
    day_lines: list[dict] = []
    for block in doc["blocks"]:
        if block["type"] == "day" and block["date"] == d.isoformat():
            day_lines = [dict(e, date=d.isoformat()) for e in block["entries"]]

    out: list[dict] = list(day_lines)
    for block in doc["blocks"]:
        if block["type"] == "day":
            if block["date"] == d.isoformat():
                pass  # already collected above
            continue

        # "week": every non-weekday section belongs to exactly one day of
        # this block (its Friday or its Shabbos), whether or not the
        # individual entry happens to carry its own `date` — a Shabbos-day
        # rule built on a FixedTime (Tehillim, Chassidus, Shabbos Shacharis)
        # carries neither `date` nor `day_spec`, since those only exist for
        # ZmanAnchored/ranged-weekday lines. Reading the *section* against
        # the block's own friday/shabbos is what actually holds for every
        # rule shape, rather than one that works only for some of them.
        friday = block.get("friday")
        shabbos = block.get("shabbos")
        for e in block["entries"]:
            if e["kind"] != "minyan":
                continue
            # A line that names its own date is believed over the section rule.
            # Hoshana Rabbah's "Tehillim, apple & honey (from chatzos halayla)"
            # is the case that forces this: it sits in the Erev Shabbos section
            # with every other line of that evening, but its chatzos halayla
            # falls at 11:45pm the night BEFORE — it carries date 1 Oct where
            # its neighbours carry 2 Oct. Attributing the whole section to the
            # block's Friday put a Thursday-night Tehillim on the Friday screen
            # and left Thursday's screen silent about the one thing happening
            # that night.
            own_date = e.get("date")
            if own_date and e["section"] != weekday_title:
                if own_date == d.isoformat():
                    out.append(dict(e))
                continue
            if e["section"] == weekday_title:
                if day_spec_includes(e.get("day_spec"), d) \
                        and not _overridden_by_day_block(e, day_lines):
                    out.append(dict(e, date=d.isoformat()))
            elif e["section"] == SECTION_TITLES[SHABBOS_DAY]:
                if shabbos == d.isoformat():
                    out.append(dict(e, date=d.isoformat()))
            else:
                # Both Erev Shabbos section titles (early and regular) map to
                # the block's Friday.
                if friday == d.isoformat():
                    out.append(dict(e, date=d.isoformat()))

    for e in out:
        # freetext ("Maariv after the drosha.") has no time, and a special-day
        # line may decorate one ("20:49 (Eicha & Kinos on Wed. after Maariv)"
        # on the 9 Av sheet) — take the leading HH:MM and ignore the rest
        # rather than crashing the screen for the week.
        m = re.match(r"(\d{1,2}):(\d{2})", e.get("time") or "")
        if not m:
            continue
        e["time_iso"] = datetime(d.year, d.month, d.day, int(m[1]), int(m[2]),
                                 tzinfo=engine.loc.tz).isoformat()

    # A timeless line sorts with the line it follows on the sheet, which is the
    # order the day block already gave us, so it keeps its neighbour's time as
    # a sort key rather than sinking to the top.
    last = ""
    keys: dict[int, str] = {}
    for e in out:
        last = e.get("time") or last
        keys[id(e)] = last
    out.sort(key=lambda e: keys[id(e)])
    return out


def _zman_line(label: str, time_s: str, section: str | None, *, kind: str = "zman",
               day_spec: str | None = None, qualifier: str | None = None,
               date_iso: str | None = None, rule_id: str | None = None,
               source: str = "zmanim") -> dict:
    return {"rule_id": rule_id, "section": section, "label": label, "kind": kind,
            "day_spec": day_spec, "date": date_iso, "time": time_s,
            "qualifier": qualifier, "source": source}


_WD_FULL = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Shabbos"]


def molad_text(shabbos: date) -> str | None:
    if luach.is_last_shabbos_of_elul(shabbos):
        # The Shabbos before Rosh Hashana announces Tishrei's molad, but
        # Tishrei is never "benched" (no Rosh Chodesh clause, no announcement
        # framing) — the Alter Rebbe's teaching in special_days/week_notes
        # covers why.
        hy = to_hebrew(shabbos).year
        m = molad_announcement(hy + 1, 1)
        unit = "chelek" if m["chalakim"] == 1 else "chalakim"
        return (f"Molad for Tishrei {hy + 1}: {_WD_FULL[m['weekday']]} "
                f"{m['hour']}:{m['minute']:02d}{m['ampm']} and {m['chalakim']} {unit} "
                "(Jerusalem time)")
    ann = luach.rosh_chodesh_announcement(shabbos)
    if ann is None:
        return None
    m = ann["molad"]
    wd_names = ["Sun.", "Mon.", "Tues.", "Wed.", "Thurs.", "Fri.", "Shabbos"]
    rc = " and ".join(_YOM_NAMES[d.weekday()] for d in ann["rosh_chodesh_days"])
    return (f"Molad for {ann['month']}: {wd_names[m['weekday']]} "
            f"{m['hour']}:{m['minute']:02d}{m['ampm']} and {m['chalakim']} chalakim, "
            f"Jerusalem Standard Time.  Rosh Chodesh {ann['month']}: {rc}.")


def _dst_on(d: date, engine: ZmanimEngine) -> bool:
    return datetime(d.year, d.month, d.day, 12,
                    tzinfo=engine.loc.tz).dst() != timedelta(0)


def week_notes(sunday: date, shabbos: date, engine: ZmanimEngine,
               notes=DEFAULT_NOTES) -> list[str]:
    """Notes for the range [sunday, shabbos]. `sunday` is the first day the
    block prints, which on a sheet that starts mid-week is not a Sunday: a
    clock change or public holiday earlier that week is out of range and is
    not mentioned."""
    out = []
    trans = luach.dst_transition(sunday, shabbos + timedelta(days=1), engine.loc.tz)
    dst = _dst_on(shabbos, engine)
    for n in notes:
        if n.trigger == "dst" and dst:
            out.append(n.text)
        elif n.trigger == "standard_time" and not dst:
            out.append(n.text)
        elif n.trigger == "dst_change_week" and trans:
            direction = "begins" if _dst_on(trans, engine) else "ends"
            out.append(n.text.format(
                dst_date=f"{_WD_ABBR[trans.weekday()]} {trans.day} {trans:%b}",
                dst_direction=direction))
    hols = luach.nsw_public_holidays(sunday.year) | luach.nsw_public_holidays(shabbos.year)
    for i in range((shabbos - sunday).days + 1):
        d = sunday + timedelta(days=i)
        # A public holiday that is itself Yom Tov (Good Friday as 2nd day
        # Pesach) davens the Yom Tov schedule off its own day block: a note
        # sending people to the Sunday Shacharis would contradict it.
        if d in hols and d.weekday() < 5 and not _is_yom_tov(d):  # Mon-Fri public holiday
            # Deliberately unnamed (just "a public holiday") per shul preference.
            out.append(f"{_WD_ABBR[d.weekday()]} {d.day} {d:%b} is a public holiday: "
                       "Shacharis follows the Sunday schedule.")
    if luach.is_last_shabbos_of_elul(shabbos):
        out.append(
            "We do not bench the incoming month of Tishrei. The Alter Rebbe "
            "said in the name of the Baal Shem Tov, “Tishrei is blessed "
            "by the Holy One, blessed be He, Himself. And with the power of "
            "that blessing, the Jews bless the other eleven months of the "
            "year.”")
    # The Goral follows the first Selichos, which is a week before the last
    # Shabbos of Elul when Rosh Hashana is on Monday or Tuesday.
    if luach.is_selichos_shabbos(shabbos):
        out.append("For an entry in the Goral, contact Yitzchok Barber on 0411 422 770")
    return out


def _fast_entries(sunday: date, shabbos: date, engine: ZmanimEngine) -> list[dict]:
    """Fast-box entries for fasts falling in the week (start/end pairs)."""
    out = []
    hy = to_hebrew(shabbos).year
    for year in (hy, hy - 1, hy + 1):
        for f in luach.fasts(year):
            d = f["date"]
            if not sunday <= d <= shabbos or f["name"] == "Yom Kippur":
                continue
            sec = f["name"] if f["name"].startswith("Fast") else f"Fast of {f['name']}"
            # 9 Av starts the previous evening at shkia; dawn fasts start at
            # alos (floor: never start late). Both end at the 6-degree tzeis
            # (corpus: 5786 9 Av ends 5:37pm = tzeis 6 deg); only Yom Kippur
            # ends at the stricter 8.4-degree Shabbos-style tzeis, and YK is
            # handled on its yom tov sheet, not here.
            if f["kind"] == "night":
                start_d = d - timedelta(days=1)
                start = engine.shkia(start_d, "nearest")
            else:
                start_d = d
                start = engine.alos(d, "floor")
            end = engine.tzeis(d, "ceil")
            # Stable ids (keyed by the fast's date) so the dashboard can
            # override/suppress fast lines like any other line — the renderer
            # contract guarantees rule_id is never null.
            out.append(_zman_line("Fast start", _fmt(start), sec, kind="fast",
                                  date_iso=start_d.isoformat(),
                                  day_spec=_WD_ABBR[start_d.weekday()],
                                  rule_id=f"fast_start_{d.isoformat()}"))
            out.append(_zman_line("Fast end", _fmt(end), sec, kind="fast",
                                  date_iso=d.isoformat(),
                                  day_spec=_WD_ABBR[d.weekday()],
                                  rule_id=f"fast_end_{d.isoformat()}"))
    return out


def build_week_context(sunday: date, engine: ZmanimEngine | None = None,
                       first_day: date | None = None) -> WeekContext:
    """`first_day` is the first day the sheet prints for this week — a sheet
    may start mid-week, and days before it are not covered by any line."""
    engine = engine or ZmanimEngine()
    first = first_day or sunday
    friday, shabbos = sunday + timedelta(days=5), sunday + timedelta(days=6)
    zman_weekdays = tuple(sunday + timedelta(days=i) for i in range(5)
                          if sunday + timedelta(days=i) >= first)
    weekdays = tuple(d for d in zman_weekdays if not _is_yom_tov(d))
    return WeekContext(
        sunday=sunday,
        # Erev Yom Kippur on a Friday is not an Erev Shabbos as far as the
        # davening goes — early Mincha and lekach, the fast beginning at
        # candle lighting, Kol Nidrei — and has its own day block for all of
        # it (see generate()), so the week prints no Erev Shabbos section.
        friday=None if (_is_yom_tov(friday) or friday < first
                        or _is_erev_yom_kippur(friday)) else friday,
        shabbos=shabbos,
        weekdays=weekdays,
        zman_weekdays=zman_weekdays,
        mevorchim=luach.mevorchim_month(shabbos) is not None,
        selichos_shabbos=luach.is_last_shabbos_of_elul(shabbos),
        first_selichos_night=luach.is_selichos_shabbos(shabbos),
        engine=engine)


def scope_overrides(overrides: dict[str, dict] | None, block_key: str) -> dict[str, dict]:
    """Reduce a sheet-wide overrides dict to one block's overrides.

    Keys may be block-scoped as "<block_key>|<rule_id>" where block_key is
    "week:<civil_start ISO>" or "day:<date ISO>" (the same keys the plugin
    uses for note edits). Scoped keys apply only to their block, with the
    prefix stripped so apply_overrides sees plain rule_ids (including
    "add:<id>" insertions). Bare legacy keys apply to every block, which
    preserves the behaviour of overrides stored before scoping existed.
    """
    if not overrides:
        return {}
    out: dict[str, dict] = {}
    for key, ov in overrides.items():
        if "|" in key and key.split("|", 1)[0].startswith(("week:", "day:")):
            bk, rid = key.split("|", 1)
            if bk == block_key and rid:
                out[rid] = ov
        else:
            out[key] = ov
    return out


def assemble_week(sunday: date, *, engine: ZmanimEngine | None = None,
                  profiles=DEFAULT_PROFILES, notes=DEFAULT_NOTES,
                  overrides: dict[str, dict] | None = None,
                  first_day: date | None = None) -> dict:
    """One week block (Sunday..Shabbos), fixture-shaped plain data.

    `first_day` starts the block later than its Sunday: a sheet may begin on
    any weekday and run to that week's Shabbos. Every day set below is
    clipped to it, so ranged lines quote the extreme over the days actually
    printed and no note talks about a day the sheet does not cover."""
    engine = engine or ZmanimEngine()
    friday, shabbos = sunday + timedelta(days=5), sunday + timedelta(days=6)
    first = min(max(first_day or sunday, sunday), shabbos)
    ctx = build_week_context(sunday, engine, first_day=first)
    week_days = [sunday + timedelta(days=i) for i in range(6)       # Sun..Fri
                 if sunday + timedelta(days=i) >= first]
    # Not week_days[:5] — week_days is clipped to `first`, so index 0 is the
    # block's first day, not necessarily Sunday.
    sun_thu = [d for d in week_days if d.weekday() != 4 and not _is_yom_tov(d)]
    sun_fri = [d for d in week_days if not _is_yom_tov(d)]

    entries: list[dict] = []

    # --- weekly zmanim (day-selection rules per engine/validate.py) ---
    # Ranged lines print the safe extreme BY TIME OF DAY across the covered
    # days (same convention as rules.ZmanAnchored) — a bare max()/min() over
    # datetimes on different dates would always pick the last/first DAY, not
    # the latest/earliest clock time.
    # These are astronomical times, so — unlike the minyan lines below — a
    # Yom Tov day is still covered: the printed sheets say "Sun.–Fri." across
    # a mid-week Yom Tov, and excluding it here skewed the extremes (the
    # 5787 Tishrei sheet prints Mi'sheyakir 4:54am with Succos on the Sunday;
    # the Monday-onward extreme is 4:52am).
    tod = lambda dt: dt.time()
    # A block starting on Friday (or Shabbos) has no Sun.-Thurs. days left,
    # so those ranged lines have nothing to quote and are simply not printed.
    zman_sun_fri = week_days
    zman_sun_thu = [d for d in week_days if d.weekday() != 4]
    spec_sf = format_day_spec(zman_sun_fri)
    if zman_sun_fri:
        entries.append(_zman_line(
            "Mi'sheyakir (earliest tallis & tefillin)",
            _fmt(max((engine.misheyakir(d, "ceil") for d in zman_sun_fri), key=tod)),
            None, day_spec=spec_sf, qualifier="approx", rule_id="z_misheyakir"))
        entries.append(_zman_line(
            "Netz Hachamah (sunrise)",
            _fmt(max((engine.netz(d, "nearest") for d in zman_sun_fri), key=tod)),
            None, day_spec=spec_sf, rule_id="z_netz"))
        entries.append(_zman_line(
            "Morning Shema",
            _fmt(min((engine.sof_zman_shema(d, "floor") for d in zman_sun_fri), key=tod)),
            None, day_spec=spec_sf, qualifier="finish by", rule_id="z_shema_wk"))
    spec_st = format_day_spec(zman_sun_thu)
    if zman_sun_thu:
        entries.append(_zman_line(
            "Shkia", _fmt(min((engine.shkia(d, "nearest") for d in zman_sun_thu), key=tod)),
            None, day_spec=spec_st, rule_id="z_shkia_wk"))
        entries.append(_zman_line(
            "Tzeis", _fmt(max((engine.tzeis(d, "ceil") for d in zman_sun_thu), key=tod)),
            None, day_spec=spec_st, rule_id="z_tzeis_wk"))

    # --- davening lines from the rules engine ---
    lines = davening_lines(ctx, profiles, overrides=None)  # overrides applied at end
    early_active = any(l["section"] == EREV_SHABBOS_EARLY for l in lines)

    # Public holidays: Mon-Fri holidays use the Sunday Shacharis schedule.
    # Sunday itself drops out when it is Yom Tov (e.g. 2nd day Succos): that
    # day davens off its own day block, so keeping it here would print a
    # weekday Shacharis contradicting the Yom Tov one on the same sheet.
    hols = luach.nsw_public_holidays(sunday.year) | luach.nsw_public_holidays(shabbos.year)
    sunday_like = ([] if (_is_yom_tov(sunday) or sunday < first) else [sunday]) \
        + [d for d in week_days if d != sunday and d in hols and not _is_yom_tov(d)]
    plain_weekdays = [d for d in week_days
                      if d != sunday and d not in sunday_like and not _is_yom_tov(d)]
    for l in lines:
        if l["rule_id"].startswith("shacharis_sun"):
            l["day_spec"] = format_day_spec(sunday_like)
        elif l["rule_id"].startswith("shacharis_wk"):
            l["day_spec"] = format_day_spec(plain_weekdays)
        elif l["section"] == WEEKDAY and l["day_spec"] == "Sun.–Thurs.":
            l["day_spec"] = format_day_spec(sun_thu)
    # A ranged weekday line whose every day was excluded above (yom tov ate
    # the whole range) has no days left to print: format_day_spec returned
    # None, and keeping the line would print a bare time with no day
    # qualifier, read as applying to the whole week.
    lines = [l for l in lines
             if not (l["section"] == WEEKDAY and l["day_spec"] is None)]

    # The late Shacharis: per day, so it cannot be a profile (see
    # rules.LATE_SHACHARIS). It sits straight after the regular pair so the
    # renderer prints one Shacharis line, and takes the pair's own id space
    # ("shacharis_wk_3") so a time edit or a removal keys on it like the rest.
    scoped = scope_overrides(overrides, f"week:{sunday.isoformat()}")
    school = [d for d in school_holiday_days(scoped.get(SCHOOL_HOLIDAYS_KEY), sunday)
              if d >= first]
    late = _late_shacharis_days(plain_weekdays, school)
    if late and not any(l["rule_id"] == "shacharis_wk_3" for l in lines):
        after = max((i for i, l in enumerate(lines)
                     if l["section"] == WEEKDAY and l["label"] == "Shacharis"),
                    default=-1)
        lines.insert(after + 1, {
            "rule_id": "shacharis_wk_3", "section": WEEKDAY, "label": "Shacharis",
            "kind": "minyan", "day_spec": format_day_spec(late), "date": None,
            "time": LATE_SHACHARIS, "qualifier": None, "source": "rule"})

    # Pirkei Avos / Seder Nigunim decoration on the Shabbos Mincha line.
    pa = luach.pirkei_avos(shabbos)
    for l in lines:
        if l["rule_id"] == "shab_mincha":
            if pa:
                chapters = " & ".join(str(c) for c in pa)
                l["label"] = f"Mincha, Pirkei Avos {chapters}, Seder Nigunim"
            else:
                l["label"] = "Mincha followed by Seder Nigunim"

    # Friday night that brings in Yom Tov together with Shabbos: Kabbolas
    # Shabbos is cut to Mizmor l'Dovid, so it starts at tzeis rather than the
    # usual tzeis-10 that leaves room for the full Kabbolas Shabbos — the
    # Maariv after it still lands at tzeis either way. This Friday gets no
    # erev-yom-tov day block of its own (see generate()), so these lines are
    # the sheet's only word on the subject and must carry the Yom Tov timing.
    yt_on_shabbos = _yom_tov_name(shabbos)
    # Erev Rosh Hashana additionally pulls Mincha back to the early weekday
    # slot (extra prep time before Yom Tov) and names it as the year's last.
    friday_is_erev_rh = (ctx.friday is not None
                        and "Erev Rosh Hashana" in luach.day_labels(ctx.friday))
    if ctx.friday is not None and yt_on_shabbos:
        wk_mincha = next((l for l in lines if l["rule_id"] == "weekday_mincha"), None)
        for l in lines:
            if l["rule_id"] == "es_mincha" and friday_is_erev_rh and wk_mincha:
                l["label"] = "Mincha (the last one for the year) followed by Tehillim"
                l["time"] = wk_mincha["time"]
            elif l["rule_id"] == "es_kabbolas_shabbos":
                l["label"] = "Kabbolas Shabbos (Mizmor l'Dovid…) & Maariv"
                # The minute AFTER the printed tzeis, not tzeis itself: the
                # abbreviated Kabbolas Shabbos begins only once night has
                # unambiguously arrived (shul's sheets print 6:10pm against a
                # 6:09pm tzeis — 5787 Tishrei sheet and the submitted schedule).
                l["time"] = _fmt(engine.tzeis(friday, "ceil") + timedelta(minutes=1))

    entries.extend(l for l in lines if l["section"] == WEEKDAY)
    if early_active:
        entries.extend(l for l in lines if l["section"] == EREV_SHABBOS_EARLY)

    # --- Erev Shabbos key times + candle lighting (pure zmanim) ---
    if ctx.friday is not None:
        entries.append(_zman_line("Plag Hamincha", _fmt(engine.plag_hamincha(friday, "ceil")),
                                  KEY_TIMES, date_iso=friday.isoformat(), rule_id="z_plag_fri"))
        entries.append(_zman_line("Shkia", _fmt(engine.shkia(friday, "nearest")),
                                  KEY_TIMES, date_iso=friday.isoformat(), rule_id="z_shkia_fri"))
        entries.append(_zman_line("Tzeis hachochavim", _fmt(engine.tzeis(friday, "ceil")),
                                  KEY_TIMES, date_iso=friday.isoformat(), rule_id="z_tzeis_fri"))
        if friday_is_erev_rh:
            # Rosh Hashana's candles are lit for "Yom Hazikaron" by name.
            candle_label = "Candle lighting (Shabbos Kodesh & Yom Hazikaron)"
        elif yt_on_shabbos:
            candle_label = f"Candle lighting (Shabbos Kodesh & {yt_on_shabbos})"
        else:
            candle_label = "Candle lighting"
        entries.append(_zman_line(candle_label, _fmt(engine.candle_lighting(friday)),
                                  SECTION_TITLES[EREV_SHABBOS], date_iso=friday.isoformat(),
                                  rule_id="z_candles_fri"))
    entries.extend(l for l in lines if l["section"] == EREV_SHABBOS)
    # Hoshana Rabbah on a Friday has no day block of its own (its evening is
    # this section), so its customs are added here instead.
    if ctx.friday is not None and "Hoshana Rabbah" in luach.day_labels(ctx.friday):
        hr = hoshana_rabbah_lines(ctx.friday, engine, EREV_SHABBOS)
        es_names = (EREV_SHABBOS, SECTION_TITLES[EREV_SHABBOS])
        entries.insert(next((i for i, e in enumerate(entries)
                             if e["section"] in es_names), len(entries)), hr[0])
        entries.append(hr[1])

    # --- Shabbos day ---
    # When Shabbos itself is Yom Tov (e.g. Rosh Hashana day 1), the regular
    # Chassidus/Shacharis/Mincha/Motzaei-Maariv lines are wrong for the day
    # and would just duplicate the actual Yom Tov day-block below with
    # conflicting content — that block is the single source of truth for the
    # day, so this section (and its own Morning Shema line, which the day
    # block carries instead) is skipped entirely.
    if not _is_yom_tov(shabbos):
        entries.append(_zman_line("Morning Shema", _fmt(engine.sof_zman_shema(shabbos, "floor")),
                                  SECTION_TITLES[SHABBOS_DAY], date_iso=shabbos.isoformat(),
                                  qualifier="finish by", rule_id="z_shema_shab"))
        # Yom Tov beginning on Motzaei Shabbos (Erev Pesach / Erev Shavuos on
        # Shabbos): that night's Maariv is the Yom Tov Maariv, and Shabbos's
        # own erev-Yom-Tov day block carries it ("Motzaei Shabbos, Maariv
        # (Yom Tov)") — printing the ordinary line as well says it twice.
        motzaei_is_yt = _is_yom_tov(shabbos + timedelta(days=1))
        entries.extend(l for l in lines if l["section"] == SHABBOS_DAY
                       and not (motzaei_is_yt and l["rule_id"] == "motzaei_maariv"))

    # --- fasts in the week ---
    entries.extend(_fast_entries(first, shabbos, engine))

    # --- special-day rules (mined catalog, phase 1): fast-day Mincha splits,
    # 9 Av schedule, Elul customs, Rosh Chodesh span, seasonal notes. Mutates
    # davening entries in place and returns extra notes.
    sd_notes = special_days.apply_special_days(entries, sunday, shabbos, engine,
                                              first_day=first)

    # Map rule-section keys to printed headings; regular ES section is renamed
    # when the early minyan runs, or when Friday night brings in a Yom Tov
    # along with Shabbos (e.g. "Erev Shabbos & Rosh Hashana candle lighting &
    # davening") — that takes precedence, since the two are the same davening.
    if yt_on_shabbos:
        es_title = f"Erev Shabbos & {yt_on_shabbos} candle lighting & davening"
    elif early_active:
        es_title = "Erev Shabbos regular times: candle lighting and davening"
    else:
        es_title = SECTION_TITLES[EREV_SHABBOS]
    for l in entries:
        if l["section"] in SECTION_TITLES:
            l["section"] = SECTION_TITLES[l["section"]]
        if l["section"] == SECTION_TITLES[EREV_SHABBOS]:
            l["section"] = es_title

    entries = _keep_erev_days(entries, scoped, week_days)
    entries = apply_overrides(entries, scoped)

    parsha = luach.week_parsha(shabbos)
    block = {
        "type": "week",
        "title": f"The week of Parshas {parsha}:",
        "parsha": parsha,
        "shabbos_labels": luach.shabbos_labels(shabbos),
        # Yom Tov falling on the week's Shabbos. The Shabbos is named by it
        # rather than by the parsha (the sedra is not read on a Yom Tov
        # Shabbos, and the week title already carries the deferred one).
        "shabbos_yom_tov": [l for l in luach.day_labels(shabbos) if l in _YOM_TOV],
        "hebrew_dates": luach.hebrew_date_range(first, shabbos),
        # civil_start stays the week's Sunday even when the block starts
        # later: it is the block's identity (the "week:<ISO>" override key)
        # and the anchor renderers add a day_spec's Sun-first index to.
        # first_day is what the sheet actually prints from.
        "civil_start": sunday.isoformat(),
        "first_day": first.isoformat(),
        "civil_end": shabbos.isoformat(),
        "friday": friday.isoformat(),
        "shabbos": shabbos.isoformat(),
        "active_profiles": [p.id for p in active_profiles(ctx, profiles)],
        # The days marked as school holidays for this week (printed
        # abbreviations), so an editor can show the setting it sent back.
        "school_holidays": [_WD_ABBR[d.weekday()] for d in school],
        # 1..8 for each evening of this block on which Chanukah candles are
        # lit, keyed by ISO date; {} outside Chanukah.
        "chanukah_nights": {d.isoformat(): n for d, n in
                            chanukah.nights_in(first, shabbos).items()},
        "entries": entries,
        "molad": molad_text(shabbos),
        "notes": week_notes(first, shabbos, engine, notes) + sd_notes,
    }
    return block


def hoshana_rabbah_lines(d: date, engine: ZmanimEngine, section: str | None = None) -> list[dict]:
    """The two Hoshana Rabbah customs the sheets print: Tehillim with apple &
    honey from chatzos halayla the night before, and the Kiddush in the sukkah
    with Hakafos after Maariv.

    Shared, because Hoshana Rabbah gets a day block of its own in most years
    but on a Friday is folded into the week's Erev Shabbos section instead
    (that Friday's day block is suppressed — see generate()), and the lines
    have to reach the sheet either way.
    """
    eve = d - timedelta(days=1)
    chatzos = engine.chatzos(eve, "nearest")
    return [
        _zman_line("Tehillim, apple & honey (from chatzos halayla)",
                   _fmt(chatzos), section, kind="minyan",
                   day_spec=_WD_ABBR[chatzos.weekday()],
                   date_iso=eve.isoformat(), rule_id="hr_tehillim", source="rule"),
        _zman_line("Kiddush in the sukkah, followed by Hakafos, after Maariv.",
                   "", section, kind="freetext", date_iso=d.isoformat(),
                   rule_id="hr_kiddush", source="rule"),
    ]


def assemble_day(d: date, *, engine: ZmanimEngine | None = None,
                 overrides: dict[str, dict] | None = None) -> dict:
    """Day block for a yom tov / erev yom tov day. Key zmanim lines are
    rule-derived; YT minyan times are the most override-edited lines in the
    corpus (see PHASE3-FINDINGS), so they are emitted as editable defaults."""
    engine = engine or ZmanimEngine()
    labels = luach.day_labels(d)
    h = to_hebrew(d)
    is_yt = _is_yom_tov(d)
    next_yt = _is_yom_tov(d + timedelta(days=1))
    next_shabbos = (d + timedelta(days=1)).weekday() == 5
    entries: list[dict] = []

    def add(label, dt, section=None, *, kind="zman", qualifier=None, rule_id=None):
        entries.append(_zman_line(label, _fmt(dt), section, kind=kind,
                                  qualifier=qualifier, date_iso=d.isoformat(),
                                  rule_id=rule_id,
                                  source="rule" if kind == "minyan" else "zmanim"))

    def free(text, rule_id):
        entries.append(_zman_line(text, "", None, kind="freetext",
                                  date_iso=d.isoformat(), rule_id=rule_id,
                                  source="rule"))

    # Tishrei-specific content per the shul's Tishrei sheets (5785/5786
    # fixtures + the shul-checked 5787 sheet); everything stays an editable
    # default line like the rest of the day block.
    prev_yt = _is_yom_tov(d - timedelta(days=1))
    rh = any(l.startswith("Rosh Hashana") for l in labels)
    yk = "Yom Kippur" in labels
    succos1 = "Succos day 1" in labels
    shemini = "Shemini Atzeres" in labels
    simchas_torah = "Simchas Torah" in labels
    from .special_days import _ampm, _ceil5, _floor5, _round5

    def mincha_gedola():
        """Chatzos + half a sha'ah zmanis (netz->shkia), nearest minute — the
        sheets print it beside RH Mincha/Tashlich and on Succos day 1."""
        netz, shkia = engine.netz(d, "nearest"), engine.shkia(d, "nearest")
        return netz + (shkia - netz) * 13 / 24

    if is_yt:
        # Morning Shema: printed once per two-day Yom Tov, at the earlier
        # (2nd day's) time — "Morning Shema (for both days) finish by ...".
        if not prev_yt:
            shema = engine.sof_zman_shema(d, "floor")
            shema_label = "Morning Shema"
            if next_yt:
                shema2 = engine.sof_zman_shema(d + timedelta(days=1), "floor")
                shema = min(shema, shema2, key=lambda x: x.time())
                shema_label = "Morning Shema (for both days)"
            add(shema_label, shema, qualifier="finish by", rule_id="yt_shema")
        if rh:
            add("Shacharis (Hodu…)", datetime(d.year, d.month, d.day, 9, 0),
                kind="minyan", rule_id="yt_shacharis")
            if d.weekday() != 5:  # no shofar on Shabbos
                add("Tekias Shofar", datetime(d.year, d.month, d.day, 11, 10),
                    kind="minyan", qualifier="approx", rule_id="yt_shofar")
            # Mincha follows Musaf on both days; Tashlich joins it on day 1
            # (deferred to day 2 when day 1 is Shabbos).
            day1 = d if h.day == 1 else d - timedelta(days=1)
            tashlich = (day1 if day1.weekday() != 5 else day1 + timedelta(days=1)) == d
            free(f"Mincha{', then Tashlich' if tashlich else ''}: after Musaf "
                 f"(Mincha Gedolah {_ampm(mincha_gedola())})", "yt_mincha")
        elif yk:
            add("Shacharis (Hodu…)", datetime(d.year, d.month, d.day, 9, 30),
                kind="minyan", rule_id="yt_shacharis")
            add("Yizkor", datetime(d.year, d.month, d.day, 12, 15), kind="minyan",
                qualifier="approx", rule_id="yt_yizkor")
            add("Mincha followed by a drosha",
                _floor5(engine.shkia(d, "nearest") - timedelta(minutes=130)),
                kind="minyan", rule_id="yt_mincha")
            add("Neilah", _round5(engine.shkia(d, "nearest") - timedelta(minutes=40)),
                kind="minyan", rule_id="yt_neilah")
        else:
            shacharis_label = "Shacharis"
            if succos1:
                shacharis_label = "Shacharis (Kiddush in sukkah after Musaf)"
            elif shemini:
                shacharis_label = ("Shacharis (in Musaf, change to "
                                   "Mashiv haRuach uMorid haGeshem)")
            elif simchas_torah:
                shacharis_label = "Shacharis, including Birchas Kohanim"
            add(shacharis_label, datetime(d.year, d.month, d.day, 10, 0),
                kind="minyan", rule_id="yt_shacharis")
            if shemini:
                add("Yizkor", datetime(d.year, d.month, d.day, 11, 45),
                    kind="minyan", qualifier="approx", rule_id="yt_yizkor")
            if simchas_torah:
                add("Kiddush, then Hakafos, Krias haTorah, Musaf",
                    datetime(d.year, d.month, d.day, 11, 0), kind="minyan",
                    qualifier="approx", rule_id="yt_hakafos_day")
            if succos1:
                add("Mincha Gedolah (earliest time for Mincha)", mincha_gedola(),
                    rule_id="z_mincha_gedola")
            mincha_label = "Mincha"
            if shemini:
                mincha_label = "Mincha followed by Tahalucha"
            elif simchas_torah:
                mincha_label = "Mincha followed by farbrengen & nigunim of the Rebbeim"
            add(mincha_label, engine.shkia(d, "nearest") - timedelta(minutes=10),
                kind="minyan", rule_id="yt_mincha")
            if shemini:
                # After Mincha: the day's lines print in time order.
                add("Children's program including Hakofos (until 7:00pm)",
                    datetime(d.year, d.month, d.day, 18, 0), kind="minyan",
                    rule_id="yt_childrens_program")
        if rh and not next_yt:
            add("Nigunim of the Rebbeim",
                engine.shkia(d, "nearest") - timedelta(minutes=10),
                kind="minyan", rule_id="yt_nigunim")
        if next_yt and next_shabbos:
            # Friday Yom Tov running into a Shabbos that is also Yom Tov
            # (Shevi'i -> Acharon shel Pesach, Shavuos day 1 -> day 2). This
            # is a Friday night like any other as far as candles go: they are
            # lit at the ordinary Shabbos time, BEFORE shkia — the "not
            # before tzeis" of a weekday second night would have them lit on
            # Shabbos. Sheets: Fri 22 May 2026 "Candle lighting (Shabbos &
            # Yom Tov) 4:40pm", "Maariv (Shabbos & Yom Tov) 5:30pm"; Fri 22
            # Apr 2022 5:06pm and 5:50pm. Maariv is that Friday's tzeis
            # rounded up to the next 5 minutes in both.
            add("Candle lighting (Shabbos & Yom Tov)", engine.candle_lighting(d),
                rule_id="yt_candles_shabbos")
            add("Maariv (Shabbos & Yom Tov)", _ceil5(engine.tzeis(d, "ceil")),
                kind="minyan", rule_id="yt_maariv_shabbos")
        elif next_yt:
            add("Candle lighting for Simchas Torah" if shemini else "Candle lighting",
                engine.tzeis_shabbos(d, "nearest"),
                qualifier="not before", rule_id="yt_candles_2nd")
            maariv_label = "Maariv"
            if rh:
                maariv_label = "Tehillim before Maariv, then Maariv"
            elif shemini:
                maariv_label = "Maariv followed by Hakofos"
            add(maariv_label, engine.tzeis_shabbos(d, "nearest"), kind="minyan",
                rule_id="yt_maariv_2nd")
            if shemini:
                free("Kiddush & farbrengen after Hakofos.", "yt_kiddush_farbrengen")
        elif next_shabbos:
            add("Candle lighting", engine.candle_lighting(d),
                rule_id="yt_candles_shabbos")
            add("Kabbolas Shabbos & Maariv", engine.tzeis(d, "ceil") - timedelta(minutes=10),
                kind="minyan", rule_id="yt_ks")
        else:
            ends_label = ("Maariv and end of Fast, then refreshments & Kiddush Levana"
                          if yk else "Yom Tov ends; Maariv")
            add(ends_label, engine.tzeis_shabbos(d, "nearest"),
                kind="minyan", rule_id="yt_ends")
    else:
        # erev yom tov (or an interleaved chol day on a yom tov sheet)
        yk_next = "Yom Kippur" in luach.day_labels(d + timedelta(days=1))
        if next_yt and yk_next:
            # Erev Yom Kippur has its own sequence (fast + Kol Nidrei), per
            # the Tishrei sheets; the generic erev-YT Mincha/Maariv are wrong.
            add("Early Mincha followed by lekach",
                datetime(d.year, d.month, d.day, 15, 15), kind="minyan",
                rule_id="erev_yk_mincha")
            add("Candle lighting (Shabbos & Yom HaKippurim); Fast begins"
                if next_shabbos else "Candle lighting (Yom HaKippurim); Fast begins",
                engine.candle_lighting(d), rule_id="erev_yt_candles")
            add("Shkia – Fast begins for men (tallis already on, with a brocha)",
                engine.shkia(d, "nearest"), rule_id="erev_yt_shkia")
            free("Stand and individually say Ashamnu & Al Chet before Kol Nidrei.",
                 "erev_yk_alchet")
            add("Kol Nidrei, followed by a drosha",
                _round5(engine.shkia(d, "nearest") + timedelta(minutes=10)),
                kind="minyan", rule_id="erev_yk_kol_nidrei")
            free("Maariv after the drosha.", "erev_yk_maariv")
        elif next_yt and d.weekday() == 5:
            # Erev Yom Tov on Shabbos (Erev Pesach 5785, Erev Shavuos 5782):
            # Yom Tov comes in on Motzaei Shabbos. Nothing is lit, and no
            # Yom Tov Maariv davened, until Shabbos is out — a before-shkia
            # candle time here would be lighting on Shabbos. Mincha is the
            # Shabbos Mincha, which the week block already carries. Sheet
            # (12 Apr 2025): "Motzaei Shabbos, Maariv (Yom Tov) 6:13pm",
            # "Candle lighting (Yom Tov) not before 6:13pm".
            out_shabbos = engine.tzeis_shabbos(d, "nearest")
            add("Motzaei Shabbos, Maariv (Yom Tov)", out_shabbos, kind="minyan",
                rule_id="erev_yt_maariv")
            add("Candle lighting (Yom Tov)", out_shabbos, qualifier="not before",
                rule_id="erev_yt_candles")
        elif next_yt:
            hr = "Hoshana Rabbah" in labels
            if hr:
                entries.append(hoshana_rabbah_lines(d, engine)[0])   # Tehillim
            add("Candle lighting", engine.candle_lighting(d), rule_id="erev_yt_candles")
            add("Mincha", engine.candle_lighting(d) + timedelta(minutes=8),
                kind="minyan", rule_id="erev_yt_mincha")
            add("Shkia", engine.shkia(d, "nearest"), rule_id="erev_yt_shkia")
            add("Maariv (Yom Tov)", engine.tzeis(d, "ceil"), kind="minyan",
                rule_id="erev_yt_maariv")
            if hr:
                entries.append(hoshana_rabbah_lines(d, engine)[1])   # Kiddush

    return apply_day_block(d, h, labels, entries, overrides)


def apply_day_block(d, h, labels, entries, overrides):
    # The generic "Erev Yom Tov" tag adds nothing to a heading that already
    # names the day ("Erev Yom Kippur, Erev Yom Tov" -> "Erev Yom Kippur");
    # it stays in `labels` for anything that filters on it.
    named = [l for l in labels if l != "Erev Yom Tov"] or labels
    return {
        "type": "day",
        "title": ", ".join(named) or None,
        "weekday": _WD_ABBR[d.weekday()],
        "hebrew_date": f"{h.day} {h.month_name}",
        "date": d.isoformat(),
        "labels": labels,
        "omer_day": luach.omer_day(d),
        "entries": apply_overrides(
            entries, scope_overrides(overrides, f"day:{d.isoformat()}")),
        "notes": [],
    }


def _has_own_erev_block(d: date) -> bool:
    """A chol day that generate() gives a block of its own: any erev Yom Tov,
    less the Friday that the week's Erev Shabbos section already covers."""
    if _is_yom_tov(d) or not _is_yom_tov(d + timedelta(days=1)):
        return False
    return d.weekday() != 4 or _is_erev_yom_kippur(d)


def _keep_erev_days(entries: list[dict], scoped: dict[str, dict],
                    week_days: list[date]) -> list[dict]:
    """Shield a named erev day from an edit to the week's day RANGES.

    An override carrying `day_spec` says which days of the printed weekday
    range a time applies to. Erev Yom Kippur / Erev Pesach is not in that
    printed range — its lines are moved into its own block afterwards, by
    _rehome_weekday_lines — so the editor never lists it, and taking the edit
    literally would silently lose that day's Shacharis. The line is split: the
    erev day keeps its calculated copy, the edit applies to the rest."""
    erev = [d for d in week_days if _has_own_erev_block(d)]
    if not erev:
        return entries
    out: list[dict] = []
    for e in entries:
        ov = scoped.get(e.get("rule_id", "")) or {}
        if "day_spec" in ov and not ov.get("suppress"):
            mine = [d for d in erev if day_spec_includes(e.get("day_spec"), d)]
            if mine:
                out.append(dict(e, day_spec=format_day_spec(mine), _erev=True))
        out.append(e)
    return out


def _rehome_weekday_lines(week_block: dict, day_blocks: list[dict],
                          overrides: dict[str, dict] | None = None) -> None:
    """Move a named day's weekday lines into that day's own block.

    A chol day that carries its own block — Erev Yom Kippur, Erev Pesach — is
    still an ordinary weekday as far as the ranged weekday lines are concerned,
    so the sheet printed "Mincha Sun., Tues.-Thurs. 5:40pm" over a Sunday whose
    own block davens Mincha at 3:15, and listed that day's Shacharis in a range
    headed by a day the reader has already been told is Erev Yom Kippur. The
    shul's own sheet does neither: the weekday block runs Tues.-Thurs., and the
    day's Shacharis sits under its own heading.

    So for each such day, every weekday line covering it either:

      - is already answered by the day's block (it has a Mincha of its own) and
        simply loses that day from its range; or
      - is not, and moves into the day's block, keeping its time.

    Per tefilla, not per day, for the reason `_overridden_by_day_block`
    explains: Erev Yom Kippur has no Shacharis of its own, and dropping the day
    wholesale leaves the sheet with none.

    Yom Tov days need none of this — they are already out of every weekday
    range — and the weekly ZMANIM lines are deliberately left alone: those are
    astronomical, they legitimately span a Yom Tov, and the sheets print them
    across the whole week (see the ranged-zmanim comment in assemble_week).
    """
    # Assembled entries carry the section TITLE, not the WEEKDAY constant the
    # rules engine works in — the same distinction day_minyanim makes.
    weekday_title = SECTION_TITLES[WEEKDAY]

    for day_block in day_blocks:
        d = date.fromisoformat(day_block["date"])
        if _is_yom_tov(d):
            continue

        abbr = _WD_ABBR[d.weekday()]
        moved: list[dict] = []
        keep: list[dict] = []
        for line in week_block["entries"]:
            if line.get("section") != weekday_title \
                    or not day_spec_includes(line.get("day_spec"), d):
                keep.append(line)
                continue

            if not _overridden_by_day_block(line, day_block["entries"]):
                # The day block's own overrides were applied before this line
                # arrived in it, so an edit made there is applied here.
                own = {k.split("|", 1)[1]: v for k, v in (overrides or {}).items()
                       if k.startswith(f"day:{d.isoformat()}|")
                       and not k.split("|", 1)[1].startswith("add:")}
                moved += apply_overrides(
                    [dict(line, day_spec=None, date=d.isoformat())], own)

            # Either way the day leaves the range: it is spoken for by its own
            # block now, whether by the line just moved there or by one that
            # was already there.
            remaining = [n for n in expand_day_spec(line.get("day_spec")) if n != abbr]
            spec = collapse_day_names(remaining)
            if spec is None:
                continue  # nothing left to print; the line was only ever this day
            keep.append(dict(line, day_spec=spec))

        if not moved:
            week_block["entries"] = keep
            continue

        week_block["entries"] = keep
        # Stable sort by time, with a timeless line ("Maariv after the
        # drosha.") holding the place its neighbour gives it rather than
        # sinking to the top.
        entries = day_block["entries"] + moved
        last = ""
        keys: dict[int, str] = {}
        for e in entries:
            last = e.get("time") or last
            keys[id(e)] = last
        day_block["entries"] = sorted(entries, key=lambda e: keys[id(e)])


def generate(start: date, end: date, *, engine: ZmanimEngine | None = None,
             profiles=DEFAULT_PROFILES, notes=DEFAULT_NOTES,
             overrides: dict[str, dict] | None = None,
             clip_start: bool = True) -> dict:
    """Generate sheet content for [start, end] as plain data: one week block
    per Sunday..Shabbos week intersecting the range, plus day blocks for yom
    tov and erev yom tov days in range. `overrides` maps rule_id -> edit and
    always wins over rules (see rules.Timesheet).

    `start` need not be a Sunday: a sheet may begin on any weekday, and the
    first week block is then clipped to it — it prints nothing for the days
    before, and its ranged lines quote the extreme over the days it does
    print.

    `clip_start=False` keeps that first week whole. A single-day caller
    (day_minyanim) needs it: clipping would make Monday quote the Mon-Thurs
    extreme while the sheet on the wall prints the Sun-Thurs one, and the
    screen beside it must not disagree."""
    engine = engine or ZmanimEngine()
    blocks: list[dict] = []
    # first Sunday on/before start
    sunday = start - timedelta(days=(start.weekday() + 1) % 7)
    while sunday <= end:
        week_block = assemble_week(sunday, engine=engine, profiles=profiles,
                                   notes=notes, overrides=overrides,
                                   first_day=max(start, sunday) if clip_start else None)
        blocks.append(week_block)
        week_day_blocks: list[dict] = []
        for i in range(7):
            d = sunday + timedelta(days=i)
            if not start <= d <= end:
                continue
            # A Friday that brings in Yom Tov together with Shabbos would
            # normally also get its own generic "erev yom tov" day-block, but
            # the week block's own Erev Shabbos section already carries the
            # combined candle-lighting/Mincha/Kabbolas Shabbos treatment for
            # that evening (see assemble_week's `yt_on_shabbos` handling) — a
            # separate day-block would just repeat it with different,
            # uncoordinated times (a plain "Maariv (Yom Tov)" at tzeis beside
            # the week block's Kabbolas Shabbos, and candle lighting twice).
            # Erev Yom Kippur is the exception: nothing about it is an
            # ordinary Erev Shabbos (the 5785 sheet: Early Mincha followed by
            # lekach, "Candle lighting (Shabbos & Yom HaKippurim); Fast
            # begins", Kol Nidrei), so it keeps its day block and the week
            # block drops its Erev Shabbos section instead — see
            # build_week_context.
            if (not _is_yom_tov(d) and d.weekday() == 4
                    and _is_yom_tov(d + timedelta(days=1))
                    and not _is_erev_yom_kippur(d)):
                continue
            if _is_yom_tov(d) or (_is_yom_tov(d + timedelta(days=1)) and not _is_yom_tov(d)):
                day_block = assemble_day(d, engine=engine, overrides=overrides)
                blocks.append(day_block)
                week_day_blocks.append(day_block)
        _rehome_weekday_lines(week_block, week_day_blocks, overrides)
        sunday += timedelta(days=7)
    return {"format": "weekly", "start": start.isoformat(), "end": end.isoformat(),
            "blocks": blocks}
