# Findings: fasts-av (17 Tammuz, Three Weeks, Nine Days, Tisha b'Av, minor-fast mechanics)

Scope read: 5780 wk 41 + "5780 Tisha b'Av"; 5782 wk 42–45, wk 46–49 (repo PDF, re-extracted), "5782 Nine Days and
Fast day" (repo PDF); 5784 wk 44–47, wk 48–51, "The Nine Days", "Tisha b'Av details"; 5785 wk 41–44, wk 47–50 (repo PDF);
5786 wk 41–44 v2, wk 45–48, "The Nine Days". For general fast mechanics I also pulled the fast lines of the 10 Teves /
Taanis Esther / Tzom Gedaliah sheets (5782–5787).

Corrections to the brief:
- **5785 is not nidche.** 9 Av 5785 = Sun 3 Aug 2025 (its own date); Shabbos 2 Aug was 8 Av = Erev Tisha b'Av. Only 5782
  (9 Av = Shabbos 6 Aug 2022, fast Sun 7 Aug) is a true nidche. Both years share the "fast begins on Shabbos afternoon /
  Motzaei Shabbos" shape, but the after-fast halacha differs (see §3 item 9).
- **No 5785 sheet covers the fast day itself** (week of Va'eschanan, 3–9 Aug 2025 = wk 45/46 is not in the archive; the
  repo PDF "5785 wk 47 to 50" starts at Re'eh). So the only sheet for a Sunday Tisha b'Av day is 5782.
- 17 Tammuz 5785 (Sun 13 Jul 2025) is also not nidche (17 Tammuz fell on Sunday). 17 Tammuz 5782 is nidche.

Shul decisions touching this theme (catalog, applied 2026-07-26 — i.e. AFTER the 5786 Tisha b'Av sheet of 23 Jul 2026,
so no sheet has been published since them): 1c fast Mincha = weekday Mincha −15; 2e Motzaei-Shabbos Kinos ≈ +30 min;
2f ONE 9 Av Shacharis 9:00; 2h late 9 Av Mincha = shkia −30; 2j refreshments.

---------------------------------------------------------------------------------------------------------------------

## 1. Evidence tables

Engine zmanim below are from `ZmanimEngine` (Bondi). "wk Mincha" = the sheet's Sun–Thurs Mincha for that week.

### 1.1 Minor fast: start / end (17 Tammuz)

| Year | Date | Wd | Sheet wording | Sheet start / end | Engine alos(floor) / tzeis(ceil) | Δ |
|---|---|---|---|---|---|---|
| 5780 | 9 Jul 2020 | Thu | "17 Tammuz on Thurs: fast begins at 5.36am; ends at 5.29pm." | 5:36 / 5:29 | 5:36 / 5:29 | 0 / 0 |
| 5782 | 17 Jul 2022 | Sun (nidche) | "Postponed Fast of 17 Tammuz: Sun. Starts 5:34am, ends 5:33pm" | 5:34 / 5:33 | 5:34 / 5:33 | 0 / 0 |
| 5784 | 23 Jul 2024 | Tue | "Fast of 17 Tammuz on Tues. Fast begins at 5:32am, ends at 5:37pm." | 5:32 / 5:37 | 5:32 / 5:37 | 0 / 0 |
| 5785 | 13 Jul 2025 | Sun | "Fast of 17 Tammuz on Sun. Fast begins at 5:36am, ends at 5:31pm." | 5:36 / 5:31 | 5:36 / 5:31 | 0 / 0 |
| 5786 | 2 Jul 2026 | Thu | boxed: "Fast of 17 Tammuz (Thurs.) starts at 5:37am; ends at 5:26pm." | 5:37 / 5:26 | 5:37 / 5:26 | 0 / 0 |

Engine start/end are exact in all 5 years. Rules 1a/1b need no change.

### 1.2 Fast-day Mincha (all dawn fasts, for the general rule)

| Fast | Date | Wd | wk Mincha (sheet) | Fast Mincha (sheet) | Δ | round5(wk−15) | Engine | OK? |
|---|---|---|---|---|---|---|---|---|
| 17 Tam 5780 | 9 Jul 2020 | Thu | 4:49 | 4:35 | −14 | 4:35 | 4:35 | ✓ |
| 10 Tev 5782 | 14 Dec 2021 | Tue | 7:50 | 7:35 | −15 | 7:35 | – | ✓ |
| 17 Tam 5782 | 17 Jul 2022 | Sun | 4:55 | 4:40 | −15 | 4:40 | 4:40 | ✓ |
| 17 Tam 5784 | 23 Jul 2024 | Tue | 4:58 | **4:43** | −15 | 4:45 | 4:45 | ✗ 2 min |
| T.Esther 5785 | 13 Mar 2025 | Thu | 7:06 | 6:50 | −16 | 6:50 | – | ✓ |
| 17 Tam 5785 | 13 Jul 2025 | Sun | 4:53 | **4:38** | −15 | 4:40 | 4:40 | ✗ 2 min |
| 10 Tev 5786 | 30 Dec 2025 | Tue | 7:58 | 7:45 | −13 | 7:45 | – | ✓ |
| T.Esther 5786 | 2 Mar 2026 | Mon | 7:17 | 7:00 | −17 | 7:00 | – | ✓ |
| 17 Tam 5786 | 2 Jul 2026 | Thu | 4:45 | 4:30 | −15 | 4:30 | 4:30 | ✓ |
| 10 Tev 5787 | 20 Dec 2026 | Sun | 7:55 | 7:40 | −15 | 7:40 | 7:40 | ✓ |

The implemented rule (1c: week Mincha −15, round to 5) reproduces 8/10, including all three of the most recent fasts.
The two misses (5784, 5785) are the gabbai applying −15 without rounding. No change recommended.

### 1.3 Fast-day Maariv vs the week's Maariv

| Fast | Wd | Fast end (sheet) | Week Maariv (sheet) | Sheet splits the Maariv line? |
|---|---|---|---|---|
| 17 Tam 5780 | Thu | 5:29 | Sun–Thurs 5:29 | no (same) |
| 10 Tev 5782 | Tue | 8:31 | Sun–Thurs 8:32 | no (1 min) |
| 17 Tam 5782 | Sun | 5:33 | Mon–Thurs 5:35 | **yes**: "Sun 5:33pm, followed by refreshments; Mon–Thurs 5:35pm" |
| 17 Tam 5784 | Tue | 5:37 | Sun–Thurs 5:38 | no (1 min) |
| 9 Av 5784 | Tue | 5:51 | Wed & Thurs 5:52 | **yes**: "Sun–Tues 5:51pm (Eicha & Kinos on Mon after Maariv); Wed & Thurs 5:52pm" |
| T.Esther 5785 | Thu | 7:42 | Sun–Wed 7:47 | **yes**: "Sun–Wed 7:47pm, Thurs 7:42pm and Megillah at 7:55pm" |
| 17 Tam 5785 | Sun | 5:31 | Mon–Thurs 5:33 | **yes**: "Sun. 5:31pm; Mon.–Thurs. 5:33pm" |
| 10 Tev 5786 | Tue | 8:38 | Sun–Thurs 8:39 | no (1 min) |
| T.Esther 5786 | Mon | 7:56 | Sun,Mon,Wed,Thurs 7:58 | no (2 min) |
| 17 Tam 5786 | Thu | 5:26 | Sun–Thurs 5:26 | no (same) |
| 9 Av 5786 | Thu | 5:37 | Sun–Thurs 5:37 | no (same) |
| 10 Tev 5787 | Sun | 8:35 | Mon–Thurs 8:36 | **yes**: "Sun. 8:35pm; Mon.–Thurs. 8:36pm" |

Pattern: Maariv on the fast day is AT the fast end. Every Sunday fast (3/3) is split, because Sunday is the earliest
tzeis of the week (winter/spring) while the week line carries a later value. Mid-week fasts are split when the gap is
≥ ~2 min (5785 Esther) and otherwise left (0–1 min, 5786 Esther 2 min left). Engine never splits (prints week Maariv
for the fast day, 1–2 min after the printed fast end).

### 1.4 Tisha b'Av — calendar shapes

| Year | 9 Av (observed) | Shape | Sheets |
|---|---|---|---|
| 5780 | Thu 30 Jul 2020 | weekday | "5780 Tisha b'Av" (COVID year) |
| 5782 | Sun 7 Aug 2022 (nidche from Shabbos) | fast begins Shabbos shkia | wk 46–49 + Nine Days guide |
| 5784 | Tue 13 Aug 2024 | weekday | wk 48–51 + "Tisha b'Av details" + Nine Days guide |
| 5785 | Sun 3 Aug 2025 (9 Av itself) | Shabbos = Erev 9 Av | wk 41–44 (Shabbos Chazon only; fast-day sheet missing) |
| 5786 | Thu 23 Jul 2026 | weekday | wk 41–44 v2 + Nine Days guide |

### 1.5 Erev Tisha b'Av Mincha (weekday erev)

| Year | Erev | Sheet | shkia that day | offset | Engine `sd_erev_av9_mincha` (floor5(shkia−80)) |
|---|---|---|---|---|---|
| 5780 | Wed 29 Jul 2020 | "Mincha on Erev Tisha b'Av (no tachanun) 3.45pm" | 5:14 | −89 | 3:50 ✗ |
| 5784 | Mon 12 Aug 2024 | "Mon 3:45pm" / "Mincha on Erev Tisha b'Av (no Tachanun) 3:45pm" | 5:23 | −98 | 4:00 ✗ |
| 5786 | Wed 22 Jul 2026 | "Wed. 3:45pm" | 5:09 | −84 | 3:45 ✓ |

**Fixed 3:45pm in all three years**, across a 14-minute spread of shkia. The shkia−80 formula was fitted to 5786 only.

### 1.6 Fast start (shkia of erev) / fast end

| Year | Sheet start | Engine shkia(nearest) [raw] | Sheet end | Engine tzeis |
|---|---|---|---|---|
| 5780 | Wed 5.14pm | 5:14 [17:13:39] | Thu 5.41pm | 5:41 |
| 5782 | Shabbos 5:19pm "Shkia, start of Fast" | 5:19 [17:18:54] | Sun 5:46pm | 5:46 |
| 5784 | Mon 5:24pm | **5:23** [17:23:29] | Tue 5:51pm | 5:51 |
| 5785 | Shabbos 5:16pm "The Fast of 9 Av begins at" | 5:16 [17:16:18] | (no sheet) | 5:44 |
| 5786 | Wed 5:09pm | 5:09 [17:08:38] | Thu 5:37pm | 5:37 |

Engine correct (5784 is 1 min, noise). Fast-box wording ("Fast of 9 Av: starts Wed. at 5:09pm; ends Thurs. at 5:37pm.")
matches 5786 verbatim.

### 1.7 Tisha b'Av night

| Year | Sheet | Time | Anchor |
|---|---|---|---|
| 5780 | "Maariv, followed by Megillas Eicha, Kinos and a siyum" | 5.41pm | tzeis (weekday Maariv) |
| 5784 | weekly: "Maariv: Sun–Tues 5:51pm (Eicha & Kinos on Mon after Maariv)"; details: "Maariv, followed by Megillas Eicha, Kinos and a siyum 5:51pm" | 5:51pm | weekday Maariv |
| 5786 | "Maariv ... Sun.–Thurs. 5:37pm (Eicha & Kinos on Wed. after Maariv)" | 5:37pm | weekday Maariv |
| 5782 (Motzaei Shabbos) | "Motzaei Shabbos (at home, say "Baruch hamavdil…") 5:58pm" then "Maariv, Megillas Eicha, Kinos, Siyum 6:45pm" | 6:45pm | tzeis_shabbos 5:58 **+47** |
| 5785 (Motzaei Shabbos) | "Motzaei Shabbos; say "Baruch hamavdil…" at home 5:55pm" then "Maariv followed by Eicha & Kinos 6:30pm" | 6:30pm | tzeis_shabbos 5:55 **+35** |

Engine (decision 2e, `round5(tzeis_shabbos+30)`): 6:30 for 5782 (sheet 6:45), **6:25 for 5785 (sheet 6:30)**, and prints it
only as a free note in the FOLLOWING week's block (see §2-C).

### 1.8 Tisha b'Av day

| Line | 5780 (Thu) | 5782 (Sun) | 5784 (Tue) | 5786 (Thu) | Engine |
|---|---|---|---|---|---|
| Shacharis + Kinos | 8.00am & 9.30am | 9:00am (one) | 8:00am & 9:30am | 8:00am & 9:30am | 9:00am one minyan (decision 2f) |
| Chatzos | 12.01pm | 12:01pm | 12:00pm | 12:01pm (guide) | not printed; `chatzos(nearest)` = 12:02 / 12:01 / 12:00 / 12:02 |
| Mincha 1 (Mincha Gedola) | 12.30pm | 12:29pm ("starting with korbonos") | 12:30pm | 12:30pm | 12:30 ✓ (all years) |
| Mincha 2 (late) | 4.45pm "(alternative)" | 4:55pm "also" | 5:00pm "(later)" | 4:40pm | 4:45 ✓ / 4:50 ✗ / 4:55 ✗ / 4:40 ✓ |
| End of fast / Maariv | 5.41pm | 5:46pm | 5:51pm | 5:37pm | ✓ all |
| Refreshments | yes (Gunsberger) | yes | yes | yes | note ✓ |

Late-Mincha anchors:

| Year | Sheet | shkia (raw) | shkia offset | wk Mincha (sheet) | wk Mincha offset | round5(shkia−30) | round5(wkMincha−15) |
|---|---|---|---|---|---|---|---|
| 5780 | 4:45 | 17:14:21 | −29 | (5:02 engine; sheet n/a) | −17 | 4:45 ✓ | 4:45 ✓ |
| 5782 | 4:55 | 17:19:36 | −25 | 5:10 | −15 | 4:50 ✗ | 4:55 ✓ |
| 5784 | 5:00 | 17:24:11 | −24 | 5:13 | −13 | 4:55 ✗ | 5:00 ✓ |
| 5786 | 4:40 | 17:09:18 | −29 | 4:57 | −17 | 4:40 ✓ | 4:40 ✓ |

`round5(week Mincha − 15)` — i.e. exactly the minor-fast rule 1c — fits 4/4; `round5(shkia − 30)` (decision 2h as coded)
fits 2/4, including a miss in 5784.

### 1.9 Shabbos = Erev Tisha b'Av / 9 Av (5782, 5785)

| Line | 5782 (Shabbos 9 Av, 6 Aug 2022) | 5785 (Shabbos 8 Av, 2 Aug 2025) | Engine (both years) |
|---|---|---|---|
| Shabbos header | "Shabbos kodesh: Devarim, Chazon"; section retitled "Shabbos Day, Motzaei Shabbos and start of the Fast (if Moshiach delays)" | "Shabbos kodesh: Devarim, Chazon, Erev Tisha b'Av" | "Devarim, Chazon" |
| Shabbos Mincha | "Mincha: after Musaf, but note that Mincha Gedola time is 12:29pm" | "Mincha (Note early time) 12:25pm" | **"Mincha, Pirkei Avos 3, Seder Nigunim 5:00pm"** |
| Pirkei Avos | none | none | ch. 3 |
| Seder Nigunim | none | none | printed |
| Fast start | "Shkia, start of Fast 5:19pm" | "The Fast of 9 Av begins at 5:16pm" | not in this week's block (fast box lands in next week's block: "starts Shabbos at …") |
| Motzaei Shabbos | "Motzaei Shabbos (at home, say "Baruch hamavdil…") 5:58pm" | "Motzaei Shabbos; say "Baruch hamavdil…" at home 5:55pm" | **"Motzaei Shabbos, Maariv 5:58pm / 5:55pm"** |
| Maariv + Eicha | "Maariv, Megillas Eicha, Kinos, Siyum 6:45pm" | "Maariv followed by Eicha & Kinos 6:30pm" | none in this block; note in next week's block |

### 1.10 Pirkei Avos after a skipped Shabbos Chazon

| Shabbos | 5782 sheet | 5782 engine | 5785 sheet | 5785 engine |
|---|---|---|---|---|
| Mattos-Masei | 2 | 2 | 2 | 2 |
| Devarim (Chazon, erev fast) | — | 3 | — | 3 |
| Va'eschanan | 3 | 4 | (no sheet) | 4 |
| Eikev | 4 | 5 | (no sheet) | 5 |
| Re'eh | 5 | 6 | 5 | 6 |
| Shoftim | 6 | 1 | 6 | 1 |
| Ki Seitzei | 1 & 2 | 2 | 1 & 2 | 2 |
| Ki Savo | (3 & 4) | 3 & 4 | 3 & 4 | 3 & 4 |

In normal years (5784, 5786) engine and sheet agree on every Shabbos (Chazon = ch. 3 in 5784, ch. 2 in 5786; Nine Days
guide item "After Mincha we say the third/second chapter of Pirkei Avos" also agrees).

### 1.11 Nine Days / Rosh Chodesh Av notes on the weekly sheet

| Year | RC Av | Week printed in | RC line | Av line(s) |
|---|---|---|---|---|
| 5782 | Fri 29 Jul 2022 | week containing RC (Mattos-Masei) | "Rosh Chodesh Menachem Av: Thurs night to Fri evening." | ""When Av enters, we reduce our joy and minimise any business involvement that leads to joy." (Luach Colel Chabad 5782)" |
| 5784 | Mon 5 Aug 2024 | week containing RC (Devarim) | "Rosh Chodesh Menachem Av: Sun night to Mon evening" | "When the month of Av comes, we reduce our joy." |
| 5785 | Shabbos 26 Jul 2025 | week ending on RC (Mattos-Masei) | "Rosh Chodesh Menachem Av: Shabbos kodesh" | "When the month of Av comes, we reduce our joy and minimise any business involvement that leads to joy." + "Siyum each night of Menachem Av, up to and including 15th." |
| 5786 | Wed 15 Jul 2026 | week containing RC (Devarim) | "Rosh Chodesh: from Tues. night to Wed. afternoon" | ""When Av enters, we reduce our joy and minimise any business involvement that leads to joy." – Luach Colel Chabad" |

Engine: RC span note only; no Av line in any year. (Engine has the parallel "When Adar enters…" precedent on the sheets:
5785 wk 20–22, 5786 wk 20–22.)

### 1.12 Other lines in these weeks

| Line | 5782 | 5784 | 5785 | 5786 | Engine |
|---|---|---|---|---|---|
| Gimmel Tammuz weekday note (week containing 3 Tammuz) | "Gimmel Tammuz is on Shabbos. Special events planned." | "Gimmel Tammuz: Mon night to Tues evening. Special events TBA" | "Gimmel Tammuz: special events TBA" (Sun) | "Gimmel Tammuz: special farbrengen. Details TBA" (Thu) | nothing (only the Shabbos label when 3 Tammuz is Shabbos) |
| "Extra readings of Torah parsha for the Shabbos before 3 Tammuz" (under Shabbos Shacharis) | — (3 Tammuz was Shabbos; "Chassidus: special shiur 9:15am") | yes (Shabbos 30 Sivan) | yes (Shabbos 2 Tammuz) | yes (Shabbos 29 Sivan) | nothing |
| Early Shabbos Mincha + farbrengen "re Gimmel Tammuz" + "Regular Mincha" | "Mincha, Pirkei Avos 4 … after Musaf (Mincha Gedola 12:25pm)", "Full seudah & farbrengen … after Mincha" | "Early Mincha, Pirkei Avos 4 (after Musaf) 12.25pm" + "Regular Mincha … 4:40pm" | "Early Mincha, Pirkei Avos 4 (after Musaf) from 12:24pm" + "Regular Mincha … 4:40pm" | not printed (Shabbos Mevorchim farbrengen only) | nothing |
| 12–13 Tammuz | "12&13 Tammuz: Sun night to Tues evening. Chag HaGeulah of the Friererdike Rebbe. Special events TBA." (Mon–Tue) | "12-13 Tammuz: special events TBA" (Thu–Fri) | "12-13 Tammuz: special events TBA" (Tue–Wed) | no line (Shabbos–Sun) | nothing |
| Nidche pre-notice (week before) | "17 Tammuz: This year it is on Shabbos, so the Fast is postponed to the next day. Details will be sent out in due course." | – | – | – | nothing |
| Shabbos Chazon / Nachamu labels | "Devarim, Chazon" / "Va'eschanan, Shabbos Nachamu" | "Devarim, Chazon" / "Va'eschanan, Nachamu" | "Devarim, Chazon, Erev Tisha b'Av" | "Devarim, Chazon" / "Va'es'chanan, Nachamu" | ✓ (except "Erev Tisha b'Av") |
| 15 Av | none | none (Mon 19 Aug) | (no sheet) | none (Wed 29 Jul) | none ✓ |
| 10 Av restrictions | guide only: "until the morning of 11 Av" (nidche) | guide/details: until Chatzot Hayom 10 Av (12:00pm) | – | guide: until Chatzot Hayom 10 Av (12:01pm) | none |
| Chatzos on weekly sheet | fast-day section: "Chatzot Hayom (earliest time for tallis & tefillin today) 12:01pm" | "Chatzot Hayom on Mon & Tues: 12:00pm" | – | not on weekly (guide only) | none |
| Kiddush Levana after the fast | guide | details sheet line "…refreshments, Kiddush Levana 5:51pm" | – | guide item 18 | none |

Chatzos rounding: sheets print 12:01 / 12:01 / 12:00 / 12:01 for raw solar noon 12:01:44 / 12:01:15 / 12:00:21 /
12:01:46 — i.e. **floor**. Engine `chatzos(d, "nearest")` gives 12:02 in 5780 and 5786.

---------------------------------------------------------------------------------------------------------------------

## 2. Engine vs sheet diffs (grouped by cause)

Compared week blocks: 5780 (2), 5782 (5), 5784 (8), 5785 (6), 5786 (8). Zmanim rows (misheyakir/netz/shema/shkia/tzeis/
plag/candles) matched within ±1 min everywhere and are not listed. about 50 line-level diffs in theme (≈53 counting wording-only), 12 causes:

**A. Erev Tisha b'Av Mincha is a shkia formula; sheet is fixed 3:45pm** (`sd_erev_av9_mincha`)
- 5780: engine 3:50, sheet 3:45. 5784: engine 4:00, sheet 3:45. (5786 3:45 = 3:45 by coincidence.) — 2 diffs.

**B. Late 9 Av Mincha** (`sd_av9_mincha_2`, round5(shkia−30))
- 5782: engine 4:50, sheet 4:55. 5784: engine 4:55, sheet 5:00. (5780, 5786 match.) — 2 diffs.

**C. Shabbos erev-fast (9 Av on Shabbos or Sunday) is not modelled in the Chazon week block** — 5782 and 5785, 5 lines each
- Shabbos Mincha printed as the regular late-afternoon "Mincha, Pirkei Avos 3, Seder Nigunim 5:00pm" instead of the
  early Mincha (5782 "after Musaf … Mincha Gedola 12:29pm"; 5785 "(Note early time) 12:25pm"), with no Pirkei Avos and
  no Seder Nigunim.
- "Motzaei Shabbos, Maariv 5:55pm" is emitted; the sheet has NO Maariv at that time — it prints "Motzaei Shabbos; say
  'Baruch hamavdil…' at home 5:55pm" and then a separate, later "Maariv followed by Eicha & Kinos 6:30pm". (Changes
  meaning: the engine sends people to shul 35–47 min early.)
- The fast-start line ("The Fast of 9 Av begins at 5:16pm") is missing from the Chazon block. The engine attaches the
  fast box and the "Megillas Eicha & Kinos after Maariv on Motzaei Shabbos (approx …)" note to the NEXT week's block
  (`_fast_entries` / `_av9` key on the fast date, Sunday), so a sheet that ends on Shabbos Chazon says nothing about
  the fast beginning that afternoon.
- Shabbos header lacks "Erev Tisha b'Av" (5785).
- Kinos time: engine 6:25 (5785) vs sheet 6:30; engine 6:30 (5782) vs sheet 6:45.

**D. Sunday Tisha b'Av: regular Sunday Shacharis not removed** (`_av9` only excludes `shacharis_wk_1/2/3`)
- Engine 5782 and 5785 Va'eschanan week prints "Shacharis Sun. 8:00am", "Sun. 9:15am" AND "Sun. 9:00am followed by
  Kinos". Sheet 5782: only "Shacharis, then Kinos (no tallis or tefillin; no tachanun) 9:00am". — 2 diffs (5782) + 2
  (5785, no sheet but same bug).

**E. Pirkei Avos off by one after a skipped Chazon** (`luach._pirkei_avos_schedule`)
- 5782: Devarim, Va'eschanan, Eikev, Re'eh, Shoftim, Ki Seitzei all wrong (6 Shabbosos). 5785: Devarim, Re'eh, Shoftim,
  Ki Seitzei verified wrong against sheets (Va'eschanan, Eikev have no sheet but follow). — 10 sheet-verified diffs.
  Next occurrences: 5789 (2029), 5792, 5796, 5799 (9 Av on Shabbos) and any year 9 Av is Sunday.

**F. Fast-day Maariv not split to the fast end** (`weekday_maariv`)
- 5782 17 Tammuz: sheet "Sun 5:33pm, followed by refreshments; Mon–Thurs 5:35pm", engine Sun–Thurs 5:35.
- 5785 17 Tammuz: sheet "Sun. 5:31pm; Mon.–Thurs. 5:33pm", engine Sun–Thurs 5:33.
- 5784 9 Av: sheet "Sun–Tues 5:51pm …; Wed & Thurs 5:52pm", engine Sun–Thurs 5:52.
- (Outside this theme's sheets, same cause: 5785 Taanis Esther, 5787 10 Teves "Sun. 8:35pm; Mon.–Thurs. 8:36pm" —
  engine prints Sun.–Thurs. 8:36pm.) — 3 diffs in theme.

**G. Fast-day Mincha rounding** (`sd_fast_mincha`)
- 5784: sheet 4:43, engine 4:45. 5785: sheet 4:38, engine 4:40. Gabbai did not round in those two years; did in 5780,
  5782, 5786, 5787. — 2 diffs, no change recommended.

**H. 9 Av Shacharis: engine one minyan 9:00; sheets 8:00 & 9:30** (decision 2f)
- 5780, 5784, 5786 weekday years all print "8:00am & 9:30am followed by Kinos". Engine follows the shul's decision,
  which post-dates all three sheets. Not a bug; listed because every weekday-year sheet disagrees. — 3 diffs.

**I. No Rosh Chodesh Av / Nine Days note** (missing rule 2a)
- All four years print a "When Av enters…" line in the week of Rosh Chodesh Av; 5785 adds the nightly-siyum line.
  Engine prints none. — 4 diffs (+1 siyum line).
- 5785 RC wording: engine "Rosh Chodesh: from Shabbos to the end of Shabbos." vs sheet "Rosh Chodesh Menachem Av:
  Shabbos kodesh" (one-day RC on Shabbos; engine wording reads oddly). — 1 diff.

**J. Gimmel Tammuz and 12–13 Tammuz notes missing** (rules 7a/7b not implemented in the weekly generator)
- Gimmel Tammuz weekday note: 4/4 years on sheets, engine none. "Extra readings of Torah parsha for the Shabbos before
  3 Tammuz": 3/3 applicable years, engine none. 12–13 Tammuz: 3/4 years, engine none. — 10 diffs.

**K. Chatzos not printed on the fast week / rounding**
- 5784 weekly "Chatzot Hayom on Mon & Tues: 12:00pm"; 5782 fast-day section "Chatzot Hayom (earliest time for tallis &
  tefillin today) 12:01pm". 5786 weekly has none. Engine none. — 2 diffs. If added, use floor (see 1.12).

**L. Wording / layout only**
- Nidche label: sheet "Postponed Fast of 17 Tammuz" (5782); engine section "Fast of 17 Tammuz (Nidche)". (The 5785
  Tishrei sheet itself uses "Tzom Gedaliah (Nidche)", so both forms are the gabbai's.)
- 5782 fast-day layout: the Sunday fast gets its own section "Davening times on the Fast day, 10 Menachem Av" and the
  rest is "Davening times during the rest of the week … Mon–Fri / Mon–Thurs"; week title "The week of Parshas
  Va'eschanan & the Fast:". Engine keeps one "Davening times during the week" with Sun. rows.
- 5784 weekly fast start 5:24pm vs engine 5:23pm (raw 17:23:29) — noise.

**Lines the engine emits that the sheets never have:** on a Sunday 9 Av, "Shacharis Sun. 8:00am / 9:15am" (cause D);
on Shabbos Chazon erev-fast, "Motzaei Shabbos, Maariv" at tzeis and "Pirkei Avos 3, Seder Nigunim" (cause C). Nothing
else.

**Not generated at all (separate documents):** the one-page "Tisha b'Av [year]" times sheet (5780, 5784) and the
numbered "The Nine Days" guide (5782, 5784, 5786). The guide is a stable template with ~8 computed slots: Erev Shabbos
Chazon date; Pirkei Avos chapter on Chazon; Erev 9 Av weekday/date; chatzos (erev, day, 10 Av); shkia of erev; and —
when the fast begins Motzaei Shabbos — the 5782 variant text (Havdalah on wine given to a child on Motzaei Shabbos 2 Av,
"Baruch hamavdil" time, borei me'orei ha'esh after Maariv, Havdalah without candle/spices after the fast, meat/wine
"until the morning of 11 Av" when nidche).

---------------------------------------------------------------------------------------------------------------------

## 3. Proposed rule changes (ranked)

1. **Erev Tisha b'Av Mincha = fixed 3:45pm** — `special_days._av9`, `sd_erev_av9_mincha`. Replace
   `_floor5(shkia(erev) − 80)` with constant 15:45 (weekday erev only; unchanged condition `erev.weekday() != 5`).
   Supports: 5780, 5784, 5786 (3/3, incl. most recent). Contradicts: none. **HIGH.**

2. **Skip Pirkei Avos on Shabbos Chazon when it is 8 or 9 Av, and shift the cycle** — `luach._pirkei_avos_schedule`:
   drop from `slots` the Shabbos `s` where `to_hebrew(s)` is 8 Av or 9 Av (equivalently: 9 Av falls on Sunday or
   Shabbos). The existing end-of-year doubling then yields exactly the sheets' sequence (… Shoftim 6, Ki Seitzei 1&2,
   Ki Savo 3&4, Nitzavim 5&6). Supports: 5782 (6 Shabbosos), 5785 (4 Shabbosos verified). Contradicts: none.
   **HIGH** (both occurrences in the archive; 5785 is the most recent applicable year).

3. **Shabbos erev-fast block (9 Av on Shabbos or Sunday)** — `assemble.assemble_week` Shabbos section + `_av9`
   + `_fast_entries`. In the week whose Shabbos is 8 or 9 Av:
   - header labels: add "Erev Tisha b'Av" (5785 wording) after "Chazon";
   - replace `shab_mincha` with "Mincha (Note early time)" at an early time, no Pirkei Avos, no Seder Nigunim
     (time: see Question 3 — 12:25pm in 5785; "after Musaf, Mincha Gedola 12:29pm" in 5782);
   - add "The Fast of 9 Av begins at <shkia(Shabbos), nearest>";
   - replace `motzaei_maariv` with "Motzaei Shabbos; say "Baruch hamavdil…" at home" at tzeis_shabbos;
   - add "Maariv followed by Eicha & Kinos" at tzeis_shabbos + 30 **rounded UP to the next quarter-hour**
     (5785: 5:55+30 → 6:30 ✓; 5782: 5:58+30 → 6:30 vs sheet 6:45, pre-decision). Remove the free-text
     "(approx …)" note from the following week.
   - emit the fast-start line in THIS week's block (the fast box in the next week can keep "starts Shabbos at …").
   Supports: 5782, 5785 (2/2 of this shape). Contradicts: none on structure; Kinos time 6:45 (5782) vs 6:30 (5785) —
   5785 and decision 2e agree on ≈+30/35. **HIGH** for the structure, **MEDIUM** for the two clock times.

4. **Sunday Tisha b'Av: remove the regular Sunday Shacharis** — `_av9`: add `shacharis_sun_1`, `shacharis_sun_2` to the
   rule ids excluded on the fast date (and insert the Kinos line after whichever Shacharis line survives or at the
   Shacharis position). Supports: 5782 (single 9:00am); decision 2f (ONE minyan). **HIGH** (it is a contradiction of
   2f as coded).

5. **Fast-day Maariv = fast end; split the Maariv line when it differs from the week's** — `_minor_fast_mincha` /
   `_av9` (or a shared helper): on the fast day set Maariv to `tzeis(d, "ceil")` (same value as `fast_end_*`); if that
   differs from `weekday_maariv`'s time, `_exclude_days` the fast day and insert e.g. "Maariv | Sun. | 5:31pm"
   (`sd_fast_maariv`). Always split when the fast is Sunday (3/3: 5782, 5785, 5787); mid-week split when the gap is
   ≥ 2 min. Supports: 17 Tam 5782, 17 Tam 5785, 9 Av 5784, T.Esther 5785, 10 Tev 5787 (most recent). Contradicts:
   T.Esther 5786 (2-min gap left unsplit); 1-min gaps unsplit in 5782/5784/5786 Tue fasts. **MEDIUM-HIGH**
   (HIGH for Sunday fasts).

6. **Rosh Chodesh Av note** — new note in `apply_special_days`, printed in the same week as the RC Av span note:
   `"When Av enters, we reduce our joy and minimise any business involvement that leads to joy." – Luach Colel Chabad`
   (5786 wording; mirrors the existing sheets' "When Adar enters…" line). Optionally follow with
   "Siyum each night of Menachem Av, up to and including 15th." (5785 weekly only; 5780/5782/5784 put the nightly
   siyum on the Tisha b'Av sheet instead). Supports note: 5782, 5784, 5785, 5786 (4/4). **HIGH** for the Av line,
   **LOW-MEDIUM** for the siyum line on the weekly sheet.
   Also: when RC is a single day on Shabbos, print "Rosh Chodesh <Month>: Shabbos kodesh" rather than "from Shabbos to
   the end of Shabbos" (`_rosh_chodesh_span`) — 5785, 1 instance, **MEDIUM**.

7. **Late 9 Av Mincha: use the minor-fast rule (week Mincha − 15, round 5)** instead of `round5(shkia − 30)` —
   `sd_av9_mincha_2`. Fits 5780/5782/5784/5786 (4/4) vs 2/4 for the coded rule; identical output in the most recent
   year (5786, 4:40). **Conflicts with the wording of decision 2h ("shkia −30")**, so do not change without asking —
   see Question 1. Evidence strength MEDIUM-HIGH; action: ask.

8. **Gimmel Tammuz lines** — new notes (rule 7a, not yet in the weekly generator):
   (a) week containing 3 Tammuz: "Gimmel Tammuz: special farbrengen. Details TBA" (5786 wording; 5784 added the span
   "Mon night to Tues evening") — 4/4 years, **HIGH**;
   (b) under Shabbos Shacharis on the Shabbos before 3 Tammuz: "Extra readings of Torah parsha for the Shabbos before
   3 Tammuz" — 5784, 5785, 5786 (3/3 where 3 Tammuz was a weekday), **HIGH**;
   (c) the early Shabbos Mincha (≈12:25pm) + "Farbrengen re Gimmel Tammuz after Mincha" + "Regular Mincha" set:
   5782, 5784, 5785 yes, 5786 no — event-dependent, leave to manual edit. **LOW.**

9. **12–13 Tammuz note** — week containing 12 Tammuz: "12-13 Tammuz: special events TBA" (5784/5785 wording).
   Supports 5782, 5784, 5785; absent 5786 (fell Shabbos–Sunday, straddling two sheets). **MEDIUM**; suggest emit only
   when 12 Tammuz is Sun–Thu, pending Question 6.

10. **Chatzos rounding = floor** wherever chatzos hayom is printed (Tisha b'Av, Nittel, Nine Days guide) —
    `zmanim.chatzos` callers. 4/4 Tisha b'Av years (12:01/12:01/12:00/12:01) match floor; nearest misses 2/4.
    **MEDIUM** (1-minute effect).

11. **Tisha b'Av week extras (optional lines)** — "Chatzot Hayom on <erev> & <day>: HH:MM" under the fast box (5784
    weekly; 5782 fast-day section; not in 5786 weekly) — **LOW**. Kiddush Levana mention after the fast appears only
    on the details sheet / guide, never the weekly sheet — no change.

12. **After-fast restriction wording in any generated guide**: nidche (9 Av on Shabbos) → "until the morning of 11 Av";
    otherwise (incl. 9 Av on Sunday) → "until after Chatzot Hayom on 10 Av (HH:MM)". Guide-only. **HIGH** as halacha,
    only relevant if the guide is generated.

No change recommended: fast start/end (rules 1a/1b) — exact 5/5; fast-day Mincha (1c) — 8/10 with both misses being
un-rounded −15; Mincha Gedola minyan 12:30 — 4/4; 9 Av fast box wording; refreshments note; Chazon/Nachamu labels;
no 15 Av line (sheets never print one).

---------------------------------------------------------------------------------------------------------------------

## 4. Questions for the shul

1. **Late Mincha on Tisha b'Av**: the sheets printed 4:45 (5780), 4:55 (5782), 5:00 (5784), 4:40 (5786). All four equal
   "that week's ordinary Mincha, 15 minutes earlier"; only two of them equal "30 minutes before shkia" (the others are
   25 before). Which should the generator use — 15 min before the week's Mincha, or a strict 30 min before shkia?
2. **Tisha b'Av morning**: every weekday year printed two minyanim (8:00am & 9:30am); only the Sunday year (5782) had
   one at 9:00am. You told us "one minyan at 9:00am". Does that apply to weekday years too, or only when it falls on
   Sunday?
3. **Shabbos erev Tisha b'Av Mincha** (next: 2029): 5785 printed 12:25pm, but Mincha Gedola that Shabbos was about
   12:28 (5782 printed "Mincha Gedola 12:29pm"). Should the sheet print a fixed 12:30pm, "after Musaf (not before
   Mincha Gedola HH:MM)", or 12:25pm as in 5785?
4. **Motzaei-Shabbos Tisha b'Av Maariv/Eicha**: 6:45pm in 5782 (47 min after Shabbos) and 6:30pm in 5785 (35 min). Is
   "30 minutes after Shabbos ends, rounded up to the next quarter-hour" the right rule?
5. **Maariv on a fast day**: should the sheet always show the fast day's Maariv at the exact end-of-fast time (as on
   Sunday fasts: "Sun. 5:31pm; Mon.–Thurs. 5:33pm"), even when that is only 1 minute different from the rest of the
   week?
6. **12–13 Tammuz and Gimmel Tammuz**: print "12-13 Tammuz: special events TBA" and "Gimmel Tammuz: special
   farbrengen. Details TBA" automatically every year (also when the date is on Shabbos/Sunday), or leave both for
   manual entry?
7. **Nightly siyum**: should "Siyum each night of Menachem Av, up to and including 15th" be printed on the weekly sheet
   every year (it was in 5785 only), and should it run to 15 Av as printed?
8. **Separate Tisha b'Av documents**: do you want the generator to produce the one-page "Tisha b'Av times" sheet and
   the numbered "Nine Days" guide each year (dates/times filled in automatically), or will those stay hand-made?
9. **Nidche wording**: "Postponed Fast of 17 Tammuz" (5782 weekly) or "Fast of 17 Tammuz (Nidche)" (style of the
   5785 Tishrei sheet)?

---------------------------------------------------------------------------------------------------------------------

## 5. Sheet typos / anomalies noticed (not rules)

- 5786 wk 41–44 (non-v2): "Fast of 9 Av: starts Wed. at 5:09am" — fixed to pm in v2.
- 5784 wk 48–51, Re'eh: "Morning Shema … finish by 9:204m".
- 5785 wk 47–50, Shoftim week (24–30 Aug 2025): "Maariv Sun. 5:31pm; Mon.–Thurs. 6:00pm" — 5:31pm is the 17 Tammuz
  fast-end carried over by copy-paste (tzeis that Sunday ≈ 6:00pm); not a rule.
- 5786 Matos–Masei: "Public holiday on Mon." (6 Jul 2026 is not a NSW public holiday; the 9:15am weekday Shacharis
  that fortnight is the school-holiday minyan).
- 5782 wk 42–45: "Friererdike Rebbe" spelling.
- 5786 Shabbos Mincha on Chazon/Nachamu weeks printed 4:45 / 4:50 where the engine gives 4:50 / 4:55 (regular
  Shabbos-Mincha rule, outside this theme — flag for whoever owns Shabbos Mincha).
