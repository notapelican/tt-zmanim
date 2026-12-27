"""Schedule-rules engine for TTCC sheets (warplan module 3).

The shul's minyan-time policies as editable data. Every davening line is one of:
  - zman-anchored : offset from a halachic time, with explicit rounding and the
                    halachic bound the line must respect (editor warns, never
                    blocks, when a manual edit crosses it);
  - fixed clock   : e.g. "Shacharis Mon-Fri 6:15 & 7:30";
  - manual override: typed on a given Timesheet; always wins over the rule.

Rules are grouped into ScheduleProfiles with activation conditions (date range,
DST state, or a zman condition such as "Friday candle lighting >= 18:45"), so the *set* of
minyanim can differ by season, not just the times.

Rule constants below were recovered from the 27-sheet fixture corpus by
phase0/scripts/fit_rules.py and are regression-tested by engine/validate_rules.py;
the triage of what fits exactly vs. what the shul overrides per sheet is in
phase3/PHASE3-FINDINGS.md.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import date, datetime, time, timedelta
from typing import Any

from . import luach
from .zmanim import ZmanimEngine

# Section keys (renderer maps these to the printed headings; see RENDERER-CONTRACT.md)
WEEKDAY = "weekday_davening"
EREV_SHABBOS = "erev_shabbos_davening"
EREV_SHABBOS_EARLY = "erev_shabbos_early_minyan"
SHABBOS_DAY = "shabbos_day"


def _fmt(dt: datetime) -> str:
    return f"{dt.hour:02d}:{dt.minute:02d}"


def _parse_hm(s: str) -> time:
    h, m = s.split(":")
    return time(int(h), int(m))


def _grid_round(dt: datetime, grid: int, mode: str) -> datetime:
    """Round a minute-precision datetime onto a `grid`-minute grid."""
    if grid <= 1:
        return dt
    total = dt.hour * 60 + dt.minute
    if mode == "floor":
        snapped = total // grid * grid
    elif mode == "ceil":
        snapped = -(-total // grid) * grid
    else:  # nearest
        snapped = int(round(total / grid)) * grid
    return dt.replace(hour=0, minute=0) + timedelta(minutes=snapped)


@dataclass(frozen=True)
class WeekContext:
    """Everything a rule may need about the week being generated.
    `weekdays` are the Sun-Thurs dates a ranged weekday line covers (yom tov
    days already excluded by the caller); `friday`/`shabbos` may be None for a
    partial week.

    `zman_weekdays` is the day set the sheet's own weekday Shkia/Tzeis lines
    are computed over (Sun-Thurs, yom tov days *included*). A ranged minyan
    line anchored to shkia or tzeis must use this set, not `weekdays`, or the
    sheet contradicts itself: it would print "Shkia 7:00pm" from a Sunday the
    minyan anchor skipped and then a Mincha that is not 10 minutes before it.
    Defaults to `weekdays` when the caller does not supply it."""
    sunday: date
    friday: date | None
    shabbos: date | None
    weekdays: tuple[date, ...]
    zman_weekdays: tuple[date, ...] = ()
    mevorchim: bool = False
    # `selichos_shabbos` is the LAST SHABBOS OF ELUL (the name predates the
    # distinction and is kept because stored profile sets carry it as a rule's
    # `when`): Tehillim and the Mevorchim-style Shacharis. Selichos themselves
    # begin that night in most years, but a week earlier when Rosh Hashana is
    # on Monday or Tuesday — `first_selichos_night` is the Shabbos they
    # actually begin after.
    selichos_shabbos: bool = False
    first_selichos_night: bool = False
    engine: ZmanimEngine = field(default_factory=ZmanimEngine, compare=False)

    def zman(self, anchor: str, d: date, rounding: str | None = None) -> datetime:
        fn = getattr(self.engine, anchor)
        return fn(d, rounding=rounding) if rounding else fn(d)


# --- timing specs ---------------------------------------------------------

@dataclass(frozen=True)
class ZmanAnchored:
    """time = round_grid( zman(anchor, day) + offset_min )."""
    anchor: str                    # method name on ZmanimEngine: shkia, tzeis,
                                   # tzeis_shabbos, plag_hamincha, candle_lighting...
    day: str                       # 'friday' | 'shabbos' | 'shabbos_eve' |
                                   # 'earliest' | 'latest' (earliest/latest of
                                   # ctx.zman_weekdays). 'shabbos_eve' reads
                                   # the zman on the day BEFORE Shabbos but the
                                   # line still belongs to Shabbos — and, unlike
                                   # 'friday', it resolves when that Friday is
                                   # Yom Tov or before the sheet's first day.
    offset_min: int = 0
    rounding: str = "floor"        # rounding applied to the anchor zman itself
    grid: int = 1                  # snap final time onto an n-minute grid
    grid_rounding: str = "nearest"

    def resolve(self, ctx: WeekContext) -> tuple[datetime, date] | None:
        if self.day == "friday":
            if ctx.friday is None:
                return None
            days = [ctx.friday]
        elif self.day == "shabbos":
            if ctx.shabbos is None:
                return None
            days = [ctx.shabbos]
        elif self.day == "shabbos_eve":
            if ctx.shabbos is None:
                return None
            eve = ctx.shabbos - timedelta(days=1)
            dt = ctx.zman(self.anchor, eve, self.rounding)
            # Carried onto Shabbos's own date: the line is a Shabbos line, and
            # a bound or a screen reading its date must see Shabbos.
            dt = datetime.combine(ctx.shabbos, dt.time(), tzinfo=dt.tzinfo)
            dt += timedelta(minutes=self.offset_min)
            return _grid_round(dt, self.grid, self.grid_rounding), ctx.shabbos
        else:
            days = list(ctx.zman_weekdays or ctx.weekdays)
            if not days:
                return None
        # earliest/latest by TIME OF DAY across the covered days: a ranged
        # line prints one clock time valid for the whole range (the safe
        # extreme), not the chronologically first/last moment.
        pick = min if self.day == "earliest" else max
        dt, line_date = pick(
            ((ctx.zman(self.anchor, d, self.rounding), d) for d in days),
            key=lambda pair: pair[0].time())
        dt += timedelta(minutes=self.offset_min)
        return _grid_round(dt, self.grid, self.grid_rounding), line_date


@dataclass(frozen=True)
class FixedTime:
    time: str                      # "HH:MM"

    def resolve(self, ctx: WeekContext) -> tuple[datetime, date] | None:
        d = ctx.sunday
        t = _parse_hm(self.time)
        return datetime(d.year, d.month, d.day, t.hour, t.minute), d


@dataclass(frozen=True)
class Bound:
    """Halachic bound carried on a line so a later editor can warn (not block)
    when a manual edit crosses it. `direction` says which side is permitted:
    'not_before' means edited time must be >= the bound zman; 'not_after' <=."""
    anchor: str
    direction: str                 # 'not_before' | 'not_after'
    day: str = "same"              # 'same' = the date the line resolved to

    def resolve(self, ctx: WeekContext, line_date: date) -> dict:
        rounding = "ceil" if self.direction == "not_before" else "floor"
        dt = ctx.zman(self.anchor, line_date, rounding)
        return {"zman": self.anchor, "direction": self.direction,
                "date": line_date.isoformat(), "time": _fmt(dt)}


# --- rules and profiles ---------------------------------------------------

# The lines of the first Selichos night itself (as opposed to the last Shabbos
# of Elul's morning schedule) — see WeekContext.first_selichos_night.
FIRST_SELICHOS_RULE_IDS = frozenset({"selichos_farbrengen", "selichos_goral"})


@dataclass(frozen=True)
class ScheduleRule:
    """One davening line. `when` optionally gates the line on week state
    ('mevorchim' / 'not_mevorchim'). `day_spec` is the printed day qualifier
    for ranged weekday lines ('Sun.' / 'Mon.-Fri.' / 'Sun.-Thurs.'); the
    assembler adjusts it when yom tov truncates the week."""
    id: str
    section: str
    label: str
    timing: ZmanAnchored | FixedTime
    day_spec: str | None = None
    qualifier: str | None = None   # 'not before' | 'not after approx' | ...
    bound: Bound | None = None
    when: str | None = None
    kind: str = "minyan"
    after: str | None = None       # rule_id this line must follow, across
                                   # profiles. Ordering is otherwise profile
                                   # then declaration order, which puts a line
                                   # from a later profile at the end of its
                                   # section; a line that belongs to an
                                   # earlier same-label group (a third weekday
                                   # Shacharis) must sit beside it or the
                                   # renderer cannot merge the printed line.

    def applies(self, ctx: WeekContext) -> bool:
        if self.when == "mevorchim":
            return ctx.mevorchim
        if self.when == "not_mevorchim":
            return not ctx.mevorchim
        if self.when == "selichos_shabbos":
            # A profile set stored before the two were told apart still gates
            # the Selichos-night lines on "selichos_shabbos".
            if self.id in FIRST_SELICHOS_RULE_IDS:
                return ctx.first_selichos_night
            return ctx.selichos_shabbos
        if self.when == "first_selichos_night":
            return ctx.first_selichos_night
        return True

    def resolve(self, ctx: WeekContext) -> dict | None:
        if not self.applies(ctx):
            return None
        resolved = self.timing.resolve(ctx)
        if resolved is None:
            return None
        dt, line_date = resolved
        line = {
            "rule_id": self.id,
            "section": self.section,
            "label": self.label,
            "kind": self.kind,
            "day_spec": self.day_spec,
            "date": line_date.isoformat() if isinstance(self.timing, ZmanAnchored)
                    and self.timing.day in ("friday", "shabbos", "shabbos_eve") else None,
            "time": _fmt(dt),
            "qualifier": self.qualifier,
            "source": "rule",
        }
        if self.bound:
            line["bound"] = self.bound.resolve(ctx, line_date)
        return line


@dataclass(frozen=True)
class Condition:
    """Profile activation condition.
    type: 'always' | 'date_range' | 'since' | 'dst' | 'zman' | 'all_of' | 'any_of'
      date_range: recurring month-day window, inclusive ('12-14'..'01-27'
                  wraps the year end)
      since:      every week from an absolute date onward ('2026-10-05').
                  This is how a permanent change to the shul's schedule is
                  recorded: the old sheets stay reproducible (and the golden
                  fixtures keep scoring against the schedule that was
                  actually printed) while every week from the changeover
                  gets the new minyan.
      dst:        daylight saving in effect on the week's Friday (or Sunday
                  when there is no Friday)
      zman:       compare a Friday zman to a clock time, e.g. candle
                  lighting >= 18:45
      never:      off. A profile kept in the set for the operator to switch
                  on (by giving it another condition) rather than deleted.
      after_shabbos_bereishis:
                  false from Rosh Hashana through the week of Shabbos
                  Bereishis: the seasonal minyanim resume for Shabbos Noach,
                  never earlier, however late candle lighting already is.
      not_fast_friday:
                  false when the week's Friday is a fast (10 Teves): the fast
                  does not end until tzeis, so Shabbos is not brought in early.
      not_shabbos_chol_hamoed:
                  false when the week's Shabbos is Shabbos Chol HaMoed.
    """
    type: str
    start_md: str | None = None
    end_md: str | None = None
    since_date: str | None = None  # ISO date, for type 'since'
    zman: str | None = None
    op: str | None = None
    time: str | None = None
    children: tuple["Condition", ...] = ()

    def active(self, ctx: WeekContext) -> bool:
        if self.type == "always":
            return True
        if self.type == "never":
            return False
        if self.type == "after_shabbos_bereishis":
            return ctx.shabbos is None or not luach.is_tishrei_through_bereishis(ctx.shabbos)
        if self.type == "not_fast_friday":
            return ctx.friday is None or not luach.is_fast_day(ctx.friday)
        if self.type == "not_shabbos_chol_hamoed":
            return ctx.shabbos is None or not any(
                l.startswith("Chol HaMoed") for l in luach.day_labels(ctx.shabbos))
        if self.type == "all_of":
            return all(c.active(ctx) for c in self.children)
        if self.type == "any_of":
            return any(c.active(ctx) for c in self.children)
        probe = ctx.friday or ctx.sunday
        if self.type == "date_range":
            md = f"{probe.month:02d}-{probe.day:02d}"
            if self.start_md <= self.end_md:
                return self.start_md <= md <= self.end_md
            return md >= self.start_md or md <= self.end_md
        if self.type == "since":
            # The week's Shabbos, not `probe`: a changeover mid-week applies
            # to the sheet that contains it, and a week block is one sheet.
            return (ctx.shabbos or probe) >= date.fromisoformat(self.since_date)
        if self.type == "dst":
            probe_dt = datetime(probe.year, probe.month, probe.day, 12,
                                tzinfo=ctx.engine.loc.tz)
            return probe_dt.dst() != timedelta(0)
        if self.type == "zman":
            if ctx.friday is None:
                return False
            z = ctx.zman(self.zman, ctx.friday)
            zt, ref = _fmt(z), self.time
            return {"<=": zt <= ref, ">=": zt >= ref,
                    "<": zt < ref, ">": zt > ref}[self.op]
        raise ValueError(f"unknown condition type {self.type}")


@dataclass(frozen=True)
class ScheduleProfile:
    """A named set of minyanim active under a condition. Profiles are
    additive: every active profile contributes its rules."""
    id: str
    name: str
    condition: Condition
    rules: tuple[ScheduleRule, ...]

    def active(self, ctx: WeekContext) -> bool:
        return self.condition.active(ctx)


@dataclass(frozen=True)
class NoteTemplate:
    """Reusable sheet note. trigger: 'always' | 'dst' | 'standard_time' |
    'dst_change_week' — evaluated by the assembler, which may also substitute
    {placeholders} from week context."""
    id: str
    trigger: str
    text: str


@dataclass
class Timesheet:
    """A generated sheet: the date range, the generated blocks (plain data,
    see RENDERER-CONTRACT.md) and the per-line manual overrides that were
    applied. Overrides always win over rules and are keyed by the line's
    rule_id (or a fresh id for added lines):
        {"<rule_id>": {"time": "19:15"}}         edit a time
        {"<rule_id>": {"day_spec": "Mon., Wed."}}  edit the days it covers
        {"<rule_id>": {"suppress": true}}        drop the line/section
        {"add:<id>": {full line dict}}           insert a manual line
    Keys may be block-scoped as "week:<sunday ISO>|<rule_id>" or
    "day:<date ISO>|<rule_id>" so an edit applies to one block of a
    multi-week/yom-tov sheet (see assemble.scope_overrides). Bare keys
    apply to every block (legacy sheets).
    """
    start: date
    end: date
    format: str = "weekly"
    blocks: list[dict] = field(default_factory=list)
    overrides: dict[str, dict] = field(default_factory=dict)
    export_history: list[dict] = field(default_factory=list)


def apply_overrides(lines: list[dict], overrides: dict[str, dict]) -> list[dict]:
    """Manual overrides always win over rules. Suppressed lines are removed,
    edited lines keep their bound (so an editor can still warn), added lines
    are inserted with source='manual'.

    An added line may carry an ``after`` key (the rule_id it should follow); it
    is inserted immediately after that line instead of appended. Placing it next
    to a same-label group makes it MERGE into that printed line (e.g. a third
    weekday Shacharis time), and lets a no-time free-text line (``kind`` =
    'freetext', e.g. a Kiddush notice) sit exactly where the editor put it.
    ``after`` is metadata, not a printed field, so it is stripped here."""
    out = []
    for line in lines:
        if line.get("_erev"):       # shielded copy: assemble._keep_erev_days
            out.append({k: v for k, v in line.items() if k != "_erev"})
            continue
        ov = overrides.get(line.get("rule_id", ""))
        if ov:
            if ov.get("suppress"):
                continue
            line = {**line, **{k: v for k, v in ov.items()
                               if k not in ("suppress", "after")},
                    "source": "override"}
        out.append(line)
    for key, ov in overrides.items():
        if not key.startswith("add:"):
            continue
        new = {"rule_id": key, "source": "manual", "kind": "minyan",
               **{k: v for k, v in ov.items() if k != "after"}}
        after = ov.get("after")
        pos = None
        if after:
            for i, l in enumerate(out):
                if l.get("rule_id") == after:
                    pos = i + 1
                    break
        if pos is None:
            out.append(new)
        else:
            out.insert(pos, new)
    return out


# --- the recovered TTCC rule set (fit: phase0/scripts/fit_rules.py) --------

_BASE_RULES = (
    # Weekday Shacharis: fixed sets. Sunday also applies on NSW public
    # holidays (the assembler swaps the day_spec).
    ScheduleRule("shacharis_sun_1", WEEKDAY, "Shacharis", FixedTime("08:00"), day_spec="Sun."),
    ScheduleRule("shacharis_sun_2", WEEKDAY, "Shacharis", FixedTime("09:15"), day_spec="Sun."),
    ScheduleRule("shacharis_wk_1", WEEKDAY, "Shacharis", FixedTime("06:15"), day_spec="Mon.–Fri."),
    ScheduleRule("shacharis_wk_2", WEEKDAY, "Shacharis", FixedTime("07:30"), day_spec="Mon.–Fri."),
    # Weekday Mincha: 10 min before the earliest shkia of the covered days
    # (so it is >=10 min before shkia on every covered day).
    ScheduleRule("weekday_mincha", WEEKDAY, "Mincha",
                 ZmanAnchored("shkia", "earliest", -10, rounding="nearest"),
                 day_spec="Sun.–Thurs.",
                 bound=Bound("shkia", "not_after")),
    # Weekday Maariv: at the latest weekday tzeis of the covered days.
    ScheduleRule("weekday_maariv", WEEKDAY, "Maariv",
                 ZmanAnchored("tzeis", "latest", 0, rounding="ceil"),
                 day_spec="Sun.–Thurs.",
                 bound=Bound("tzeis", "not_before")),

    # Erev Shabbos: Mincha 8 min after candle lighting; Kabbolas Shabbos 10
    # min before Friday tzeis, so the Maariv that follows lands at tzeis.
    ScheduleRule("es_mincha", EREV_SHABBOS, "Mincha",
                 ZmanAnchored("candle_lighting", "friday", +8, rounding="nearest"),
                 bound=Bound("shkia", "not_after")),
    ScheduleRule("es_kabbolas_shabbos", EREV_SHABBOS, "Kabbolas Shabbos followed by Maariv",
                 ZmanAnchored("tzeis", "friday", -10, rounding="ceil"),
                 bound=Bound("candle_lighting", "not_before")),

    # Shabbos morning: Mevorchim -> Tehillim 8:15 + Shacharis 10:10;
    # otherwise Chassidus 9:15 + Shacharis 10:00.
    ScheduleRule("shab_tehillim", SHABBOS_DAY, "Tehillim", FixedTime("08:15"),
                 when="mevorchim"),
    ScheduleRule("shab_shacharis_mev", SHABBOS_DAY,
                 "Shacharis (Kiddush / farbrengen after Musaf)", FixedTime("10:10"),
                 when="mevorchim"),
    ScheduleRule("shab_chassidus", SHABBOS_DAY, "Chassidus", FixedTime("09:15"),
                 when="not_mevorchim"),
    ScheduleRule("shab_shacharis", SHABBOS_DAY, "Shacharis (followed by Musaf)",
                 FixedTime("10:00"), when="not_mevorchim"),
    # Last Shabbos of Elul (Selichos begin that night): never technically
    # Mevorchim (Tishrei isn't blessed), but given the same Tehillim/Shacharis
    # pair as a Mevorchim Shabbos.
    ScheduleRule("shab_tehillim_selichos", SHABBOS_DAY, "Tehillim", FixedTime("08:15"),
                 when="selichos_shabbos"),
    ScheduleRule("shab_shacharis_selichos", SHABBOS_DAY,
                 "Shacharis (Kiddush & farbrengen after Musaf)", FixedTime("10:10"),
                 when="selichos_shabbos"),
    # Shabbos Mincha: the candle-lighting time printed for the Friday, to the
    # nearest 5-minute mark (163/173 of the archive's weeks; the earlier
    # "Shabbos shkia - 18, snapped" differs whenever Friday's and Shabbos's
    # shkia straddle a rounding boundary). The assembler appends ", Pirkei
    # Avos N" / ", Seder Nigunim" decorations.
    ScheduleRule("shab_mincha", SHABBOS_DAY, "Mincha",
                 ZmanAnchored("candle_lighting", "shabbos_eve", 0, rounding="nearest",
                              grid=5, grid_rounding="nearest"),
                 bound=Bound("shkia", "not_after")),
    # Motzaei Shabbos Maariv: at tzeis 8.5 deg as displayed by chabad.org (nearest).
    ScheduleRule("motzaei_maariv", SHABBOS_DAY, "Motzaei Shabbos, Maariv",
                 ZmanAnchored("tzeis_shabbos", "shabbos", 0, rounding="nearest"),
                 bound=Bound("tzeis_shabbos", "not_before")),
    # Selichos night: farbrengen leading up to the first Selichos, then
    # Selichos followed by the Goral to the Rebbe. Usually the last Shabbos of
    # Elul, but a week earlier when Rosh Hashana is on Monday or Tuesday.
    ScheduleRule("selichos_farbrengen", SHABBOS_DAY,
                 "Farbrengen leading up to Selichos", FixedTime("23:00"),
                 when="first_selichos_night"),
    ScheduleRule("selichos_goral", SHABBOS_DAY,
                 "Selichos followed by Goral to the Rebbe", FixedTime("23:55"),
                 when="first_selichos_night"),
)

# Early Erev Shabbos minyan: runs while Friday candle lighting is at or after
# 6:45pm (on at 6:47/6:49/6:53, off at 6:44/6:42/6:39 across 2022-2026 — the
# shul's own "until candle lighting gets too early"), resumes for Shabbos
# Noach and never earlier, and is not held when the Friday is 10 Teves. See
# EARLY_ES_CONDITION below.
_EARLY_ES_RULES = (
    ScheduleRule("early_es_mincha", EREV_SHABBOS_EARLY,
                 "Mincha (must be completely finished before Plag Hamincha)",
                 ZmanAnchored("plag_hamincha", "friday", -20, rounding="ceil"),
                 bound=Bound("plag_hamincha", "not_after")),
    ScheduleRule("early_es_candles_from", EREV_SHABBOS_EARLY, "Candle lighting",
                 ZmanAnchored("plag_hamincha", "friday", 0, rounding="ceil"),
                 qualifier="not before", kind="zman",
                 bound=Bound("plag_hamincha", "not_before")),
    ScheduleRule("early_es_candles_to", EREV_SHABBOS_EARLY, "Candle lighting",
                 ZmanAnchored("plag_hamincha", "friday", +10, rounding="ceil"),
                 qualifier="not after approx", kind="zman"),
    ScheduleRule("early_es_ks", EREV_SHABBOS_EARLY,
                 "Kabbolas Shabbos (followed by Maariv)",
                 ZmanAnchored("plag_hamincha", "friday", 0, rounding="ceil"),
                 bound=Bound("plag_hamincha", "not_before")),
    ScheduleRule("early_es_kiddush_before", EREV_SHABBOS_EARLY, "Start Kiddush & meal",
                 ZmanAnchored("tzeis", "friday", -30, rounding="ceil"),
                 qualifier="before", kind="zman"),
    ScheduleRule("early_es_kiddush_after", EREV_SHABBOS_EARLY, "Start Kiddush & meal",
                 ZmanAnchored("tzeis", "friday", 0, rounding="ceil"),
                 qualifier="or after", kind="zman"),
    ScheduleRule("early_es_shema", EREV_SHABBOS_EARLY,
                 "Kerias Shema (said from Tzeis Hachochavim)",
                 ZmanAnchored("tzeis", "friday", 0, rounding="ceil"),
                 qualifier="from", kind="zman"),
    ScheduleRule("early_es_kezayis", EREV_SHABBOS_EARLY,
                 "Eat another kezayis bread after Tzeis Hachochavim",
                 ZmanAnchored("tzeis", "friday", 0, rounding="ceil"),
                 qualifier="after", kind="zman"),
)

# Shabbos-afternoon halacha shiur, 30 min before Shabbos Mincha (same anchor,
# -30, on the same 5-minute grid). Runs through the DST season — a longer
# window than the early minyan's (the corpus prints it on late-March
# Shabbosos after the early minyan has stopped for the year) — but, like it,
# not before Shabbos Noach, and not on Shabbos Chol HaMoed.
_HALACHA_SHIUR_RULES = (
    ScheduleRule("shab_halacha_shiur", SHABBOS_DAY,
                 "Halacha shiur, from the Shulchan Aruch Harav",
                 ZmanAnchored("candle_lighting", "shabbos_eve", -30, rounding="nearest",
                              grid=5, grid_rounding="nearest")),
)

# The 2:00pm weekday Mincha. It was fitted as a summer-holiday extra (14 Dec -
# 27 Jan) together with a 9:00pm Maariv, but the sheets print it in scattered
# runs of weeks at any time of year and not at all in that window in 5786 or
# 5787, and print no 9:00pm Maariv except Chanukah's own (chanukah.py). So the
# Maariv rule is gone and the Mincha is OFF by default: the operator switches
# it on by giving the profile a condition ("always", or a date_range).
_EXTRA_MINCHA_RULES = (
    ScheduleRule("holiday_early_mincha", WEEKDAY, "Mincha", FixedTime("14:00"),
                 day_spec="Sun.–Thurs."),
)

# The late (9:15am) weekday Shacharis is NOT a profile. It runs on Sundays and
# public holidays (the Sunday set above) and, Mon.-Fri., on school holidays and
# Chol HaMoed — a per-DAY condition, where a profile switches a whole week on
# or off. The assembler adds the line for exactly the days it applies to (see
# assemble._late_shacharis_days); school holidays come from the operator, per
# week, because term dates are not computable.
LATE_SHACHARIS = "09:15"

# A short-lived "weekday_915" profile printed that Shacharis on EVERY weekday
# from 5 October 2026. That week was school holidays; the minyan was never
# daily. The profile is gone from the defaults, but profile sets are stored by
# the plugin, and one saved while it existed would go on printing a minyan the
# shul does not hold — so the id is refused outright rather than trusted.
RETIRED_PROFILE_IDS = frozenset({"weekday_915"})

EARLY_ES_CONDITION = Condition("all_of", children=(
    Condition("zman", zman="candle_lighting", op=">=", time="18:45"),
    Condition("after_shabbos_bereishis"),
    Condition("not_fast_friday"),
))
HALACHA_SHIUR_CONDITION = Condition("all_of", children=(
    Condition("dst"),
    Condition("after_shabbos_bereishis"),
    Condition("not_shabbos_chol_hamoed"),
))

DEFAULT_PROFILES = (
    ScheduleProfile("base", "Year-round schedule", Condition("always"), _BASE_RULES),
    ScheduleProfile("early_erev_shabbos", "Early Erev Shabbos minyan season",
                    EARLY_ES_CONDITION, _EARLY_ES_RULES),
    ScheduleProfile("halacha_shiur_season", "Shabbos halacha shiur (DST season)",
                    HALACHA_SHIUR_CONDITION, _HALACHA_SHIUR_RULES),
    ScheduleProfile("summer_holidays", "Extra 2:00pm weekday Mincha (off unless switched on)",
                    Condition("never"), _EXTRA_MINCHA_RULES),
)


def upgrade_stored_profiles(profiles: tuple[ScheduleProfile, ...]
                            ) -> tuple[ScheduleProfile, ...]:
    """Bring a STORED profile set (the plugin keeps the set it was seeded
    with) up to the current defaults — but only where a value is still exactly
    the superseded default. Anything an operator changed is left alone.

    Without this, a rule corrected in DEFAULT_PROFILES never reaches a shul
    whose set was saved before the correction: it would keep the plag >= 5:50
    early-minyan season, the 14 Dec - 27 Jan 2:00pm Mincha / 9:00pm Maariv and
    the old Shabbos Mincha anchor indefinitely."""
    old_mincha = ZmanAnchored("shkia", "shabbos", -18, rounding="nearest",
                              grid=5, grid_rounding="nearest")
    old_shiur = ZmanAnchored("shkia", "shabbos", -48, rounding="nearest",
                             grid=5, grid_rounding="nearest")
    old_early = Condition("zman", zman="plag_hamincha", op=">=", time="17:50")
    old_summer = Condition("date_range", start_md="12-14", end_md="01-27")
    new_timing = {r.id: r.timing for r in _BASE_RULES + _HALACHA_SHIUR_RULES}
    out = []
    for p in profiles:
        cond, rules = p.condition, list(p.rules)
        if p.id == "early_erev_shabbos" and cond == old_early:
            cond = EARLY_ES_CONDITION
        elif p.id == "halacha_shiur_season" and cond == Condition("dst"):
            cond = HALACHA_SHIUR_CONDITION
        elif p.id == "summer_holidays" and cond == old_summer:
            cond = Condition("never")
            rules = [r for r in rules
                     if not (r.id == "holiday_late_maariv"
                             and r.timing == FixedTime("21:00"))]
        for i, r in enumerate(rules):
            if (r.id, r.timing) in (("shab_mincha", old_mincha),
                                    ("shab_halacha_shiur", old_shiur)):
                rules[i] = replace(r, timing=new_timing[r.id])
        out.append(replace(p, condition=cond, rules=tuple(rules)))
    return tuple(out)


DEFAULT_NOTES = (
    NoteTemplate("kiddush_window_dst", "dst",
                 "It is customary to not make Kiddush on Friday nights between "
                 "6:55pm and 7:55pm Daylight Saving Time (per the Mogen Avrohom; "
                 "Alter Rebbe's Shulchan Aruch O.C. 271)."),
    NoteTemplate("kiddush_window_est", "standard_time",
                 "It is customary to not make Kiddush on Friday nights between "
                 "5:55pm and 6:55pm (per the Mogen Avrohom; Alter Rebbe's "
                 "Shulchan Aruch O.C. 271)."),
    NoteTemplate("dst_change", "dst_change_week",
                 "Note: clocks change on {dst_date} — Daylight Saving "
                 "{dst_direction}. All times printed are clock times for "
                 "the day they refer to."),
)


def active_profiles(ctx: WeekContext,
                    profiles: tuple[ScheduleProfile, ...] = DEFAULT_PROFILES
                    ) -> list[ScheduleProfile]:
    return [p for p in profiles
            if p.id not in RETIRED_PROFILE_IDS and p.active(ctx)]


def davening_lines(ctx: WeekContext,
                   profiles: tuple[ScheduleProfile, ...] = DEFAULT_PROFILES,
                   overrides: dict[str, dict] | None = None) -> list[dict]:
    """Resolve every active profile's rules for the week and apply manual
    overrides (which always win). Returns plain line dicts; ordering within a
    section follows rule declaration order, profiles in declaration order."""
    resolved: list[tuple[dict, ScheduleRule]] = []
    for p in active_profiles(ctx, profiles):
        for rule in p.rules:
            line = rule.resolve(ctx)
            if line is not None:
                line["profile_id"] = p.id
                resolved.append((line, rule))
    # The Selichos-Shabbos morning (Tehillim + the 10:10 Shacharis) stands in
    # for the ordinary one — but only when it is actually present. Those
    # replacement rules live in the profile SET, which operators edit and the
    # plugin stores, so a set saved before they existed would otherwise lose
    # BOTH halves and print a Shabbos morning with no Shacharis at all. The
    # decision is made here, against the resolved set, because a per-rule
    # `when` cannot see whether its own replacement is in the profile set.
    if any(r.when == "selichos_shabbos" and r.id not in FIRST_SELICHOS_RULE_IDS
           for _, r in resolved):
        resolved = [(l, r) for l, r in resolved
                    if not (r.when == "not_mevorchim" and r.section == SHABBOS_DAY)]
    lines = _place_after([l for l, _ in resolved],
                         {r.id: r.after for _, r in resolved if r.after})
    return apply_overrides(lines, overrides or {})


def _place_after(lines: list[dict], wanted: dict[str, str]) -> list[dict]:
    """Move each line in `wanted` (rule_id -> the rule_id it must follow) to
    sit directly after its anchor. A line whose anchor did not resolve this
    week stays where it is."""
    for rule_id, anchor in wanted.items():
        src = next((i for i, l in enumerate(lines) if l["rule_id"] == rule_id), None)
        if src is None or not any(l["rule_id"] == anchor for l in lines):
            continue
        line = lines.pop(src)
        dst = next(i for i, l in enumerate(lines) if l["rule_id"] == anchor)
        lines.insert(dst + 1, line)
    return lines
