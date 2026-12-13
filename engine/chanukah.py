"""Chanukah on the weekly sheet.

Chanukah is not a Yom Tov — no day blocks, no melacha — but it rearranges more
of an ordinary week than most Yomim Tovim do, because every evening of it has a
lighting that the davening has to fit around. In Sydney it always falls in high
summer (25 Kislev lands between 28 November and 28 December), with shkia near
8pm, and that is what drives the shape of all of it:

  * Sun.–Thurs. nights: the shul lights between Mincha and Maariv, and the
    shul's menorah may not be lit before plag. So Mincha moves from just before
    shkia to just before PLAG ("Mincha and Chanukah candles in shule"), people
    go home to light at shkia, and Maariv waits for them at 9:00pm.
  * Friday: Chanukah candles are lit before Shabbos candles, and Mincha is
    davened before either. So there is ONE Mincha, before plag, for both
    minyanim; the early minyan lights at plag and comes back for a later
    Kabbolas Shabbos; the regular minyan lights both before the usual time.
  * Motzaei Shabbos: light at home after Havdalah.

Everything follows the LIGHTING, not the day (`luach.chanukah_night`): the
evening before the first day is the first night, and the eighth day has no
lighting after it, so its evening is an ordinary one.

Evidence: the shul's own Chanukah sheets for 5782, 5783 and 5786
(phase0/pdfs-archive) and the two 5787 sheets this was built against; the
regression is engine/validate_chanukah.py. Every line emitted here carries an
``sd_chanukah_*`` rule_id, so each is removable per sheet through the ordinary
overrides, and a time edited in the dashboard still wins.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

from . import luach
from .rules import EREV_SHABBOS_EARLY, SHABBOS_DAY, WEEKDAY
from .zmanim import ZmanimEngine

# Its own one-line section: the Mincha both Friday minyanim share. Not one of
# the rule-section keys in assemble.SECTION_TITLES, so it reaches the block
# under this printed name unchanged.
ES_MINCHA = "Erev Shabbos Mincha"

# Weeknight Maariv during Chanukah. Fixed, on all four sheets: late enough to
# have lit at home at shkia and sat with the candles, in any year (the latest
# Chanukah shkia in Sydney is 8:10pm).
SHUL_MAARIV = "21:00"

# Friday, early minyan. Kabbolas Shabbos is held back so people can go home,
# light Chanukah and then Shabbos candles, and return; Shabbos lighting is to
# be finished ten minutes after it starts. The sheets print 7:30pm / 7:40pm —
# except where regular candle lighting is itself before 7:40pm (5787
# Vayeishev: candles 7:36pm, printed 7:25pm / 7:35pm), because the EARLY
# minyan cannot be told to light later than the regular one. So: regular
# candle lighting, down to the 5-minute mark, and never after 7:40pm.
EARLY_LIGHTING_CAP = 19 * 60 + 40
EARLY_KS_BEFORE_LIGHTING_DONE = 10

# Mincha this long before plag: finished by plag, so the shul's menorah (and,
# on Friday, the candles at home) are lit straight after it.
MINCHA_BEFORE_PLAG = 10


def nights_in(first: date, shabbos: date) -> dict[date, int]:
    """{civil date: candle number} for each evening in [first, shabbos] on
    which Chanukah candles are lit."""
    out: dict[date, int] = {}
    for i in range((shabbos - first).days + 1):
        d = first + timedelta(days=i)
        n = luach.chanukah_night(d)
        if n:
            out[d] = n
    return out


def _hm(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def _mins(hhmm: str) -> int:
    return int(hhmm[:2]) * 60 + int(hhmm[3:5])


def _ampm(hhmm: str) -> str:
    h, m = int(hhmm[:2]), int(hhmm[3:5])
    return f"{h % 12 or 12}:{m:02d}{'am' if h < 12 else 'pm'}"


def weeknight_mincha(days: list[date], engine: ZmanimEngine) -> datetime:
    """Mincha before the shul's lighting: ten minutes before the EARLIEST plag
    of the nights covered, to the nearest five.

    Fits six of the seven printed weeknight times across four years (6:15,
    6:20, 6:30, 6:30, 6:25, 6:20); the seventh, the last night of 5786, was
    left at the previous week's 6:25 where this gives 6:30. Anchored to the
    nights the line covers rather than to Friday's plag, which fits the same
    six but would time a lone Sunday off a zman five days away."""
    from .special_days import _round5
    plag = min((engine.plag_hamincha(d, "ceil") for d in days), key=lambda t: t.time())
    return _round5(plag - timedelta(minutes=MINCHA_BEFORE_PLAG))


def home_lighting(days: list[date], engine: ZmanimEngine) -> datetime:
    """"Light at home from": shkia, the latest across the nights covered, so
    the one printed time is not before shkia on any of them. Same rounding as
    the sheet's own Shkia rows; matches all six printed times (5782–5787)."""
    return max((engine.shkia(d, "nearest") for d in days), key=lambda t: t.time())


def early_lighting_done(candles_hhmm: str) -> str:
    """When the early minyan's Shabbos candles are to be lit by (see
    EARLY_LIGHTING_CAP)."""
    c = _mins(candles_hhmm)
    return _hm(min(EARLY_LIGHTING_CAP, c - c % 5))


def notice_text(nights: dict[date, int], weeknights: list[date], friday_night: bool,
                engine: ZmanimEngine) -> str:
    """The boxed notice under the week's zmanim.

    Says, in this order: where Chanukah stands (starting, and when; continuing;
    or down to its last lighting), when to light at home on the nights that
    share one time, and that Friday is different. The wording is the sheets':
    "Chanukah starts on Sun. evening. Light at home from 8:04pm, except on
    Friday (see below)." / "Chanukah continues. …" / "Sun. evening is the last
    Chanukah lighting. Light at home from 7:55pm." / "Chanukah starts on Fri.
    evening. See below for details."
    """
    from .special_days import _WD
    first_night = next((d for d, n in nights.items() if n == 1), None)
    last_night = next((d for d, n in nights.items() if n == 8), None)
    # The last lighting is called out only on a weeknight, where it is the
    # reader's cue that the rest of the week's Mincha and Maariv are ordinary
    # again. On a Friday or Motzaei Shabbos nothing on the sheet turns on it.
    last = last_night if last_night in weeknights else None
    last_s = f"{_WD[last.weekday()]} evening is the last Chanukah lighting." if last else ""
    only_last = last is not None and len(weeknights) == 1

    parts: list[str] = []
    if first_night is not None:
        parts.append("Chanukah starts on Motzaei Shabbos." if first_night.weekday() == 5
                     else f"Chanukah starts on {_WD[first_night.weekday()]} evening.")
    elif only_last:
        parts.append(last_s)
    else:
        parts.append("Chanukah continues.")

    if weeknights:
        t = home_lighting(weeknights, engine)
        parts.append(f"Light at home from {_ampm(f'{t.hour:02d}:{t.minute:02d}')}"
                     + (", except on Friday (see below)." if friday_night else "."))
    else:
        parts.append("See below for details.")

    if last and not only_last:
        parts.append(last_s)
    return " ".join(parts)


def _line(label, time_s, **kw):
    from .special_days import _line as sd_line
    return sd_line(label, time_s, **kw)


def _day_index(d: date) -> int:
    return (d.weekday() + 1) % 7          # Sun-first, as day_specs are written


def _split_weekday_line(entries: list, rule_id: str, days: list[date], new: dict,
                        week_days: list[date]) -> None:
    """Take `days` out of the ranged weekday line `rule_id` and put `new` (the
    Chanukah line for those days) beside it, in day order — so a week Chanukah
    ends on prints "Maariv Sun. 9:00pm; Mon.–Thurs. 8:27pm" and one it starts
    in prints the ordinary nights first."""
    from .assemble import _SUN_FIRST_ABBR, expand_day_spec
    from .special_days import _exclude_days, _find
    idx = _find(entries, rule_id)
    if idx is None:
        # No ordinary line to split (a profile set without it): the Chanukah
        # line still has to print, at the foot of the weekday section.
        at = max((i for i, e in enumerate(entries) if e["section"] == WEEKDAY),
                 default=len(entries) - 1)
        entries.insert(at + 1, new)
        return
    _exclude_days(entries, idx, set(days), week_days)
    rest = expand_day_spec(entries[idx]["day_spec"])
    if not rest:
        entries[idx] = new                # Chanukah took every night it covered
    elif min(_SUN_FIRST_ABBR.index(a) for a in rest) < min(_day_index(d) for d in days):
        entries.insert(idx + 1, new)
    else:
        entries.insert(idx, new)


def _weeknights(entries: list, days: list[date], engine: ZmanimEngine,
                week_days: list[date]) -> None:
    from .assemble import _fmt, format_day_spec
    from .special_days import _exclude_days, _find
    spec = format_day_spec(days)
    one = days[0].isoformat() if len(days) == 1 else None
    _split_weekday_line(
        entries, "weekday_mincha", days,
        _line("Mincha and Chanukah candles in shule",
              _fmt(weeknight_mincha(days, engine)), day_spec=spec, date_iso=one,
              rule_id="sd_chanukah_mincha"),
        week_days)
    _split_weekday_line(
        entries, "weekday_maariv", days,
        _line("Maariv", SHUL_MAARIV, day_spec=spec, date_iso=one,
              rule_id="sd_chanukah_maariv"),
        week_days)
    # The summer-holiday extra Maariv is the same 9:00pm: on a Chanukah night
    # it IS the Chanukah Maariv, and both would print "9:00pm" twice.
    idx = _find(entries, "holiday_late_maariv")
    if idx is not None and entries[idx]["time"][:5] == SHUL_MAARIV:
        _exclude_days(entries, idx, set(days), week_days)
        if entries[idx]["day_spec"] is None:
            del entries[idx]


def _erev_shabbos(entries: list, friday: date, engine: ZmanimEngine) -> None:
    from .assemble import _fmt
    from .special_days import _find
    ci = _find(entries, "z_candles_fri")
    if ci is None:
        return                             # this block prints no Friday
    iso = friday.isoformat()
    plag = engine.plag_hamincha(friday, "ceil")
    plag_s = _ampm(_fmt(plag))
    early = any(e["section"] == EREV_SHABBOS_EARLY for e in entries)

    # --- regular minyan: light Chanukah first, then Shabbos candles at the
    # usual time (which keeps its own line: the banner, the Shabbos screen and
    # the WhatsApp text all read candle lighting from it). No second Mincha.
    # The sentence states the time itself, as every sheet does ("...which is
    # at 7:36pm", 5783-5787), so it reads whole without the row beneath it.
    entries.insert(ci, _line(
        f"Chanukah candle lighting at home: not before {plag_s}, but before "
        f"{'regular ' if early else ''}Shabbos candle lighting which is at "
        f"{_ampm(entries[ci]['time'][:5])}.", "",
        section=entries[ci]["section"], kind="freetext", date_iso=iso,
        rule_id="sd_chanukah_es_regular"))
    done = early_lighting_done(entries[ci + 1]["time"])
    i = _find(entries, "es_mincha")
    if i is not None:
        del entries[i]

    # --- early minyan: its Mincha is the shared one, its candle window is the
    # Chanukah sequence, and Kabbolas Shabbos waits for people to come back.
    if early:
        i = _find(entries, "early_es_mincha")
        if i is not None:
            del entries[i]
        at = None
        for rid in ("early_es_candles_from", "early_es_candles_to"):
            i = _find(entries, rid)
            if i is not None:
                del entries[i]
                at = i if at is None else min(at, i)
        if at is None:
            at = next(i for i, e in enumerate(entries)
                      if e["section"] == EREV_SHABBOS_EARLY)
        entries.insert(at, _line(
            f"Chanukah candle lighting at home: not before {plag_s}, followed by "
            f"Shabbos lighting which is to be completed by {_ampm(done)}.", "",
            section=EREV_SHABBOS_EARLY, kind="freetext", date_iso=iso,
            rule_id="sd_chanukah_es_early"))
        i = _find(entries, "early_es_ks")
        if i is not None:
            entries[i]["time"] = _hm(_mins(done) - EARLY_KS_BEFORE_LIGHTING_DONE)

    # --- the one Mincha, for everyone, finished by plag.
    mincha = _line("Mincha (This is the only Mincha)",
                   _fmt(plag - timedelta(minutes=MINCHA_BEFORE_PLAG)),
                   section=ES_MINCHA, date_iso=iso, rule_id="sd_chanukah_es_mincha")
    mincha["bound"] = {"zman": "plag_hamincha", "direction": "not_after",
                       "date": iso, "time": _fmt(engine.plag_hamincha(friday, "floor"))}
    i = _find(entries, "z_tzeis_fri")
    entries.insert(len(entries) if i is None else i + 1, mincha)


def apply(entries: list[dict], first: date, shabbos: date, engine: ZmanimEngine,
          week_days: list[date]) -> None:
    """Rework a week's entries for the Chanukah nights in [first, shabbos].
    Called from special_days.apply_special_days, so davening entries still
    carry their rule-section keys. `week_days` is Sun..Fri, clipped to the
    first day the block prints."""
    nights = nights_in(first, shabbos)
    if not nights:
        return
    friday = shabbos - timedelta(days=1)
    weeknights = [d for d in week_days if d.weekday() != 4 and d in nights]
    friday_night = friday in nights

    if weeknights:
        _weeknights(entries, weeknights, engine, week_days)
    if friday_night:
        _erev_shabbos(entries, friday, engine)
    if shabbos in nights:
        entries.append(_line(
            "Chanukah candles on Motzaei Shabbos – light at home after Havdalah",
            "", section=SHABBOS_DAY, kind="freetext", date_iso=shabbos.isoformat(),
            rule_id="sd_chanukah_motzaei"))

    notice = _line(notice_text(nights, weeknights, friday_night, engine), "",
                   section=None, kind="notice", rule_id="sd_chanukah_notice")
    at = max((i for i, e in enumerate(entries) if e["section"] is None), default=-1)
    entries.insert(at + 1, notice)
