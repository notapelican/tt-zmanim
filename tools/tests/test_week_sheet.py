"""The reader has to cope with layouts that change from sheet to sheet, so these
use short made-up sheets in the styles that have turned up."""
from datetime import date

import pytest

from tools import week_sheet as w

ORDINARY = """
The week of Parshas Shemos:
17–23 Teves 5787 (27 Dec. ’26 – 2 Jan. ’27)
Shkia Sun.-Thurs. ........ 8:08pm
Davening times during the week
Shacharis ....... Sun. 8:00am & 9:15am;
            Mon.–Thurs. 7:30am & 9:15am; Fri. 8:00am & 9:15am
Mincha ....... Sun.–Thurs. 7:58pm
Erev Shabbos early minyan (and essential halachic details)
• Mincha ....... 6:22pm
Erev Shabbos regular times: candle lighting and davening
Mincha ....... 8.01pm
Shabbos Day and Motzaei Shabbos
Chassidus ....... 9.15am
"""
WEEK = date(2026, 12, 27)


def read(text, week=WEEK):
    items, unplaced, notes, covered = w.read_sheet(w.tidy(text), week)
    found = {(d.isoformat(), i.key): [t for t, _ in i.times] for i in items for d in i.dates}
    return found, unplaced, covered


def test_ordinary_week_over_two_lines_and_two_years():
    found, unplaced, covered = read(ORDINARY)
    assert unplaced == [] and len(covered) == 7
    assert found["2026-12-27", "shacharis"] == [480, 555]
    assert found["2026-12-31", "shacharis"] == [450, 555]
    assert found["2027-01-01", "early mincha"] == [18 * 60 + 22]
    assert found["2027-01-01", "mincha"] == [20 * 60 + 1]
    assert found["2027-01-02", "chassidus"] == [555]


def test_sheet_wins_and_false_holiday_note_goes():
    doc, report, stats = w.check([w.tidy(ORDINARY)], WEEK)
    week = doc["blocks"][0]
    shacharis = [(e["day_spec"], e["time"]) for e in week["entries"]
                 if e["label"] == "Shacharis"]
    assert shacharis == [("Sun., Fri.", "08:00"), ("Sun., Fri.", "09:15"),
                         ("Mon.–Thurs.", "07:30"), ("Mon.–Thurs.", "09:15")]
    assert not any(n.startswith("Mon. 28 Dec") for n in week["notes"])
    assert any(n.startswith("Fri. 1 Jan") for n in week["notes"])


def test_days_under_their_own_headings():
    found, unplaced, _ = read("""
Tzom Gedaliah: 3 Tishrei (Mon. 14 Sept.)
Shacharis with Selichos 5:55am & 7:00am
Maariv and end of Fast 6:14pm
4–7 Tishrei (Tues. 15 to Fri. 18 Sept.)
Shacharis (Tues.–Fri.) 6:15am & 7:30am
Mincha (Tues.–Thurs.) 5:35pm
""", date(2026, 9, 13))
    assert unplaced == []
    assert found["2026-09-14", "shacharis"] == [355, 420]
    assert found["2026-09-14", "fast ends"] == [18 * 60 + 14]
    assert ("2026-09-18", "shacharis") in found and ("2026-09-18", "mincha") not in found


def test_heading_that_runs_from_evening_to_next_day():
    found, _, _ = read("""
Shavuos: Erev, 1st night & 1st day: 5–6 Sivan 5786
(Thurs. 21 & Fri 22 May ’26)
Candle lighting (Yom Tov) ..... 4:41pm
Mincha ..... 4:50pm
Shacharis (Aseres Hadibros approx 11:15am)2 ..... 10:00am
Mincha ..... 4:30pm
""", date(2026, 5, 17))
    assert found["2026-05-21", "mincha"] == [16 * 60 + 50]
    assert found["2026-05-22", "shacharis"] == [600]
    assert found["2026-05-22", "mincha"] == [16 * 60 + 30]


def test_slips_in_a_heading_date():
    assert len(w.heading_dates("14–20 Marcheshvan 5787 (23–31 Oct. '26)", date(2026, 10, 25))[0]) == 7
    days = w.heading_dates("Chol Hamoed: 17–20 Tishrei (Mon.–Thurs. 21 Sept.–1 Oct)", date(2026, 9, 27))[0]
    assert (days[0], len(days)) == (date(2026, 9, 28), 4)


@pytest.mark.parametrize("line", [
    "Shacharis ..... Sun. 8:000am, 9:15am; Mon.–Fri. 6:15am",
    "Maariv ..... Sun. TBA; Mon.–Thurs. 9:00pm",
    "Mincha ..... 7:00pm",                       # which day?
    "Mincha ..... 5:30pm EST",
])
def test_unclear_lines_are_reported(line):
    _, unplaced, _ = read(f"(27 Dec. ’26 – 2 Jan. ’27)\n{line}\n")
    assert len(unplaced) == 1


def test_heading_date_that_contradicts_itself_is_reported():
    _, unplaced, _ = read("(27 Dec. ’26 – 2 Jan. ’27)\nErev Yom Tov (Mon. 30 Dec.)\nMincha 7:00pm\n")
    assert "doesn't add up" in unplaced[0]


def test_date_in_a_sentence_is_not_a_heading():
    found, _, _ = read("(27 Dec. ’26 – 2 Jan. ’27)\nThe shul office is closed on 30 Dec for repairs\nMincha Sun.–Thurs. 7:58pm\n")
    assert ("2026-12-28", "mincha") in found


def test_likely_typo_is_not_copied():
    text = ORDINARY.replace("Sun.–Thurs. 7:58pm", "Sun.–Thurs. 7:58am").replace("8:08pm", "9:08pm")
    doc, report, stats = w.check([w.tidy(text)], WEEK)
    assert stats["doubtful"] == 10          # Mincha and Shkia, five days each
    times = {e["label"]: e["time"] for e in doc["blocks"][0]["entries"] if e.get("day_spec") == "Sun.–Thurs."}
    assert times["Mincha"] > "19:00" and times["Shkia"] < "20:30"


def test_correction_replaces_only_what_it_lists():
    fix = "(27 Dec. ’26 – 2 Jan. ’27)\nMincha Sun.–Thurs. 7:45pm\n"
    doc, _, _ = w.check([w.tidy(ORDINARY), w.tidy(fix)], WEEK)
    week = doc["blocks"][0]["entries"]
    assert [e["time"] for e in week if e["label"] == "Mincha" and e.get("day_spec")] == ["19:45"]
    assert ("Mon.–Thurs.", "07:30") in [(e["day_spec"], e["time"]) for e in week]


def test_wrong_week_stops():
    with pytest.raises(SystemExit) as stop:
        w.check([w.tidy(ORDINARY)], date(2027, 1, 10))
    assert stop.value.code == 2
