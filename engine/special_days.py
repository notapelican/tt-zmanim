"""Special-day rules, phase 1 (weekly-sheet impact only).

Implements the first tranche of the mined rule catalog
(phase0/mining/SPECIAL-DAYS-CATALOG.md), pending shul review — every emitted
line carries an ``sd_*`` rule_id and every note is a plain note, so each one
is editable/removable per sheet through the normal overrides:

  1c  fast-day Mincha pulled earlier (shkia - 25, floored to 5 min)
  1d  nidche fasts inherit the split automatically (fast date = Sunday)
  1e  10 Teves falling on Erev Shabbos: explanatory notes
  2   9 Av set: Kinos Shacharis (8:00 & 9:30), Mincha Gedola + afternoon
      Mincha on the fast, erev-fast early Mincha, "Eicha & Kinos" decoration
      on the Maariv line, break-fast refreshments note
  8a  Elul customs notes (L'David from Rosh Chodesh, shofar + 3 Tehillim
      from 1 Elul, phrased by weekday)
  12b V'sein Tal U'Matar start note (4/5 December)
  12e Nittel note (24 December night)
  12i mid-week Rosh Chodesh span note
  11  Chanukah — its own module, engine/chanukah.py, applied from here

Times are zmanim-anchored per the catalog evidence; wording follows the
printed sheets. Layout/data only — never re-rounds an existing time.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

from engine import luach
from engine.hebcal import from_hebrew, month_number, to_hebrew
from engine.rules import WEEKDAY
from engine.zmanim import ZmanimEngine

_WD = ["Mon.", "Tues.", "Wed.", "Thurs.", "Fri.", "Shabbos", "Sun."]


def _fmt(dt: datetime) -> str:
    """Entry storage format (24h HH:MM, same as assemble._fmt)."""
    return f"{dt.hour:02d}:{dt.minute:02d}"


def _floor5(dt: datetime) -> datetime:
    return dt.replace(minute=dt.minute - dt.minute % 5, second=0, microsecond=0)


def _ceil5(dt: datetime) -> datetime:
    dt = dt.replace(second=0, microsecond=0)
    return dt + timedelta(minutes=-dt.minute % 5)


def _round5(dt: datetime) -> datetime:
    """Round to the nearest 5 minutes (the sheets' minyan-time convention)."""
    dt = dt.replace(second=0, microsecond=0)
    rem = dt.minute % 5
    return dt + timedelta(minutes=(5 - rem) if rem >= 3 else -rem)


def _ampm(dt: datetime) -> str:
    return f"{dt.hour % 12 or 12}:{dt.minute:02d}{'am' if dt.hour < 12 else 'pm'}"


def _shift_hhmm(hhmm: str, minutes: int) -> str:
    """'19:58' shifted by N minutes, rounded to the nearest 5 -> 'HH:MM'."""
    h, m = int(hhmm[:2]), int(hhmm[3:5])
    total = h * 60 + m + minutes
    total = 5 * round(total / 5)
    return f"{total // 60 % 24:02d}:{total % 60:02d}"


def _shift_exact(hhmm: str, minutes: int) -> str:
    """'08:00' shifted by N minutes, no rounding -> 'HH:MM'."""
    total = int(hhmm[:2]) * 60 + int(hhmm[3:5]) + minutes
    return f"{total // 60 % 24:02d}:{total % 60:02d}"


def _line(label, time_s, *, day_spec=None, date_iso=None, rule_id=None,
          section=WEEKDAY, kind="minyan"):
    return {"rule_id": rule_id, "section": section, "label": label,
            "kind": kind, "day_spec": day_spec, "date": date_iso,
            "time": time_s, "qualifier": None, "source": "special_day"}


def _fasts_in(sunday: date, shabbos: date) -> list[dict]:
    hy = to_hebrew(shabbos).year
    out = []
    for year in (hy, hy - 1, hy + 1):
        for f in luach.fasts(year):
            if sunday <= f["date"] <= shabbos:
                out.append(f)
    return out


def _insert_after(entries: list, idx: int, new: list[dict]) -> None:
    for off, e in enumerate(new, 1):
        entries.insert(idx + off, e)


def _find(entries: list, rule_id: str) -> int | None:
    for i, e in enumerate(entries):
        if e.get("rule_id") == rule_id:
            return i
    return None


def _exclude_days(entries: list, idx: int, excl: set[date],
                  week_days: list[date]) -> None:
    """Remove the given days from an entry's day_spec.

    Reads the days the spec CURRENTLY covers (expand_day_spec) rather than
    re-deriving a standard span: by the time a fast split runs, yom tov may
    already have reshaped the spec (a Sun.–Thurs. Mincha becomes Mon.–Thurs.
    when Sunday is Yom Tov), and assuming Mon.–Fri. for anything not starting
    with "Sun" put a phantom Friday Mincha on the 5787 Tzom Gedaliah week."""
    from engine.assemble import _SUN_FIRST_ABBR, expand_day_spec, format_day_spec
    e = entries[idx]
    # Keyed on each date's own Sun-first index, not its position in the list:
    # week_days is clipped on a sheet that starts mid-week, so week_days[0]
    # is the block's first day rather than necessarily Sunday.
    by_index = {(d.weekday() + 1) % 7: d for d in week_days}
    days = [by_index[_SUN_FIRST_ABBR.index(a)]
            for a in expand_day_spec(e.get("day_spec"))
            if _SUN_FIRST_ABBR.index(a) in by_index]
    e["day_spec"] = format_day_spec([x for x in days if x not in excl])


EREV_AV9_MINCHA = "15:45"


# --- rule groups ------------------------------------------------------------

def _minor_fast_mincha(entries, notes, sunday, shabbos, engine, week_days):
    """Rules 1c/1d/1e: fast-day Mincha (and the 10-Teves-on-Friday notes)."""
    for f in _fasts_in(sunday, shabbos):
        if f["kind"] != "dawn" or f["name"] == "Taanis Bechorim":
            continue
        d = f["date"]
        if d.weekday() == 4:  # Erev Shabbos fast (only 10 Teves can) - rule 1e
            notes.append(
                "No early minyanim for Erev Shabbos. (Due to the Fast not "
                "finishing until Tzeis Hachochavim, and other considerations, "
                "there is little benefit to bring in Shabbos early this week.)")
            notes.append(
                "Note that Mincha for Erev Shabbos today is earlier than usual "
                "and includes Kerias Hatorah, but no Tachanun or Avinu Malkenu.")
            continue
        if d.weekday() == 5:  # never happens post-nidche, defensive
            continue
        idx = _find(entries, "weekday_mincha")
        if idx is None:
            continue
        # Shul review (rule 1c): the fast-day Mincha is the regular weekday
        # Mincha moved ~15 minutes earlier (not an independent shkia offset).
        t = _shift_hhmm(entries[idx]["time"][:5], -15)
        _exclude_days(entries, idx, {d}, week_days)
        _insert_after(entries, idx, [
            _line("Mincha", t, day_spec=_WD[d.weekday()],
                  date_iso=d.isoformat(), rule_id="sd_fast_mincha"),
        ])


def _av9(entries, notes, sunday, shabbos, engine, week_days):
    """Rules 2e-2m (fast-day subset): Kinos Shacharis, Mincha Gedola +
    afternoon Mincha, erev-fast Mincha, Eicha decoration, refreshments."""
    fast = next((f for f in _fasts_in(sunday, shabbos) if f["kind"] == "night"), None)
    if fast is None:
        return
    d = fast["date"]
    erev = d - timedelta(days=1)
    wd = _WD[d.weekday()]

    # Shacharis followed by Kinos. Shul review (rule 2f): ONE minyan going
    # forward (the 5786 sheet's two-minyan 8:00/9:30 pattern is superseded);
    # 9:00am per the one-minyan year (5782).
    # shacharis_wk_3 too: 9 Av can fall in the July school holidays, and the
    # ruling is ONE minyan — the late Shacharis must not survive beside it.
    # The Sunday pair too: when 9 Av is observed on a Sunday (5782, 5785) the
    # ordinary 8:00 / 9:15 Sunday Shacharis printed beside the 9:00 Kinos
    # minyan — three minyanim where the ruling is one (5782 sheet: a single
    # "Shacharis, then Kinos ... 9:00am").
    kinos = _line("Shacharis", "09:00 followed by Kinos", day_spec=wd,
                  date_iso=d.isoformat(), rule_id="sd_av9_shacharis")
    sun_at = None  # where the Sunday pair stood, if the fast took its only day
    for rid in ("shacharis_sun_1", "shacharis_sun_2",
                "shacharis_wk_1", "shacharis_wk_2", "shacharis_wk_3"):
        idx = _find(entries, rid)
        if idx is not None:
            _exclude_days(entries, idx, {d}, week_days)
            if entries[idx]["day_spec"] is None:
                del entries[idx]
                if rid.startswith("shacharis_sun") and sun_at is None:
                    sun_at = idx
    if sun_at is not None:
        entries.insert(sun_at, kinos)      # Sunday prints first, as it did
    else:
        idx = _find(entries, "shacharis_wk_2")
        if idx is None:
            idx = _find(entries, "shacharis_sun_2")
        if idx is not None:
            _insert_after(entries, idx, [kinos])

    # Mincha: erev-fast early Mincha (weekday erev only, ahead of the seudah
    # hamafsekes) — a fixed 3:45pm in every weekday year (5780, 5784, 5786,
    # across a 14-minute spread of shkia) — then on the fast a Mincha Gedola
    # minyan + late-afternoon Mincha (shkia - 30, evidence 5786 4:40pm).
    idx = _find(entries, "weekday_mincha")
    if idx is not None:
        new = []
        excl = {d}
        if erev.weekday() != 5 and sunday <= erev:
            excl.add(erev)
            new.append(_line("Mincha", EREV_AV9_MINCHA, day_spec=_WD[erev.weekday()],
                             date_iso=erev.isoformat(), rule_id="sd_erev_av9_mincha"))
        _exclude_days(entries, idx, excl, week_days)
        noon = engine.chatzos(d, "nearest") - timedelta(hours=12)
        t_gedola = _floor5(noon + timedelta(minutes=30))
        t_late = _round5(engine.shkia(d, "nearest") - timedelta(minutes=30))
        new.append(_line("Mincha", _fmt(t_gedola), day_spec=wd,
                         date_iso=d.isoformat(), rule_id="sd_av9_mincha_1"))
        new.append(_line("Mincha", _fmt(t_late), day_spec=wd,
                         date_iso=d.isoformat(), rule_id="sd_av9_mincha_2"))
        _insert_after(entries, idx, new)

    # Eicha & Kinos after Maariv on the night the fast begins.
    midx = _find(entries, "weekday_maariv")
    if erev.weekday() == 5:  # nidche: fast begins Motzaei Shabbos
        # Shul review (rule 2e): Kinos ~30 minutes after Shabbos ends.
        t = _round5(engine.tzeis_shabbos(erev, "nearest") + timedelta(minutes=30))
        notes.append("Megillas Eicha & Kinos after Maariv on Motzaei Shabbos "
                     f"(approx {_ampm(t)}).")
    elif midx is not None:
        e = entries[midx]
        e["time"] = f"{e['time']} (Eicha & Kinos on {_WD[erev.weekday()]} after Maariv)"

    # Break-fast refreshments (standing custom, often sponsored).
    notes.append(f"Refreshments after Maariv on {wd} following the end of the Fast")


def _elul(notes, sunday, shabbos):
    """Rule 8a: Elul customs, phrased by the weekdays they start on."""
    hy = to_hebrew(shabbos).year
    elul1 = from_hebrew(hy, "Elul", 1)
    if not (sunday <= elul1 <= shabbos):
        return
    ldavid = from_hebrew(hy, "Av", 30)  # first day Rosh Chodesh Elul
    day2 = elul1 + timedelta(days=1)
    notes.append(f"From {_WD[ldavid.weekday()]} add “L’David Adn.. Ori” in "
                 "Shacharis and Mincha.")
    notes.append(
        f"From {_WD[elul1.weekday()]} sound the shofar at the end of Shacharis "
        "(excl. Shabbos) and say three extra Tehillim. "
        f"(On {_WD[elul1.weekday()]} say Tehillim 1–3; on {_WD[day2.weekday()]} "
        "say Tehillim 4–6 and so on.)")


def _selichos_season(entries, notes, sunday, shabbos, engine, week_days):
    """Rule 8b/8d: weekday Selichos before Rosh Hashana. From the day after
    the first Selichos night through Erev Rosh Hashana, each Shacharis is
    preceded by a Selichos line. Shacharis times themselves never change.

    - The Sunday straight after the midnight Selichos has none.
    - Weekdays, Friday included: 5:50am & 7:00am.
    - A later Sunday (only when Rosh Hashana is on Monday or Tuesday, and
      Selichos therefore began a week early): 30 minutes before each Sunday
      Shacharis — 7:30am & 8:45am on the 5786 sheet (Sun 21 Sep 2025).
    - Erev Rosh Hashana: earlier (5:30am & 6:30am) + Hatoras Nedarim. On a
      Sunday (5783) the sheet had Selichos 45 minutes before each Shacharis.
    """
    from engine.assemble import day_spec_includes, format_day_spec
    selichos_days = [d for d in week_days if luach.is_selichos_weekday(d)]
    if not selichos_days:
        return
    first_day = (luach.elul_selichos_shabbos(to_hebrew(selichos_days[0]).year)
                 + timedelta(days=1))
    erev_rh = next((d for d in week_days
                    if "Erev Rosh Hashana" in luach.day_labels(d)), None)
    # Days davening the Sunday Shacharis pair (Sunday, or a public holiday).
    sun_idx = _find(entries, "shacharis_sun_1")
    sun_spec = entries[sun_idx]["day_spec"] if sun_idx is not None else None
    sunday_like = [d for d in selichos_days if day_spec_includes(sun_spec, d)]
    rest = [d for d in selichos_days if d != first_day and d != erev_rh]
    regular = [d for d in rest if d not in sunday_like]
    sundays = [d for d in rest if d in sunday_like]

    def minus(rule_id: str, minutes: int) -> str | None:
        i = _find(entries, rule_id)
        return None if i is None else _shift_exact(entries[i]["time"][:5], -minutes)

    before: dict[str, list[dict]] = {}  # Shacharis rule_id -> Selichos before it
    if regular:
        spec = format_day_spec(regular)
        before.setdefault("shacharis_wk_1", []).append(
            _line("Selichos", "05:50", day_spec=spec, rule_id="sd_selichos_1"))
        before.setdefault("shacharis_wk_2", []).append(
            _line("Selichos", "07:00", day_spec=spec, rule_id="sd_selichos_2"))
    if sundays:
        spec = format_day_spec(sundays)
        for n in ("1", "2"):
            t = minus(f"shacharis_sun_{n}", 30)
            if t:
                before.setdefault(f"shacharis_sun_{n}", []).append(
                    _line("Selichos", t, day_spec=spec, rule_id=f"sd_selichos_sun_{n}"))
    if erev_rh is not None and erev_rh != first_day:
        wd = _WD[erev_rh.weekday()]
        if erev_rh in sunday_like:
            times = {f"shacharis_sun_{n}": minus(f"shacharis_sun_{n}", 45)
                     for n in ("1", "2")}
        else:
            times = {"shacharis_wk_1": "05:30", "shacharis_wk_2": "06:30"}
        for n, (anchor, t) in enumerate(times.items(), 1):
            if t:
                before.setdefault(anchor, []).append(
                    _line("Selichos", t, day_spec=wd, date_iso=erev_rh.isoformat(),
                          rule_id=f"sd_selichos_erev_rh_{n}"))

    # Spliced immediately before each Shacharis, looked up afresh each time
    # so an earlier insertion cannot shift a later index.
    for anchor, new in before.items():
        idx = _find(entries, anchor)
        if idx is not None:
            entries[idx:idx] = new

    if erev_rh is not None:
        # Printed inside the davening block, directly under the Shacharis
        # lines it qualifies (the historical sheets set it right there —
        # "Shacharis followed by Hatoras Nedorim" — not as a foot note).
        # A freetext entry so every renderer places it in the section and the
        # dashboard can still suppress/edit it by rule_id like any line.
        idx2 = _find(entries, "shacharis_wk_2")
        hn = _line("Hatoras Nedarim after each Shacharis on Erev Rosh Hashana.",
                   "", rule_id="sd_hatoras_nedarim", kind="freetext")
        if idx2 is None:
            entries.append(hn)
        else:
            entries.insert(idx2 + 1, hn)


def _tishrei_weekdays(entries, notes, sunday, shabbos, engine, week_days):
    """Tishrei-season weekday adjustments (evidence: the 5785/5786 Tishrei
    sheets and the shul-checked 5787 sheet):

    - Tzom Gedaliah's Shacharis is its own earlier pair with Selichos
      (5:55am & 7:00am), replacing the day's regular minyanim.
    - (The 11–21 Tishrei 9:15am Shacharis is the assembler's late Shacharis
      now — one line for Tishrei, Chol HaMoed and school holidays alike; see
      assemble._late_shacharis_days.)
    - Shabbos Shuva's Shacharis line carries the derasha.
    """
    # Tzom Gedaliah: Shacharis with Selichos.
    for f in _fasts_in(sunday, shabbos):
        if f["name"] != "Tzom Gedaliah" or f["date"].weekday() == 5:
            continue
        d = f["date"]
        for rid in ("shacharis_wk_1", "shacharis_wk_2"):
            idx = _find(entries, rid)
            if idx is not None:
                _exclude_days(entries, idx, {d}, week_days)
        idx = _find(entries, "shacharis_wk_2")
        if idx is not None:
            wd = _WD[d.weekday()]
            _insert_after(entries, idx, [
                _line("Shacharis with Selichos", "05:55", day_spec=wd,
                      date_iso=d.isoformat(), rule_id="sd_tg_shacharis_1"),
                _line("Shacharis with Selichos", "07:00", day_spec=wd,
                      date_iso=d.isoformat(), rule_id="sd_tg_shacharis_2"),
            ])

    # Shabbos Shuva: the derasha on the Shacharis line.
    if "Shuva" in luach.shabbos_labels(shabbos):
        for rid in ("shab_shacharis", "shab_shacharis_mev", "shab_shacharis_selichos"):
            idx = _find(entries, rid)
            if idx is not None:
                entries[idx]["label"] = ("Shacharis "
                                         "(Shabbos Shuva derasha before Krias Hatorah)")


def _rosh_chodesh_span(notes, sunday, shabbos):
    """Rule 12i: 'Rosh Chodesh: from X night to Y evening.'.

    The wording always describes the FULL Rosh Chodesh span (which can begin
    the previous week, e.g. a 30th falling on Shabbos), and the note prints on
    the week containing the last RC day, so it appears exactly once. Rosh
    Hashana (1 Tishrei) is a yom tov with its own sheet, not an RC note."""
    day1 = None  # the 1st of the new month inside this week (or just after Shabbos)
    for i in range((shabbos - sunday).days + 1):
        d = sunday + timedelta(days=i)
        h = to_hebrew(d)
        if h.day == 1 and h.month != month_number(h.year, "Tishrei"):
            day1 = d
            break
    if day1 is None:
        return
    # Full span: [30th of the old month if it exists] .. day1.
    prev = day1 - timedelta(days=1)
    first = prev if to_hebrew(prev).day == 30 else day1
    eve = first - timedelta(days=1)
    # Rosh Chodesh runs to nightfall, so it ends in the "evening" (every
    # sheet but two says so), and the night after Shabbos is "Motzaei
    # Shabbos", never "Shabbos night".
    start = ("Shabbos" if first.weekday() == 5
             else "Motzaei Shabbos" if eve.weekday() == 5
             else f"{_WD[eve.weekday()]} night")
    end = ("the end of Shabbos" if day1.weekday() == 5
           else f"{_WD[day1.weekday()]} evening")
    notes.append(f"Rosh Chodesh: from {start} to {end}.")


TAL_UMATAR_MOTZAEI = "Motzaei Shabbos, Maariv Change to “v’sein tal u’matar”"


def _december_notes(entries, notes, sunday, shabbos, engine):
    """Rules 12b (V'sein Tal U'Matar) + 12e (Nittel)."""
    for year in {sunday.year, shabbos.year}:
        # Tal U'Matar: Maariv of 4 December (5 December before a civil leap year).
        start = date(year, 12, 5) if (year + 1) % 4 == 0 and (
            (year + 1) % 100 != 0 or (year + 1) % 400 == 0) else date(year, 12, 4)
        if sunday <= start <= shabbos:
            # It is said in the weekday Shemoneh Esrei only. When the date
            # falls on a Friday night there is none until Motzaei Shabbos —
            # the 5787 sheet prints it on that Maariv line — and "Shabbos
            # night" is not what anyone calls Motzaei Shabbos either.
            first_said = start + timedelta(days=1) if start.weekday() == 4 else start
            # On Motzaei Shabbos the sheets say it on that Maariv's own
            # line (5781, 5782, 5787) rather than in a note at the top.
            midx = _find(entries, "motzaei_maariv")
            if first_said == shabbos and midx is not None:
                entries[midx]["label"] = TAL_UMATAR_MOTZAEI
            else:
                when = ("Motzaei Shabbos" if first_said.weekday() == 5
                        else f"{_WD[first_said.weekday()]} night")
                notes.append(
                    f"Start saying V'sein Tal U'Matar in Shemoneh Esrei from Maariv "
                    f"on {when} ({first_said.day} {first_said:%b}).")
        nittel = date(year, 12, 24)
        if sunday <= nittel <= shabbos:
            c = engine.chatzos(nittel, "nearest")
            night = ("Motzaei Shabbos" if nittel.weekday() == 5
                     else f"{_WD[nittel.weekday()]} night")
            notes.append(
                f"Nittel ({night}): the custom is not to "
                f"study Torah from shkia until chatzos ({_ampm(c)}).")


def apply_special_days(entries: list[dict], sunday: date, shabbos: date,
                       engine: ZmanimEngine,
                       first_day: date | None = None) -> list[str]:
    """Mutate the week's entries in place (fast-day splits, decorations) and
    return extra notes. Called by assemble_week after the fast boxes, before
    section-title mapping — davening entries still carry the WEEKDAY key.

    `first_day` is the first day the block actually prints (a sheet may start
    mid-week); days before it are out of range, so nothing is said about
    them."""
    first = first_day or sunday
    week_days = [sunday + timedelta(days=i) for i in range(6)  # Sun..Fri
                 if sunday + timedelta(days=i) >= first]
    notes: list[str] = []
    _minor_fast_mincha(entries, notes, first, shabbos, engine, week_days)
    _av9(entries, notes, first, shabbos, engine, week_days)
    _elul(notes, first, shabbos)
    _selichos_season(entries, notes, first, shabbos, engine, week_days)
    _tishrei_weekdays(entries, notes, first, shabbos, engine, week_days)
    _rosh_chodesh_span(notes, first, shabbos)
    _december_notes(entries, notes, first, shabbos, engine)
    # Last: it splits the weekday Mincha/Maariv lines by day, and reads the
    # Erev Shabbos lines the groups above leave alone.
    from engine import chanukah
    chanukah.apply(entries, first, shabbos, engine, week_days)
    return notes
