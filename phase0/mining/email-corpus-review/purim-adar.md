# Findings: purim-adar (Shevat / Adar, Purim, end-of-summer switch)

Sheets read: Purim times 5782/5783/5786; Purim notes 5782/5783/5784/5785; weekly 5782 wk25-27, wk28-31;
5783 wk16-18, wk25-27; 5784 wk20-22, wk23-25, wk29-31; 5785 wk20-22, wk23-25 CORRECTED, wk26-28;
5786 wk17-19 (Yud Shevat), wk20-22, wk23-25, wk26-28a; 5781 wk18-20 (Yud Shevat/Tu b'Shevat only).
Engine: `generate()` dumps for 2022-02-20..04-09, 2023-02-26..04-01, 2024-02-18..04-06, 2025-02-23..04-05,
2026-01-25..04-11.

Gaps in the corpus (not in the pulled set): the 5784 Purim-week weekly sheet (wk26-28, 10–30 Mar 2024), the
5783 Zachor/Purim weekly sheet (wk22-24), 5784/5785 Yud-Shevat sheets (wk17-19). 5784 Purim evidence comes
only from "Purim Notes 5784".

**Headline: the engine has no Purim logic at all.** Only three things in this theme exist today:
the Taanis Esther fast box + fast-day Mincha (`special_days._minor_fast_mincha`), the Shabbos labels
(`luach.shabbos_labels`: Shekalim/Zachor/Parah/HaChodesh/Shushan Purim/Shushan Purim Katan), and the fast
date shift to Thursday (`luach._shift_fast`). All three are correct in every year checked. Everything else
(Purim-day Shacharis, Megillah, Purim Mincha/Maariv, Purim-Friday early Mincha, Purim-Sunday/Motzaei-Shabbos
shape, Zachor time, Machatzis Hashekel, titles, notes, the one-pager) is missing.

Calendar shapes: 5782 Purim Thu 17 Mar 2022 (leap, Adar II); 5783 Tue 7 Mar 2023; 5784 Sun 24 Mar 2024
(leap; Purim night = Motzaei Shabbos Zachor; fast advanced to Thu 21 Mar); 5785 Fri 14 Mar 2025 (Shushan
Purim = Shabbos); 5786 Tue 3 Mar 2026. Coming: 5787 Tue 23 Mar 2027 (leap), **5788 Sun 12 Mar 2028
(Motzaei-Shabbos shape again, fast Thu 9 Mar)**, 5789 Thu, 5790 Tue, 5791 Sun.

---------------------------------------------------------------------------------------------------

## 1. Evidence tables

Engine zmanim (ZmanimEngine): alos / netz / chatzos / shkia / tzeis(ceil, = "fast end").

### 1.1 Taanis Esther

| Year | Date | Fast start (sheet / engine alos) | Fast end (sheet / engine tzeis) | Shacharis | Mincha (sheet) | Regular Mincha that week | Shkia | Mincha vs regular / vs shkia | Engine `sd_fast_mincha` |
|---|---|---|---|---|---|---|---|---|---|
| 5782 | Wed 16 Mar 2022 | 5:36am / 5:36 | 7:38pm / 7:38 | 6:15 & 7:30 | 6:45pm | 7:00 (engine 7:01) | 7:12 | −15 / −27 | 6:45 ✓ |
| 5783 | Mon 6 Mar 2023 | 5:26am / 5:26 | 7:52pm / 7:52 | 6:15 & 7:30 | 6:55pm | 7:12 (engine) | 7:26 | −17 / −31 | 6:55 ✓ |
| 5784 | **Thu 21 Mar 2024 (11 Adar II, advanced)** | 5:41am / 5:41 | 7:30pm / 7:30 | (weekly sheet missing) | 6:40pm | 6:55 (engine) | 7:05 | −15 / −25 | 6:40 ✓ |
| 5785 | Thu 13 Mar 2025 | 5:33am / 5:33 | 7:42pm / 7:42 | 6:15, 7:30, 9:00* | 6:50pm | 7:06 | 7:16 | −16 / −26 | 6:50 ✓ |
| 5786 | Mon 2 Mar 2026 | 5:23am / 5:22 | 7:56pm / 7:56 | 6:15 & 7:30 | 7:00pm | 7:17 | 7:31 | −17 / −31 | 7:00 ✓ |

\* 9:00 is the 5785-only "also Mon, Wed, Thurs 9:00am" minyan, not a fast rule.
Shacharis on Taanis Esther is always the ordinary pair (no Selichos-style earlier start) ✓ engine.
Shul rule 1c ("regular Mincha ~15 min earlier", rounded to 5) reproduces 5/5. Fast times 5/5 within 1 min.

Wording on the weekly sheet (zmanim header area, not a bottom box):
- 5786: "Fast of Esther on Mon. Begins 5:23am; ends 7:56pm. Purim follows."
- 5785: "13 Adar, Thurs 13 Mar. Fast of Esther. Starts at 5:33am, ends 7:42pm" (first line under the date range)
- 5782: no fast line; only "Wed (Taanis) 6:15am & 7:30am" inside the Shacharis line.
Engine: a bottom section titled **"Fast of Taanis Esther"** (tautology: `assemble.py:469` prefixes "Fast of "
to the name "Taanis Esther") with "Fast start / Fast end".

Machatzis Hashekel: "Machatzis HaShekel before Mincha" on Taanis Esther in every one-pager
(5782, 5783, 5785, 5786) and in Purim Notes 5784 (on the advanced Thursday, "Machatzis Hashekel before
Mincha"). Never on the weekly sheet. Standing text: three 50-cent coins; "Tzemach Tzedek will endeavour to have
suitable coins available before Mincha (H:MM)" — the time is that day's fast Mincha.

### 1.2 Purim night (Maariv + Megillah)

| Year | Night | Maariv (sheet) | Engine tzeis that day | Engine `weekday_maariv` (whole week) | Megillah (sheet) | Megillah − Maariv | After |
|---|---|---|---|---|---|---|---|
| 5782 | Wed 16 Mar | 7:38pm | 7:38 | 7:42 (**diff −4**) | 7:50pm SHARP | +12 | "Refreshments After Maariv" |
| 5783 | Mon 6 Mar | 7:53pm | 7:52 | 7:53 ✓ | 8:05pm SHARP | +12 | "Refreshments After Megillah" |
| 5784 | **Motzaei Shabbos 23 Mar** | 8:10pm (Shabbos ends 7:39) | tzeis_shabbos 7:39 | `motzaei_maariv` 7:39 (**diff −31**) | approx 8:25pm, "then Havdalah" | +15 | — |
| 5785 | Thu 13 Mar | 7:42pm | 7:42 | 7:47 (**diff −5**) | 7:55pm SHARP | +13 | "Refreshments after Megillah" |
| 5786 | Mon 2 Mar | 7:56pm (one-pager); weekly sheet groups Mon with "7:58pm" | 7:56 | 7:58 | 8:15pm SHARP | +19 | "Refreshments After Megillah" |

- Weeknight Purim: Maariv = **that day's tzeis (= the printed fast-end time)**, not the week's Sun–Thurs Maariv.
  4/4 (5786's weekly sheet lumps it with the 7:58 group — the one-pager, issued the same week, says 7:56).
- Megillah = Maariv + 12/12/13/19 min, always printed as a clock time on a 5-minute mark with "SHARP".
  `ceil5(maariv + 12)` gives 7:50 ✓, 8:05 ✓, 7:55 ✓, 8:10 ✗ (5786 printed 8:15).
- Motzaei Shabbos (5784): Maariv = Shabbos-end + 31 (8:10), Megillah ≈ +15, Havdalah after Megillah; note
  "No earlier than 7:39pm, say 'Baruch hamavdil bein kodesh l'chol' before doing any weekday activities or
  making any preparations for the evening"; parking note. Compare shul rule 2e (9 Av Motzaei Shabbos: Kinos ≈
  Shabbos-end + 30) — same +30 pattern.
- Weekly-sheet wording: 5782 "Maariv .. Sun–Tues 7:42pm; Wed 7:38pm and Megillah at 7:50pm / Thurs 8:30pm";
  5785 "Maariv .. Sun–Wed 7:47pm, Thurs 7:42pm and Megillah at 7:55pm (Refreshments after Megillah on Thurs
  evening)"; 5786 "Maariv .. Sun., Mon., Wed., Thurs. 7:58pm; Tues. 8.30pm / Megillah & refreshments: Mon.
  evening 8.15pm".

### 1.3 Purim day

| Year | Day | Shacharis | Megillah (day) | Mincha | Maariv at end of Purim | Shkia (sheet "seudah by") / engine | Engine tzeis |
|---|---|---|---|---|---|---|---|
| 5782 | Thu 17 Mar | 6:15 & 7:00am | 6:45 & 7:30am (approx) | 4:30pm | 8:30pm | 7:11 / 7:11 | 7:37 |
| 5783 | Tue 7 Mar | **6:05** & 7:00am | 6:35 & 7:30am (approx) | 4:30pm | 8:30pm | 7:25 / 7:25 | 7:51 |
| 5784 | **Sun 24 Mar** | **8:00 & 9:30am** | "approx 30 minutes after each start" | **4:00pm** | **7:30pm** | 7:01 / 7:01 | 7:27 |
| 5785 | **Fri 14 Mar** | 6:15 & 7:00am | 6:45 & 7:30am (approx) | early ES Mincha **3:00pm** "(Note early start time)"; regular ES Mincha 7:05pm | (Shabbos) | seudah before chatzos 1:04pm / 1:04; "10th hour" 4:09pm | — |
| 5786 | Tue 3 Mar | **6:05** & 7:00am | 6:35 & 7:30am (approx) ("Megillah 30 mins later") | 4:30pm | 8:30pm | — / 7:29 | 7:56 |

- Megillah = Shacharis + 30 in every year (5/5).
- Second weekday minyan 7:00am in every weekday year (4/4) — i.e. the regular 7:30 minyan moves 30 min earlier.
- First weekday minyan: 6:15 (5782 Thu, 5785 Fri) vs 6:05 (5783 Tue, 5786 Tue). Shul decision 3f: the
  difference was not intended → one standard time (which one is not stated — see Questions).
- Sunday Purim: 8:00 & 9:30 (regular Sunday is 8:00 & 9:15 → second minyan 15 min later).
- Weekday Mincha 4:30pm fixed (3/3: Thu, Tue, Tue); Sunday 4:00pm (1/1).
- Maariv at end of Purim 8:30pm fixed on weekdays (3/3; tzeis was 7:37–7:56, i.e. +34..+53); Sunday 5784:
  7:30pm (tzeis 7:27, ≈ ordinary Maariv rounded to 5).
- Engine on Purim day: ordinary Shacharis 6:15/7:30, ordinary Mincha (shkia−10), ordinary Maariv. Wrong on
  every line, every year.

Purim-day wording on the weekly sheet:
- 5782: "Thurs (Purim) 6:15am & 7:00am, Megillah 30mins later"; "Mincha .. Sun–Tues 7:00pm; Wed 6:45pm; Thurs 4:30pm"
- 5785: "Fri (Purim) 6:15am and 7:00am; Megillah at 6:45am & 7:30am"
- 5786: "Shacharis Sun. 8:00 & 9:15am; Mon., Wed.–Fri. 6:15am & 7:30am / Tues. (Purim) 6:05am & 7:00am. Megillah
  30 mins later"; "Mincha ......Sun., Wed., Thurs. 7:17pm; Mon. 7:00pm; Tues. 4:30pm"

### 1.4 Purim on Friday (5785 only) — and Shushan Purim on Shabbos

- Early Erev Shabbos minyan still runs, but its **Mincha is 3:00pm "(Note early start time)"** (normal would be
  plag−20 = 5:41pm); candles 6:01–6:11pm and Kabbolas Shabbos 6:01pm unchanged (plag). Regular minyan unchanged
  (candles 6:57, Mincha 7:05, KS 7:30).
- Seudah: "before Chatzos HaYom (1:04pm)"; "If delayed … until the 10th halachic hour (4:09pm)"; else until
  Shabbos (least desirable). Engine chatzos 14 Mar 2025 = 1:04 ✓. 4:09pm = netz (6:53) + 9 × (shkia−netz)/12
  (12h22m day → 61.8 min) = 4:09:30 ✓ — plain netz→shkia hours (same "sha'a asiris" the shul asked for at
  Pesach, decision 4e).
- Megillah window printed: "between 6:53am and 7:15pm" = netz / shkia ✓; night "from tzeis (7:42pm) until alos (5:34am)" ✓.
- Shabbos label "Ki Tissa, Shushan Purim" ✓ engine. Notes (Purim notes only): no Av Harachamim after leining,
  no Tzidkascha Tzedek at Mincha; Al HaNisim at Erev Shabbos Mincha.
- Title: "The week of Parshas Ki Tissa, Purim:".

### 1.5 Purim on Sunday / Motzaei Shabbos (5784 only; recurs 5788 = March 2028)

Source: Purim Notes 5784 (weekly sheet for that week not in corpus).
- Taanis Esther advanced to Thu 11 Adar II; Mincha 6:40pm; Machatzis Hashekel before that Mincha; fast ends 7:30pm.
- Shabbos Zachor = Erev Purim: Shacharis 10:00 (Shema by 9:59); "Kiddush & farbrengen after Musaf, in honour of
  Shabbos Zachor"; Zachor "at about 11:30am"; **Shabbos Mincha 1:30pm "early davening … after a kiddush/short
  farbrengen"** (engine chatzos 1:02pm → mincha gedola 1:32; i.e. 1:30 = mincha gedola rounded to the 5-min mark);
  no afternoon halacha shiur / Seder Nigunim implied.
- Motzaei Shabbos: "No earlier than 7:39pm say Baruch hamavdil…" (engine tzeis_shabbos 7:39 ✓); Maariv 8:10pm;
  Megillah approx 8:25pm; then Havdalah.
- Sunday: Shacharis 8:00 & 9:30, Megillah +30; Mincha 4:00pm; seudah by shkia 7:01pm ✓; Maariv 7:30pm.
- Engine for that Shabbos/Sunday: `shab_mincha` 6:45pm "followed by Seder Nigunim", `shab_halacha_shiur` 6:15pm,
  `motzaei_maariv` 7:39pm, Sunday 8:00/9:15, Mincha 6:45pm, Maariv 7:26pm — all wrong.

### 1.6 Shushan Purim / Purim Katan

| Year | Shushan Purim | Printed |
|---|---|---|
| 5782 | Fri 18 Mar | Notes: "Shushan Purim. A person should add slightly to his joy…". Weekly: nothing; Shabbos line just "Tzav". **No early ES minyan that Friday** (see §1.9). |
| 5783 | Wed 8 Mar | Notes: same sentence. |
| 5784 | Mon 25 Mar | Notes: "No tachanun or tachanun-related sections in the davening." + joy sentence. |
| 5785 | Shabbos 15 Mar | Shabbos label "Ki Tissa, Shushan Purim" (engine ✓). |
| 5786 | Wed 4 Mar | Nothing on weekly sheet or one-pager. |

Purim Katan (leap year, 5784 only in corpus): zmanim-header note "Purim Katan: 14 Adar I" (Fri 23 Feb 2024) and
Shabbos line "Tetzaveh, Shushan Purim Katan" (24 Feb = 15 Adar I). Engine: label "Shushan Purim Katan" ✓; no
"Purim Katan: 14 Adar I" note (`luach` knows the date — `add(h("Adar I", 14), "Purim Katan")` — but nothing
prints it on the week block). Next: 5787 (Purim Katan Sun 21 Feb 2027, Shushan Purim Katan Mon 22 Feb).

"Sof Zeman Kiddush Levana for Adar" appears in every Purim-notes document (5782–5785), computed in Jerusalem
time and converted; engine has nothing (would need molad + 14d 18h 22m; LOW priority, notes doc only).

### 1.7 Four parshiyos labels (Shabbos kodesh line)

| Year | Shekalim | Zachor | Parah | HaChodesh | Engine |
|---|---|---|---|---|---|
| 5782 | "Vayakhel, Shekalim, Mevorchim" 26 Feb | "Vayikra, Zachor" 12 Mar | "Shemini, Mevorchim, Parah" 26 Mar | "Tazria, Hachodesh" 2 Apr (= Rosh Chodesh) | all 4 ✓ |
| 5783 | (sheet missing) | (missing) | (missing) | "Vayakhel-Pikudei, Mevorchim, Chazak, HaChodesh" 18 Mar | ✓ |
| 5784 | "Vayakhel, Mevorchim, Shekalim" 9 Mar | 23 Mar (notes) | (missing) | "Shemini, Mevorchim, HaChodesh" 6 Apr | ✓ |
| 5785 | "Terumah, Shekalim" 1 Mar (= Rosh Chodesh) | "Tetzaveh, Zachor" 8 Mar | "Vayakhel, Parah" 22 Mar | "Pikudei, Mevorchim, Chazak, HaChodesh" 29 Mar | ✓ |
| 5786 | "Mishpatim, Mevorchim, Shekalim" 14 Feb | "Tetzaveh, Zachor" 28 Feb | "Ki Sissa, Parah" 7 Mar | "Vayak'hel-Pikudei, HaChodesh, Mevorchim" 14 Mar | ✓ |

Label computation is right 15/15. Small differences:
- Shabbos that is itself Rosh Chodesh: sheet never adds "Rosh Chodesh" to the Shabbos-kodesh line
  (5782 Tazria 1 Nisan; 5784 Mishpatim 1 Adar I; 5785 Terumah 1 Adar) — engine `shabbos_labels` adds
  `'Rosh Chodesh'` (3/3 against, but other themes may show otherwise elsewhere in the year).
- "Chazak": printed 5782, 5783, 5785; omitted 5786 (probably an oversight).
- "Shira": printed 5781 ("Beshalach, Shirah"); not printed 5784, 5786 ("Beshalach"). Engine always emits "Shira".

Zachor extras on the weekly sheet: **none in any year** (5782, 5785, 5786 Zachor columns are ordinary
Shabbosos). The reading time appears only in Purim Notes 5784: "The time of reading will be at about 11:30am".
5785 notes have a Zachor paragraph without a time. Oddities on the 5786 Zachor column: section heading
"Shabbos Day, Motzaei Shabbos, Purim (Megillah)" and Mincha without "followed by Seder Nigunim" — a stale copy
of the 5784 template (when Zachor really was Erev Purim); not a rule.

### 1.8 Shevat / Rosh Chodesh Adar notes

| Item | Year / shape | Printed |
|---|---|---|
| Yud Shevat | 5781 (Shabbos 23 Jan 2021) | header note "Yud Shevat is on Shabbos." |
| | 5783 (Wed 1 Feb 2023) | nothing on the preceding Shabbos Bo; (week-of sheet not in corpus) |
| | 5786 (Wed 28 Jan 2026) | preceding Shabbos: "Shabbos kodesh: Bo – the Shabbos before Yud Shevat"; week-of header: "Yud Shevat: special events TBA." |
| Tu b'Shevat | 5781 (Thu 28 Jan 2021) | nothing |
| | 5785 (Thu 13 Feb 2025) | header: "15 Shevat (New year for trees). No tachanun 14 Shevat Mincha and all 15 Shevat. Minhag to eat fruit, especially the "7 species" and carob." |
| | 5786 (Mon 2 Feb 2026) | nothing |
| Rosh Chodesh Adar | 5782 Adar II | "Rosh Chodesh: from Wed night to Fri afternoon" |
| | 5784 Adar I | "Rosh Chodesh Adar I: Thurs night to motzaei Shabbos" |
| | 5785 | "Rosh Chodesh Adar: from Thurs night to Motzaei Shabbos." + "“When Adar enters, we increase our joy.”" |
| | 5786 | "Rosh Chodesh Adar: from Mon. evening to Wed. evening." + ""When Adar enters, we increase our joy."" |
| Rosh Chodesh Nisan | 5783, 5786 | "Rosh Chodesh Nisan is from Wed evening to Thurs night." + "Say the relevant "Nasi" and "Y'hi ratzon" in Shacharis for each of the first 13 days of Nisan." (5782, 5784 similar) |

Engine: no Yud Shevat line, no Tu b'Shevat line, no "When Adar enters" line, no Nasi line; RC note is the
generic "Rosh Chodesh: from Mon. night to Wed. afternoon." (no month name; ends "afternoon" where 5785/5786 end
"evening"/"Motzaei Shabbos"/"night").

### 1.9 End-of-summer switch

**Last early Erev Shabbos minyan** (engine profile `early_erev_shabbos`: Friday plag ≥ 17:50):

| Year | Last Friday WITH early minyan (plag / regular candles) | First Friday WITHOUT (plag / candles) | Sheet wording | Engine |
|---|---|---|---|---|
| 5782 | 11 Mar 2022 (6:04 / 7:01) | 18 Mar (5:57 / 6:52) — Shushan Purim, COVID-era | silently dropped | emits 18 Mar ✗ |
| 5783 | 17 Mar 2023 (5:58 / 6:53) | **24 Mar (5:50 / 6:44)** | "(This is the last early minyan until after Sukkos 5784.)" then next week "Erev Shabbos early minyan is in recess. It will resume after Sukkos 5784." | **emits 24 Mar ✗** (plag exactly 17:50) |
| 5784 | (sheet missing; 22 Mar = 5:52 / 6:46) | 5 Apr (5:36) | — | emits 22 Mar, not 29 Mar |
| 5785 | 21 Mar 2025 (5:53 / 6:47) | 28 Mar (5:45 / 6:38) | "(The last one until after Tishrei 5786.)" | ✓ |
| 5786 | 20 Mar 2026 (5:54 / 6:49) | 27 Mar (5:46 / 6:39) | silently dropped | ✓ |

Kept at candles 6:47, 6:49, 6:53; dropped at 6:44, 6:39, 6:38 (and 6:52 in COVID/Purim 5782). The cut is between
plag 5:50 (off) and 5:53 (on) = candles 6:44 (off) / 6:47 (on). Engine's `>= 17:50` sits exactly on the one
"off" data point.

**Last Shabbos-afternoon halacha shiur** (engine profile `halacha_shiur_season`: DST):

| Year | Last shiur | Wording | Engine |
|---|---|---|---|
| 5782 | 2 Apr 2022 (last DST Shabbos) | none | ✓ |
| 5783 | 1 Apr 2023 (last DST Shabbos, HaGadol) | footnote "This is the last Shabbos halacha shiur until after Sukkos 5784." | ✓ (no footnote) |
| 5784 | 6 Apr 2024 (last DST Shabbos) | footnote "This is the last Shabbos afternoon halacha shiur until after Sukkos 5785." | ✓ (no footnote) |
| 5785 | 5 Apr 2025 (last DST Shabbos) | "(The last one until after Tishrei 5786.)" | ✓ (no footnote) |
| 5786 | **28 Mar 2026 (Tzav/HaGadol)** — the last DST Shabbos (4 Apr) was Shabbos Chol HaMoed Pesach | footnote "This is the last Shabbos halacha shiur until after Sukkos 5787." | **engine also emits a shiur on 4 Apr 2026 (Shabbos Chol HaMoed), 6:00pm ✗** |

**DST-end wording** (clocks back first Sunday of April):
- 5782: end of the last DST Shabbos block: "Daylight Saving Time ends overnight. Adjust clocks one hour back."
  and in the next week's header: "Daylight Saving Time ends at 2:00am on Sun morning, 3 Apr. Adjust clocks one
  hour backwards."
- 5783: after Motzaei Shabbos Maariv: "Daylight Saving Time ends overnight. Adjust clocks so they are one hour earlier."
- 5784: "Daylight Saving time ends overnight. Adjust clocks 1 hour back."; next column headed "Eastern Standard times".
- 5785: next week headed "All times following are for Eastern Standard Time in Sydney".
- Footer kiddush note on the transition sheet merges both: "…between 6.55pm and 7.55pm DST (between 5.55pm and
  6.55pm EST) in Sydney."
- Engine: "Note: clocks change on Sun. 5 Apr — Daylight Saving ends. All times printed are clock times for the
  day they refer to." on both weeks.

---------------------------------------------------------------------------------------------------

## 2. Engine vs sheet diffs (grouped by cause)

Counting each distinct sheet line the engine gets wrong or omits: **≈ 75 line-level diffs across 19 sheets,
collapsing to 17 causes.** Zmanim themselves (mi'sheyakir, netz, shema, shkia, tzeis, plag, candles, fast
start/end, ES Mincha/KS) agree within ±1 min everywhere checked — no zman diffs > 2 min in this theme.

| # | Cause | Sheets/years affected | Engine output | Sheet |
|---|---|---|---|---|
| D1 | No Purim-day Shacharis + Megillah | 5782, 5783, 5784, 5785, 5786 (weekly + one-pager) | Purim day stays in "Mon.–Fri. 6:15 / 7:30" (Sunday 8:00/9:15) | §1.3 |
| D2 | No Purim-day Mincha | 5782, 5783, 5784, 5786 | shkia−10 (7:01, 7:12, 6:45, 7:17) | 4:30pm (Sun: 4:00pm) |
| D3 | No end-of-Purim Maariv | 5782, 5783, 5784, 5786 | week Maariv (7:42, 7:53, 7:26, 7:58) | 8:30pm (Sun: 7:30pm) |
| D4 | Purim-night Maariv not day-specific | 5782 (7:42 vs 7:38), 5785 (7:47 vs 7:42), 5786 one-pager (7:58 vs 7:56) | week's Sun–Thurs value | tzeis of Taanis Esther = fast end |
| D5 | No Megillah-night line / refreshments | all 5 years | nothing | "… and Megillah at H:MM" + "Refreshments after Megillah" |
| D6 | Purim-Friday early ES Mincha | 5785 | 5:41pm | 3:00pm "(Note early start time)" |
| D7 | Motzaei-Shabbos Purim: Shabbos Mincha, Maariv, Megillah, Havdalah order, no shiur/Seder Nigunim | 5784 | 6:45pm / 7:39pm / shiur 6:15pm | 1:30pm / 8:10pm / Megillah ~8:25 |
| D8 | Week title lacks "Purim" | 5782 "Tzav and Purim", 5785 "Ki Tissa, Purim", 5786 "Ki Sissa and Purim" | "The week of Parshas Ki Sisa:" | "The week of <parsha> and Purim:" |
| D9 | Fast box naming/placement | 5785, 5786 | bottom section "Fast of Taanis Esther" | header line "Fast of Esther on Mon. Begins 5:23am; ends 7:56pm. Purim follows." |
| D10 | Zachor time (shul decision 3b) not implemented | every Zachor week | nothing | 11:30am (decision; printed only in 5784 notes) |
| D11 | Early ES minyan season end off by one week | 5783 (24 Mar 2023), 5782 (18 Mar 2022) | early-minyan block emitted | in recess |
| D12 | No "last one until after Sukkos/Tishrei" wording / "in recess" line | 5783, 5784, 5785, 5786 | nothing | §1.9 |
| D13 | Halacha shiur on Shabbos Chol HaMoed Pesach while still DST | 5786 (4 Apr 2026) | 6:00pm shiur | none (last was 28 Mar) |
| D14 | Purim Katan note | 5784 | nothing (only Shabbos label) | "Purim Katan: 14 Adar I" |
| D15 | Adar/Shevat header notes: "When Adar enters…", RC note names the month, Yud Shevat, Tu b'Shevat, Nasi | 5785, 5786 (+5784, 5783) | generic RC note only | §1.8 |
| D16 | "Rosh Chodesh" / "Shira" / (5786) "Chazak" in the Shabbos-kodesh line | 5782, 5784, 5785, 5786 | extra labels | not printed |
| D17 | No Purim one-pager / Machatzis Hashekel line | 5782, 5783, 5785, 5786 | no such block type | "Schedule for Purim 57xx" |

Outside this theme but visible in these sheets (for the owners of those themes):
- **Shabbos Mincha / halacha shiur 5 min early** in 10 of 34 Shabbosos checked (e.g. 7 & 14 Mar 2026: sheet
  7:10/7:00, engine 7:05/6:55; 18 & 25 Mar 2023; 2 Mar 2024; 22 Feb, 29 Mar, 5 Apr 2025; 2 Apr 2022; 13 Apr 2024).
  Engine rule `shab_mincha` = nearest5(shkia−18). `floor5(shkia−15)` fits 30/34 (misses 2 Apr 2022, 13 Apr 2024,
  29 Mar 2025, 7 Mar 2026 — all shkia ending in :x4/:x9 where the sheet is at shkia−14). Halacha shiur = Mincha −30
  holds in all but one (19 Mar 2022: 6.15 / 6:50, likely typo).
- Shabbos HaGadol Mincha ("Mincha, Haggadah (Avadim Hayinu…) and Seder Nigunim") is 10–15 min earlier than the
  engine: 5782 5:10 vs 5:20; 5783 6:20 vs 6:35; 5786 6:30 vs 6:40; plus "Shacharis¹ (kiddush & farbrengen² after
  Musaf)" footnotes "1. Shabbos HaGadol derosha before leining. 2. In honour of Shabbos HaGadol and the Rebbe's birthday."
- 5784 public-holiday Monday 1 Apr 2024: sheet "Mon 8:00am & 9:00am" (engine: Sunday schedule 8:00 & 9:15).
- 5782 weekday Mincha Purim week "Sun–Tues 7:00pm" vs engine 7:01 (hand-rounded when the line is split by day).

---------------------------------------------------------------------------------------------------

## 3. Proposed rule changes (ranked)

### P1. Purim-day davening split on the weekly sheet — HIGH
New `special_days._purim(entries, notes, …)`; Purim = 14 Adar (Adar II in a leap year), `luach` already has it.
Weekday Purim (Mon–Thu shapes; 5782, 5783, 5786 agree, 5786 most recent):
- Exclude Purim from `shacharis_wk_1/2`; add `sd_purim_shacharis`: label "Shacharis", day_spec "Tues. (Purim)",
  times **6:05am & 7:00am** [or 6:15 — see Q1; decision 3f requires one standard], qualifier "Megillah 30 mins later".
- Exclude Purim from `weekday_mincha`; add `sd_purim_mincha` **4:30pm fixed**.
- Exclude Purim from `weekday_maariv`; add `sd_purim_maariv` **8:30pm fixed**.
Supports: 5782, 5783, 5786 (3/3 for Mincha & Maariv; Megillah +30 5/5). Contradicts: none for weekdays.

### P2. Purim-night Maariv + Megillah line — HIGH (Maariv) / per decision 3e (Megillah)
- On the eve of Purim when it is a weeknight (= Taanis Esther): exclude that day from `weekday_maariv`; add
  `sd_purim_night_maariv` = `engine.tzeis(d, "ceil")` (identical to the fast-end time already computed for the
  fast box). Years: 5782 7:38, 5783 7:53 (tzeis 7:52), 5785 7:42, 5786 7:56 — 4/4 within 1 min.
- Megillah: shul decision 3e says no computed clock time → emit "Megillah immediately after Maariv; refreshments
  after Megillah" (`sd_purim_megillah_night`, editable). Flag: every sheet through 5786 (all pre-decision) printed
  a clock time "SHARP" = Maariv +12..+19; if the gabbai wants a default to edit, `ceil5(maariv+12)` matches 3 of 4.
- Refreshments line: "Refreshments after Megillah" (5783, 5785, 5786; 5782 said "After Maariv").

### P3. Purim on Sunday / Motzaei Shabbos shape — MEDIUM (1 instance, but recurs March 2028 and 2031)
When 14 Adar is Sunday:
- Taanis Esther Thursday (already right), Machatzis Hashekel before that Mincha.
- Shabbos (Zachor, Erev Purim): `shab_mincha` → **mincha gedola rounded to 5 (5784: 1:30pm)**, label "Mincha
  (early; after kiddush / short farbrengen)", drop Seder Nigunim and `shab_halacha_shiur`; Shacharis label
  "Kiddush & farbrengen after Musaf, in honour of Shabbos Zachor".
- Note: "No earlier than {tzeis_shabbos} say 'Baruch hamavdil bein kodesh l'chol' before any preparations".
- `motzaei_maariv` → **round5(tzeis_shabbos + 30)** (5784: 7:39 → 8:10), "followed by the Megillah, then Havdalah".
- Sunday: Shacharis **8:00 & 9:30am**, Megillah +30; Mincha **4:00pm**; Maariv **7:30pm** (5784; see Q3).

### P4. Purim on Friday shape — MEDIUM (1 instance; shul decision 3h "Confirmed")
When 14 Adar is Friday (5785): Thursday is Taanis Esther + Purim night (P2); Friday Shacharis as P1 with day_spec
"Fri. (Purim)"; **`early_es_mincha` → 3:00pm, label "Mincha (Note early start time)"**; rest of early/regular
Erev Shabbos unchanged; no separate 4:30 Mincha / 8:30 Maariv. Notes: seudah before chatzos
({chatzos}), else until the 10th hour ({netz + 9 sha'os zmaniyos, netz→shkia}); Shabbos = Shushan Purim: no Av
Harachamim, no Tzidkascha. Next Friday Purim is beyond 5792, so low urgency.

### P5. Early Erev Shabbos minyan: season-end threshold — HIGH
Change `early_erev_shabbos` condition from `plag_hamincha >= 17:50` to **`>= 17:52`** (equivalently regular
candle lighting ≥ 6:45pm DST, the form the shul used in decision 12g). Supports: 5783 (off at 5:50/6:44),
5785 (on 5:53/6:47, off 5:45), 5786 (on 5:54/6:49, off 5:46). Contradicts: 5782 (off at 5:57/6:52 — COVID year,
Shushan Purim Friday). Only the autumn end is evidenced here; the spring start is another theme's call.
Add the wording: on the last active Friday "(This is the last early minyan until after Sukkos {next year}.)"
(5783; 5785 "The last one until after Tishrei 5786"), and optionally the following week "Erev Shabbos early
minyan is in recess. It will resume after Sukkos {year}." (5783 only) — MEDIUM for the wording.

### P6. Halacha shiur: stop before Pesach, add "last" footnote — HIGH
`halacha_shiur_season`: DST **and not a Shabbos of Yom Tov / Chol HaMoed** (5786: no shiur 4 Apr 2026). On the
final shiur of the season add "(This is the last Shabbos halacha shiur until after Sukkos {next year}.)" —
printed 5783, 5784, 5785, 5786 (4/4 recent years).

### P7. Zachor reading time — implement shul decision 3b — HIGH (authoritative), evidence 1 sheet
On Shabbos Zachor add a line/note: "Parshas Zachor: everyone — men, women and children — should be in shule to
hear the reading, at about 11:30am." (`sd_zachor`, fixed 11:30). Note for the shul: no weekly sheet 5782–5786
printed it; only Purim Notes 5784 did.

### P8. Week title and fast line — HIGH
- Purim week title: "The week of Parshas {parsha} and Purim:" (5782 "Tzav and Purim", 5786 "Ki Sissa and
  Purim"; 5785 "Ki Tissa, Purim").
- Fast: name the section/line **"Fast of Esther"**, not "Fast of Taanis Esther" (`assemble.py:469` — special-case
  names starting "Taanis"), and prefer the header one-liner "Fast of Esther on {Mon.}. Begins {alos}; ends
  {tzeis}. Purim follows." (5786 wording).

### P9. Purim one-pager block ("Schedule for Purim 57xx at Tzemach Tzedek") — MEDIUM
A day-block pair like the yom-tov blocks, layout stable 5782/5783/5785/5786:
```
Taanis Esther: 13 Adar (Mon 2 Mar)
Fast starts at {alos}, ends at {tzeis}
Shacharis 6:15am and 7:30am.
Machatzis HaShekel before Mincha
Mincha {fast mincha} (note that the start is earlier than the other regular days this week)
Maariv {tzeis}
Megillah reading … / Refreshments After Megillah
Additional readings of Megillah: see the list to be emailed for all of Sydney   [5786; earlier years named a private home — leave editable]
Purim Day: 14 Adar (Tues 3 Mar)
Shacharis 6:05am and 7:00am
Megillah readings 6:35am and 7:30am (approx)
Mincha 4:30pm
Maariv 8:30pm at Tzemach Tzedek Community Centre
A Freilichen Purim!!!
```
Differences from the weekly sheet: the one-pager carries Machatzis Hashekel, refreshments, additional readings,
the day-specific Maariv, and (5782/5783) "Purim party for kids: 6–8pm, with Megillah" (one-off, not since);
5785's version also appends the Erev Shabbos/Shabbos Shushan Purim times. The "Mitzvos of Purim" page needs two
computed values: Machatzis-Hashekel Mincha time and "main part of the meal by Shekia ({shkia of Purim})"
(5782 7:11 ✓, 5783 7:25 ✓, 5784 7:01 ✓ vs engine).

### P10. Header notes for Shevat/Adar — MEDIUM/LOW
- "“When Adar enters, we increase our joy.”" under the Rosh Chodesh Adar note (5785, 5786; in a leap year not
  printed for Adar I in 5784 — Adar II sheet missing) — MEDIUM. Catalog rule 12 lists it; not implemented.
- RC note should name the month: "Rosh Chodesh Adar: from Mon. evening to Wed. evening." (5783–5786 all name it:
  "Rosh Chodesh Shevat:", "Rosh Chodesh Adar I:", "Rosh Chodesh Nisan is from …") — HIGH for the month name;
  end-of-span word is inconsistent (see Q6).
- "Purim Katan: 14 Adar I" header note in leap years (5784) — MEDIUM (1 instance, next 5787).
- Yud Shevat: "Yud Shevat: special events TBA." in the week containing 10 Shevat and "– the Shabbos before Yud
  Shevat" on the preceding Shabbos line (5786 only; 5781 "Yud Shevat is on Shabbos."; 5783 nothing) — LOW/MEDIUM
  (catalog rule 7c).
- Tu b'Shevat: "15 Shevat (New year for trees). No tachanun 14 Shevat Mincha and all 15 Shevat. Minhag to eat
  fruit, especially the "7 species" and carob." — printed 5785 only, not 5781/5786 — LOW; ask (Q7).
- Nisan: "Say the relevant "Nasi" and "Y'hi ratzon" in Shacharis for each of the first 13 days of Nisan."
  (5782, 5783, 5784, 5786) — HIGH, belongs to the Pesach theme.

### P11. Shabbos-line labels — LOW
Do not print "Rosh Chodesh" as a Shabbos-kodesh label when Shabbos is Rosh Chodesh (3/3 here); consider dropping
"Shira" (absent 5784, 5786; present 5781). Keep "Chazak" (5786 omission looks accidental).

### P12. DST-end wording — LOW
Print on the last DST week, after Motzaei Shabbos Maariv: "Daylight Saving Time ends overnight. Adjust clocks
one hour back." (5782, 5783, 5784) and head the first standard-time week "All times following are for Eastern
Standard Time in Sydney" (5785; 5784 "Eastern Standard times"), instead of the same generic note on both weeks.

---------------------------------------------------------------------------------------------------

## 4. Questions for the shul

1. Purim morning first minyan: you said the 6:05 / 6:15 difference was unintended — which is the standard,
   **6:05am** (5783, 5786) or **6:15am** (5782, 5785)? (Second minyan 7:00am, Megillah 30 min after each.)
2. Megillah on Purim night: every sheet to date printed a clock time "SHARP" (Maariv + 12 to 19 min). You asked
   for "immediately after Maariv" with no clock time — should the sheet now print no time at all, or a default
   (Maariv + 15, rounded) that you edit?
3. Maariv at the end of Purim: 8:30pm on weekdays (5782, 5783, 5786) but 7:30pm when Purim was Sunday (5784).
   Is Sunday always "ordinary Maariv time", or should it be 8:30pm too?
4. When Purim is Sunday (next: March 2028): confirm Shabbos Zachor Mincha at mincha gedola (1:30pm in 5784),
   Maariv 30 min after Shabbos ends, Sunday Shacharis 8:00 & 9:30, Mincha 4:00pm.
5. Early Erev Shabbos minyan: is the last week of the season the last Friday whose regular candle lighting is
   6:45pm or later (2023: stopped at 6:44; 2025/2026: still ran at 6:47/6:49)? And is it always skipped on a
   Shushan-Purim Friday (as in 2022), or was that COVID?
6. Rosh Chodesh note: which ending do you want — "to Wed. evening" (5786), "to Fri afternoon" (5782), or
   "to Thurs night" (RC Nisan 5783/5786)?
7. Tu b'Shevat note (printed 5785 only) and "the Shabbos before Yud Shevat" / "Yud Shevat: special events TBA"
   (5786 only): print every year?
8. Should Parshas Zachor 11:30am be printed on the weekly sheet (it never has been), or only in the Purim notes?
9. Purim Mincha 4:30pm: is that fixed regardless of how early shkia is (Purim can fall as late as ~25 March,
   shkia ≈ 7:00pm), and is the 4:00pm of 5784 Sunday-specific?
10. Is the "Purim notes, zmanim, minhagim" booklet (with Sof Zeman Kiddush Levana, Machatzis Hashekel coins,
    Krinsky matanos l'evyonim, donation cards) something the generator should produce, or will it stay hand-edited?
