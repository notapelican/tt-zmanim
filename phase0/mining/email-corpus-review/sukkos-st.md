# Findings: sukkos-st (day after Yom Kippur → first weeks after Simchas Torah)

Sheets read: Tishrei Times 5783, 5784, 5785, 5786, 5787-TT; weekly sheets 5781 wk 06–08, 5782 wk 06,
5783 wk 04–06, 5784 wk 05–07, 5785 wk 05–07, 5786 wk 04, 5786 wk 05–07, 5787 wk 05–07 (+ 5787 wk 08–10 for one cross-check).
Engine: `tools/dump.py` over each year's range; zmanim from `engine/zmanim.py`.
No Tishrei sheet exists for 5781/5782 (COVID), so yom-tov evidence is 5783–5787 only.

Calendar shapes covered

| Year | Sukkos d1 | Shape | DST start | Labour Day (PH) |
|---|---|---|---|---|
| 5783 (2022) | Mon 10 Oct | YT Mon–Tue; Shabbos Chol Hamoed 15 Oct; Hoshana Rabba Sun; SA/ST Mon–Tue | Sun 2 Oct (7 Tishrei, before Sukkos) | Mon 3 Oct (8 Tishrei) |
| 5784 (2023) | **Shabbos** 30 Sep | YT Shab–Sun; no Shabbos Chol Hamoed; Hoshana Rabba Fri; SA Shab, ST Sun | **Sun 1 Oct = Sukkos day 2** | Mon 2 Oct (Chol Hamoed) |
| 5785 (2024) | Thu 17 Oct | YT Thu–Fri into Shabbos Chol Hamoed (eruv tavshilin ×2); Hoshana Rabba Wed; ST Fri into Shabbos Bereishis | Sun 6 Oct (before) | Mon 7 Oct (5 Tishrei) |
| 5786 (2025) | Tue 7 Oct | YT Tue–Wed; Shabbos Chol Hamoed 11 Oct; Hoshana Rabba Mon; SA/ST Tue–Wed | Sun 5 Oct (13 Tishrei) | Mon 6 Oct = **Erev Sukkos** |
| 5787 (2026) | **Shabbos** 26 Sep | same shape as 5784; Hoshana Rabba Fri; SA Shab 3 Oct, ST Sun 4 Oct | **Sun 4 Oct = Simchas Torah** | Mon 5 Oct = Isru Chag |

Zmanim quoted below are engine values (shkia nearest; "tzeis" = weekday tzeis, ceil; "tzShab" = `tzeis_shabbos`).

---

## 1. Evidence tables

### 1.1 Daylight-saving change that falls ON yom tov (5784, 5787) — the shul stays on standard time

| Year | Day | Sheet (verbatim) | Engine |
|---|---|---|---|
| 5784 | Sun 1 Oct 2023, Sukkos day 2 | Boxed NOTE before Sukkos: "We are staying in Eastern Standard Time until after the end of 2nd day Sukkos, when clocks can be changed to Daylight Saving Time." Heading "Succos Day 2: 16 Tishrei (Sun 1 Oct) Eastern Standard Times"; "Shacharis followed by Musaf 10:00am EST", "Mincha 5:45pm EST", "Maariv 6:35pm EST". Then "General times for the remainder of the week (Daylight Saving times)" with zmanim "Mon-Fri"; Chol Hamoed heading ends "DST". | Shacharis 10:00am, Mincha 6:47pm, Yom Tov ends 7:35pm — all DST clock, no EST marking; weekly zmanim "Sun.–Fri."; note says "All times printed are clock times for the day they refer to." |
| 5787 | Sun 4 Oct 2026, Simchas Torah | NOTE: "Daylight Saving Time (DST) starts overnight, but the times below for Simchas Torah have been kept in Eastern Standard Time (EST). If your watch or clock changes to DST overnight automatically, add 1 hour to the Simchas Torah EST times below." Every Simchas Torah line carries "EST": "Shacharis including Birchas Kohanim 10:00am EST", "Kiddush, then Hakafos, Krias haTorah, Musaf approx 11:00am EST", "Mincha followed by farbrengen & niggunim of the Rebbeim 5:30pm EST", "Shkia 6:00pm EST", "Maariv and end of Yom Tov 6:37pm EST". Then "General times for the week ahead (Daylight Saving times)", zmanim "Mon.-Fri.". | Shacharis 10:00am, Kiddush/Hakafos 11:00am, Mincha 6:50pm, Yom Tov ends 7:37pm — DST clock. |

Consequence: the engine's fixed-clock lines (Shacharis 10:00, Hakafos 11:00) are **one real hour earlier** than the shul's
(10:00am DST = 9:00am EST; the shul davens at 10:00 EST = 11:00 DST). Zman-derived lines are the same instant but shown on the other clock.
In 5783/5785/5786 DST began on an ordinary weekday-Sunday before Sukkos and the sheet simply switched (header line
"Daylight Saving Time starts Sun. 5 Oct. Adjust clocks forward 1 hr." 5786; similar 5785/5783).

### 1.2 Yom-tov-day Mincha (weekday yom tov, no farbrengen attached)

| Year | Date | Day | Sheet | shkia | offset | Engine (`yt_mincha` = shkia−10, unrounded) |
|---|---|---|---|---|---|---|
| 5783 | Mon 10 Oct 22 | Sukkos 1 | "Mincha followed by Kinus Torah part 1 6:50pm" | 7:04 | −14 | 6:54 |
| 5783 | Tue 11 Oct 22 | Sukkos 2 | "Mincha 6:55pm" | 7:05 | −10 | 6:55 |
| 5783 | Mon 17 Oct 22 | Shemini Atzeres | "Mincha followed by Tahalucha 7:00pm" | 7:10 | −10 | 7:00 |
| 5784 | Sun 1 Oct 23 | Sukkos 2 | "Mincha 5:45pm EST" | 5:57 EST | −12 | 6:47 DST (=5:47 EST) |
| 5785 | Thu 17 Oct 24 | Sukkos 1 | "Mincha followed by Kinus Torah part 1 6:55pm" | 7:10 | −15 | 7:00 |
| 5785 | Fri 18 Oct 24 | Sukkos 2 → Shabbos | "Mincha 7:00pm" (candles 6:53) | 7:11 | −11 | 7:01 |
| 5785 | Thu 24 Oct 24 | Shemini Atzeres | "Mincha followed by Tahalucha 7:05pm" | 7:16 | −11 | 7:06 |
| 5785 | Fri 25 Oct 24 | Simchas Torah → Shabbos | "Mincha 7:05pm" (candles 6:59) | 7:17 | −12 | 7:07 |
| 5786 | Tue 7 Oct 25 | Sukkos 1 | "Mincha followed by Kinus Torah part 1 6:50pm" | 7:02 | −12 | 6:52 |
| 5786 | Wed 8 Oct 25 | Sukkos 2 | "Mincha 6:50pm" | 7:03 | −13 | 6:53 |
| 5786 | Tue 14 Oct 25 | Shemini Atzeres | "Mincha 6:55pm" (no "Tahalucha" this year) | 7:08 | −13 | 6:58 |
| 5786 | Wed 15 Oct 25 | Simchas Torah | "Mincha 6:55pm" (no farbrengen wording) | 7:08 | −13 | 6:58 |
| 5787 | Sun 27 Sep 26 | Sukkos 2 | "Mincha 5:45am" [typo for pm] | 5:55 | −10 | 5:45 |

`floor5(shkia − 10)` reproduces 12 of 13 (miss: 5785 Sukkos 1, sheet 5 min earlier). The engine's unrounded shkia−10 matches only 3 of 13.
In 5786 the gabbai also used a single Mincha time for the whole week including the yom-tov days (6:50 all of 5–10 Oct; 6:55 all of 12–15 Oct).

### 1.3 Yom tov that IS Shabbos — Mincha

| Year | Date | Day | Sheet | shkia | Shabbos rule round5(shkia−18) | Engine |
|---|---|---|---|---|---|---|
| 5784 | 30 Sep 23 | Sukkos 1 | "Mincha followed by Kinus Torah 5.40pm" | 5:57 | 5:40 ✓ | 5:47 |
| 5784 | 7 Oct 23 | Shemini Atzeres | "Mincha followed by Tahalucha 6:45pm" | 7:02 | 6:45 ✓ | 6:52 |
| 5787 | 26 Sep 26 | Sukkos 1 | "Mincha followed by Kinus Torah 5.35pm" | 5:54 | 5:35 ✓ | 5:44 |
| 5787 | 3 Oct 26 | Shemini Atzeres | "Mincha followed by Tahalucha 5:45pm" | 5:59 | 5:40 ✗ (sheet = that week's Chol Hamoed Mincha 5:45) | 5:49 |

### 1.4 Simchas Torah Mincha "followed by farbrengen & niggunim of the Rebbeim" (+ a Shkia line)

| Year | Date | Sheet | shkia | offset | Engine |
|---|---|---|---|---|---|
| 5783 | Tue 18 Oct 22 | "Mincha followed by farbrengen & niggunim of the Rebbeim 6:35pm"; "Shkia 7:11pm" | 7:11 | −36 | 7:01 (label yes, no Shkia line) |
| 5784 | Sun 8 Oct 23 | same wording 6:30pm; "Shkia 7:03pm" | 7:03 | −33 | 6:53 |
| 5785 | Fri 25 Oct 24 | plain "Mincha 7:05pm" (Shabbos follows; no farbrengen) | 7:17 | −12 | 7:07, *with* farbrengen label |
| 5786 | Wed 15 Oct 25 | plain "Mincha 6:55pm" | 7:08 | −13 | 6:58, *with* farbrengen label |
| 5787 | Sun 4 Oct 26 | same wording "5:30pm EST"; "Shkia 6:00pm EST" | 6:00 EST | −30 | 6:50 DST (=5:50 EST) |

When the farbrengen is printed, Mincha is ~30–36 min before shkia (time to wash before shkia) and a Shkia line is printed. The engine prints the
farbrengen label every year but at shkia−10.

### 1.5 Second-night candles / Maariv / end of yom tov (tzeis_shabbos)

| Year | Evening | Sheet | tzShab | Engine |
|---|---|---|---|---|
| 5783 | Sukkos 1→2 Mon | Maariv 7:42; candles "not before 7:42pm" | 7:42 | 7:42 ✓ |
| 5783 | end Sukkos 2 | "Maariv 7:43pm" | 7:43 | ✓ |
| 5783 | SA→ST | candles nb 7:48; "Maariv followed by Hakofos 7:48pm" | 7:48 | ✓ |
| 5783 | end ST | "Maariv and end of Yom Tov 7:49pm" | 7:49 | ✓ |
| 5784 | Sukkos 1 (Shab)→2 | Maariv 6:35; candles nb 6:34 | 6:34 | 6:34 (1 min) |
| 5784 | end Sukkos 2 | "Maariv 6:35pm EST" | 7:35 DST | 7:35 (clock label differs, §1.1) |
| 5784 | SA (Shab)→ST | candles nb 7:39; Maariv 7:40 | 7:39 | 7:39 |
| 5784 | end ST | 7:40 | 7:40 | ✓ |
| 5785 | Sukkos 1→2 Thu | 7:48 / 7:48 | 7:48 | ✓ |
| 5785 | SA→ST Thu | 7:55 / 7:55 | 7:55 | ✓ |
| 5786 | Sukkos 1→2 | 7:40 / 7:40 | 7:40 | ✓ |
| 5786 | end Sukkos 2 | 7:41 | 7:41 | ✓ |
| 5786 | SA→ST | 7:46 / 7:46 | 7:46 | ✓ |
| 5786 | end ST | 7:46 | 7:46 | ✓ |
| 5787 | Sukkos 1 (Shab)→2 | Maariv 6:31; candles nb 6:31 | 6:31 | ✓ |
| 5787 | end Sukkos 2 | "Maariv & end of Yom Tov 6:32pm" | 6:32 | ✓ |
| 5787 | SA (Shab)→ST | candles nb 6:36; "Maariv followed by Hakofos 6:35pm" | 6:36 | 6:36 (1 min) |
| 5787 | end ST | "6:37pm EST" | 7:37 DST | 7:37 (clock label, §1.1) |

All good — the tzeis_shabbos rule holds for every year. No change proposed.

### 1.6 Friday night Kabbolas Shabbos in this season (Mizmor l'Dovid)

| Year | Friday | Kind | Sheet | shkia / tzeis | Engine |
|---|---|---|---|---|---|
| 5783 | 14 Oct 22 | Erev Shabbos **Chol Hamoed** | "Kabbolas Shabbos (“Mizmor l’Dovid…”) & Maariv 7:30pm" | 7:07 / 7:33 | "Kabbolas Shabbos followed by Maariv" 7:23 |
| 5784 | 29 Sep 23 | Erev Shabbos & Erev Sukkos | "Kabbolas Shabbos (“Mizmor l’Dovid…”) followed by Maariv 6.25pm" | 5:56 / 6:21 | 6:22 (tzeis+1) |
| 5784 | 6 Oct 23 | Hoshana Rabba, Erev Shabbos & SA | same wording 7:30pm | 7:01 / 7:27 | 7:28 |
| 5785 | 18 Oct 24 | **Sukkos day 2 → Shabbos** | "Kabbolas Shabbos (“Mizmor l’Dovid”) & Maariv 7:37pm" | 7:11 / 7:37 | `yt_ks` "Kabbolas Shabbos & Maariv" **7:27** (tzeis−10) |
| 5785 | 25 Oct 24 | **Simchas Torah → Shabbos Bereishis** | same wording 7:45pm | 7:17 / 7:44 | `yt_ks` **7:34** |
| 5786 | 10 Oct 25 | Erev Shabbos **Chol Hamoed** | "Tzeis, Kabbolas Shabbos (“Mizmor l’Dovid”) & Maariv 7:30pm" | 7:04 / 7:30 | "Kabbolas Shabbos followed by Maariv" **7:20** |
| 5787 | 25 Sep 26 | Erev Shabbos & Erev Sukkos | "Kabbolas Shabbos (Mizmor L’Dovid) followed by Maariv 6.15pm" | 5:53 / 6:19 | 6:20 |
| 5787 | 2 Oct 26 | Hoshana Rabba, Erev Shabbos & SA | "Kabbolas Shabbos (Mizmor L’Dovid…) followed by Maariv 6:20pm" | 5:58 / 6:24 | 6:25 |

Pattern 5783–5786 (6 of 6): whenever the Shabbos is yom tov, Chol Hamoed, or immediately follows yom tov, Kabbolas Shabbos is the short
Mizmor-l'Dovid form and is timed AT tzeis (0…+4), never tzeis−10. The engine only does this when Shabbos itself is yom tov.
5787 printed both Fridays 4 min *before* tzeis (shkia+22) — see Questions.

### 1.7 Erev-yom-tov / Hoshana Rabba / Chol-Hamoed-Friday Mincha

| Year | Date | Day | Sheet Mincha | candles / shkia | that week's weekday Mincha (sheet) | Engine |
|---|---|---|---|---|---|---|
| 5783 | Sun 9 Oct | Erev Sukkos | 6:50 | 6:45 / 7:03 | (YT week) | 6:53 (candles+8) |
| 5783 | Fri 14 Oct | Erev Shab. Chol Hamoed | 6:55 | 6:49 / 7:07 | CH Wed–Thu 6:55 | 6:57 |
| 5783 | Sun 16 Oct | Hoshana Rabba | 6:59 | 6:51 / 7:09 | Wed–Thu 6:59–7:01 | 6:59 |
| 5784 | Fri 29 Sep | Erev Shab. & Erev Sukkos | 5:45 | 5:38 / 5:56 | Tue–Thu 5:42 | 5:46 |
| 5784 | Fri 6 Oct | Hoshana Rabba (Fri) | 6:50 | 6:43 / 7:01 | CH Mon–Thu 6:48 | 6:51 |
| 5785 | Wed 16 Oct | Erev Sukkos | 6:55 | 6:51 / 7:09 | Sun–Tue 6:57 | 6:59 |
| 5785 | Wed 23 Oct | Hoshana Rabba | 7:03 | 6:57 / 7:15 | CH Sun–Tue 7:03 | 7:05 |
| 5786 | Mon 6 Oct | Erev Sukkos (PH) | 6:50 | 6:43 / 7:01 | Sun 6:50 | 6:51 |
| 5786 | Fri 10 Oct | Erev Shab. Chol Hamoed | 6:50 | 6:46 / 7:04 | CH Thu 6:50 | 6:54 |
| 5786 | Mon 13 Oct | Hoshana Rabba | 6:55 | 6:49 / 7:07 | CH Sun 6:55 | 6:57 |
| 5787 | Fri 25 Sep | Erev Shab. & Erev Sukkos | 5.43 | 5:35 / 5:53 | Tue–Thu 5:40 | 5:43 ✓ |
| 5787 | Fri 2 Oct | Hoshana Rabba (Fri) | 5:45 | 5:40 / 5:58 | CH Mon–Thu 5:45 | 5:48 |

Hoshana Rabba Mincha = that week's Chol Hamoed weekday Mincha in 5 of 5 years (within 2 min), whatever weekday it falls on. The engine's candles+8
is 2–3 min later each time. Erev Sukkos on a weekday is the week's weekday Mincha floored to :x0/:x5 (6:50, 6:55, 6:50).

### 1.8 Erev-yom-tov Maariv (weekday eve, no Kabbolas Shabbos)

| Year | Date | Sheet | tzeis | Engine |
|---|---|---|---|---|
| 5783 | Sun 9 Oct (Erev Sukkos) | 7:30 | 7:29 | 7:29 |
| 5783 | Sun 16 Oct (HR) | 7:35 | 7:35 | 7:35 |
| 5785 | Wed 16 Oct | 7:35 | 7:36 | 7:36 |
| 5785 | Wed 23 Oct (HR) | 7:45 | 7:42 | 7:42 (3 min) |
| 5786 | Mon 6 Oct | 7:27 | 7:27 | 7:27 |
| 5786 | Mon 13 Oct (HR) | 7:35 | 7:33 | 7:33 |

Within noise; HR night tends to be rounded up to :x5. No change needed.

### 1.9 Weekday Shacharis, 11 Tishrei → Hoshana Rabba (the late minyan)

| Year | 11–13 Tishrei | Erev Sukkos | Chol Hamoed weekdays | Hoshana Rabba | Sun / public holiday |
|---|---|---|---|---|---|
| 5783 | Thu–Fri "6:15am, 7:30am, 9:00am" | Sun "8:00am & 9:00am" | Wed–Fri "6:15am & 7:30am" (no late) | Sun "8:00 & 9:00am" | PH Mon 3 Oct "8:00am & 9:00am" |
| 5784 | Tue–Thu "6:15am & 7:30am" (no late) | Fri "6:15am & 7:30am" | "Mon 8:00am & 9:15am [PH]; Tues–Thurs 6:15am, 7:30am & 9:00am" | Fri "6:15am, 7:30am & 9:00am" | — |
| 5785 | "Sun 8:00am & 9:15am; Mon & Tues 6:15am, 7:30am, 9:00am" | Wed "6:15am, 7:30am, 9:00am" | "Sun 8:00 & 9:15am; Mon & Tues 6:15am, 7:30am, 9:00am" | Wed "6:15am, 7:30am, 9:00am" | PH Mon 7 Oct "8:00am & 9:00am" |
| 5786 | Fri 3 Oct "6:15am, 7:30am, 9:15am"; Sun "8:00am & 9:15am" | Mon PH "8:00am, 9:15am" | Thu, Fri "6:15am, 7:30am, 9:15am"; Sun "8:00 & 9:15am" | Mon "6:15am, 7:30am, 9:15am" | (PH = Erev Sukkos) |
| 5787 | Tue–Thu "6:15am, 7:30am, 9:15am" | Fri "6:15am, 7:30am, 9:15am" | Mon–Thu "6:15am, 7:30am & 9:15am" | "Fri. 6:15am, 7:30am & 9:15am" | PH Mon 5 Oct (after ST) "8:00am & 9:15am" |

Engine (`_is_late_shacharis_season`: 11–21 Tishrei + Chol Hamoed, 9:15) matches 5785–5787 fully (time was 9:00 until 5785, 9:15 from 5786). Correct as is.
After Simchas Torah the late minyan stops in every year (5783 Wed–Fri, 5784 Mon–Fri, 5786 Thu–Fri: "6:15am & 7:30am") **except** 5787:
"Shacharis Mon. 8:00am & 9:15am; Tues. 6:15am, 7:30am, 9:15am; Wed. – Fri. 6:15am & 7:30am" — a 9:15 on Tues 6 Oct only (see Questions).

### 1.10 Chol Hamoed weekday Mincha / Maariv

| Year | Days | Sheet Mincha | earliest shkia −10 | Sheet Maariv | latest tzeis | Engine Mincha / Maariv |
|---|---|---|---|---|---|---|
| 5783 | Wed–Thu 12–13 Oct | 6:55 | 6:56 | 7:33 | 7:33 | **6:53** / 7:33 |
| 5784 | Mon–Thu 2–5 Oct | 6:48 | 6:48 | 7:26 | 7:26 | 6:47 (clipped run) / 7:26 |
| 5785 | Sun–Tue 20–22 Oct | 7:03 | 7:03 | 7:43 | 7:41 | 7:03 / 7:43 |
| 5786 | Thu 9 Oct | 6:50 | 6:54 | 7:30 | 7:30 | **6:51** / 7:30 |
| 5786 | Sun 12 Oct | 6:55 | 6:56 | 7:35 | 7:32 | 6:56 / 7:35 |
| 5787 | Mon–Thu 28 Sep–1 Oct | 5:45 | 5:45 | 6:23 | 6:23 | 5:45 / 6:23 |

Engine bug visible here: when yom tov removes days from the week, the printed day_spec shrinks ("Wed. & Thurs.", "Sun., Thurs.") but the
time is still computed from the earliest shkia of the *whole* Sun–Thu set (5783: 6:53 = Sunday-Erev-Sukkos shkia 7:03−10, printed for
Wed & Thu whose earliest shkia is 7:06). Harmless direction (earlier), but it is not the rule as documented.
5786 onward the gabbai also rounds weekday Mincha down to :x0/:x5 in the Tishrei sheet (6:50, 6:55; 5787: 5:40, 5:45, 6:50) — engine prints 5:41, 6:51, 6:56.

### 1.11 Hoshana Rabba night Tehillim

| Year | HR date | Sheet | chatzos | Engine |
|---|---|---|---|---|
| 5783 | Sun 16 Oct | "Hoshana Rabba: Tehillim, apple & honey 12:41am" (printed under Motzaei Shabbos Chol Hamoed) | 12:41 | Sun. 12:41am ✓ |
| 5784 | Fri 6 Oct | "Tehillim, apple & honey 12:43am" | 12:43 | Fri. 12:44am (1 min) |
| 5785 | Wed 23 Oct | "Tehillim, apple & honey Wed 12:40am" | 12:39–12:40 | Wed. 12:40am ✓ |
| 5786 | Mon 13 Oct | "Tehillim, apple & honey (starting at chatzot ha’laila) Tues. 12:42am" [weekday is a sheet typo — should be Mon.] | 12:41–12:42 | Mon. 12:42am ✓ |
| 5787 | Fri 2 Oct (EST) | "Tehillim, apple & honey Thurs. 11:45pm" | 11:45pm | Thurs. 11:45pm ✓ |

Engine correct (including the standard-time "Thurs. 11:45pm" case).

### 1.12 Hoshana Rabba evening / Shemini Atzeres / Simchas Torah fixed items

| Line | 5783 | 5784 | 5785 | 5786 | 5787 | Engine |
|---|---|---|---|---|---|---|
| "Kiddush in sukkah, followed by Hakafos — after Maariv" (SA night) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| "Farbrengen — after Hakofos" (SA night) | ✓ | — (Fri night) | ✓ | ✓ | — (Fri night) | **never** |
| SA Shacharis 10:00 "(Musaf change to mashiv haruach…)" | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Yizkor "approx 11:45am" | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| "Children’s program including Hakofos" | 6:30pm–8:30pm | 6:30pm–8:00pm | 6:30pm–8:00pm | 6:30pm–8:00pm | **6:00pm–7:00pm** (standard time) | 6:00–7:00pm in **every** year |
| "Mincha followed by Tahalucha" | ✓ | ✓ | ✓ | plain "Mincha" | ✓ | ✓ |
| "Shemini Atzeres Under the Stars" community meal | — | — | — | — | — | — (decision 10f not implemented; no sheet prints it) |
| ST night "Maariv followed by Hakofos" + "Kiddush & farbrengen after Hakofos" | ✓ | ✓ | merged one line | merged one line | ✓ | ✓ |
| ST "Shacharis including Birchas Kohanim 10:00am" | ✓ | ✓ | ✓ | ✓ | ✓ (EST) | ✓ (clock issue §1.1) |
| ST "Kiddush, then Hakafos, Krias haTorah, Musaf approx 11:00am" | ✓ | ✓ | ✓ | ✓ | ✓ (EST) | ✓ |
| Morning Shema line on SA | — | "Morning Shema finish by 9:32am" (Shabbos) | — | — | "Morning Shema finish by 8:35am" (Shabbos) | "Morning Shema (for both days)" every year |
| Morning Shema line on Sukkos day 1 | — | "Morning Shema (Sukkos day 1 & 2) finish by 8:37am" (Shabbos) | — | — | "… finish by 8:40am" (Shabbos) | "(for both days)" every year |
| "Mincha Gedolah (earliest time for Mincha)" on Sukkos 1 | — (weekly line instead) | 12:17pm (Shabbos) | — | — | 12:18pm (Shabbos) | every year (12:16 / 12:17 in the Shabbos years) |

Children's program relative to Maariv: DST years start 70–85 min before Maariv (7:39–7:55); 5787 (standard time, Maariv 6:35) starts 35 min before.
Simplest fit: 6:30–8:00pm when DST is on, 6:00–7:00pm when it is not. The sheet always lists it *before* the Mincha line.

### 1.13 Kinus Torah / eruv tavshilin / other recurring one-liners

| Line | 5783 | 5784 | 5785 | 5786 | 5787 | Engine |
|---|---|---|---|---|---|---|
| Sukkos day 1 "Mincha followed by Kinus Torah part 1" | ✓ | "…Kinus Torah" (single; day 1 = Shabbos) | ✓ | ✓ | "…Kinus Torah" (single) | never |
| Shabbos Chol Hamoed "Mincha followed by Kinus Torah part 2" | ✓ 6:50 | n/a | ✓ 6:50 | ✓ 6:45 | n/a | "Mincha followed by Seder Nigunim" |
| ">>> MAKE AN ERUV TAVSHILLIN <<<" | n/a | n/a | Erev Sukkos Wed 16 Oct **and** Hoshana Rabba Wed 23 Oct (YT Thu–Fri) | n/a | n/a | never (no eruv-tavshilin logic in engine) |
| "Farbrengen each night of Sukkos. Venues and times TBA" | ✓ | — | ✓ | ✓ | — | never |
| "Shule Simchas Beis Ha’shoevah: children’s rally" | "Wed. 5:45pm–6:45pm" | — | "Details TBA" | "Details TBA" | — | never |
| "Mincha Gedolah" on the weekly general-times line, Sukkos weeks | 1:15 / 1:14 | 1:17 / 1:16 | 1:14 / 1:14 | 1:16 / 1:14 | 1:15 (DST week only) | never on the week line |

(The two "—" years for the farbrengen/rally lines are exactly the Shabbos–Sunday yom tov years.)

### 1.14 Shabbos Chol Hamoed day

| Year | Sheet | Engine |
|---|---|---|
| 5783 (15 Oct 22) | Shema 9:25; "Chassidus 9:15am"; "Shacharis 10:00am"; "Mincha followed by Kinus Torah part 2 6:50pm"; Maariv 7:46 | Shema 9:25; Chassidus 9:15; "Shacharis (followed by Musaf)" 10:00; "Mincha followed by Seder Nigunim" 6:50; Maariv 7:46; **+ Halacha shiur 6:20** |
| 5785 (19 Oct 24) | Shema 9:22; "Shacharis (Kiddush in sukkah after Musaf) 10:00am"; "Mincha followed by Kinus Torah part 2 6:50pm"; Maariv 7:50. No Chassidus. | Chassidus 9:15; Shacharis 10:00; Mincha Seder Nigunim **6:55**; 7:50; **+ Halacha shiur 6:25** |
| 5786 (11 Oct 25) | Shema 9:28; "Shacharis (“Hodu…”) followed by Musaf 10:00am"; "Mincha followed by Kinus Torah part 2 6:45pm"; Maariv 7:43. No Chassidus. | Chassidus 9:15; Shacharis 10:00; Mincha Seder Nigunim 6:45; 7:43; **+ Halacha shiur 6:15** |

### 1.15 Resumption of the early Erev Shabbos minyan and the halacha shiur

| Year | Shabbos Bereishis sheet | First early minyan (sheet) | First halacha shiur (sheet) | Engine first early minyan | Engine first halacha shiur |
|---|---|---|---|---|---|
| 5781 | (no sheet) | Noach, Fri 23 Oct 20 | Noach "Halacha shiur (new series) … 6.30pm" | — | — |
| 5783 | wk 04: "Resuming next week: Erev Shabbos early minyan and Shabbos afternoon halacha shiur" | Noach, Fri 28 Oct 22 (Mincha 5:39) | Noach "(new series)" 6:30 | **Fri 14 Oct (Chol Hamoed)**, and Bereishis 21 Oct | from DST start (8 Oct, 15 Oct, 22 Oct…) |
| 5784 | Tishrei sheet: neither printed | Noach, Fri 20 Oct 23 | Noach "(new series)" 6:25 | **Bereishis, Fri 13 Oct** | **SA/Bereishis weeks** (14 Oct 6:20) |
| 5785 | Tishrei sheet: neither printed | Noach, Fri 1 Nov 24 | Noach "(new series)" 6:35 | Noach ✓ | **Shabbos Chol Hamoed 19 Oct, Bereishis 26 Oct** |
| 5786 | wk 04: "Note: The Erev Shabbos early minyan for Mincha, Kabbolas Shabbos and Maariv will resume next week, for Shabbos Noach." No shiur line. | Noach, Fri 24 Oct 25 (5:37… sheet) | Noach "(new series)" 6:30 | **Bereishis, Fri 17 Oct** | **11 Oct, 18 Oct** |
| 5787 | Tishrei sheet: neither printed | Noach, Fri 16 Oct 26 (5:32) | Noach "Halacha shiur (new series), from the Shulchan Aruch Harav 6:20pm" | Noach ✓ (plag threshold happened to fall there) | **Bereishis 10 Oct (6:15)** |

Six of six years: both resume on Shabbos Noach, and the first shiur is labelled "(new series)". The engine's conditions
(plag ≥ 5:50pm for the minyan; `Condition("dst")` for the shiur) start too early in 4 of 5 / 5 of 5 years respectively.
From Noach on, the engine's times match the sheets (5787: early Mincha 5:32/5:36/5:40 ✓, shiur 6:20/6:25[sheet]–6:30[engine]/6:35 ✓ etc.).

### 1.16 Shabbos Bereishis (Mevorchim Cheshvan)

| Year | Sheet | Engine |
|---|---|---|
| 5783 (22 Oct 22) | KS 7:30; Tehillim 8:15; Shema 9:21; "Shacharis (Kiddush/ farbrengen after Musaf) 10:10am"; Mincha Seder Nigunim 6:55; Maariv 7:53 | KS 7:29; 8:15; 9:21; 10:10; 6:55; 7:53; + early minyan + shiur 6:25 |
| 5784 (14 Oct 23) | Candles 6:48; "Erev Shabbos Mincha 6:55pm"; Shkia 7:06; KS 7:22; Tehillim 8:15; Shema 9:26; Shacharis 10:10; "Molad for Marcheshvan: Shabbos afternoon 6:33pm and 1 chelek / Rosh Chodesh: from Motzaei Shabbos to Mon evening"; Mincha 6:50; "Motzaei Shabbos, Maariv (Rosh Chodesh) 7:45pm" | 6:48; 6:56; 7:06; 7:22; 8:15; 9:26; 10:10; molad "Shabbos 6:33pm and **1 chalakim**, Jerusalem Standard Time. Rosh Chodesh Marcheshvan: yom rishon and yom sheini."; 6:50; 7:45; + early minyan + shiur 6:20 |
| 5785 (26 Oct 24, after ST Fri) | Tehillim 8.15; Shema 9:18; Shacharis 10:10; "Molad for Marcheshvan: Fri 4:05pm and 14 chalakim, Jerusalem Standard Time. Rosh Chodesh Marcheshvan: yom shishi & Shabbos."; "Mincha followed by farbrengen with washing, seder nigunim 6:35pm"; Shkia 7:18; Maariv 7:57 | 8:15; 9:18; 10:10; "…Rosh Chodesh Marcheshvan: erev Shabbos and Shabbos kodesh."; Mincha 7:00; 7:57; + shiur 6:30 |
| 5786 (18 Oct 25) | Candles 6:52; Mincha 7:00; KS 7:26; Tehillim 8:15; Shema 9:23; "Shacharis (Kiddush/ farbrengen after Musaf) **10:15am**"; "Molad for Cheshvan: Wed. 12:54am and 8 chalakim, Jerusalem Standard Time. Rosh Chodesh Cheshvan: yom revii and yom chamishi."; "Mincha, Seder Nigunim **6:50pm**"; Maariv 7:49 | 6:52; 7:00; 7:26; 8:15; 9:23; **10:10**; molad same (says "Marcheshvan"); Mincha **6:55**; 7:49; + early minyan + shiur 6:25 |
| 5787 (10 Oct 26) | Candles 6:46; "Erev Shabbos Mincha 6:54pm"; Shkia 7:04; KS 7:20; Tehillim 8:15; Shema 9:29; Shacharis 10:10; "Molad for Marcheshvan: Sun. morning 9:43am and 2 chalakim / Rosh Chodesh: from Motzaei Shabbos to Mon evening"; Mincha 6:45; "Motzaei Shabbos, Maariv (Rosh Chodesh) 7:42pm" | 6:46; 6:54; 7:04; 7:19; 8:15; 9:29; 10:10; molad "Sun. 9:43am and 2 chalakim, Jerusalem Standard Time. Rosh Chodesh Marcheshvan: yom rishon and yom sheini."; 6:45; 7:42; + shiur 6:15 |

### 1.17 Rosh Chodesh Cheshvan span note (Noach week)

| Year | RC days | Sheet | Engine |
|---|---|---|---|
| 5781 | Sun–Mon | "Rosh Chodesh: from Motzaei Shabbos Bereishis to Mon evening" | — |
| 5783 | Tue–Wed | "Rosh Chodesh: from Mon night to Wed evening" | "from Mon. night to Wed. afternoon." |
| 5784 | Sun–Mon | "Rosh Chodesh: from Motzaei Shabbos Bereishis to Mon evening" | "from **Shabbos night** to Mon. afternoon." |
| 5785 | Fri–Shab | "Rosh Chodesh: from Thurs night up to and including Shabbos" | "from Thurs. night to the end of Shabbos." |
| 5786 | Wed–Thu | "Rosh Chodesh: from Tues. night to Thurs. night." | "from Tues. night to Thurs. afternoon." |
| 5787 | Sun–Mon | "Rosh Chodesh: from Sun. morning to Mon. night." [sic] | "from **Shabbos night** to Mon. afternoon." |

### 1.18 Ba'Hab / 7 Cheshvan
None of the post-yom-tov weekly sheets 5781–5787 (Noach, Lech L'cha, Vayeira columns) prints Ba'Hab fasts, 7 Cheshvan, or any
"v'sein tal umatar"-type note. The engine prints none either. Nothing to implement.

---

## 2. Engine vs sheet diffs, grouped by cause

Counted: **≈ 95 line-level diffs** across the 13 sheets, collapsing to the 19 causes below (count in brackets).

**A. DST change on yom tov not handled [12 lines; 5784, 5787]** — §1.1. Sukkos day 2 5784 (3 lines) and Simchas Torah 5787 (5 lines) are printed
on the DST clock with no "EST"; fixed-time Shacharis/Hakafos are a real hour early; weekly zmanim say "Sun.–Fri." where the sheet says "Mon.–Fri."
(2); the generic "clocks change… all times are clock times" note contradicts the sheet's "kept in EST" note (2).

**B. Early Erev Shabbos minyan starts before Shabbos Noach [8 lines × 4 weeks = 32 line emissions; 5783 ×2 weeks, 5784, 5786]** — §1.15.

**C. Halacha shiur printed before Shabbos Noach [≈10 Shabbosos: 5783 ×3, 5784 ×1, 5785 ×2, 5786 ×2, 5787 ×1, plus any DST Shabbos before Sukkos]**
and the "(new series)" tag missing on the Noach shiur [5 years] — §1.15.

**D. Kabbolas Shabbos on Chol-Hamoed Friday and on yom-tov Friday timed tzeis−10 instead of tzeis, without "Mizmor l'Dovid" [4 lines:
5783 14 Oct (7:23 vs 7:30), 5785 18 Oct (7:27 vs 7:37) and 25 Oct (7:34 vs 7:45), 5786 10 Oct (7:20 vs 7:30)]** — §1.6.

**E. Yom-tov Mincha not on the 5-minute grid [9 lines]**; **on a Shabbos yom tov it should follow the Shabbos-Mincha rule [4 lines, 7–9 min late]** — §1.2, §1.3.

**F. Simchas Torah Mincha with farbrengen printed at shkia−10 instead of ≈shkia−33, no Shkia line [3 years: 5783, 5784, 5787]; and farbrengen
label printed in years the sheet has plain Mincha [5785 (ST Friday), 5786]** — §1.4.

**G. Children's program fixed 6:00–7:00pm [4 DST years wrong: sheet 6:30–8:00pm (8:30 in 5783)]**; listed after Mincha instead of before — §1.12.

**H. Erev-yom-tov / Hoshana Rabba / Chol-Hamoed-Friday Mincha = candles+8 instead of the week's Mincha [9 lines, 1–4 min]** — §1.7.

**I. Morning Shema "(for both days)" and "Mincha Gedolah" emitted on weekday yom tov where the sheet has neither [5783, 5785, 5786: 2 lines × 2 days
× 3 years]; on SA the label should be plain "Morning Shema" with that Shabbos's own time (5784: sheet 9:32, engine 9:31)**; the both-days
minimum is compared by clock time across the DST change (5784 Sukkos: engine 8:38, sheet 8:37 = day 2's 9:37 DST expressed in EST) — §1.12.

**J. Kinus Torah never emitted [7 lines over 5 years]** — decision 10h says confirmed; §1.13.

**K. Eruv tavshilin reminder never emitted [5785: 2 lines]** — §1.13.

**L. Shabbos Chol Hamoed gets the ordinary-Shabbos set [3 years]: Chassidus 9:15 (sheet dropped it in 5785, 5786), "Seder Nigunim" on Mincha,
halacha shiur; no "Shabbos Chol HaMoed" label (`luach.shabbos_labels` returns [])** — §1.14.

**M. Week titles**: the engine titles every week from Yom Kippur to Bereishis "The week of Parshas Bereishis:" (5784 and 5787: THREE consecutive
blocks, 9–15, 16–22 and 23–29 Tishrei; other years two). The shul's weekly-format sheet uses "The week of Parshas Bereishis" only for
the week that ends on Shabbos Bereishis (5783 wk 04: 21–27 Tishrei; 5786 wk 04: 20–26 Tishrei) and replaces the yom-tov part of it with a pointer:
"For Chol ha’Moed 20 Tishrei (Sunday) to Simchas Torah (Wednesday) incl., see the Tishrei schedule." followed by a "Thurs. & Fri." sub-block.
The Tishrei sheet itself never titles by parsha: its week headers are "General times for the week ahead: 13-19 Tishrei (5–11 Oct.)" and its
Shabbos headings are "Shabbos Chol HaMoed Succos: 19 Tishrei (11 Oct.)", "Shemini Atzeres, Shabbos Kodesh: 22 Tishrei (3 Oct.)",
"29 Tishrei: Shabbos Kodesh, Mevorchim, parshas Bereishis".

**N. "Farbrengen after Hakofos" on Shemini Atzeres night missing [5783, 5785, 5786]** — §1.12.

**O. Rosh Chodesh span wording [5 years]**: "Shabbos night" (reads as Friday night) where the sheet says "Motzaei Shabbos [Bereishis]"; end given as
"afternoon" where every sheet in this period says "evening"/"night" — §1.17.

**P. Molad line wording [3]**: "1 chalakim" (should be "1 chelek", 5784); "erev Shabbos and Shabbos kodesh" vs sheet "yom shishi & Shabbos" (5785);
when Rosh Chodesh starts Motzaei Shabbos Bereishis the sheet prints a span ("Rosh Chodesh: from Motzaei Shabbos to Mon evening") instead of
"yom rishon and yom sheini" (5784, 5787) and tags the Maariv "(Rosh Chodesh)".

**Q. Weekday Mincha when yom tov shortens the week [2–3 lines]**: time computed over days no longer in the day_spec (5783 CH: 6:53 vs 6:55/6:56;
5786: 6:51 vs 6:50) — §1.10. Plus 1-min non-grid differences against the 5786/5787 sheets' rounded values (5:41 vs 5:40, 6:56 vs 6:55).

**R. Shabbos Bereishis one-offs [3]**: 5786 Shacharis 10:15 (engine 10:10) and Mincha 6:50 (engine 6:55); 5785 Mincha 6:35 "farbrengen with washing"
(engine 7:00) — see Questions.

**S. 5787 post-Simchas-Torah Tuesday 9:15 Shacharis [1]** — sheet has it, engine does not — see Questions.

Lines the engine emits that no sheet in this period has: weekday-YT "Morning Shema (for both days)"; weekday-YT "Mincha Gedolah" on Sukkos 1;
early-minyan block and halacha shiur before Noach; "public holiday: Shacharis follows the Sunday schedule" note (sheet instead tags the heading
"[Public Holiday]" / "Shacharis (Public Holiday on Mon)" — same meaning).

Things the engine gets right (no action): all second-night "not before" candle times and yom-tov-end Maariv (18/18 within 1 min); erev-YT candle
lighting (6/6 exact); Hoshana Rabba Tehillim (5/5); 11–21 Tishrei 9:15 Shacharis; public-holiday Monday = Sunday set incl. Erev Sukkos 5786 and
Isru Chag 5787; Yizkor 11:45; Hakafos 11:00; Shabbos Bereishis Tehillim 8:15; general weekly zmanim (all within 1 min on the 5787 sheet).

Probable slips in the brand-new 5787 sheets worth telling the gabbai (not engine issues): "Succos Day 2 … Mincha 5:45**am**";
"Chol Hamoed Succos: 17–20 Tishrei (Mon.–Thurs. **21 Sep.t**–1 Oct)" (should be 28 Sept.); Noach week (wk 05) "Shkia Sun.-Thurs. 7:08pm /
Mincha 6:58pm" uses Thursday's shkia — every other week uses Sunday's (7:05 → Mincha 6:55); "Rosh Chodesh: from Sun. morning to Mon. night."

---

## 3. Proposed rule changes (ranked)

1. **DST transition on a yom-tov day → keep that day on the previous clock and say so.** HIGH (both occurrences: 5784, 5787 — the newest sheet).
   Rule: if `luach.dst_transition` date D is yom tov (or Shabbos-yom-tov run not yet ended), then for the day block D: compute every time as now but
   display it shifted back to standard time (−60 min for zmanim; fixed times 10:00 / 11:00 / 11:45 are *standard-time* values, i.e. do not shift), suffix
   each time with "EST", add heading suffix "Eastern Standard Times", and put this note before the block: "NOTE: Daylight Saving Time (DST) starts
   overnight, but the times below for <day> have been kept in Eastern Standard Time (EST). If your watch or clock changes to DST overnight
   automatically, add 1 hour to the <day> EST times below." The week block that starts that Sunday: zmanim day_spec "Mon.–Fri." and header
   "General times for the week ahead (Daylight Saving times)"; suppress the generic `dst_change` note for that week. Touches `assemble_day`,
   `week_notes` (`NoteTemplate dst_change`), ranged-zmanim day_spec in `assemble_week`. Also fix the cross-DST comparison in `yt_shema` (compare
   on a common UTC offset).

2. **Early Erev Shabbos minyan and halacha shiur resume on Shabbos Noach, never earlier.** HIGH (5781, 5783, 5784, 5785, 5786, 5787; two sheets say so
   in words). Rule: in the spring half of the year both profiles (`early_erev_shabbos`, `halacha_shiur_season` in `rules.DEFAULT_PROFILES`) are
   inactive until the first week whose Shabbos is after Simchas Torah **and** is not Shabbos Bereishis — i.e. active from the week of Parshas Noach
   (keep the plag ≥ 5:50pm test as an additional condition for the minyan). First shiur of the season is labelled "Halacha shiur (new series), from
   the Shulchan Aruch Harav". On the Bereishis week print the note "The Erev Shabbos early minyan for Mincha, Kabbolas Shabbos and Maariv will
   resume next week, for Shabbos Noach." (5786 wording; 5783 similar). Contradicting years: none.

3. **Mizmor-l'Dovid Kabbolas Shabbos at tzeis whenever Shabbos is yom tov, Chol Hamoed, or Friday is yom tov.** HIGH for 5783–5786 (6/6);
   5787 printed 4 min before tzeis on its two Fridays (see Q1). Rule: extend the existing `yt_on_shabbos` branch in `assemble_week` to
   `Shabbos is Chol HaMoed`, and change `yt_ks` in `assemble_day` from `tzeis−10` to the same value; label "Kabbolas Shabbos (Mizmor l’Dovid) &
   Maariv". Time = Friday tzeis (ceil), which the gabbai then tends to round to :x0/:x5 (7:30, 7:30, 7:37, 7:45, 6:25, 7:30).

4. **Yom-tov Mincha on the 5-minute grid; Shabbos yom tov uses the Shabbos rule.** HIGH. `yt_mincha` = `floor5(shkia − 10)` on weekday yom tov
   (12/13 rows; includes YT-Friday-into-Shabbos); when the yom-tov day is Shabbos use the `shab_mincha` rule `round5(shkia − 18)` (3/4 rows;
   5787 Shemini Atzeres printed 5:45 where the rule gives 5:40). Label on Sukkos day 1 gains "followed by Kinus Torah [part 1]" (see 8).

5. **Children's program time depends on DST.** HIGH. `yt_childrens_program`: "Children’s program including Hakofos 6:30pm–8:00pm" when DST is in
   force on Shemini Atzeres (5784, 5785, 5786; 5783 ran to 8:30), "6:00pm–7:00pm" on standard time (5787). Print it before the Mincha line.
   Decision 10f ("Shmini Atzeres Under the Stars" community meal as a separate item) is still unimplemented — and note that no sheet,
   including the new 5787 one, prints it; if implemented it needs a time from the shul (Q5).

6. **Simchas Torah Mincha with farbrengen.** MEDIUM. When Simchas Torah is not a Friday: "Mincha followed by farbrengen & niggunim of the Rebbeim"
   at `round5(shkia − 33)` (sheet 6:35/7:11, 6:30/7:03, 5:30/6:00; rule gives 6:40, 6:30, 5:25 — within 5) and add a "Shkia" line. When Simchas
   Torah is Friday: plain "Mincha" at `floor5(shkia−10)`, then candle lighting, Shkia, Mizmor-l'Dovid Kabbolas Shabbos (5785). Contradiction:
   5786 (Wed) printed plain "Mincha 6:55pm" — see Q3.

7. **Hoshana Rabba / erev-yom-tov Mincha = the week's weekday Mincha, not candles+8.** MEDIUM-HIGH. `erev_yt_mincha` (and `es_mincha` when Friday is
   Hoshana Rabba or Erev Shabbos Chol Hamoed) = `floor5(shkia(d) − 10)`, i.e. the same time as the surrounding Chol Hamoed days (5/5 Hoshana
   Rabbas within 2 min; Erev Sukkos 3/3 weekdays). Keep candles+8 for Friday Erev Sukkos (5787 5:43 ✓, 5784 5:45).

8. **Kinus Torah on Sukkos (decision 10h "Confirmed", not in engine).** MEDIUM. Sukkos day 1 Mincha label "Mincha followed by Kinus Torah part 1";
   Shabbos Chol Hamoed Mincha label "Mincha followed by Kinus Torah part 2" (replacing "Seder Nigunim"); if day 1 is Shabbos (no Shabbos Chol
   Hamoed) a single "Mincha followed by Kinus Torah". 5/5 years. Caveat: decision 4k makes the *Pesach* Kinus Torah confirm-only — ask whether
   Sukkos is the same (Q6); if so emit as an editable/flagged default.

9. **Eruv tavshilin reminder.** MEDIUM (one Sukkos occurrence, 5785, but halachically determinate and also in the catalog for RH/Shavuos).
   On any erev yom tov that is a Wednesday or Thursday (yom tov runs into Shabbos): centred line ">>> MAKE AN ERUV TAVSHILLIN <<<" after Shacharis,
   before candle lighting — applies to both Erev Sukkos and Hoshana Rabba in such a year. Add in the `elif next_yt:` branch of `assemble_day`.

10. **Shabbos Chol Hamoed block.** MEDIUM. Add a "Shabbos Chol HaMoed Succos" label (luach.shabbos_labels); on that Shabbos: no halacha shiur
    (covered by 2), no "Chassidus 9:15" (absent 5785, 5786; present 5783), Shacharis "Shacharis (“Hodu…”) followed by Musaf" 10:00, Mincha per 8,
    Friday night per 3.

11. **Week titling through Tishrei.** MEDIUM. Do not title a block by a parsha that is not read that Shabbos. For weeks whose Shabbos is yom tov or
    Chol Hamoed use the Shabbos's own name + dates ("Shabbos Chol HaMoed Succos" / "Succos" / "Shemini Atzeres"; header "General times for the
    week ahead: 13–19 Tishrei (5–11 Oct.)"). Only the block that ends on Shabbos Bereishis is "The week of Parshas Bereishis" (and, in weekly
    format, carries the pointer "For Chol ha’Moed … to Simchas Torah … incl., see the Tishrei schedule." with the remaining days as a sub-block).
    Touches `luach.week_parsha` use in `assemble_week` ("title").

12. **Morning Shema / Mincha Gedolah on yom tov only when that yom tov is Shabbos.** MEDIUM. `yt_shema` and Sukkos-1 `z_mincha_gedola`: emit only if the
    day is Shabbos (5784, 5787); on weekday yom tov rely on the week line (and add "Mincha Gedolah" to the weekly general-times line for the Sukkos
    weeks, as all five sheets do). Label on Sukkos 1: "Morning Shema (Sukkos day 1 & 2)"; on Shemini Atzeres: plain "Morning Shema" with that
    day's own time. (The other analyst should confirm the RH side before this is changed globally.)

13. **"Farbrengen after Hakofos" on Shemini Atzeres night when it is not Friday night.** MEDIUM (5783, 5785, 5786 yes; 5784, 5787 Friday night no).
    Add to `hoshana_rabbah_lines`.

14. **Rosh Chodesh span wording.** MEDIUM. `_rosh_chodesh_span`: start "Motzaei Shabbos" (not "Shabbos night") when the first RC day is Sunday; end
    "<day> evening" rather than "afternoon" (5783, 5784, 5781 "evening"; 5786, 5787 "night"). In `molad_text`: singular "1 chelek"; when RC begins
    Motzaei Shabbos Mevorchim print "Rosh Chodesh: from Motzaei Shabbos to Mon evening" and tag "Motzaei Shabbos, Maariv (Rosh Chodesh)".

15. **Weekday Mincha over a yom-tov-shortened week.** LOW-MEDIUM. Compute `weekday_mincha` "earliest shkia" over the days actually left in the
    day_spec (fix in `assemble_week` where `sun_thu` is applied only to the label); the 5786/5787 Tishrei sheets additionally floor to 5 minutes.

16. **Optional TBA lines.** LOW. "Farbrengen each night of Sukkos. Venues and times TBA" and "Shule Simchas Beis Ha’shoevah: children’s rally —
    Details TBA" appear in the three weekday-yom-tov years and in neither Shabbos-yom-tov year. Offer as editable defaults only.

---

## 4. Questions for the shul

1. **Friday-night yom tov, 5787 sheet**: Erev Sukkos Kabbolas Shabbos is printed 6.15pm and Hoshana Rabba 6:20pm — 4 minutes *before* tzeis (6:19 / 6:24).
   In 5784 the same two nights were 4 and 3 minutes *after* tzeis, and Erev Rosh Hashana 5787 is 1 minute after. Intended (round down to the 5), or
   should these be 6:20 / 6:25?
2. **Tues 6 Oct 2026 (25 Tishrei)**: the sheet gives Shacharis "6:15am, 7:30am, 9:15am" for Tuesday only, then 6:15 & 7:30 Wed–Fri. Why Tuesday only?
   (School holidays run to Fri 9 Oct; in earlier years there was no 9:15 at all after Simchas Torah.)
3. **Simchas Torah afternoon**: is "Mincha followed by farbrengen & niggunim of the Rebbeim" (about half an hour before shkia) the standing practice
   whenever Simchas Torah is not a Friday? It was printed in 5783, 5784, 5787 but 5786 (Wednesday) had a plain "Mincha 6:55pm".
4. **Children's program on Shemini Atzeres**: is it 6:30–8:00pm in daylight-saving years and 6:00–7:00pm when still on standard time (as in 5787)?
5. **"Shemini Atzeres Under the Stars"** (your earlier answer: a community meal, separate from the children's program): it is not on any Tishrei
   sheet including 5787. Should it be printed, and at what time?
6. **Kinus Torah on Sukkos** (day 1 Mincha, part 2 on Shabbos Chol Hamoed): print automatically every year, or only after yearly confirmation as for Pesach?
7. **Shabbos Mevorchim Shacharis**: Shabbos Bereishis 5786 was printed 10:15am and Chayei Sarah 5787 10:15am, but Shabbos Bereishis on the 5787 Tishrei
   sheet says 10:10am. Which is current?
8. **Shabbos Chol Hamoed**: is there Chassidus at 9:15am? (Printed 5783; not printed 5785, 5786.)
9. **Early Erev Shabbos minyan / halacha shiur**: do they always restart on Shabbos Noach, even in a year when Noach falls early in October?
10. **Shabbos Bereishis after a Friday Simchas Torah (5785)**: "Mincha followed by farbrengen with washing, seder nigunim 6:35pm" — one-off, or the rule
    whenever Shabbos Bereishis is the day after Simchas Torah?
11. **Rosh Chodesh note**: do you want it to end "…to Mon evening" / "Mon night" (as the sheets print) rather than "Mon afternoon"?
