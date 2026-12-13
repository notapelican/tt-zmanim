# Findings: omer-shavuos-regular

Scope: 18 sheets (5780 wk30-33 … 5787 wk08-10), 57 regular week blocks + 5 Shavuos schedules
(5781, 5782, 5784, 5785, 5786; no 5783 Shavuos sheet in the archive). For the seasonal switches I
also scanned every other `times -wk` sheet in the archive (173 week blocks, 2020-2026).
Working files (scripts, per-week dumps): `/tmp/claude-0/s/311202890986/scratchpad/work/osr/`
(`cmp.out` = full sheet-vs-engine diff per week, `season.out` = early-minyan/halacha/2pm presence for
all 173 weeks, `stats.py` = rule scoring). Engine = repo HEAD 6ff6cfd.

Legend: tz6 = weekday tzeis (6°, ceil); tz8.5 = motzaei tzeis; candles = shkia-18 (nearest).
COVID years (5780-5782) marked (C).

---------------------------------------------------------------------------------------------------
## 0. Headline results

1. **Two calendar-shape bugs in the Yom Tov day blocks (halachically wrong output).**
   - *Yom Tov day 1 on Friday (Shavuos 5783, 5786; any YT)*: engine prints
     "Candle lighting not before 5:38pm / Maariv 5:38pm" for Friday night (tz8.5). The sheet prints
     "Candle lighting (Shabbos & Yom Tov) 4:40pm / Maariv (Shabbos & Yom Tov) 5:30pm". Candles on a
     Friday must be at the regular Shabbos time. Cause: in `assemble_day` the `if next_yt:` branch
     precedes `elif next_shabbos:`.
   - *Erev Yom Tov on Shabbos (Shavuos 5782; any YT starting Motzaei Shabbos)*: engine emits an
     "Erev Shavuos" day block on Shabbos with "Candle lighting 4:36pm, Mincha 4:44pm, Maariv (Yom Tov)
     5:21pm". The sheet prints "Candle lighting ("Yom Tov") & Shechechianu … not before 5:34pm;
     Maariv (incl "Vatodienu" in Shmonei Esrei) 5:34pm; Make Kiddush in the order יקנהז" (5:34 = tz8.5).
2. **Shabbos Mincha is the printed Friday candle-lighting time rounded to the nearest 5 minutes**, not
   Shabbos shkia-18 snapped to 5. Archive-wide: 163/173 exact vs 141/173 for the engine rule;
   5786: 39/40 vs 33/40; 5787: 10/10 vs 9/10. The 10 residuals are special Shabbosos/typos.
3. **Early-minyan season**: ends when Friday candle lighting drops below **6:45pm** (ON at 6:47, 6:49,
   6:53; OFF at 6:44, 6:42, 6:39, 6:38), and starts on **Erev Shabbos Noach** (never Erev Shabbos
   Bereishis: OFF at 6:55 in 5783 and 6:52 in 5786, both Bereishis). Engine's `plag >= 17:50` gets
   3 boundary weeks wrong. Also suppressed (engine does not) when 10 Teves is Friday (2 of 2).
4. **Shavuos content is almost entirely missing** from the engine: Aseres Hadibros, Yizkor, 2nd-day
   early Mincha + farbrengen (decision 6e), Tikkun Leil Shavuos, Alos, Eruv Tavshilin, Isru Chag,
   "No tachanun during the first twelve days of Sivan".
5. **Omer-period notes missing**: Pesach Sheni (6/6 years printed), Lag b'Omer (6/6), Gimmel Tammuz
   (3/3 in scope), and NSW's Anzac-Day-Monday public holiday 2026 (engine has no observed-Monday).
6. The regular-week machinery otherwise holds up very well on these sheets: weekday Mincha 121/131,
   Maariv 124/135 (rest ±1 or special days), Erev Shabbos Mincha = candles+8 42/44 in 5786-5787,
   Kabbolas Shabbos = tz6-10 41/45 in 5786-5787, Motzaei 170/176 (rest ±1), early-minyan Mincha 57/59.

---------------------------------------------------------------------------------------------------
## 1. Evidence tables

### 1.1 Shavuos — calendar shape and printed lines

| Year | Erev | Day 1 | Day 2 | Sheet |
|---|---|---|---|---|
| 5781 (C) | Sun 16 May 21 | Mon | Tue | wk 35-36 & Shavuos |
| 5782 (C-tail) | **Shabbos** 4 Jun 22 | Sun | Mon | wk 39-41 |
| 5784 | Tue 11 Jun 24 | Wed | Thu | wk 39 |
| 5785 | Sun 1 Jun 25 | Mon | Tue | wk 35 & 36 |
| 5786 | Thu 21 May 26 | **Fri** | **Shabbos** | wk 34-36 |

**Erev Shavuos / 1st night**

| Line | 5781 | 5782 (Motzaei Shab.) | 5784 | 5785 | 5786 | Zman / pattern | Engine |
|---|---|---|---|---|---|---|---|
| "Sha'a Asiris (start of 10th hour…)" | 2:26pm | — | 2:24pm | 2:23pm | 2:25pm | sea-level netz + 9/12·(shkia-netz), floor: 14:26:45 / 14:24:00 / 14:23:30 / 14:25:15 — 4/4 | omitted (decision 6a says not needed) |
| "Candle lighting (Yom Tov)" | 4:44 | "not before 5:34pm" + "& Shechechianu" | 4:35 | 4:36 | 4:41 | candles +0 (4/4); 5782 = tz8.5 +0 | 4:44 / **4:36 (wrong, Shabbos)** / 4:35 / 4:36 / 4:41 |
| "Mincha" | 4:49 | — (Shabbos Mincha 4:35) | 4:43 | 4:43 | 4:50 | = that week's weekday Mincha (min shkia-10): 4:49 / 4:43 / 4:43 / 4:49(+1) | candles+8: 4:52 / 4:44(on Shabbos!) / 4:43 / 4:44 / 4:49 |
| "Maariv (Yom Tov)" | 5:30 | 5:34 "(incl “Vatodienu”…)" | 5:25 | 5:25 | 5:30 | tz6 = 5:29 / 5:21 / 5:22 / 5:26 → **ceil to 5 min** 4/4; 5782 = tz8.5 | tz6 exact: 5:29 / **5:21** / 5:21 / 5:22 / 5:26 |
| "Make Kiddush in the order יקנהז" | — | printed | — | — | — | Motzaei-Shabbos start only | omitted |
| "Tikkun Leil Shavuos program … Details TBA" | ✓ | "…at TT, with refreshments. Starts at 9:30pm. Details TBA" | ✓ | ✓ | ✓ | 5/5 | omitted |
| "Remember to make an Eruv Tavshilin on Thurs." | n/a | n/a | n/a | n/a | ✓ | needed iff YT day 1 or 2 is Friday | omitted (no eruv-tavshilin code anywhere in engine/) |
| Tikkun Leil Shavuos promo box + "May we all merit to receive the Torah… b'simcha uv'pnimiyus…" | ✓ | ✓ | ✓ (wk38 sheet) | ✓ | ✓ | printed in the sheet's spare space, week before | omitted |

**Day 1**

| Line | 5781 | 5782 | 5784 | 5785 | 5786 (Fri) | Zman / pattern | Engine |
|---|---|---|---|---|---|---|---|
| "Alos hashachar (dawn)" | 5:20am | 5:30am | 5:33am | 5:29am | 5:23am "(Friday, dawn)" | alos 16.9° +0, 5/5 | omitted |
| Mi'sheyakir (earliest time for morning Shema) | — | approx 6:05am (+Netz 6:54) | — | — | approx 5:57am | misheyakir +0/+1 | omitted |
| Morning Shema | "Latest morning Shema 9.14am" (each day) | "(days 1&2) finish by 9:21am" | — | — | 9:16am each day | sof zman shema | "Morning Shema (for both days)" ✓ |
| "Shacharis (Aseres Hadibros approx 11:15am)²" | 10:00 | 10:00 | 10:00 | 10:00 | 10:00 | fixed 5/5 | "Shacharis 10:00am" — no Aseres Hadibros |
| "Mincha" | 4:45 | 4:40 | 4:43 | 4:43 | 4:50 | last 3 yrs = same as Erev Mincha | shkia-10: 4:51 / 4:43 / 4:43 / 4:44 / 4:48 |
| 2nd-night "Candle lighting (Yom Tov) … not before" | 5:41 | 5:34 "& Shechechianu" | "Wed not before 5:34pm" | "Mon. not before 5:34pm" | **"Candle lighting (Shabbos & Yom Tov) 4:40pm"** | tz8.5 +0 (4/4); Friday = regular candles | 5:41 / 5:34 / 5:34 / 5:34 / **"not before 5:38pm" (wrong)** |
| 2nd-night "Maariv (Yom Tov)" | 5:41 | 5:34 | 5:35 | 5:35 | **"Maariv (Shabbos & Yom Tov) 5:30pm"** | tz8.5 (5781-82), ceil-to-5 of tz8.5 (5784-85); Friday: same 5:30 as erev (ceil5 of tz6 5:26) | 5:41 / 5:34 / 5:34 / 5:34 / **5:38** |

**Day 2**

| Line | 5781 | 5782 | 5784 | 5785 | 5786 (Shabbos) | Zman / pattern | Engine |
|---|---|---|---|---|---|---|---|
| "Shacharis (Yizkor approx 11:30am)" | 10:00 | 10:00 | 10:00 | 10:00 | 10:00 | fixed 5/5 | "Shacharis 10:00am" — **no Yizkor** (engine has Yizkor only for YK and Shemini Atzeres) |
| "Mincha (followed by farbrengen – see below³)" | 4:15 | 4:15 | 4:15 | 4:15 | 4:20 | **round5(candle-lighting time) - 20**: 4:25✗ / 4:15 / 4:15 / 4:15 / 4:20 (4/5; miss is the COVID year). Relative to day-1 Mincha it is 25-30 min earlier. | shkia-10: 4:51 / 4:43 / 4:43 / 4:44 / 4:48 — decision 6e not implemented |
| "Shkia" | — | — | — | — | 4:58pm | | omitted |
| End of YT | "Motzaei Yom Tov & Maariv 5.40pm" | "Motzaei Yom Tov, Maariv 5:34pm" | "Motzaei Yom Tov & Maariv 5:34pm" | same 5:34pm | "Motzaei Shabbos, Motzaei Yom Tov, Maariv 5:38pm" | tz8.5 +0, 5/5 | time ✓; label "Yom Tov ends; Maariv" |

Footnotes printed on every Shavuos sheet (5781-5786), verbatim 5786:
- "2. Aseres Hadibros: 1st day Shavuos: (approx 11:15am). Bring children to shule so they can hear the
  reading. After the leining there will be an icecream party for children. A big “thank you” to the
  sponsors." (5781/5784 name the sponsors.)
- "3. Farbrengen on 2nd day Shavuos: following Mincha, with washing, to see out the Yom Tov. Hence the
  early start for Mincha."

**Around Shavuos**

| Line | Years | Engine |
|---|---|---|
| "No tachanun during the first twelve days of Sivan." — printed in the week block that contains 1 Sivan, directly under the Rosh Chodesh line | 5784 (wk38), 5785, 5786; not 5781/5782 | omitted |
| Isru Chag: "Isru Chag: 8 Sivan" (5781), "8 Sivan: Isru Chag" (5784, 5785), "Davening times during the week (8 Sivan: Isru Chag)" (5786, 8 Sivan = Sunday of next week) | 4/5 (not 5782) | omitted (luach only labels 23 Nisan) |
| Post-YT weekday block: "Davening times Wed–Fri" / "Davening & other times Tues–Fri" with Shacharis/Mincha/Maariv for the remaining days | 5/5 | ✓ (day_spec handled) |
| Shabbos line carries the Hebrew date on Shavuos sheets: "Shabbos kodesh: Naso 9 Sivan" / "Naso 11 Sivan" / "Naso 14 Sivan" | 5784-5786 | not emitted (cosmetic) |
| 5782: Shabbos block ends "Motzaei Shabbos & 1st night Shavuos – see below … 5:34pm" | 1/1 | prints "Motzaei Shabbos, Maariv 5:34pm" + the wrong Erev block |
| 5786 Bemidbar (Motzaei Shabbos = Rosh Chodesh): "Motzaei Shabbos, Maariv (Rosh Chodesh) … 5:41pm" | 1 | plain label |

### 1.2 Sefirah annotation on the Friday-night line

| Year | Printed form (Kabbolas Shabbos line) | Weeks |
|---|---|---|
| 5780 (C) | "Kabbolas Shabbos followed by Maariv (Sefirah 16)" / 23 / 30 / 37 | 4/4 |
| 5781 (C) | "… followed by Maariv (48 L’Omer)" | 1/1 |
| 5782 | "… followed by Maariv & Sefirah 21" / 28 / 35 / 42; "(Sefirah 49)" | 5/5 |
| 5783 | "(Sefirah 16)" / 23 / 30 / 37 | 4/4 |
| 5784 | "(Sefirah 18)" / 25 / 32 / 39; wk38 (count 46) omitted | 4/5 |
| 5785 | none (wk31-35: 5 Omer Fridays) | 0/5 |
| 5786 | none (wk30-34: 5 Omer Fridays) | 0/5 |

N is always the count said that night (= omer day of Shabbos). Never printed on the weekday Maariv
line. Engine: `omer_day` exists only on day blocks; nothing on the week's Kabbolas Shabbos line.
Shul decision 5a = "Confirmed", but the two most recent years dropped it → question Q1.

### 1.3 Pesach Sheni / Lag b'Omer notes (printed in the top zmanim block of the week)

| Year | 14 Iyar | Sheet text | 18 Iyar | Sheet text |
|---|---|---|---|---|
| 5780 | Fri 8 May 20 | "Pesach Sheni: 14 Iyar (Thurs night and Friday daytime)" | Tue 12 May | "Lag b’Omer: 18 Iyar (from Mon night to Tues evening)" |
| 5782 | Sun 15 May 22 | "Pesach Sheni: 14 Iyar (Motzaei Shabbos 13 Iyar to Sun evening)" | Thu 19 May | "Lag b’Omer: 18 Iyar (from Wed night to Thurs evening). Events TBA" |
| 5783 | Fri 5 May 23 | "Pesach Sheni: 14 Iyar (Thurs night and Friday daytime)" | Tue 9 May | "Lag b’Omer: 18 Iyar (Mon night to Tues evening) Special events TBA" |
| 5784 | Wed 22 May 24 | "Pesach Sheni: 14 Iyar (Tues night and Wed daytime)" | **Sun** 26 May | previous week's block: "Lag b’Omer: 18 Iyar (from motzaei Shabbos to Sun evening). Special events TBA" + in the Shabbos section "Lag b’Omer: from motzaei Shabbos to Sun evening. Special events."; the Sunday's own week: "Lag b’Omer continuing on Sunday" |
| 5785 | Mon 12 May 25 | "Pesach Sheni: 14 Iyar (Sun. night and Mon. daytime)" | Fri 16 May | "Lag b’Omer: 18 Iyar (Thurs. night and Fri.). Special events TBA" + "(No Tachanun on either of the above)" |
| 5786 | Fri 1 May 26 | "Pesach Sheni: 14 Iyar (Thurs. night and Fri. daytime).No Tachanun." | Tue 5 May | "Lag b’Omer: 18 Iyar (Mon. night and Tues.). Special events TBA" + "(No Tachanun)" |

Engine: emits neither (luach has the labels "Pesach Sheni"/"Lag BaOmer"; no note is generated).
"No Tachanun" appears from 5785.

### 1.4 Gimmel Tammuz / 12-13 Tammuz

| Year | 3 Tammuz | Shabbos before | Sheet |
|---|---|---|---|
| 5784 | Tue 9 Jul 24 | 6 Jul (30 Sivan, R"Ch) | Shabbos: "Extra readings of Torah parsha for the Shabbos before 3 Tammuz"; revised single sheet (wk 42) adds "Farbrengen & seudah on Shabbos Rosh Chodesh (see below)", "Early Mincha, Pirkei Avos 4 (after Musaf) … 12.25pm", "Farbrengen re Gimmel Tammuz … after Mincha", "Regular Mincha, Pirkei Avos 4, Seder Nigunim … 4:40pm". Next week top block: "Gimmel Tammuz: Mon night to Tues evening. Special events TBA" |
| 5785 | Sun 29 Jun 25 | 28 Jun (2 Tammuz) | top: "Farbrengen on Shabbos kodesh 2 Tammuz (see below)"; Shabbos: "Extra readings…", "Early Mincha, Pirkei Avos 4 (after Musaf) … from 12:24pm", "Kiddush/ farbrengen re Gimmel Tammuz … after Mincha", "Regular Mincha, Pirkei Avos 4, Seder Nigunim … 4:40pm". Next week: "Gimmel Tammuz: special events TBA" |
| 5786 | Thu 18 Jun 26 | 13 Jun (28 Sivan, Mevorchim) | Shabbos: "Extra readings of Torah parsha for the Shabbos before 3 Tammuz" only (no early Mincha). Week of 3 Tammuz: "Gimmel Tammuz: special farbrengen. Details TBA" |

Early Mincha = Mincha Gedola (sea-level netz + 6.5 hours): 6 Jul 24 → 12:24:55 (sheet 12:25); 28 Jun 25
→ 12:23:17 (sheet "from 12:24pm") → ceil. The Shabbos farbrengen ran when 3 Tammuz was Sun-Tue
(5784, 5785; 5782 when it was Shabbos itself), not when Thursday (5786).
12-13 Tammuz: outside my sheets except by absence — 5786 wk40 (12 Tammuz = Shabbos 27 Jun 26) prints
nothing. Other sheets: "12-13 Tammuz: special events TBA" (5784 wk44, 5785 wk41), long form 5782.
Engine: nothing for either (luach labels only).

### 1.5 Regular week: zman-anchored minyan lines, my sheets (57 week blocks)

Offsets in parentheses are sheet minus the zman in the column to its left.
Columns: Sunday of week | min shkia Sun-Thu | weekday Mincha | max tz6 Sun-Thu | weekday Maariv |
Fri candles | Erev Shabbos Mincha | Fri tz6 | Kabbolas Shabbos | Shabbos shkia | Shabbos Mincha |
tz8.5 | Motzaei Maariv. "—" = line absent/irregular that week (Yom Tov, split spec).

| Sun | shkia | Mincha | tz6 | Maariv | candles | ES Mincha | tz6 Fri | K.Shabbos | shkia Shab | Shab Mincha | tz8.5 | Motzaei |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2020-04-19 | 5:23 | 5:13 (-10) | 5:53 | 5:53 (+0) | 5:04 | 5:10 (+6) | 5:48 | 5:40 (-8) | 5:20 | 5:05 (-15) | 5:58 | 5:58 (+0) |
| 2020-04-26 | 5:15 | 5:05 (-10) | 5:46 | 5:46 (+0) | 4:56 | 5:00 (+4) | 5:41 | 5:35 (-6) | 5:13 | 4:55 (-18) | 5:52 | 5:52 (+0) |
| 2020-05-03 | 5:09 | 4:59 (-10) | 5:39 | 5:39 (+0) | 4:50 | 4:55 (+5) | 5:35 | 5:25 (-10) | 5:07 | 4:50 (-17) | 5:46 | 5:46 (+0) |
| 2020-05-10 | 5:03 | 4:53 (-10) | 5:33 | 5:33 (+0) | 4:44 | 4:50 (+6) | 5:29 | 5:20 (-9) | 5:02 | 4:45 (-17) | 5:41 | 5:41 (+0) |
| 2020-11-08 | 7:30 | 7:20 (-10) | 8:01 | 8:01 (+0) | 7:17 | 7:24 (+7) | 8:02 | 7:52 (-10) | 7:35 | 7:15 (-20) | 8:17 | 8:17 (+0) |
| 2020-11-15 | 7:36 | 7:26 (-10) | 8:09 | 8:09 (+0) | 7:23 | 7:30 (+7) | 8:10 | 8:00 (-10) | 7:42 | 7:25 (-17) | 8:24 | 8:24 (+0) |
| 2020-11-22 | 7:43 | 7:33 (-10) | 8:16 | 8:16 (+0) | 7:30 | 7:38 (+8) | 8:17 | 8:07 (-10) | 7:49 | 7:30 (-19) | 8:31 | 8:31 (+0) |
| 2021-05-09 | 5:04 | 4:54 (-10) | 5:34 | 5:34 (+0) | 4:45 | 4:53 (+8) | 5:30 | 5:20 (-10) | 5:03 | 4:45 (-18) | 5:42 | 5:42 (+0) |
| 2021-05-16 | 4:59 | — () | 5:29 | — () | 4:41 | 4:49 (+8) | 5:26 | 5:16 (-10) | 4:58 | 4:40 (-18) | 5:38 | 5:38 (+0) |
| 2022-05-01 | 5:11 | 5:00 (-11) | 5:41 | 5:41 (+0) | 4:52 | 5:00 (+8) | 5:37 | 5:27 (-10) | 5:09 | 4:50 (-19) | 5:48 | 5:48 (+0) |
| 2022-05-08 | 5:05 | 4:55 (-10) | 5:35 | 5:35 (+0) | 4:46 | 4:54 (+8) | 5:31 | 5:21 (-10) | 5:03 | 4:45 (-18) | 5:43 | 5:43 (+0) |
| 2022-05-15 | 5:00 | 4:50 (-10) | 5:30 | 5:30 (+0) | 4:41 | 4:50 (+9) | 5:27 | 5:17 (-10) | 4:59 | 4:40 (-19) | 5:39 | 5:39 (+0) |
| 2022-05-22 | 4:56 | 4:46 (-10) | 5:26 | 5:26 (+0) | 4:38 | 4:46 (+8) | 5:24 | 5:14 (-10) | 4:56 | 4:38 (-18) | 5:36 | 5:36 (+0) |
| 2022-05-29 | 4:54 | — () | 5:23 | — () | 4:36 | 4:44 (+8) | 5:22 | 5:15 (-7) | 4:54 | 4:35 (-19) | 5:34 | 5:34 (+0) |
| 2022-06-05 | 4:53 | — () | 5:21 | — () | 4:35 | 4:43 (+8) | 5:21 | 5:15 (-6) | 4:53 | 4:35 (-18) | 5:33 | 5:34 (+1) |
| 2022-06-12 | 4:53 | — () | 5:21 | — () | 4:35 | 4:43 (+8) | 5:21 | 5:15 (-6) | 4:53 | 4:35 (-18) | 5:34 | 5:34 (+0) |
| 2023-04-16 | 5:27 | 5:17 (-10) | 5:57 | 5:57 (+0) | 5:08 | 5:15 (+7) | 5:52 | 5:42 (-10) | 5:25 | 5:10 (-15) | 6:02 | 6:02 (+0) |
| 2023-04-23 | 5:19 | 5:09 (-10) | 5:50 | 5:50 (+0) | 5:00 | 5:08 (+8) | 5:44 | 5:34 (-10) | 5:17 | 5:00 (-17) | 5:55 | 5:55 (+0) |
| 2023-04-30 | 5:12 | 5:02 (-10) | 5:42 | 5:42 (+0) | 4:53 | 5:00 (+7) | 5:38 | 5:28 (-10) | 5:10 | 4:55 (-15) | 5:49 | 5:49 (+0) |
| 2023-05-07 | 5:06 | 4:56 (-10) | 5:36 | 5:36 (+0) | 4:47 | 4:55 (+8) | 5:32 | 5:22 (-10) | 5:04 | 4:45 (-19) | 5:43 | 5:43 (+0) |
| 2024-05-05 | 5:07 | 4:57 (-10) | 5:37 | 5:37 (+0) | 4:48 | 4:56 (+8) | 5:33 | 5:25 (-8) | 5:05 | 4:45 (-20) | 5:44 | 5:44 (+0) |
| 2024-05-12 | 5:02 | 4:52 (-10) | 5:31 | 5:32 (+1) | 4:43 | 4:50 (+7) | 5:28 | 5:20 (-8) | 5:00 | 4:45 (-15) | 5:40 | 5:40 (+0) |
| 2024-05-19 | 4:58 | 4:48 (-10) | 5:27 | 5:27 (+0) | 4:39 | 4:47 (+8) | 5:25 | 5:15 (-10) | 4:57 | 4:40 (-17) | 5:37 | 5:37 (+0) |
| 2024-05-26 | 4:55 | 4:45 (-10) | 5:24 | 5:23 (-1) | 4:36 | 4:34 (-2) | 5:22 | 5:12 (-10) | 4:54 | 4:35 (-19) | 5:34 | 5:35 (+1) |
| 2024-06-02 | 4:53 | 4:43 (-10) | 5:22 | 5:22 (+0) | 4:35 | 4:43 (+8) | 5:21 | 5:11 (-10) | 4:53 | 4:35 (-18) | 5:34 | 5:34 (+0) |
| 2024-06-09 | 4:53 | — () | 5:21 | — () | 4:35 | 4:43 (+8) | 5:21 | 5:11 (-10) | 4:53 | 4:35 (-18) | 5:34 | 5:34 (+0) |
| 2024-06-16 | 4:53 | 4:43 (-10) | 5:22 | 5:22 (+0) | 4:36 | 4:44 (+8) | 5:22 | 5:12 (-10) | 4:54 | 4:35 (-19) | 5:35 | 5:35 (+0) |
| 2024-06-23 | 4:54 | 4:44 (-10) | 5:24 | 5:24 (+0) | 4:38 | 4:46 (+8) | 5:24 | 5:15 (-9) | 4:56 | 4:40 (-16) | 5:37 | 5:37 (+0) |
| 2024-06-30 | 4:57 | 4:47 (-10) | 5:27 | 5:27 (+0) | 4:41 | 4:49 (+8) | 5:27 | 5:17 (-10) | 4:59 | 4:40 (-19) | 5:40 | 5:40 (+0) |
| 2024-07-07 | 5:00 | 4:50 (-10) | 5:30 | 5:30 (+0) | 4:45 | 4:53 (+8) | 5:31 | 5:21 (-10) | 5:03 | 4:45 (-18) | 5:44 | 5:44 (+0) |
| 2025-04-27 | 5:14 | 5:04 (-10) | 5:45 | 5:45 (+0) | 4:55 | 5:00 (+5) | 5:40 | 5:30 (-10) | 5:13 | 4:55 (-18) | 5:51 | 5:51 (+0) |
| 2025-05-04 | 5:08 | 4:58 (-10) | 5:38 | 5:38 (+0) | 4:49 | 4:55 (+6) | 5:34 | 5:25 (-9) | 5:06 | 4:50 (-16) | 5:45 | 5:45 (+0) |
| 2025-05-11 | 5:03 | 4:53 (-10) | 5:32 | 5:32 (+0) | 4:44 | 4:50 (+6) | 5:29 | 5:20 (-9) | 5:01 | 4:45 (-16) | 5:41 | 5:41 (+0) |
| 2025-05-18 | 4:58 | 4:48 (-10) | 5:28 | 5:28 (+0) | 4:40 | 4:45 (+5) | 5:25 | 5:15 (-10) | 4:57 | 4:40 (-17) | 5:37 | 5:37 (+0) |
| 2025-05-25 | 4:55 | 4:45 (-10) | 5:24 | 5:24 (+0) | 4:37 | 4:45 (+8) | 5:23 | 5:15 (-8) | 4:54 | 4:35 (-19) | 5:35 | 5:35 (+0) |
| 2025-06-01 | 4:53 | — () | 5:22 | — () | 4:35 | 4:43 (+8) | 5:21 | 5:10 (-11) | 4:53 | 4:35 (-18) | 5:34 | 5:34 (+0) |
| 2025-06-08 | 4:53 | 4:43 (-10) | 5:21 | 5:21 (+0) | 4:35 | 4:43 (+8) | 5:21 | 5:11 (-10) | 4:53 | 4:35 (-18) | 5:34 | 5:34 (+0) |
| 2025-06-15 | 4:53 | 4:43 (-10) | 5:22 | 5:22 (+0) | 4:36 | 4:44 (+8) | 5:22 | 5:12 (-10) | 4:54 | 4:35 (-19) | 5:35 | 5:35 (+0) |
| 2025-06-22 | 4:54 | 4:44 (-10) | 5:23 | 5:23 (+0) | 4:38 | 4:46 (+8) | 5:24 | 5:14 (-10) | 4:56 | — () | 5:37 | 5:37 (+0) |
| 2025-06-29 | 4:56 | 4:46 (-10) | 5:26 | 5:26 (+0) | 4:40 | 4:48 (+8) | 5:26 | 5:16 (-10) | 4:59 | 4:40 (-19) | 5:39 | 5:39 (+0) |
| 2026-04-12 | 5:31 | 5:21 (-10) | 6:02 | 6:02 (+0) | 5:12 | 5:20 (+8) | 5:56 | 5:46 (-10) | 5:29 | 5:10 (-19) | 6:06 | 6:07 (+1) |
| 2026-04-19 | 5:23 | 5:13 (-10) | 5:54 | 5:54 (+0) | 5:04 | 5:12 (+8) | 5:48 | 5:38 (-10) | 5:21 | 5:05 (-16) | 5:59 | 5:59 (+0) |
| 2026-04-26 | 5:16 | 5:06 (-10) | 5:46 | 5:46 (+0) | 4:57 | 5:05 (+8) | 5:41 | 5:31 (-10) | 5:14 | 4:55 (-19) | 5:52 | 5:52 (+0) |
| 2026-05-03 | 5:09 | 4:59 (-10) | 5:39 | 5:39 (+0) | 4:50 | 4:58 (+8) | 5:35 | 5:25 (-10) | 5:07 | 4:50 (-17) | 5:46 | 5:46 (+0) |
| 2026-05-10 | 5:03 | 4:53 (-10) | 5:33 | 5:33 (+0) | 4:45 | 4:53 (+8) | 5:30 | 5:20 (-10) | 5:02 | 4:45 (-17) | 5:41 | 5:41 (+0) |
| 2026-05-17 | 4:59 | — () | 5:29 | — () | 4:40 | — () | 5:26 | — () | 4:58 | — () | 5:38 | — () |
| 2026-05-24 | 4:56 | — () | 5:25 | — () | 4:37 | 4:45 (+8) | 5:23 | 5:13 (-10) | 4:55 | 4:35 (-20) | 5:35 | 5:35 (+0) |
| 2026-05-31 | 4:54 | 4:44 (-10) | 5:22 | 5:22 (+0) | 4:35 | 4:43 (+8) | 5:21 | 5:11 (-10) | 4:53 | 4:35 (-18) | 5:34 | 5:34 (+0) |
| 2026-06-07 | 4:53 | 4:43 (-10) | 5:21 | 5:21 (+0) | 4:35 | 4:43 (+8) | 5:21 | 5:11 (-10) | 4:53 | 4:35 (-18) | 5:34 | 5:34 (+0) |
| 2026-06-14 | 4:53 | 4:43 (-10) | 5:21 | 5:21 (+0) | 4:35 | 4:43 (+8) | 5:22 | 5:12 (-10) | 4:54 | 4:35 (-19) | 5:34 | 5:34 (+0) |
| 2026-06-21 | 4:54 | 4:44 (-10) | 5:23 | 5:23 (+0) | 4:37 | 4:45 (+8) | 5:23 | 5:13 (-10) | 4:55 | 4:35 (-20) | 5:36 | 5:36 (+0) |
| 2026-08-23 | 5:31 | 5:20 (-11) | 5:59 | 6:00 (+1) | 5:16 | 5:24 (+8) | 6:00 | 5:50 (-10) | 5:35 | 5:15 (-20) | 6:12 | 6:12 (+0) |
| 2026-08-30 | 5:36 | 5:26 (-10) | 6:04 | 6:04 (+0) | 5:21 | 5:29 (+8) | 6:05 | 5:55 (-10) | 5:40 | 5:20 (-20) | 6:17 | 6:17 (+0) |
| 2026-09-06 | 5:40 | 5:30 (-10) | 6:09 | 6:09 (+0) | 5:26 | 5:30 (+4) | 6:09 | 6:10 (+1) | 5:44 | — () | 6:21 | — () |
| 2026-11-01 | 7:23 | 7:13 (-10) | 7:54 | 7:54 (+0) | 7:09 | 7:17 (+8) | 7:55 | 7:45 (-10) | 7:28 | 7:10 (-18) | 8:09 | 8:09 (+0) |
| 2026-11-08 | 7:29 | 7:19 (-10) | 8:01 | 8:01 (+0) | 7:16 | 7:24 (+8) | 8:02 | 7:52 (-10) | 7:35 | 7:15 (-20) | 8:16 | 8:16 (+0) |
| 2026-11-15 | 7:36 | 7:26 (-10) | 8:08 | 8:08 (+0) | 7:23 | 7:31 (+8) | 8:09 | 8:00 (-9) | 7:42 | 7:25 (-17) | 8:24 | 8:24 (+0) |

Rule scores, all 173 archive week blocks (sheet minus rule; "exact" counts):

| Line | Rule | 5780 | 5781 | 5782 | 5783 | 5784 | 5785 | 5786 | 5787 |
|---|---|---|---|---|---|---|---|---|---|
| Weekday Mincha | min shkia Sun-Thu - 10 | 4/4 | 11/12 | 8/9 | 8/9 | 34/35 | 22/23 | 28/31 | 6/8 |
| Weekday Maariv | max tz6 Sun-Thu | 5/5 | 11/12 | 9/9 | 8/9 | 31/36 | 22/22 | 30/33 | 8/9 |
| Erev Shabbos Mincha | candles + 8 | 1/5 | 11/13 | 17/20 | 8/12 | 24/38 | 20/26 | 34/36 | 8/8 |
| Kabbolas Shabbos | Fri tz6 - 10 | 2/5 | 13/14 | 10/20 | 11/12 | 31/38 | 18/26 | 33/36 | 8/9 |
| Shabbos Mincha (engine) | round5(Shabbos shkia - 18) | 4/5 | 14/14 | 21/25 | 10/16 | 31/38 | 19/25 | 33/40 | 9/10 |
| **Shabbos Mincha (proposed)** | **round5(Friday candle lighting)** | 5/5 | 13/14 | 23/25 | 14/16 | 36/38 | 23/25 | 39/40 | 10/10 |
| Halacha shiur | Shabbos Mincha - 30 | — | 12/12 | 9/10 | 11/11 | 15/15 | 11/11 | 19/19 | 10/10 |
| Motzaei Maariv | tz8.5 nearest | 5/5 | 13/14 | 24/26 | 16/16 | 37/39 | 26/26 | 39/40 | 10/10 |
| Early ES Mincha | plag - 20 | — | 11/11 | 1/1 | 5/5 | 13/13 | 7/8 | 13/13 | 7/8 |
| Early Kabbolas Shabbos | plag | — | 11/12 | 1/1 | 5/5 | 13/13 | 8/8 | 13/13 | 7/9 |

Notes on the misses:
- Weekday Mincha/Maariv misses are all ±1 or special-day splits (fast days, Purim). The ±1s are the
  gabbai nudging to a round number (e.g. 5786 Ki Savo 5:20/6:00 vs 5:21/5:59; 5786 Shavuos week
  4:50/5:30 vs 4:49/5:29).
- Erev Shabbos Mincha and Kabbolas Shabbos used to be rounded to :x0/:x5 in some runs of sheets
  (5780 all four weeks; 5785 wk31-34: Mincha 5:00/4:55/4:50/4:45 = floor5(candles+8), K.S. 5:30/5:25/
  5:20/5:15). In 5786-5787 they are exact (candles+8 42/44; tz6-10 41/45) — the engine matches
  current practice.
- 5784 Bechukosai Erev Shabbos Mincha "4:34pm" (candles 4:36) is a typo for 4:44. 5782 Behar
  "Plag Hamincha 3:35pm" is a typo for 3:59. 5782 Bechukosai Shabbos Mincha "4:38pm" is the candle
  time pasted unrounded.
- Shabbos Mincha: the 10 misses of the proposed rule are Shabbos HaGadol / Erev Pesach-type weeks
  (6:20, 5:10, 4:55, 5:00, 6:30 — 10-20 min early), the Erev-9-Av Shabbos early Mincha (2 Aug 25),
  3 one-offs (24 Oct 20: 7:00 vs 6:55; 26 Nov 22: 7:25 vs 7:30; 11 May 24: 4:45 vs 4:50) and the
  4:38 typo.

Early-minyan block in my sheets (5781 wk09-11 (C), 5787 wk08-10): all lines equal the engine
(Mincha = plag-20; candles "not before" plag, "not after approx" plag+10; Kabbolas Shabbos = plag;
Kiddush "before tz6-30 or after tz6"; Kerias Shema/kezayis from tz6). No diffs.

### 1.6 Fixed-clock lines

| Line | Evidence | Engine |
|---|---|---|
| Sunday Shacharis | "Sun 8.00am & 9.00am" through 5783 wk30-33 (May 2023); "8:00am & 9:15am" from 5784 on (all 5784-5787 sheets here) | ✓ 8:00/9:15 |
| Mon-Fri Shacharis | "6:15am & 7:30am" every week, all years | ✓ |
| Public-holiday Shacharis | see 1.8 | ✓ except Anzac Monday 2026 |
| Extra "also Mon., Wed., Thurs. 9:00am" | 5785 only: every week 27 Apr - 6 Jun 2025 (wk31-36; Shavuos week "also Wed. & Thurs. 9:00am"); gone by wk37 (8 Jun 25); never in 5784/5786 | not emitted — treat as a per-year operator addition |
| "Mon.–Fri. 6:15am, 7:30am, 9:15am" | 5786 wk30 (12-18 Apr 26, NSW school holidays) | operator school-holiday setting — fits (also printed in the July 2026 holidays, 5786 wk42). But the July-2024 school holidays (5784 wk43, 7-13 Jul 24) and April-2023 (5783 wk30) show **no** third minyan: the school-holiday 9:15 is a 5786-onward practice in this archive |
| Shabbos Chassidus | 9:15am every non-Mevorchim week (5780-5787); "9.15am" | ✓ |
| Shabbos Tehillim (Mevorchim) | 8:15am every Mevorchim week | ✓ |
| Shabbos Shacharis | 10:00 regular. Mevorchim: 10:10 in 5782 Bechukosai, 5784 Bechukosai, 5784 Shlach, 5785 Behar-Bechukosai, 5785 Shlach, 5786 Bemidbar, 5786 Shlach, 5786 Nitzavim-Vayelech (Selichos); **10:15** in 5787 Chayei Sarah (7 Nov 26). Archive-wide the 10:15 Mevorchim occurs 3 times, all Oct-Dec (18 Oct 25, 13 Dec 25, 7 Nov 26); the 5787 Mevorchim after it (2 Jan 27) is back to 10:10. 5781 (C) printed 10:15 every week. | 10:10 |
| Shabbos Shacharis label | regular: "Shacharis (followed by Musaf)" (5784-5787; "Shacharis"/"Shacharis followed by Musaf" earlier); Mevorchim: "Shacharis (Kiddush / farbrengen after Musaf)"; Shabbos Rosh Chodesh 5780/5783: "Shacharis followed by Musaf (Shabbos Rosh Chodesh)" | ✓ (no "(Shabbos Rosh Chodesh)" variant) |
| Shabbos Mincha label | Omer-to-Elul: "Mincha, Pirkei Avos N, Seder Nigunim"; ch. 6 before Shavuos: "Mincha & Pirkei Avos 6, followed by Seder Nigunim" (5781, 5784, 5785, 5786; 5782 used the standard form); summer: "Mincha followed by Seder Nigunim" | ✓ except the "& Pirkei Avos 6, followed by" variant |
| 2:00pm weekday Mincha | "Mincha … Sun.–Thurs. 2:00pm & 4:43pm": 5785 wk37-40 (all 4 weeks, 8 Jun - 5 Jul 25); 5786 wk39-40 (14-27 Jun 26) but **not** wk37-38 (31 May - 13 Jun 26); never in 5784 wk40-43 or the Apr-May sheets or 5787 wk08-10. Archive-wide it is also on the sheets for 5-11 Jan 2025, 9 Feb - 22 Mar 2025 (except Purim week) and 30 Nov - 13 Dec 2025, and is absent 21 Dec 2025 - Mar 2026, Jul 2025, Jul 2026 and Dec 2026. | `summer_holidays` profile prints "Mincha 2:00pm" + "Maariv 9:00pm" 14 Dec - 27 Jan. Neither the 5786 (21 Dec 25 - 24 Jan 26) nor the 5787 (13 Dec 26 - 2 Jan 27) sheets print either line. |

### 1.7 Seasonal switches — early Erev Shabbos minyan and halacha shiur (whole archive)

End of season (autumn):

| Friday | candles | plag | Sheet | Engine (plag ≥ 5:50) |
|---|---|---|---|---|
| 11 Mar 22 | 7:01 | 6:04 | ON | ON |
| 18 Mar 22 (Shushan Purim) | 6:52 | 5:57 | OFF | ON ✗ |
| 25 Mar 22 | 6:42 | 5:49 | OFF | OFF |
| 17 Mar 23 | 6:53 | 5:58 | ON — "(This is the last early minyan until after Sukkos 5784.)" | ON |
| 24 Mar 23 | **6:44** | 5:50 | OFF — "Erev Shabbos early minyan is in recess. It will resume after Sukkos 5784." | ON ✗ |
| 8 Mar 24 | 7:04 | 6:07 | ON | ON |
| 5 Apr 24 | 6:27 | 5:36 | OFF | OFF |
| 14 Mar 25 (Purim) | 6:57 | 6:01 | ON, Mincha 3:00pm "note early start" | ON (5:41) |
| 21 Mar 25 | **6:47** | 5:53 | ON — "(The last one until after Tishrei 5786.)" | ON |
| 28 Mar 25 | 6:38 | 5:45 | OFF | OFF |
| 20 Mar 26 | 6:49 | 5:54 | ON | ON |
| 27 Mar 26 | 6:39 | 5:46 | OFF | OFF |

→ ON down to 6:47pm, OFF from 6:44pm. **Threshold: Friday candle lighting ≥ 6:45pm.**

Start of season (spring):

| Friday | Parsha | candles | Sheet | Engine |
|---|---|---|---|---|
| 23 Oct 20 | Noach | 6:57 | ON (C) | ON |
| 15 Oct 21 | Lech Lecha | 6:50 | ON (first post-lockdown sheet) | ON |
| 21 Oct 22 | **Bereishis** | 6:55 | OFF (no shiur either) | ON ✗ |
| 28 Oct 22 | Noach | 7:01 | ON | ON |
| 20 Oct 23 | Noach | 6:54 | ON | ON |
| 17 Oct 25 | **Bereishis** | 6:52 | OFF — "Note: The Erev Shabbos early minyan for Mincha, Kabbolas Shabbos and Maariv will resume next week, for Shabbos Noach." | ON ✗ |
| 24 Oct 25 | Noach | 6:58 | ON; "Halacha shiur (new series), from the Shulchan Aruch Harav" | ON |
| 16 Oct 26 | Noach | 6:51 | ON; "Halacha shiur (new series)…" | ON |

→ **Starts Erev Shabbos Noach** (the first Friday after Shabbos Bereishis), 5/5; never on Erev Shabbos
Bereishis (0/2), even though candles are already ≥ 6:45.

Mid-season suppressions:

| Friday | Reason | Sheet | Engine |
|---|---|---|---|
| 22 Dec 23 | 10 Teves | OFF ("No early minyanim for Erev Shabbos…") | prints the note **and** the early-minyan block ✗ |
| 10 Jan 25 | 10 Teves | OFF (same note) | same ✗ (PHASE3 had filed this week as an "override-heavy holiday sheet") |
| 18 Mar 22 | Shushan Purim (Purim Thu) | OFF | ON |

Halacha shiur: printed every DST Shabbos from Noach through the last DST Shabbos ("This is the last
Shabbos halacha shiur until after Sukkos 5787", 28 Mar 26; "(The last one until after Tishrei 5786.)",
5 Apr 25), never in standard time; not on Shabbos Bereishis (2022, 2025). First week's label is
"Halacha shiur (new series), from the Shulchan Aruch Harav" (5786, 5787). Always Shabbos Mincha - 30
(87/88).

### 1.8 Public holidays in these sheets

| Date | Holiday | Sheet note | Sheet Shacharis | Engine |
|---|---|---|---|---|
| Mon 13 Jun 22 | Queen's Birthday | "Public holiday on Monday" | "Sun & Mon 8:00am & 9:00am; Tues–Fri 6:15am & 7:30am" | ✓ (9:15 now) |
| Tue 25 Apr 23 | Anzac Day | "Public holiday on Tues" | "Sun & Tues 8:00am & 9:00am / Mon, Wed–Fri 6:15am & 7:30am" | ✓ |
| Mon 10 Jun 24 | King's Birthday | "Public holiday on Mon 10 June" | "Sun 8:00am & 9:15am; Mon 8:00am & 9:00am" (the 9:00 is a stale-template slip) | ✓ |
| Mon 9 Jun 25 | King's Birthday | "Public holiday on Mon." | "Sun. & Mon. 8:00am & 9:15am; Tues.–Fri. 6:15am & 7:30am" | ✓ |
| **Mon 27 Apr 26** | **Anzac Day additional holiday (25 Apr = Saturday)** | "Public holiday: Mon." | "Sun. & Mon. 8:00am & 9:15am; Tues.–Fri. 6:15am & 7:30am" | **✗ not detected** — `luach.nsw_public_holidays` adds Anzac Day without an observed day |
| Mon 8 Jun 26 | King's Birthday | "Public holiday on Mon." | "Sun. & Mon. 8:00am & 9:15am; Tues.–Fri. …" | ✓ |
| Sat 25 Apr 20 | Anzac Day | none | Mon regular | ✓ (no Monday holiday that year) |

Mincha/Maariv are unchanged on public holidays (all 6). Note wording: sheet "Public holiday on Mon."
vs engine "Mon. 8 Jun is a public holiday: Shacharis follows the Sunday schedule."

### 1.9 Rosh Chodesh note and Molad wording

| Week | Rosh Chodesh days | Sheet | Engine |
|---|---|---|---|
| 5780 Tazria-Metzora | Fri-Shab | "Rosh Chodesh: from Thurs night to Motzaei Shabbos" | "…from Thurs. night to the end of Shabbos." |
| 5781 Toldos | Tue | "Rosh Chodesh: from Mon night to Tues evening" | "…to Tues. afternoon." |
| 5781 Bemidbar | Wed | "Rosh Chodesh Sivan: from Tues evening to Wed evening" | "Rosh Chodesh: from Tues. night to Wed. afternoon." |
| 5782 Kedoshim | Sun-Mon | "Rosh Chodesh: from motzaei Shabbos 29 Nisan to Mon evening" | "Rosh Chodesh: from **Shabbos night** to Mon. afternoon." |
| 5782 Bemidbar | Tue | "Rosh Chodesh Sivan: Mon night to Tues evening" | "…Mon. night to Tues. afternoon." |
| 5783 Tazria-Metzora | Fri-Shab | "Rosh Chodesh: from Thurs night to Motzaei Shabbos" | "…to the end of Shabbos." |
| 5784 Kedoshim | Wed-Thu | "Rosh Chodesh: from Tues night to Thurs evening" | "…to Thurs. afternoon." |
| 5784 Bemidbar | Fri | "Rosh Chodesh Sivan: from Thurs evening to Fri evening." | "…Thurs. night to Fri. afternoon." |
| 5784 Korach | Shab-Sun | "Rosh Chodesh: from Shabbos to Sun. evening" — printed in the week of the **first** R"Ch day | printed a week later (Chukas): "Rosh Chodesh: from Shabbos to Sun. afternoon." |
| 5785 Tazria-Metzora | Mon-Tue | "Rosh Chodesh: from Sun. night to Tues evening" | "…to Tues. afternoon." |
| 5785 Bemidbar | Wed | "Rosh Chodesh Sivan: from Tues. evening to Wed. evening." | "…Tues. night to Wed. afternoon." |
| 5785 Korach | Thu-Fri | "Rosh Chodesh: from Wed. night to Fri. afternoon" | identical ✓ |
| 5786 Tazria-Metzora | Fri-Shab | "Rosh Chodesh: from Thurs. night to the end of Shabbos." | identical ✓ |
| 5786 Naso/Shavuos | Sun | no note in that week; previous week's "Motzaei Shabbos, Maariv (Rosh Chodesh)" | "Rosh Chodesh: from **Shabbos night** to Sun. afternoon." |
| 5786 Korach | Mon-Tue | "Rosh Chodesh: from Sun. night to Tues. afternoon" | identical ✓ |
| 5787 Toldot | Tue-Wed | "Rosh Chodesh Kislev: from Mon. evening to Wed. evening" | "Rosh Chodesh: from Mon. night to Wed. afternoon." |

End word: "evening" 10×, "afternoon" 2× (both 5785-86 Tammuz) + shul-supplied Shoftim 5786; newest sheet
(5787, Nov 2026) is back to "evening" with the month named. Month is named for Sivan every year
(5781, 5782, 5784, 5785) and Kislev 5787.

Molad (Mevorchim weeks; first printed in these sheets in 5784):

| Week | Sheet | Engine |
|---|---|---|
| 5784 Bechukosai | "Molad for Sivan: Fri. 12:25am and 9 chalakim, Jerusalem Standard Time. Rosh Chodesh Sivan: yom shishi" | "…Rosh Chodesh Sivan: **erev Shabbos**." |
| 5784 Shlach | "Molad for Tammuz: Shabbos 1:09pm and 10 chalakim, Jerusalem Standard Time. Rosh Chodesh Tammuz: Shabbos Kodesh & yom rishon" | "…Shabbos kodesh and yom rishon." ✓ |
| 5785 Behar-Bechukosai | "Molad for Sivan: Tues. 9:14am and 3 chalakim, Jerusalem Standard Time. Rosh Chodesh Sivan: yom revii" | ✓ ("yom revi'i") |
| 5785 Shlach | "Molad for Tammuz: Wed. 9:58pm and 4 chalakim, Jerusalem Standard Time. Rosh Chodesh Tammuz: yom chamishi and yom shishi" | "…yom chamishi and **erev Shabbos**." |
| 5786 Bemidbar | "Molad for Sivan: Shabbos afternoon 6:02pm and 15 chalakim, Jerusalem Standard Time. Rosh Chodesh: yom rishon." | "Molad for Sivan: Shabbos 6:02pm and 15 chalakim… Rosh Chodesh Sivan: yom rishon." ✓ |
| 5786 Shlach | "Molad for Tammuz: Mon. 6:46am and 16 chalakim, Jerusalem Standard Time. Rosh Chodesh Tammuz: yom sheni and yom shliishi" | ✓ |
| 5787 Chayei Sarah | "Molad for Kislev: Monday 10:27pm and 3 chalakim, Jerusalem Standard Time. Rosh Chodesh: yom shlishi & yom revii." | "Molad for Kislev: Mon. 10:27pm and 3 chalakim…" ✓ |
| 5786 Nitzavim-Vayelech | "Molad for Tishrei 5787: Friday 8:59pm and 1 chelek (Jerusalem time)" + "We do not bench…" | identical ✓ |

All molad times match. Only real wording diff: Friday is "yom shishi" on the sheets (2/2), engine
prints "erev Shabbos". 5782 and earlier Mevorchim weeks print no molad.

### 1.10 Kiddush-window note

| Season | Sheet (verbatim, 5786) | Engine |
|---|---|---|
| Standard time, 4-week sheets | "Note: It is customary to not make Kiddush between 5.55pm and 6.55pm Eastern Standard Time in Sydney. This is based on Mogen Avrohom & Alter Rebbe Shulchan Aruch O.C. 271." — once at the foot of the page | "It is customary to not make Kiddush on Friday nights between 5:55pm and 6:55pm (per the Mogen Avrohom; Alter Rebbe's Shulchan Aruch O.C. 271)." — attached to every week block; no "Eastern Standard Time in Sydney" |
| Standard time, Shavuos sheets | footnote "1. It is customary to not make Kiddush on Friday nights between 5:55pm and 6:55pm Eastern Standard Time in Sydney, (based on Mogen Avrohom & Alter Rebbe Shulchan Aruch O.C. 271)." keyed from "Kabbolas Shabbos followed by Maariv¹" | — |
| DST (5787 wk08-10) | "* Note: It is customary to not make Kiddush between 6.55pm and 7.55pm Daylight Saving Time in Sydney (based on Mogen Avrohom & Alter Rebbe Shulchan Aruch O.C. 271)." keyed from "Start Kiddush & meal *" | "…between 6:55pm and 7:55pm Daylight Saving Time (per the Mogen Avrohom; …)" |

Window values are constant across all years (5:55-6:55 standard, 6:55-7:55 DST). Wording-only diffs.

---------------------------------------------------------------------------------------------------
## 2. Engine vs sheet diffs, grouped by cause

Counts are lines on the 18 sheets (≈62 blocks).

**A. Yom Tov day-block logic (Shavuos) — ≈45 lines over 5 sheets**
1. Day 1 = Friday (5786): 2nd-night candles "not before 5:38pm" and Maariv 5:38pm instead of
   "Candle lighting (Shabbos & Yom Tov) 4:40pm" / "Maariv (Shabbos & Yom Tov) 5:30pm". (2 lines; also
   affects 5783-shape years and any YT whose day 1 is Friday.)
2. Erev = Shabbos (5782): spurious Erev block with 4:36pm candles, 4:44pm Mincha, 5:21pm Maariv;
   should be candles "not before" tz8.5, Maariv at tz8.5, "Vatodienu", "יקנהז". (4 lines)
3. Missing on every Shavuos sheet: "(Aseres Hadibros approx 11:15am)" + footnote 2 (5), "(Yizkor
   approx 11:30am)" (5), "Mincha (followed by farbrengen – see below)" early time + footnote 3 (5),
   "Tikkun Leil Shavuos program … Details TBA" + promo box (5+5), "Alos hashachar (dawn)" (5).
4. Erev "Maariv (Yom Tov)": sheet = tz6 rounded up to 5 min (5:30/5:25/5:25/5:30); engine tz6 exact
   (5:29/5:21/5:22/5:26). (4)
5. Erev Mincha: sheet = the week's weekday Mincha; engine candles+8 (differs 2021 +3, 2025 +1,
   2026 -1). Day-1 Mincha: sheet repeats the Erev Mincha; engine shkia-10 (2025 +1, 2026 -2). (5)
6. 2nd-night Maariv on a weekday: 5:35 in 5784/5785 (ceil5 of tz8.5 5:34); engine 5:34. (2)
7. Missing: "Remember to make an Eruv Tavshilin on Thurs." (5786), "No tachanun during the first
   twelve days of Sivan." (3), Isru Chag (4), "Sha'a Asiris" (4 — intentionally dropped per 6a).
8. Label diffs: "Motzaei Yom Tov & Maariv" / "Motzaei Shabbos, Motzaei Yom Tov, Maariv" vs engine
   "Yom Tov ends; Maariv"; "Candle lighting (Yom Tov)" vs "Candle lighting".

**B. Notes the engine never emits — ≈45 lines**
Pesach Sheni (6), Lag b'Omer (6, +2 extra lines in the Sunday year), Sefirah on Kabbolas Shabbos (18,
5780-5784), Gimmel Tammuz note (3) + "Extra readings of Torah parsha for the Shabbos before 3 Tammuz"
(3) + Shabbos early-Mincha/farbrengen set (2 years × 3 lines), "Motzaei Shabbos, Maariv (Rosh
Chodesh)" (1).

**C. Public holiday not detected — 1 week**: Mon 27 Apr 2026 (note + Shacharis day_spec:
engine "Sun. / Mon.–Fri.", sheet "Sun. & Mon. / Tues.–Fri.").

**D. Shabbos Mincha anchor — 5 time diffs on my sheets** (+5 on 25 Apr 20, 22 Apr 23, 6 May 23,
18 May 24; one -2 typo). All 4 real ones are fixed by "round5(Friday candles)"; it breaks one
(11 May 24: sheet 4:45, candles 4:48). Archive-wide +22 lines net.

**E. Hand rounding of zman-derived minyan times — 34 lines, noise**: Erev Shabbos Mincha 15 (all
5780-5785; one is a typo), Kabbolas Shabbos 14 (13 pre-5786, one +1 in 5787), weekday Mincha/Maariv
±1 5. Not a rule change; current-year sheets match the engine.

**F. Mevorchim Shacharis 10:15 vs 10:10 — 1 line in current sheets** (7 Nov 26) + 3 COVID-era lines.

**G. Seasonal/operator lines — 12 weeks**: 2:00pm Mincha (6 weeks June 2025/2026, engine omits);
5785 "also Mon., Wed., Thurs. 9:00am" (6 weeks, engine omits); 5786 school-holiday 9:15 (1 week,
operator setting). Conversely the engine's `summer_holidays` 2:00pm/9:00pm lines are not on the
5786 or 5787 December-January sheets.

**H. Rosh Chodesh note — 11 wording diffs + 2 placement diffs** ("evening" vs "afternoon"; month
name; "Shabbos night" for Motzaei Shabbos; Shabbos-Sunday R"Ch printed in the first week on the sheet,
the second in the engine; Sunday R"Ch Sivan 5786 not printed by the sheet).

**I. Molad wording — 2 lines**: "yom shishi" vs engine "erev Shabbos".

**J. Kiddush note wording/placement — every week** (cosmetic; see 1.10).

**K. Sheet errors (engine is right)**: 5785 Korach "Shabbos kodesh: Korach, Rosh Chodesh" (Shabbos
was 2 Tammuz — stale 5784 template); 5784 Korach first version omits "Rosh Chodesh" from the Shabbos
line (fixed in the wk42 reissue); King's Birthday 2024 "Mon 8:00am & 9:00am"; typos in 1.5.

Lines the engine emits that these sheets never have: the spurious Erev-Shavuos-on-Shabbos block
(A2), "Shkia" inside the Erev YT block (sheets print it only on 5786 day 2), and per-week repeats of
the Kiddush note.

---------------------------------------------------------------------------------------------------
## 3. Proposed rule changes (ranked)

**P1. Yom Tov day 1 on Friday: Friday-night lines must be Shabbos lines. — HIGH (halachic; 5786)**
`assemble_day`: test `next_shabbos` before `next_yt`. When `is_yt and next_shabbos` (whether or not
the next day is also YT): "Candle lighting (Shabbos & Yom Tov)" = `candle_lighting(d)` (no "not
before"); "Maariv (Shabbos & Yom Tov)" = tz6 of that Friday rounded up to 5 min (5786: tz6 5:26 →
5:30; same value as the Erev Maariv). Day 2 heading "Shabbos 7 Sivan", end line "Motzaei Shabbos,
Motzaei Yom Tov, Maariv" = tz8.5. Supports: 5786. Contradicts: none. rule_ids `yt_candles_2nd`,
`yt_maariv_2nd`, `yt_candles_shabbos`, `yt_ks`.

**P2. Erev Yom Tov on Shabbos: no afternoon candle/Mincha/Maariv block. — HIGH (halachic; 5782)**
When Erev YT is Shabbos, suppress `erev_yt_candles/erev_yt_mincha/erev_yt_shkia/erev_yt_maariv`;
relabel the week's `motzaei_maariv` "Motzaei Shabbos & 1st night Shavuos – see below" and emit in
the day-1 block: "Candle lighting (“Yom Tov”) & Shechechianu … not before {tz8.5}", "Maariv (incl
“Vatodienu” in Shmonei Esrei) {tz8.5}", "Make Kiddush in the order יקנהז". One sheet (5782), but the
current output is wrong on its face.

**P3. Eruv Tavshilin note. — HIGH (halachic; 5786)**
Whenever a Yom Tov day (1 or 2) falls on Friday: note "Remember to make an Eruv Tavshilin on
{weekday of Erev YT}." in the week block above the Erev YT section. Engine has no such code.

**P4. Shabbos Mincha = Friday candle-lighting time, nearest 5 minutes. — HIGH**
`shab_mincha`: anchor `candle_lighting` of Friday (the printed value), offset 0, grid 5 nearest
(…2 → down, …3 → up). Halacha shiur stays Mincha - 30. Supports: 163/173 archive-wide; 5786 39/40,
5787 10/10 (engine rule 33/40, 9/10). Contradicts: 3 one-off weeks (Oct 2020, Nov 2022, May 2024); special Shabbosos keep their own
overrides.
`rules.py` `_BASE_RULES` shab_mincha + `_HALACHA_SHIUR_RULES`.

**P5. Early-minyan season condition. — HIGH**
`early_erev_shabbos` active iff (a) Friday candle lighting ≥ 18:45 **and** (b) the Friday is after
Shabbos Bereishis (first eligible = Erev Shabbos Noach) **and** (c) Friday is not 10 Teves.
Replaces `Condition("zman", zman="plag_hamincha", op=">=", time="17:50")`. Supports: every boundary
week 2021-2026 (ON 6:47/6:49/6:53; OFF 6:44/6:42/6:39/6:38; Bereishis OFF 2022, 2025; Noach ON
2020, 2022, 2023, 2025, 2026; 10 Teves OFF 2023, 2025). Contradicts: 18 Mar 2022 (Shushan Purim,
OFF at 6:52) — single case, leave to override. Matches the shul's "when candle lighting gets too
early". Same (b) gate for `halacha_shiur_season` (DST and after Bereishis), with first-week label
"Halacha shiur (new series), from the Shulchan Aruch Harav" (5786, 5787 — MEDIUM for the label).
Last-week notes ("(The last one until after Tishrei 5787.)" on the last early minyan; "This is the
last Shabbos halacha shiur until after Sukkos 5787." on the last DST Shabbos) then become derivable:
last Friday with candles ≥ 6:45, and last Shabbos of DST (5783, 5784, 5785, 5786).

**P6. Shavuos day-block content. — HIGH (5/5 sheets unless noted)**
- Day 1: `yt_shacharis` label "Shacharis (Aseres Hadibros approx 11:15am)" + note "Aseres Hadibros:
  1st day Shavuos (approx 11:15am). Bring children to shule so they can hear the reading. After the
  leining there will be an icecream party for children."; add "Alos hashachar (dawn)" = `alos(d)`.
- Day 2: `yt_shacharis` label "Shacharis (Yizkor approx 11:30am)".
- Day 2 Mincha (decision 6e): label "Mincha (followed by farbrengen)", time = round5(candle-lighting
  time of that day) - 20 → 4:15 (5782, 5784, 5785), 4:20 (5786); 4/5 (5781 COVID printed 4:15 where
  the formula gives 4:25). Note "Farbrengen on 2nd day Shavuos: following Mincha, with washing, to
  see out the Yom Tov. Hence the early start for Mincha." "20 minutes earlier than normal" only
  reproduces the sheets if "normal" is the Shabbos-style Mincha (P4), not the printed day-1 Mincha.
- Erev: "Tikkun Leil Shavuos program … Details TBA" line (and the promo box as an optional note).
- Week containing 1 Sivan: note "No tachanun during the first twelve days of Sivan." (5784-5786).
- 8 Sivan: "Isru Chag" tag on the weekday davening heading/row (4/5).
- Do not print Sha'a Asiris (6a) — sheets through May 2026 still did; nothing published since the
  decision to test it.

**P7. Erev Yom Tov Maariv rounds up to 5 minutes. — MEDIUM-HIGH (Shavuos 4/4: 5781, 5784-5786)**
`erev_yt_maariv` = ceil5(tz6). Needs confirmation from the Pesach/Succos sheets before applying
globally. Related, MEDIUM: weekday 2nd-night Maariv = ceil5(tz8.5) (5784, 5785: 5:35 vs 5:34;
5781/5782 unrounded) while the candle "not before" time stays exact.

**P8. Erev Yom Tov Mincha = that week's weekday Mincha; day-1 Mincha repeats it. — MEDIUM**
`erev_yt_mincha` = weekday rule (min shkia - 10 over the printed days) instead of candles+8:
4:49/4:43/4:43/4:50 vs weekday rule 4:49/4:43/4:43/4:49 (3/4 exact, 1 at +1) vs candles+8 1/4.
`yt_mincha` day 1 = same value (5784, 5785, 5786). Differences are 1-3 minutes.

**P9. NSW Anzac Day additional holiday. — HIGH for 2026 (sheet), verify 2027+**
`luach.nsw_public_holidays`: when 25 April is Saturday or Sunday add the following Monday (sheet:
Mon 27 Apr 2026 "Public holiday: Mon.", Sunday Shacharis schedule). 2020 (Saturday) had no Monday
holiday and the sheet shows none, so gate it by year (≥ 2026).

**P10. Pesach Sheni and Lag b'Omer notes. — HIGH (6/6 years each)**
Top-block notes, in the week containing the day:
"Pesach Sheni: 14 Iyar ({eve} night and {day} daytime). No Tachanun."
"Lag b’Omer: 18 Iyar ({eve} night and {day}). Special events TBA (No Tachanun)".
Sunday case (5782 Pesach Sheni, 5784 Lag b'Omer): eve = "Motzaei Shabbos"; 5784 also printed the
Lag b'Omer note in the *preceding* week's block and Shabbos section, and "Lag b’Omer continuing on
Sunday" in its own week — MEDIUM for that placement (1 instance each).

**P11. Gimmel Tammuz notes. — HIGH for the two notes (3/3), MEDIUM for the Shabbos set (2/3)**
- Shabbos before 3 Tammuz, after the Shacharis line: "Extra readings of Torah parsha for the Shabbos
  before 3 Tammuz" (5784, 5785, 5786).
- Week containing 3 Tammuz, top block: "Gimmel Tammuz: {eve} night to {day} evening. Special events
  TBA" (5784) / "Gimmel Tammuz: special events TBA" (5785) / "Gimmel Tammuz: special farbrengen.
  Details TBA" (5786).
- Editable default, when 3 Tammuz is Shabbos-Tuesday: "Early Mincha, Pirkei Avos N (after Musaf) …
  {Mincha Gedola, ceil}", "Kiddush/ farbrengen re Gimmel Tammuz … after Mincha", "Regular Mincha,
  Pirkei Avos N, Seder Nigunim … {shab_mincha}". Not printed in 5786 (Thursday).
- 12-13 Tammuz (decision 7b confirmed): "12-13 Tammuz: special events TBA" in the week containing
  them (5784, 5785 — other sheets); not printed 5786 when 12 Tammuz was Shabbos.

**P12. Suppress the early-minyan block when the engine itself prints "No early minyanim". — HIGH**
(part of P5c; listed separately because today's output contradicts itself on 10 Teves Fridays.)

**P13. `summer_holidays` profile should default to off. — MEDIUM-HIGH**
The 2:00pm Mincha is not seasonal: it is printed Jan-Mar 2025, 8 Jun-5 Jul 2025, 30 Nov-13 Dec 2025,
14-27 Jun 2026 and is absent from 21 Dec 2025-Mar 2026 and Dec 2026, i.e. from the profile's own window in both
most recent years. Make it an operator toggle per week (like school holidays), label "Mincha …
Sun.–Thurs. 2:00pm & {regular}" on one line. Same for the 9:00pm Maariv.

**P14. Sefirah on the Kabbolas Shabbos line. — LOW until Q1 is answered**
If wanted: `es_kabbolas_shabbos` label "Kabbolas Shabbos followed by Maariv (Sefirah N)", N =
`omer_day(shabbos)`, for Fridays 16 Nisan-4 Sivan. 5780-5784 yes (17/18), 5785-5786 no (0/10).

**P15. Wording. — LOW/MEDIUM**
- Molad: Friday = "yom shishi" (2/2), not "erev Shabbos" (`molad_text`).
- Rosh Chodesh span: never "Shabbos night" for a Sunday R"Ch — sheet says "from motzaei Shabbos…"
  (5782); end word and month name per Q3; two-week (Shabbos-Sunday) R"Ch on the first week (5784).
- Before Shavuos: "Mincha & Pirkei Avos 6, followed by Seder Nigunim" (4/5).
- Public-holiday note: "Public holiday on Mon." (5 of 6; "Public holiday: Mon." 5786 Anzac).
- Kiddush note: once per sheet, "…Eastern Standard Time in Sydney" in winter.

No change recommended: weekday Mincha/Maariv, Erev Shabbos Mincha (candles+8), Kabbolas Shabbos
(tz6-10), Motzaei Maariv, early-minyan line formulas, Sunday/weekday Shacharis, Mevorchim 8:15/10:10,
Chassidus 9:15 — all confirmed by these sheets, with 5786-5787 matching most tightly.

---------------------------------------------------------------------------------------------------
## 4. Questions for the shul

Q1. Sefirah: the Friday-night line carried "(Sefirah N)" every year to 5784 but not in 5785 or 5786.
    Print it or not?
Q2. Shabbos Mevorchim Shacharis: 10:10 or 10:15? (10:15 was printed 18 Oct 25, 13 Dec 25 and 7 Nov
    26; 10:10 on every other Mevorchim including 2 Jan 27.)
Q3. Rosh Chodesh note: "…to Wed. evening" (5787 sheet) or "…to Wed. afternoon" (5786 sheets)? And
    name the month ("Rosh Chodesh Kislev: …") always, or only sometimes?
Q4. Early minyan: is "candle lighting at or after 6:45pm, starting from Shabbos Noach" the right way
    to state the season? And is it skipped on Shushan Purim Friday (it was in 2022)?
Q5. 2:00pm weekday Mincha: what decides when it runs (it appears in scattered blocks of weeks, e.g.
    14-27 June 2026 but not the two weeks before)? Should it ever be printed automatically?
Q6. Shavuos 2nd-day Mincha: is "20 minutes earlier than normal" measured from the usual
    Shabbos-afternoon Mincha time (giving 4:15/4:20, as printed), not from the day-1 Mincha?
Q7. Erev Yom Tov Maariv: the Shavuos sheets round tzeis up to the next 5 minutes (5:26 → 5:30).
    Intended for every Yom Tov?
Q8. Gimmel Tammuz: is the Shabbos-before farbrengen with early Mincha (2024, 2025) a standing
    arrangement when 3 Tammuz falls Sunday-Tuesday, or decided each year?
Q9. When Lag b'Omer or Pesach Sheni is a Sunday, should the note go on the previous week's block (as
    in 2024), the Sunday's own week (as in 2022), or both?
Q10. The 9:00am Mon/Wed/Thu Shacharis of May-June 2025 and the 9:15am school-holiday Shacharis: the
    latter appears in April and July 2026 but not in the July 2024 or April 2023 school holidays —
    is it for every school holiday period from now on? Was the 2025 9:00am a one-off?
