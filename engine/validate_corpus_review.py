#!/usr/bin/env python3
"""Regression checks for the email-corpus review, first tranche.

Each check pins one finding of phase0/mining/email-corpus-review/*.md to the
concrete dates it was found on, against what the shul's own sheet printed.
Exits nonzero on any failure.

    python3 -m engine.validate_corpus_review
"""
from __future__ import annotations

import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine import luach  # noqa: E402
from engine.assemble import day_minyanim, generate  # noqa: E402
from engine.highlights import week_highlights  # noqa: E402
from engine.rules import (DEFAULT_PROFILES, Condition, FixedTime,  # noqa: E402
                          ScheduleProfile, ScheduleRule, WEEKDAY, SHABBOS_DAY,
                          ZmanAnchored, upgrade_stored_profiles)
from engine.zmanim import ZmanimEngine  # noqa: E402

ENGINE = ZmanimEngine()
FAILS: list[str] = []
COUNT = 0


def check(group: str, ok: bool, what: str) -> None:
    global COUNT
    COUNT += 1
    if not ok:
        FAILS.append(f"[{group}] {what}")


def eq(group: str, got, want, what: str) -> None:
    check(group, got == want, f"{what}: got {got!r}, want {want!r}")


def sunday_of(d: date) -> date:
    return d - timedelta(days=(d.weekday() + 1) % 7)


def blocks(start: date, end: date | None = None, **kw) -> list[dict]:
    return generate(start, end or start, engine=ENGINE, **kw)["blocks"]


def week(d: date, **kw) -> dict:
    """The whole week block containing `d`."""
    s = sunday_of(d)
    return next(b for b in blocks(s, s + timedelta(days=6), **kw) if b["type"] == "week")


def day(d: date) -> dict:
    return next(b for b in blocks(d) if b["type"] == "day" and b["date"] == d.isoformat())


def ids(block: dict) -> dict[str, dict]:
    return {e["rule_id"]: e for e in block["entries"]}


def early_minyan(d: date) -> bool:
    return any("early minyan" in (e["section"] or "") for e in week(d)["entries"])


# --- 1. Friday Yom Tov followed by Shabbos ---------------------------------

def check_friday_yom_tov():
    g = "1 friday yom tov"
    # (Friday, sheet candle lighting, sheet Maariv). 2027 has no sheet yet:
    # it is the next occurrence (Shavuos 5787) and must have the same shape.
    for d, candles, maariv in ((date(2022, 4, 22), "17:06", "17:50"),   # Shevi'i -> Acharon
                               (date(2026, 5, 22), "16:40", "17:30"),   # Shavuos 1 -> 2
                               (date(2027, 6, 11), "16:35", "17:25")):
        b = ids(day(d))
        check(g, "yt_candles_2nd" not in b and "yt_maariv_2nd" not in b,
              f"{d}: a 'not before tzeis' second-night line on a Friday")
        c = b.get("yt_candles_shabbos", {})
        eq(g, (c.get("time"), c.get("qualifier")), (candles, None), f"{d} candle lighting")
        eq(g, c.get("label"), "Candle lighting (Shabbos & Yom Tov)", f"{d} candle label")
        check(g, c.get("time", "99") < f"{ENGINE.shkia(d, 'floor'):%H:%M}",
              f"{d}: candle lighting is not before shkia")
        eq(g, b.get("yt_maariv_shabbos", {}).get("time"), maariv, f"{d} Maariv")
        # ... and on the public banner / Shabbos screen.
        hl = [i for i in week_highlights(sunday_of(d), engine=ENGINE)["items"]
              if i.get("kind") == "candles" and i.get("date") == d.isoformat()]
        check(g, len(hl) == 1 and hl[0].get("time") == candles
              and hl[0].get("qualifier") is None, f"{d} highlights: {hl}")
    # A weekday second night is untouched: still "not before" tzeis.
    b = ids(day(date(2026, 4, 2)))
    eq(g, (b["yt_candles_2nd"]["time"], b["yt_candles_2nd"]["qualifier"]),
       ("19:26", "not before"), "Thu 2 Apr 2026 second night")
    # Friday Yom Tov into an ordinary Shabbos is untouched too.
    b = ids(day(date(2026, 4, 3)))
    eq(g, (b["yt_candles_shabbos"]["time"], b["yt_candles_shabbos"]["qualifier"]),
       ("18:30", None), "Fri 3 Apr 2026 candle lighting")


# --- 2. Erev Yom Tov on Shabbos --------------------------------------------

def check_erev_yom_tov_on_shabbos():
    g = "2 erev yom tov on shabbos"
    for d, out in ((date(2025, 4, 12), "18:13"),     # Erev Pesach 5785
                   (date(2022, 6, 4), "17:34")):     # Erev Shavuos 5782
        b = ids(day(d))
        c = b.get("erev_yt_candles", {})
        eq(g, (c.get("time"), c.get("qualifier")), (out, "not before"), f"{d} candle lighting")
        eq(g, b.get("erev_yt_maariv", {}).get("time"), out, f"{d} Maariv")
        eq(g, b.get("erev_yt_maariv", {}).get("label"), "Motzaei Shabbos, Maariv (Yom Tov)",
           f"{d} Maariv label")
        check(g, "erev_yt_mincha" not in b and "erev_yt_shkia" not in b,
              f"{d}: a weekday erev-Yom-Tov Mincha/Shkia line on Shabbos")
        w = ids(week(d))
        check(g, "motzaei_maariv" not in w, f"{d}: week block repeats the Motzaei Shabbos Maariv")
        check(g, "shab_mincha" in w, f"{d}: Shabbos Mincha missing from the week block")
        maarivs = [e["time"] for e in day_minyanim(d, engine=ENGINE)
                   if "Maariv" in e["label"]]
        eq(g, maarivs, [out], f"{d} day_minyanim Maariv lines")
        hl = [i for i in week_highlights(sunday_of(d), engine=ENGINE)["items"]
              if i.get("kind") == "candles" and i.get("date") == d.isoformat()]
        check(g, len(hl) == 1 and hl[0].get("time") == out
              and hl[0].get("qualifier") == "not before", f"{d} highlights: {hl}")
    # An ordinary Motzaei Shabbos keeps its Maariv line.
    check(g, "motzaei_maariv" in ids(week(date(2026, 11, 14))), "ordinary week lost Motzaei Maariv")


# --- 3. NSW public holidays -------------------------------------------------

def check_public_holidays():
    g = "3 public holidays"
    h = luach.nsw_public_holidays
    for d in (date(2022, 12, 25), date(2022, 12, 26), date(2022, 12, 27)):
        check(g, d in h(2022), f"{d} is a public holiday (5783 sheet: Sun, Mon & Tues.)")
    check(g, date(2022, 12, 28) not in h(2022), "Wed 28 Dec 2022 is not a holiday")
    for d in (date(2027, 12, 27), date(2027, 12, 28)):
        check(g, d in h(2027), f"{d} substitute day (Christmas Sat, Boxing Day Sun)")
    check(g, date(2026, 12, 28) in h(2026) and date(2026, 12, 29) not in h(2026),
          "2026: Boxing Day on Saturday -> Mon 28 only")
    check(g, date(2023, 12, 27) not in h(2023), "2023: weekday Christmas has no substitute")
    check(g, date(2026, 4, 27) in h(2026), "Mon 27 Apr 2026 additional Anzac Day holiday")
    check(g, date(2027, 4, 26) in h(2027), "Mon 26 Apr 2027 additional Anzac Day holiday")
    check(g, date(2020, 4, 27) not in h(2020), "Mon 27 Apr 2020 was not a holiday")
    check(g, date(2025, 4, 28) not in h(2025), "weekday Anzac Day has no additional day")
    b = ids(week(date(2026, 4, 27)))
    eq(g, b["shacharis_sun_1"]["day_spec"], "Sun. & Mon.", "27 Apr 2026 Sunday Shacharis")
    eq(g, b["shacharis_wk_1"]["day_spec"], "Tues.–Fri.", "27 Apr 2026 weekday Shacharis")
    b = ids(week(date(2022, 12, 27)))
    eq(g, b["shacharis_sun_1"]["day_spec"], "Sun.–Tues.", "25-27 Dec 2022 Sunday Shacharis")


# --- 4. Early Erev Shabbos minyan / halacha shiur season --------------------

def check_seasons():
    g = "4 early minyan season"
    # (Friday, on the sheet?) — the boundary weeks of 2022-2026.
    for d, on in ((date(2023, 3, 17), True), (date(2023, 3, 24), False),    # 6:53 / 6:44
                  (date(2025, 3, 21), True), (date(2025, 3, 28), False),    # 6:47 / 6:38
                  (date(2026, 3, 20), True), (date(2026, 3, 27), False),    # 6:49 / 6:39
                  (date(2022, 3, 25), False), (date(2024, 3, 8), True),
                  (date(2022, 10, 21), False), (date(2022, 10, 28), True),  # Bereishis / Noach
                  (date(2025, 10, 17), False), (date(2025, 10, 24), True),
                  (date(2023, 10, 20), True), (date(2026, 10, 16), True),   # Noach
                  (date(2024, 10, 11), False),                              # Erev Yom Kippur
                  (date(2023, 12, 22), False), (date(2025, 1, 10), False),  # 10 Teves
                  (date(2023, 12, 15), True), (date(2025, 1, 3), True)):
        eq(g, early_minyan(d), on, f"early minyan on Fri {d}")
    g = "4 halacha shiur season"
    for shabbos, on in ((date(2022, 10, 22), False), (date(2022, 10, 29), True),
                        (date(2025, 10, 18), False), (date(2025, 10, 25), True),
                        (date(2026, 4, 4), False),     # Shabbos Chol HaMoed Pesach, DST
                        (date(2026, 3, 28), True),     # last DST Shabbos before it
                        (date(2026, 4, 11), False),    # standard time
                        (date(2026, 10, 3), False)):   # Shemini Atzeres week
        eq(g, "shab_halacha_shiur" in ids(week(shabbos)), on, f"shiur on Shabbos {shabbos}")


# --- 5. 2:00pm Mincha / 9:00pm Maariv ---------------------------------------

def check_summer_extras():
    g = "5 summer extras"
    for d in (date(2025, 12, 30), date(2026, 1, 13), date(2026, 12, 29), date(2027, 1, 12)):
        b = week(d)
        times = [e["time"][:5] for e in b["entries"] if e["section"] == "Davening times during the week"]
        check(g, "14:00" not in times and "21:00" not in times
              and "summer_holidays" not in b["active_profiles"],
              f"week of {d}: summer 2:00pm Mincha / 9:00pm Maariv printed")
    # Chanukah's own 9:00pm Maariv is a different line and stays.
    eq(g, ids(week(date(2026, 12, 8))).get("sd_chanukah_maariv", {}).get("time"), "21:00",
       "Chanukah 9:00pm Maariv")
    # The 2:00pm Mincha is still there for an operator to switch on.
    on = tuple(ScheduleProfile(p.id, p.name, Condition("always"), p.rules)
               if p.id == "summer_holidays" else p for p in DEFAULT_PROFILES)
    eq(g, ids(week(date(2026, 6, 16), profiles=on)).get("holiday_early_mincha", {}).get("time"),
       "14:00", "2:00pm Mincha when the profile is switched on")
    # A profile set stored with the superseded defaults is brought up to date;
    # anything the operator changed is left alone.
    old = (
        ScheduleProfile("base", "b", Condition("always"), (
            ScheduleRule("shab_mincha", SHABBOS_DAY, "Mincha",
                         ZmanAnchored("shkia", "shabbos", -18, rounding="nearest",
                                      grid=5, grid_rounding="nearest")),)),
        ScheduleProfile("early_erev_shabbos", "e",
                        Condition("zman", zman="plag_hamincha", op=">=", time="17:50"), ()),
        ScheduleProfile("summer_holidays", "s",
                        Condition("date_range", start_md="12-14", end_md="01-27"), (
            ScheduleRule("holiday_early_mincha", WEEKDAY, "Mincha", FixedTime("14:00"),
                         day_spec="Sun.–Thurs."),
            ScheduleRule("holiday_late_maariv", WEEKDAY, "Maariv", FixedTime("21:00"),
                         day_spec="Sun.–Thurs."))),
    )
    up = {p.id: p for p in upgrade_stored_profiles(old)}
    new = {p.id: p for p in DEFAULT_PROFILES}
    eq(g, up["early_erev_shabbos"].condition, new["early_erev_shabbos"].condition,
       "stored early-minyan condition upgraded")
    eq(g, up["summer_holidays"].condition.type, "never", "stored summer window upgraded")
    eq(g, [r.id for r in up["summer_holidays"].rules], ["holiday_early_mincha"],
       "stored 9:00pm Maariv dropped")
    eq(g, up["base"].rules[0].timing.anchor, "candle_lighting", "stored Shabbos Mincha upgraded")
    mine = (ScheduleProfile("summer_holidays", "s",
                            Condition("date_range", start_md="06-01", end_md="06-30"),
                            old[2].rules),)
    eq(g, upgrade_stored_profiles(mine), mine, "an operator's own window is left alone")
    eq(g, upgrade_stored_profiles(DEFAULT_PROFILES), DEFAULT_PROFILES, "defaults are a fixed point")


# --- 6. Rosh Chodesh / Nittel wording ---------------------------------------

def note(d: date, startswith: str) -> str:
    return next((n for n in week(d)["notes"] if n.startswith(startswith)), "")


def check_wording():
    g = "6 wording"
    eq(g, note(date(2026, 11, 10), "Rosh Chodesh"),
       "Rosh Chodesh: from Mon. night to Wed. evening.", "Rosh Chodesh Kislev 5787")
    eq(g, note(date(2022, 5, 2), "Rosh Chodesh"),
       "Rosh Chodesh: from Motzaei Shabbos to Mon. evening.", "Rosh Chodesh Iyar 5782")
    eq(g, note(date(2026, 4, 17), "Rosh Chodesh"),
       "Rosh Chodesh: from Thurs. night to the end of Shabbos.", "Rosh Chodesh Iyar 5786")
    for d in (date(2022, 5, 2), date(2026, 5, 17), date(2024, 12, 31), date(2022, 12, 24)):
        for n in week(d)["notes"]:
            check(g, "Shabbos night" not in n and "afternoon" not in n, f"{d}: {n!r}")
    check(g, note(date(2022, 12, 24), "Nittel").startswith("Nittel (Motzaei Shabbos):"),
          f"Nittel 2022: {note(date(2022, 12, 24), 'Nittel')!r}")
    check(g, note(date(2025, 12, 24), "Nittel").startswith("Nittel (Wed. night):"),
          "Nittel 2025")


# --- 7. Selichos start -------------------------------------------------------

def check_selichos():
    g = "7 selichos"
    eq(g, luach.elul_selichos_shabbos(5785), date(2025, 9, 13), "5785 first Selichos (RH Tue)")
    eq(g, luach.last_shabbos_of_elul(5785), date(2025, 9, 20), "5785 last Shabbos of Elul")
    eq(g, luach.elul_selichos_shabbos(5782), date(2022, 9, 17), "5782 first Selichos (RH Mon)")
    for hy, d in ((5784, date(2024, 9, 28)), (5786, date(2026, 9, 5)), (5783, date(2023, 9, 9))):
        eq(g, luach.elul_selichos_shabbos(hy), d, f"{hy} first Selichos")
        eq(g, luach.last_shabbos_of_elul(hy), d, f"{hy} last Shabbos of Elul")
    # Week of 14-20 Sep 2025: Selichos Mon-Fri 5:50 / 7:00, none on the Sunday.
    b = week(date(2025, 9, 15))
    e = ids(b)
    eq(g, (e.get("sd_selichos_1", {}).get("day_spec"), e.get("sd_selichos_1", {}).get("time")),
       ("Mon.–Fri.", "05:50"), "15-19 Sep 2025 first Selichos")
    eq(g, e.get("sd_selichos_2", {}).get("time"), "07:00", "15-19 Sep 2025 second Selichos")
    # ... and its Shabbos (20 Sep) is the last of Elul: Tehillim, 10:10, the
    # molad and the note, but no Selichos night.
    check(g, "shab_tehillim_selichos" in e and "shab_shacharis_selichos" in e
          and "shab_chassidus" not in e, "20 Sep 2025 Shabbos morning")
    check(g, "selichos_farbrengen" not in e and "selichos_goral" not in e,
          "20 Sep 2025 has no first-Selichos lines")
    check(g, (b["molad"] or "").startswith("Molad for Tishrei 5786"), "20 Sep 2025 molad")
    check(g, any(n.startswith("We do not bench") for n in b["notes"])
          and not any("Goral" in n for n in b["notes"]), "20 Sep 2025 notes")
    # The Shabbos before (13 Sep) is an ordinary Shabbos with the Selichos night.
    b = week(date(2025, 9, 13))
    e = ids(b)
    check(g, "selichos_farbrengen" in e and "selichos_goral" in e, "13 Sep 2025 Selichos night")
    check(g, "shab_chassidus" in e and "shab_shacharis" in e
          and "shab_tehillim_selichos" not in e, "13 Sep 2025 Shabbos morning is ordinary")
    check(g, b["molad"] is None and any("Goral" in n for n in b["notes"])
          and not any(n.startswith("We do not bench") for n in b["notes"]), "13 Sep 2025 notes")
    # Sunday 21 Sep 2025: Selichos 7:30 / 8:45 before the Sunday Shacharis.
    e = ids(week(date(2025, 9, 21)))
    eq(g, (e.get("sd_selichos_sun_1", {}).get("time"), e.get("sd_selichos_sun_2", {}).get("time")),
       ("07:30", "08:45"), "Sun 21 Sep 2025 Selichos")
    got = [(x["label"], x["time"]) for x in day_minyanim(date(2025, 9, 22), engine=ENGINE)
           if x["label"] in ("Selichos", "Shacharis")]
    eq(g, got, [("Selichos", "05:30"), ("Shacharis", "06:15"),
                ("Selichos", "06:30"), ("Shacharis", "07:30")], "Erev RH Mon 22 Sep 2025")
    # Unaffected years: 2026 (RH Shabbos) — Sunday none, Mon-Thurs, Fri Erev RH.
    e = ids(week(date(2026, 9, 7)))
    eq(g, e.get("sd_selichos_1", {}).get("day_spec"), "Mon.–Thurs.", "Sep 2026 Selichos days")
    check(g, "sd_selichos_sun_1" not in e and "selichos_goral" not in e, "Sep 2026 Sunday")
    check(g, "selichos_goral" in ids(week(date(2026, 9, 5))), "5 Sep 2026 Selichos night")


# --- 8. Shabbos Mincha -------------------------------------------------------

def check_shabbos_mincha():
    g = "8 shabbos mincha"
    # (Shabbos, sheet Mincha, sheet halacha shiur or None)
    for d, mincha, shiur in ((date(2025, 10, 18), "18:50", None),       # 5786 wk 04
                             (date(2025, 12, 13), "19:40", "19:10"),    # wk 11-13
                             (date(2026, 7, 18), "16:45", None),        # wk 41-44
                             (date(2026, 7, 25), "16:50", None),
                             (date(2020, 4, 25), "17:05", None),
                             (date(2023, 4, 22), "17:10", None),
                             (date(2023, 5, 6), "16:55", None),
                             (date(2024, 5, 18), "16:45", None),
                             (date(2026, 11, 14), "19:15", "18:45")):
        e = ids(week(d))
        fri = ENGINE.candle_lighting(d - timedelta(days=1))
        m = fri.hour * 60 + fri.minute
        want = 5 * round(m / 5)
        got = e["shab_mincha"]["time"]
        eq(g, got, f"{want // 60:02d}:{want % 60:02d}", f"{d} = Friday candles to 5 min")
        eq(g, e["shab_mincha"]["date"], d.isoformat(), f"{d} Mincha belongs to Shabbos")
        eq(g, got, mincha, f"{d} Shabbos Mincha (sheet)")
        eq(g, e.get("shab_halacha_shiur", {}).get("time"), shiur, f"{d} halacha shiur (sheet)")
        if "shab_halacha_shiur" in e:
            gm = int(got[:2]) * 60 + int(got[3:])
            sm = int(e["shab_halacha_shiur"]["time"][:2]) * 60 + int(e["shab_halacha_shiur"]["time"][3:])
            eq(g, gm - sm, 30, f"{d} halacha shiur is Mincha - 30")
    # Printed on a Shabbos whose Friday was Yom Tov (no Erev Shabbos section).
    check(g, "shab_mincha" in ids(week(date(2026, 4, 4))), "Shabbos Chol HaMoed Pesach 5786 Mincha")
    got = [x["time"] for x in day_minyanim(date(2026, 11, 14), engine=ENGINE)
           if x["label"].startswith("Mincha")]
    eq(g, got, ["19:15"], "day_minyanim Shabbos Mincha")
    check(g, not any(x["label"].startswith("Mincha") and x["time"] == "19:15"
                     for x in day_minyanim(date(2026, 11, 13), engine=ENGINE)),
          "Shabbos Mincha leaked onto Friday")


# --- 9. Pirkei Avos ----------------------------------------------------------

def check_pirkei_avos():
    g = "9 pirkei avos"
    pa = luach.pirkei_avos
    for d, want in ((date(2022, 7, 30), (2,)), (date(2022, 8, 6), None),     # 9 Av on Shabbos
                    (date(2022, 8, 13), (3,)), (date(2022, 8, 20), (4,)),
                    (date(2022, 8, 27), (5,)), (date(2022, 9, 3), (6,)),
                    (date(2022, 9, 10), (1, 2)), (date(2022, 9, 17), (3, 4)),
                    (date(2025, 7, 26), (2,)), (date(2025, 8, 2), None),     # 8 Av on Shabbos
                    (date(2025, 8, 23), (5,)), (date(2025, 8, 30), (6,)),
                    (date(2025, 9, 6), (1, 2)), (date(2025, 9, 13), (3, 4)),
                    (date(2024, 8, 10), (3,)), (date(2026, 7, 18), (2,))):   # ordinary Chazon
        eq(g, pa(d), want, f"{d}")
    eq(g, ids(week(date(2025, 8, 30)))["shab_mincha"]["label"],
       "Mincha, Pirkei Avos 6, Seder Nigunim", "Shoftim 5785 label")


# --- 10 / 11. Tisha b'Av ------------------------------------------------------

def check_av():
    g = "10 erev 9 av mincha"
    for erev in (date(2020, 7, 29), date(2024, 8, 12), date(2026, 7, 22)):
        e = ids(week(erev)).get("sd_erev_av9_mincha", {})
        eq(g, (e.get("time"), e.get("date")), ("15:45", erev.isoformat()), f"{erev}")
    check(g, "sd_erev_av9_mincha" not in ids(week(date(2025, 8, 3))), "Shabbos erev: none")
    g = "11 sunday 9 av"
    for d in (date(2022, 8, 7), date(2025, 8, 3)):
        got = [x["time"] for x in day_minyanim(d, engine=ENGINE) if x["label"] == "Shacharis"]
        eq(g, got, ["09:00 followed by Kinos"], f"{d} Shacharis")
        e = ids(week(d))
        check(g, "shacharis_sun_1" not in e and "shacharis_sun_2" not in e,
              f"{d}: Sunday Shacharis pair still printed")
        eq(g, e["shacharis_wk_1"]["day_spec"], "Mon.–Fri.", f"{d} weekday Shacharis")
    # A weekday 9 Av leaves the Sunday pair alone.
    e = ids(week(date(2026, 7, 23)))
    eq(g, (e["shacharis_sun_1"]["day_spec"], e["shacharis_sun_2"]["time"]), ("Sun.", "09:15"),
       "2026 Sunday Shacharis")


# --- 12 / 13. December --------------------------------------------------------

def check_december():
    g = "12 tal umatar"
    b = week(date(2026, 12, 5))
    eq(g, ids(b)["motzaei_maariv"]["label"],
       "Motzaei Shabbos, Maariv Change to “v’sein tal u’matar”", "5 Dec 2026 label")
    eq(g, ids(b)["motzaei_maariv"]["time"], "20:38", "5 Dec 2026 Maariv time")
    check(g, not any("Tal U'Matar" in n for n in b["notes"]), "5 Dec 2026: top note still printed")
    b = week(date(2025, 12, 4))
    eq(g, ids(b)["motzaei_maariv"]["label"], "Motzaei Shabbos, Maariv", "Dec 2025 label")
    check(g, any("Thurs. night (4 Dec)" in n for n in b["notes"]), "Dec 2025 note")
    g = "13 erev shabbos chanukah"
    for fri, plag, candles in ((date(2026, 12, 4), "6:28pm", "7:36pm"),
                               (date(2026, 12, 11), "6:33pm", "7:41pm"),
                               (date(2025, 12, 19), "6:38pm", "7:46pm")):
        eq(g, ids(week(fri))["sd_chanukah_es_regular"]["label"],
           f"Chanukah candle lighting at home: not before {plag}, but before regular "
           f"Shabbos candle lighting which is at {candles}.", f"{fri}")


# --- 14. Erev Yom Kippur on Friday -------------------------------------------

def check_erev_yom_kippur_friday():
    g = "14 erev yom kippur friday"
    d = date(2024, 10, 11)
    b = ids(day(d))
    eq(g, b["erev_yk_mincha"]["label"], "Early Mincha followed by lekach", "early Mincha")
    eq(g, (b["erev_yt_candles"]["label"], b["erev_yt_candles"]["time"]),
       ("Candle lighting (Shabbos & Yom HaKippurim); Fast begins", "18:47"), "candle lighting")
    eq(g, b["erev_yt_shkia"]["time"], "19:05", "shkia")
    eq(g, b["erev_yk_kol_nidrei"]["time"], "19:15", "Kol Nidrei")
    eq(g, [b[r]["time"] for r in ("shacharis_wk_1", "shacharis_wk_2")], ["06:15", "07:30"],
       "Shacharis re-homed to the day")
    w = ids(week(d))
    for rid in ("es_mincha", "es_kabbolas_shabbos", "z_candles_fri", "early_es_mincha"):
        check(g, rid not in w, f"week block still prints {rid}")
    labels = [x["label"] for x in day_minyanim(d, engine=ENGINE)]
    check(g, "Kol Nidrei, followed by a drosha" in labels and "Mincha" not in labels
          and not any("Kabbolas Shabbos" in l for l in labels), f"day_minyanim: {labels}")
    hl = [i for i in week_highlights(sunday_of(d), engine=ENGINE)["items"]
          if i.get("kind") == "candles"]
    check(g, len(hl) == 1 and hl[0].get("time") == "18:47", f"highlights: {hl}")
    # A weekday Erev Yom Kippur, and an ordinary Friday bringing in Yom Tov, are untouched.
    eq(g, ids(day(date(2026, 9, 20)))["erev_yt_candles"]["label"],
       "Candle lighting (Yom HaKippurim); Fast begins", "Erev YK 2026 label")
    w = ids(week(date(2026, 9, 11)))
    check(g, "es_kabbolas_shabbos" in w and "z_candles_fri" in w
          and not any(b["type"] == "day" and b["date"] == "2026-09-11"
                      for b in blocks(date(2026, 9, 6), date(2026, 9, 12))),
          "Friday Erev Rosh Hashana 2026 still lives in the week block")


# --- 15. Public holiday that is Yom Tov --------------------------------------

def check_public_holiday_yom_tov():
    g = "15 public holiday on yom tov"
    for d in (date(2026, 4, 3), date(2023, 4, 7), date(2020, 4, 10)):   # Good Friday = 2nd day Pesach
        check(g, not any("public holiday" in n for n in week(d)["notes"]
                         if f" {d.day} Apr" in n), f"{d}: public-holiday note on a Yom Tov")
    # Easter Monday in Chol HaMoed is still announced.
    check(g, any("Mon. 6 Apr is a public holiday" in n for n in week(date(2026, 4, 6))["notes"]),
          "Mon 6 Apr 2026 note")


def check_rendering():
    """The renderers take every reshaped block without complaint."""
    g = "rendering"
    from engine.render_html import render_html
    for a, b in ((date(2022, 4, 17), date(2022, 4, 23)), (date(2026, 5, 17), date(2026, 5, 23)),
                 (date(2025, 4, 6), date(2025, 4, 13)), (date(2024, 10, 6), date(2024, 10, 12)),
                 (date(2025, 9, 14), date(2025, 9, 27)), (date(2025, 8, 3), date(2025, 8, 9)),
                 (date(2026, 11, 29), date(2026, 12, 12))):
        try:
            html = render_html(generate(a, b, engine=ENGINE))
            check(g, len(html) > 1000, f"{a}..{b}: empty render")
        except Exception as exc:  # noqa: BLE001
            check(g, False, f"{a}..{b}: {type(exc).__name__}: {exc}")


def main() -> int:
    for fn in (check_friday_yom_tov, check_erev_yom_tov_on_shabbos, check_public_holidays,
               check_seasons, check_summer_extras, check_wording, check_selichos,
               check_shabbos_mincha, check_pirkei_avos, check_av, check_december,
               check_erev_yom_kippur_friday, check_public_holiday_yom_tov, check_rendering):
        fn()
    for f in FAILS:
        print("  FAIL", f)
    print(f"\n{COUNT - len(FAILS)}/{COUNT} checks")
    print("PASS" if not FAILS else "FAIL")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
