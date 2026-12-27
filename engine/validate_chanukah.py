"""Regressions for Chanukah on the weekly sheet (engine/chanukah.py) and for
the late Shacharis that came in with it (school holidays, Chol HaMoed).

Run:  python3 -m engine.validate_chanukah   (exits nonzero on regression)

Three kinds of check, because Chanukah fails in three different ways:

1. Against the shul's own sheets. Four years printed (5782, 5783, 5786 in
   phase0/pdfs-archive, and the two 5787 sheets this was built against). The
   5787 weeks are checked line for line; the older ones on the times the rules
   were recovered from. The one printed time the rules do not reproduce is
   listed as a residual, not hidden.

2. Across every shape the calendar can give it. 25 Kislev falls on six
   different weekdays, and each cuts the eight nights across two (or three)
   sheets differently: a first night on Motzaei Shabbos, a last night that is
   the only weeknight left, a Friday that is the eighth DAY and so has no
   lighting after it. A century is swept, and what is asserted is what must
   hold whatever the shape — one Mincha per evening, none of it before plag
   or after shkia, no night claimed by two lines.

3. The things beside the rules: a sheet that starts mid-week, a profile set
   with no early minyan, an operator's edit on top, and the renderers.
"""
from __future__ import annotations

import sys
from datetime import date, datetime, timedelta

from . import chanukah, luach
from .assemble import (SCHOOL_HOLIDAYS_KEY, day_minyanim, expand_day_spec,
                       generate, _SUN_FIRST_ABBR)
from .hebcal import from_hebrew
from .rules import DEFAULT_PROFILES
from .zmanim import ZmanimEngine

ENGINE = ZmanimEngine()


class Score:
    def __init__(self):
        self.groups: dict[str, list[int]] = {}
        self.failures: list[str] = []

    def add(self, group: str, ok: bool, msg: str = ""):
        g = self.groups.setdefault(group, [0, 0])
        g[1] += 1
        if ok:
            g[0] += 1
        else:
            self.failures.append(f"[{group}] {msg}")

    def eq(self, group: str, got, want, what: str):
        self.add(group, got == want, f"{what}: got {got!r}, want {want!r}")

    def report(self) -> bool:
        for name in sorted(self.groups):
            ok, total = self.groups[name]
            print(f"  {'OK ' if ok == total else 'FAIL'} {name}: {ok}/{total}")
        if self.failures:
            print(f"\n{len(self.failures)} failure(s):")
            for f in self.failures[:60]:
                print("  -", f)
        return not self.failures


def week(sunday: date, **kw) -> dict:
    doc = generate(sunday, sunday + timedelta(days=6), engine=ENGINE, **kw)
    return next(b for b in doc["blocks"] if b["type"] == "week")


def by_id(block: dict) -> dict[str, dict]:
    return {e["rule_id"]: e for e in block["entries"]}


def lines(block: dict) -> list[tuple]:
    """(rule_id, day_spec, time) for every davening-relevant line, in order."""
    return [(e["rule_id"], e["day_spec"], e["time"]) for e in block["entries"]]


def _t(d: date, hhmm: str) -> datetime:
    return datetime(d.year, d.month, d.day, int(hhmm[:2]), int(hhmm[3:5]),
                    tzinfo=ENGINE.loc.tz)


# --- 1. the shul's own sheets ------------------------------------------------

def check_5787(sc: Score):
    """The two sheets the rules were built against, line for line."""
    g = "sheet_5787"
    b = by_id(week(date(2026, 11, 29)))            # Vayeishev: starts Fri. night
    sc.eq(g, b["sd_chanukah_notice"]["label"],
          "Chanukah starts on Fri. evening. See below for details.", "wk1 notice")
    sc.eq(g, b["sd_chanukah_notice"]["kind"], "notice", "wk1 notice kind")
    # No Chanukah weeknight yet: the weekday lines are the ordinary ones.
    sc.eq(g, (b["weekday_mincha"]["day_spec"], b["weekday_mincha"]["time"]),
          ("Sun.–Thurs.", "19:39"), "wk1 weekday Mincha")
    sc.eq(g, (b["weekday_maariv"]["day_spec"], b["weekday_maariv"]["time"]),
          ("Sun.–Thurs.", "20:22"), "wk1 weekday Maariv")
    sc.add(g, "sd_chanukah_mincha" not in b, "wk1 has a shul-lighting Mincha")
    sc.eq(g, b["sd_chanukah_es_mincha"]["time"], "18:18", "wk1 only Mincha")
    sc.eq(g, b["sd_chanukah_es_early"]["label"],
          "Chanukah candle lighting at home: not before 6:28pm, followed by "
          "Shabbos lighting which is to be completed by 7:35pm.", "wk1 early sentence")
    sc.eq(g, b["early_es_ks"]["time"], "19:25", "wk1 early Kabbolas Shabbos")
    sc.eq(g, (b["early_es_kiddush_before"]["time"], b["early_es_kiddush_after"]["time"]),
          ("19:53", "20:23"), "wk1 Kiddush window")
    sc.eq(g, b["z_candles_fri"]["time"], "19:36", "wk1 candle lighting")
    sc.eq(g, b["es_kabbolas_shabbos"]["time"], "20:13", "wk1 regular Kabbolas Shabbos")
    sc.add(g, "sd_chanukah_motzaei" in b, "wk1 lacks the Motzaei Shabbos line")
    sc.eq(g, b["motzaei_maariv"]["time"], "20:38", "wk1 Motzaei Maariv")

    b = by_id(week(date(2026, 12, 6),              # Mikeitz: nights 3-8
                   overrides={f"week:2026-12-06|{SCHOOL_HOLIDAYS_KEY}": {"days": ["Fri."]}}))
    sc.eq(g, b["sd_chanukah_notice"]["label"],
          "Chanukah continues. Light at home from 7:58pm, except on Friday "
          "(see below).", "wk2 notice")
    sc.eq(g, (b["sd_chanukah_mincha"]["day_spec"], b["sd_chanukah_mincha"]["time"]),
          ("Sun.–Thurs.", "18:20"), "wk2 Mincha and Chanukah candles in shule")
    sc.eq(g, (b["sd_chanukah_maariv"]["day_spec"], b["sd_chanukah_maariv"]["time"]),
          ("Sun.–Thurs.", "21:00"), "wk2 Maariv")
    sc.add(g, "weekday_mincha" not in b and "weekday_maariv" not in b,
           "wk2 still prints the ordinary Mincha/Maariv")
    sc.eq(g, b["sd_chanukah_es_mincha"]["time"], "18:23", "wk2 only Mincha")
    sc.eq(g, b["sd_chanukah_es_early"]["label"],
          "Chanukah candle lighting at home: not before 6:33pm, followed by "
          "Shabbos lighting which is to be completed by 7:40pm.", "wk2 early sentence")
    sc.eq(g, b["early_es_ks"]["time"], "19:30", "wk2 early Kabbolas Shabbos")
    sc.eq(g, b["z_candles_fri"]["time"], "19:41", "wk2 candle lighting")
    sc.eq(g, b["es_kabbolas_shabbos"]["time"], "20:19", "wk2 regular Kabbolas Shabbos")
    # The eighth day is the Shabbos: nothing is lit on Motzaei Shabbos.
    sc.add(g, "sd_chanukah_motzaei" not in b, "wk2 has a Motzaei Shabbos line")
    sc.eq(g, (b["shacharis_wk_3"]["day_spec"], b["shacharis_wk_3"]["time"]),
          ("Fri.", "09:15"), "wk2 Friday's late Shacharis (school holidays)")


def check_archive(sc: Score):
    """The times the rules were recovered from, on the three earlier years."""
    g = "sheets_5782_5786"
    cases = [
        # sunday, home lighting, shul Mincha (day_spec, time)
        (date(2021, 11, 28), "7:52pm", ("Sun.–Thurs.", "18:15")),
        (date(2021, 12, 5), "7:55pm", ("Sun.", "18:20")),
        (date(2022, 12, 18), "8:06pm", ("Sun.–Thurs.", "18:30")),
        (date(2022, 12, 25), "8:07pm", ("Sun.", "18:30")),
        (date(2025, 12, 14), "8:04pm", ("Sun.–Thurs.", "18:25")),
    ]
    for sunday, home, mincha in cases:
        b = by_id(week(sunday))
        sc.add(g, f"Light at home from {home}" in b["sd_chanukah_notice"]["label"],
               f"{sunday}: home lighting {home} not in {b['sd_chanukah_notice']['label']!r}")
        sc.eq(g, (b["sd_chanukah_mincha"]["day_spec"], b["sd_chanukah_mincha"]["time"]),
              mincha, f"{sunday} shul Mincha")
        sc.eq(g, b["sd_chanukah_maariv"]["time"], "21:00", f"{sunday} Maariv")

    b = by_id(week(date(2025, 12, 14)))            # 5786, the fullest sheet
    sc.eq(g, b["sd_chanukah_notice"]["label"],
          "Chanukah starts on Sun. evening. Light at home from 8:04pm, except "
          "on Friday (see below).", "5786 notice")
    sc.eq(g, b["sd_chanukah_es_mincha"]["time"], "18:28", "5786 only Mincha")
    sc.eq(g, b["early_es_ks"]["time"], "19:30", "5786 early Kabbolas Shabbos")
    sc.add(g, "completed by 7:40pm" in b["sd_chanukah_es_early"]["label"]
           and "not before 6:38pm" in b["sd_chanukah_es_early"]["label"],
           f"5786 early sentence: {b['sd_chanukah_es_early']['label']!r}")
    sc.eq(g, b["z_candles_fri"]["time"], "19:46", "5786 candle lighting")
    sc.add(g, "sd_chanukah_motzaei" in b, "5786 lacks the Motzaei Shabbos line")

    b = by_id(week(date(2022, 12, 18)))            # 5783
    sc.eq(g, b["sd_chanukah_es_mincha"]["time"], "18:30", "5783 only Mincha")
    sc.eq(g, b["early_es_ks"]["time"], "19:30", "5783 early Kabbolas Shabbos")

    # Last night, 5782 and 5783: the wording, and the rest of the week ordinary.
    b = by_id(week(date(2021, 12, 5)))
    sc.eq(g, b["sd_chanukah_notice"]["label"],
          "Sun. evening is the last Chanukah lighting. Light at home from 7:55pm.",
          "5782 last-night notice")
    sc.eq(g, (b["weekday_mincha"]["day_spec"], b["weekday_mincha"]["time"]),
          ("Mon.–Thurs.", "19:45"), "5782 Mincha after the last night")
    sc.eq(g, b["weekday_maariv"]["day_spec"], "Mon.–Thurs.", "5782 Maariv after the last night")
    sc.add(g, "sd_chanukah_es_mincha" not in b and "es_mincha" in b,
           "5782 wk2 Friday is not an ordinary Erev Shabbos")


# Printed times the rules knowingly do not reproduce. Checked so that a rule
# change which happens to start matching (or drifts further) is noticed.
RESIDUALS = [
    # 5786 last night: the sheet kept the previous week's 6:25pm for the one
    # remaining Sunday; ten minutes before that Sunday's plag (6:39) is 6:30.
    (date(2025, 12, 21), "sd_chanukah_mincha", "18:25", "18:30"),
]


def check_residuals(sc: Score):
    for sunday, rid, printed, expect in RESIDUALS:
        got = by_id(week(sunday))[rid]["time"]
        sc.add("known_residuals", got == expect,
               f"{sunday} {rid}: engine {got}, was {expect} (sheet printed {printed})")
        print(f"  residual  {sunday} {rid}: sheet {printed}, engine {got}")


# --- 2. every shape of the calendar -----------------------------------------

def _days_of(block: dict, spec: str | None) -> list[date]:
    sunday = date.fromisoformat(block["civil_start"])
    return [sunday + timedelta(days=_SUN_FIRST_ABBR.index(a)) for a in expand_day_spec(spec)]


def check_sweep(sc: Score):
    shapes: set[str] = set()
    for hy in range(5780, 5880):
        k25 = from_hebrew(hy, "Kislev", 25)
        shapes.add(k25.strftime("%a"))
        night1 = k25 - timedelta(days=1)
        first_sunday = night1 - timedelta(days=(night1.weekday() + 1) % 7)
        # the week before, the two or three with nights, and the week after
        for w in range(-1, 4):
            sunday = first_sunday + timedelta(days=7 * w)
            _check_week(sc, sunday, hy)
    sc.eq("sweep_shapes", shapes, {"Sun", "Mon", "Wed", "Thu", "Fri", "Sat"},
          "weekdays 25 Kislev fell on in the sweep")


def _check_week(sc: Score, sunday: date, hy: int):
    shabbos, friday = sunday + timedelta(days=6), sunday + timedelta(days=5)
    blk = week(sunday)
    b = by_id(blk)
    nights = {sunday + timedelta(days=i): luach.chanukah_night(sunday + timedelta(days=i))
              for i in range(7)}
    nights = {d: n for d, n in nights.items() if n}
    weeknights = [d for d in nights if d.weekday() not in (4, 5)]
    tag = f"{sunday} ({hy})"

    sc.eq("sweep_nights", blk["chanukah_nights"],
          {d.isoformat(): n for d, n in sorted(nights.items())}, f"{tag} chanukah_nights")
    sc.add("sweep_notice", ("sd_chanukah_notice" in b) == bool(nights),
           f"{tag}: notice {'missing' if nights else 'printed with no night'}")
    chan_ids = [r for r in b if r.startswith("sd_chanukah")]
    if not nights:
        sc.add("sweep_notice", not chan_ids, f"{tag}: Chanukah lines outside Chanukah {chan_ids}")
        return

    notice = b["sd_chanukah_notice"]["label"]
    first_night = next((d for d, n in nights.items() if n == 1), None)
    sc.add("sweep_notice", ("starts" in notice) == (first_night is not None),
           f"{tag}: 'starts' vs first night: {notice!r}")
    sc.add("sweep_notice", ("except on Friday" in notice) == (friday in nights and bool(weeknights)),
           f"{tag}: Friday clause: {notice!r}")
    last = next((d for d, n in nights.items() if n == 8), None)
    sc.add("sweep_notice", ("last Chanukah lighting" in notice) == (last in weeknights),
           f"{tag}: last-night clause: {notice!r}")

    # -- weeknights: the Chanukah lines cover exactly the nights of lighting,
    # the ordinary lines exactly the other evenings, and nothing twice.
    sun_thu = [sunday + timedelta(days=i) for i in range(5)]
    for chan, plain in (("sd_chanukah_mincha", "weekday_mincha"),
                        ("sd_chanukah_maariv", "weekday_maariv")):
        c = _days_of(blk, b[chan]["day_spec"]) if chan in b else []
        p = _days_of(blk, b[plain]["day_spec"]) if plain in b else []
        sc.eq("sweep_weeknights", c, weeknights, f"{tag} {chan} days")
        sc.eq("sweep_weeknights", sorted(c + p), sun_thu, f"{tag} {chan}+{plain} cover Sun-Thurs once")
    if weeknights:
        m = b["sd_chanukah_mincha"]["time"]
        for d in weeknights:
            plag = ENGINE.plag_hamincha(d, "ceil")
            # Mincha is over by plag (so the shul lights after it), and not so
            # early that the minyan stands waiting for plag to light.
            gap = (plag - _t(d, m)).total_seconds() / 60
            sc.add("sweep_shul_mincha", 8 <= gap <= 20,
                   f"{tag} {d}: Mincha {m} is {gap:.0f} min before plag {plag:%H:%M}")
            sc.add("sweep_shul_maariv", _t(d, "21:00") >= ENGINE.tzeis(d, "ceil"),
                   f"{tag} {d}: 9:00pm Maariv before tzeis")
        home = notice.split("Light at home from ")[1].split("pm")[0]
        hh, mm = home.split(":")
        for d in weeknights:
            sc.add("sweep_home_lighting",
                   _t(d, f"{int(hh) + 12}:{mm}") >= ENGINE.shkia(d, "nearest"),
                   f"{tag} {d}: home lighting {home}pm before shkia")
        late = b.get("holiday_late_maariv")
        sc.add("sweep_weeknights",
               late is None or not set(_days_of(blk, late["day_spec"])) & set(weeknights),
               f"{tag}: summer 9:00pm Maariv doubled on a Chanukah night")

    # -- Friday
    if friday in nights:
        plag = ENGINE.plag_hamincha(friday, "ceil")
        sc.eq("sweep_friday", b["sd_chanukah_es_mincha"]["time"],
              f"{(plag - timedelta(minutes=10)):%H:%M}", f"{tag} only Mincha = plag - 10")
        sc.add("sweep_friday", "es_mincha" not in b and "early_es_mincha" not in b
               and "early_es_candles_from" not in b and "early_es_candles_to" not in b,
               f"{tag}: an ordinary Friday Mincha/candle line survived")
        candles = b["z_candles_fri"]["time"]
        ks = b["early_es_ks"]["time"]
        done = f"{(_t(friday, ks) + timedelta(minutes=10)):%H:%M}"
        sc.add("sweep_friday", done <= candles and done <= "19:40",
               f"{tag}: early lighting done {done} vs candles {candles}")
        sc.add("sweep_friday", int(done[3:]) % 5 == 0
               and done == chanukah.early_lighting_done(candles),
               f"{tag}: early lighting {done} not on a 5-minute mark")
        sc.add("sweep_friday", _t(friday, ks) > plag + timedelta(minutes=30),
               f"{tag}: early Kabbolas Shabbos {ks} leaves no time to light after plag")
        sc.add("sweep_friday", f"completed by {int(done[:2]) - 12}:{done[3:]}pm"
               in b["sd_chanukah_es_early"]["label"], f"{tag}: early sentence time")
        sc.add("sweep_friday", "sd_chanukah_es_regular" in b, f"{tag}: regular sentence missing")
    else:
        sc.add("sweep_friday", "es_mincha" in b and "sd_chanukah_es_mincha" not in b
               and "sd_chanukah_es_early" not in b,
               f"{tag}: Friday without lighting is not an ordinary Erev Shabbos")
    sc.add("sweep_motzaei", ("sd_chanukah_motzaei" in b) == (shabbos in nights),
           f"{tag}: Motzaei Shabbos line vs night")

    # -- what a screen is told for each day: one evening Mincha, and on a
    # Chanukah weeknight one Maariv, the 9:00pm one.
    for i in range(6):
        d = sunday + timedelta(days=i)
        got = day_minyanim(d, engine=ENGINE)
        minchas = [e for e in got if e["label"].startswith("Mincha") and e["time"] > "16:00"]
        want = 1 if (d.weekday() != 4 or d in nights) else 2   # early + regular Friday
        sc.add("sweep_per_day", len(minchas) == want,
               f"{tag} {d:%a %d %b}: {[(e['label'], e['time']) for e in minchas]}")
        if d in weeknights:
            maarivs = [e["time"] for e in got if e["label"].startswith("Maariv")]
            sc.eq("sweep_per_day", maarivs, ["21:00"], f"{tag} {d:%a %d %b} Maariv")


# --- 3. beside the rules -----------------------------------------------------

def check_clipped_starts(sc: Score):
    """A sheet may start on any weekday: nights before it are not its business,
    and the lines must quote only the nights it prints."""
    g = "clipped_start"
    for sunday in (date(2025, 12, 14), date(2026, 12, 6), date(2028, 12, 10)):
        for i in range(7):
            start = sunday + timedelta(days=i)
            try:
                doc = generate(start, sunday + timedelta(days=13), engine=ENGINE)
            except Exception as exc:  # noqa: BLE001 - a crash IS the regression
                sc.add(g, False, f"start {start}: {exc!r}")
                continue
            blk = doc["blocks"][0]
            b = by_id(blk)
            if "sd_chanukah_mincha" in b:
                days = _days_of(blk, b["sd_chanukah_mincha"]["day_spec"])
                sc.add(g, days and min(days) >= start,
                       f"start {start}: shul Mincha covers {days}")
            sc.add(g, all(date.fromisoformat(k) >= start for k in blk["chanukah_nights"]),
                   f"start {start}: nights {blk['chanukah_nights']}")
            if blk["chanukah_nights"] and luach.chanukah_night(start - timedelta(days=1)):
                sc.add(g, "starts" not in b["sd_chanukah_notice"]["label"],
                       f"start {start}: {b['sd_chanukah_notice']['label']!r}")


def check_profiles_and_overrides(sc: Score):
    g = "profiles_overrides"
    sunday = date(2026, 12, 6)
    # No early minyan in the profile set: still one early Mincha (it has to
    # come before the Chanukah candles), and "regular" has nothing to contrast.
    base_only = tuple(p for p in DEFAULT_PROFILES if p.id == "base")
    b = by_id(week(sunday, profiles=base_only))
    sc.add(g, "sd_chanukah_es_mincha" in b and "es_mincha" not in b
           and "sd_chanukah_es_early" not in b, "base-only profiles: Friday shape")
    sc.eq(g, b["sd_chanukah_es_regular"]["label"],
          "Chanukah candle lighting at home: not before 6:33pm, but before "
          "Shabbos candle lighting which is at 7:41pm.", "base-only regular sentence")

    key = f"week:{sunday.isoformat()}|"
    b = by_id(week(sunday, overrides={
        key + "sd_chanukah_notice": {"suppress": True},
        key + "early_es_ks": {"time": "19:20"},
        key + "sd_chanukah_mincha": {"time": "18:30"}}))
    sc.add(g, "sd_chanukah_notice" not in b, "notice not removable")
    sc.eq(g, (b["early_es_ks"]["time"], b["early_es_ks"]["source"]), ("19:20", "override"),
          "edited early Kabbolas Shabbos")
    sc.eq(g, b["sd_chanukah_mincha"]["time"], "18:30", "edited shul Mincha")

    # Every entry still has the full LINE shape the renderers rely on.
    need = {"rule_id", "section", "label", "kind", "day_spec", "date", "time",
            "qualifier", "source"}
    for sunday in (date(2026, 11, 29), date(2026, 12, 6)):
        for e in week(sunday)["entries"]:
            sc.add(g, need <= set(e) and e["rule_id"], f"{sunday} entry shape: {e}")


def check_highlights(sc: Score):
    """The banner and the Shabbos screen read candle lighting from its own
    line — the reason that line was kept on a Chanukah Friday."""
    from .highlights import week_highlights
    h = week_highlights(date(2026, 11, 29), engine=ENGINE)
    candles = [i for i in h["items"] if i["kind"] == "candles"]
    sc.eq("highlights", [(i["date"], i["time"]) for i in candles],
          [("2026-12-04", "19:36")], "candle lighting on Erev Shabbos Chanukah")
    sc.add("highlights", any(c["text"] == "Chanukah" for c in h["chips"]), "Chanukah chip")


def check_late_shacharis(sc: Score):
    g = "late_shacharis"
    # An ordinary week has none: the 9:15 is not a daily minyan.
    b = by_id(week(date(2026, 11, 15)))
    sc.add(g, "shacharis_wk_3" not in b, "ordinary week prints a weekday 9:15am")
    sc.eq(g, week(date(2026, 11, 15))["school_holidays"], [], "school_holidays default")

    def school(sunday, days):
        return week(sunday, overrides={
            f"week:{sunday.isoformat()}|{SCHOOL_HOLIDAYS_KEY}": {"days": days}})

    sunday = date(2026, 12, 13)
    blk = school(sunday, ["Mon.", "Tues.", "Wed.", "Thurs.", "Fri."])
    sc.eq(g, by_id(blk)["shacharis_wk_3"]["day_spec"], "Mon.–Fri.", "whole week")
    sc.eq(g, blk["school_holidays"], ["Mon.", "Tues.", "Wed.", "Thurs.", "Fri."], "echoed back")
    blk = school(sunday, ["Wed.", "2026-12-18", "Sun.", "Shabbos", "nonsense", 7, "2027-01-01"])
    sc.eq(g, by_id(blk)["shacharis_wk_3"]["day_spec"], "Wed., Fri.",
          "abbreviations and ISO dates; Sunday, Shabbos, other weeks and junk ignored")
    sc.add(g, "shacharis_wk_3" not in by_id(school(sunday, [])), "empty list adds a line")
    # Scoped: one week's setting must not leak into the next.
    doc = generate(sunday, sunday + timedelta(days=13), engine=ENGINE, overrides={
        f"week:{sunday.isoformat()}|{SCHOOL_HOLIDAYS_KEY}": {"days": ["Fri."]}})
    wks = [x for x in doc["blocks"] if x["type"] == "week"]
    sc.add(g, "shacharis_wk_3" in by_id(wks[0]) and "shacharis_wk_3" not in by_id(wks[1]),
           "school holidays leaked across weeks")
    # A public holiday davens the Sunday set (which has its own 9:15): marking
    # it a school holiday too must not print the day in both groups.
    sunday = date(2026, 12, 20)                    # Fri. 25 Dec is a public holiday
    b = by_id(school(sunday, ["Thurs.", "Fri."]))
    sc.eq(g, b["shacharis_wk_3"]["day_spec"], "Thurs.", "public holiday not doubled")
    sc.eq(g, b["shacharis_sun_2"]["day_spec"], "Sun., Fri.", "public holiday keeps the Sunday set")
    # The screen for the day gets it like any other minyan.
    got = day_minyanim(date(2026, 12, 11), engine=ENGINE, overrides={
        f"week:2026-12-06|{SCHOOL_HOLIDAYS_KEY}": {"days": ["Fri."]}})
    sc.eq(g, [e["time"] for e in got if e["label"] == "Shacharis"],
          ["06:15", "07:30", "09:15"], "day_minyanim on a school-holiday Friday")

    # Chol HaMoed and 11-21 Tishrei need no setting.
    # (Not Mon. 26 Apr 2027: that is the additional Anzac Day public holiday,
    # which davens the Sunday set.)
    for d, what in ((date(2028, 4, 13), "Chol HaMoed Pesach"),
                    (date(2026, 9, 29), "Chol HaMoed Succos"),
                    (date(2026, 9, 23), "12 Tishrei")):
        got = [e["time"] for e in day_minyanim(d, engine=ENGINE) if e["label"] == "Shacharis"]
        sc.eq(g, got, ["06:15", "07:30", "09:15"], f"{what} ({d})")

    # A profile set saved while the daily "weekday_915" profile existed.
    from .rules import Condition, FixedTime, ScheduleProfile, ScheduleRule, WEEKDAY
    stale = DEFAULT_PROFILES + (ScheduleProfile(
        "weekday_915", "Weekday 9:15am Shacharis", Condition("since", since_date="2026-10-05"),
        (ScheduleRule("shacharis_wk_3", WEEKDAY, "Shacharis", FixedTime("09:15"),
                      day_spec="Mon.–Fri.", after="shacharis_wk_2"),)),)
    blk = week(date(2026, 11, 15), profiles=stale)
    sc.add(g, "shacharis_wk_3" not in by_id(blk) and "weekday_915" not in blk["active_profiles"],
           "a stored weekday_915 profile still prints a daily 9:15am")


def check_tal_umatar(sc: Score):
    g = "tal_umatar"
    # A weeknight start is a note; a Motzaei Shabbos start goes on that
    # Maariv's own line, as the 5781/5782/5787 sheets print it, with no note.
    for sunday, want in ((date(2026, 11, 29), None),                        # 4 Dec is a Friday
                         (date(2021, 11, 28), None),                        # 4 Dec is Shabbos
                         (date(2025, 11, 30), "Thurs. night (4 Dec)"),
                         (date(2027, 12, 5), "Sun. night (5 Dec)")):        # before a leap year
        blk = week(sunday)
        note = next((n for n in blk["notes"] if "Tal U'Matar" in n), "")
        label = by_id(blk)["motzaei_maariv"]["label"]
        if want is None:
            sc.add(g, note == "" and label ==
                   "Motzaei Shabbos, Maariv Change to “v’sein tal u’matar”",
                   f"{sunday}: {note!r} / {label!r}")
        else:
            sc.add(g, note.endswith(f"from Maariv on {want}.")
                   and label == "Motzaei Shabbos, Maariv", f"{sunday}: {note!r} / {label!r}")


def check_rendering(sc: Score):
    g = "rendering"
    from .render_docx import regroup_by_day, render_docx
    from .render_html import render_html, week_items
    ov = {f"week:2026-12-06|{SCHOOL_HOLIDAYS_KEY}": {"days": ["Fri."]}}
    doc = generate(date(2026, 11, 29), date(2026, 12, 12), engine=ENGINE, overrides=ov)
    wk1, wk2 = [x for x in doc["blocks"] if x["type"] == "week"]

    items = week_items(wk2, notes_inline=False)
    kinds = [it[0] for it in items]
    sc.add(g, "noticebox" in kinds and kinds.index("noticebox") < kinds.index("bar"),
           "notice box is not under the zmanim, above the first section")
    sc.add(g, not any(it[0] == "zman" and "Chanukah" in it[1] for it in items),
           "notice printed as a zman row")
    shach = next(it for it in items if it[0] == "line" and it[1].startswith("Shacharis"))
    sc.eq(g, shach[2], "Sun. 8:00am & 9:15am; Mon.–Thurs. 6:15am & 7:30am; "
          "Fri. 6:15am, 7:30am & 9:15am", "Shacharis line, one Friday of school holidays")
    bar = next((it for it in items if it[0] == "barline"), None)
    sc.eq(g, bar, ("barline", "Erev Shabbos Mincha", "(This is the only Mincha)", "6:23pm"),
          "the one Mincha as a single bar-led row")
    order = [it[1] for it in items if it[0] in ("bar", "barline", "subhead")]
    sc.eq(g, order[1:6], ["Shabbos kodesh: Mikeitz", "Erev Shabbos key times",
                          "Erev Shabbos Mincha",
                          "Erev Shabbos early minyan (and essential halachic details)",
                          "Erev Shabbos regular times: candle lighting and davening"],
          "section order on Erev Shabbos Chanukah")

    # regroup_by_day leaves non-overlapping groups exactly as they were.
    plain = [it for it in week_items(wk1, notes_inline=False)
             if it[0] == "line" and it[1].startswith("Shacharis")]
    sc.eq(g, plain[0][2], "Sun. 8:00am & 9:15am; Mon.–Fri. 6:15am & 7:30am",
          "ordinary Shacharis line unchanged")
    groups = [("Sun.", [{"time": "08:00", "qualifier": None}]),
              ("some text", [{"time": "09:00", "qualifier": None}])]
    sc.add(g, regroup_by_day(groups) is groups, "a hand-typed day_spec was regrouped")

    html = render_html(doc)
    sc.add(g, html.count('class="noticebox"') == 2 and html.count("row barline") == 2,
           "classic HTML: notice boxes / bar lines")
    try:
        render_docx(doc)
        ok = True
    except Exception as exc:  # noqa: BLE001
        ok = False
        print("    docx:", repr(exc))
    sc.add(g, ok, "docx export raised")
    try:
        sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
        from service.render_modern import render_modern
        from service.render_whatsapp import render_whatsapp
    except ImportError:
        return                                     # engine-only checkout
    sc.add(g, render_modern(doc).count('class="notice"') == 2, "modern HTML: notices")
    wa = render_whatsapp(doc)
    sc.add(g, "🕎 Chanukah continues. Light at home from 7:58pm" in wa
           and "🌇 Mincha (This is the only Mincha) 6:23pm" in wa
           and "🕎 Mincha and Chanukah candles in shule" in wa
           and "🕯️🕯️ Candle lighting 7:41pm" in wa
           and "*Early minyan*" in wa and "*Regular minyan*" in wa,
           "WhatsApp text for a Chanukah week")
    plain_wa = render_whatsapp(generate(date(2026, 11, 15), date(2026, 11, 21), engine=ENGINE))
    # Two minyanim are always told apart, Chanukah or not; one needs no name.
    sc.add(g, "*Early minyan*" in plain_wa and "*Regular minyan*" in plain_wa
           and "🕎" not in plain_wa, "WhatsApp text for an early-minyan week")
    winter_wa = render_whatsapp(generate(date(2026, 7, 12), date(2026, 7, 18), engine=ENGINE))
    sc.add(g, "minyan*" not in winter_wa, "WhatsApp text for a one-minyan week")


def main() -> int:
    sc = Score()
    check_5787(sc)
    check_archive(sc)
    check_residuals(sc)
    check_sweep(sc)
    check_clipped_starts(sc)
    check_profiles_and_overrides(sc)
    check_highlights(sc)
    check_late_shacharis(sc)
    check_tal_umatar(sc)
    check_rendering(sc)
    ok = sc.report()
    print("\nPASS" if ok else "\nFAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
