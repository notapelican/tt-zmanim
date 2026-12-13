# Pesach — sheets vs engine (5780, 5782–5786)

Sheets read: the six "Schedule for Pesach … and surrounding days" sheets plus the weekly sheets either side.
Engine: `tools/dump.py` over each range; raw zmanim from `ZmanimEngine` (scripts in `scratchpad/pesach_work/`).
5780 is COVID (no minyanim; its times are still the template values). Read-only; nothing in the repo was touched.

Calendar shapes covered:

| Year | Erev Pesach | Day 1 | Shvi'i / Acharon | DST end | Public hols inside |
|---|---|---|---|---|---|
| 5780 | Wed 8 Apr 2020 | Thu | Wed / Thu | Sun 5 Apr (before) | Fri 10 (YT2), Mon 13 (CH) |
| 5782 | **Fri** 15 Apr 2022 (Good Fri) | **Shabbos** | **Fri / Shabbos** | Sun 3 Apr (before) | Fri 15 (E.P.), Mon 18 (CH), Mon 25 (after) |
| 5783 | Wed 5 Apr 2023 | Thu | Wed / Thu | Sun 2 Apr (before) | Fri 7 (YT2), Mon 10 (CH) |
| 5784 | Mon 22 Apr 2024 | Tue | Mon / Tue | 7 Apr (before) | Thu 25 (CH, Anzac) |
| 5785 | **Shabbos** 12 Apr 2025 | Sun | **Shabbos** / Sun | Sun 6 Apr (before) | Fri 18 (erev Shvi'i), Mon 21 (Isru Chag), Fri 25 |
| 5786 | Wed 1 Apr 2026 | Thu | Wed / Thu | **Sun 5 Apr (mid-Pesach)** | Fri 3 (YT2), Mon 6 (CH) |

---

## 1. Evidence tables

### 1.1 Chometz deadlines — which day-definition? (shul ruling: end of 4th / 5th halachic hour)

Engine values are unrounded; "BHT" = netz amiti → shkia amitis day (the engine's `_shaah_zmanis_baal_hatanya`), "SL" = sea-level sunrise→sunset, "MGA" = alos 16.9° → tzeis 16.9°.

| Year | Date | Sheet "Finish eating" | BHT 4h | SL 4h | MGA 4h | Sheet "Finish burning" | BHT 5h | SL 5h | sha'ah (BHT) |
|---|---|---|---|---|---|---|---|---|---|
| 5780 | Wed 8 Apr 20 | 10:00 | 10:00:45 | 10:01:58 | 9:36 | 10:58 | 10:58:43 | 10:59:20 | 57:58 |
| 5782 | Fri 15 Apr 22 | 10:01 | 10:01:14 | 10:02:28 | 9:36 | 10:58 | 10:58:07 | 10:58:44 | 56:53 |
| 5783 | Wed 5 Apr 23 | 10:00 | 10:00:31 | 10:01:44 | 9:36 | 10:59 | 10:59:07 | 10:59:44 | 58:36 |
| 5784 | Mon 22 Apr 24 | 10:02 | 10:02:01 | 10:03:16 | 9:37 | 10:57 | 10:57:42 | 10:58:19 | 55:41 |
| 5785 | Shabbos 12 Apr 25 | 10:01 | 10:01:01 | 10:02:14 | 9:36 | 10:58 | 10:58:21 | 10:58:58 | 57:20 |
| 5785 | Fri 11 Apr 25 ("Selling & burning chometz finish by") | — | — | — | — | 10:58 | 10:58:26 | — | — |
| 5786 | Wed 1 Apr 26 | 11:00 | 11:00:19 | 11:01:32 | 10:36 | 11:59 | 11:59:34 | 12:00:10 | 59:14 |

**Result: 12/12 printed values = Baal-HaTanya day (netz amiti + 4 / + 5 sha'os), rounded DOWN (floor).** The sea-level day fails the eating deadline every year (always 1 min later); MGA is 25 min off. The "+59 min" in the old catalog is only the length of the sha'ah (it ranged 55:41–59:14). So `sof achilas = engine.sof_zman_tfila(d, "floor")` exactly; `sof biur = netz_amiti + 5 × shaah, floor` (no method yet).

### 1.2 Sha'a asiris

| Year | Sheet (label) | BHT 9h | printed-netz + 9/12·(printed shkia − printed netz) | BHT 10h |
|---|---|---|---|---|
| 5780 | 2:49 "start of 10th hour: time from which to not over-eat before the Seder" | 2:50:36 | 6:13→5:41: **2:49:00** | 3:48 |
| 5782 | 2:44 | 2:45:40 | 6:17→5:33: **2:44:00** | 3:42 |
| 5783 | 2:52 | 2:53:33 | 6:10→5:46: **2:52:00** | 3:52 |
| 5784 | 2:38 "start of 10th hour" | 2:40:26 | 6:23→5:24: **2:38:45** | 3:36 |
| 5785 | 2:45 "10th hour" (Shabbos) | 2:47:42 | 6:15→5:36: **2:45:45** | 3:45 |
| 5786 | 3:55 | 3:56:33 | 7:07→6:51: **3:55:00** | 4:55 |

**6/6 = START of the 10th hour (9 sha'os) of the SEA-LEVEL sunrise→sunset day, computed from the minute-rounded netz and shkia, floored.** (A different day-definition from the chometz deadlines — the gabbai evidently works it out from the printed sunrise/shkia.) The BHT day is 1.5–2 min later every year. Note the shul decision 4e says "end of the 10th halachic hour"; every sheet prints (and twice labels) the *start* of the 10th hour = end of the 9th. See Q3.

### 1.3 Bedikas chometz, Taanis Bechorim, chatzos

| Year | Bedikah night | Sheet "not before" | tzeis 6° raw → ceil | Maariv that night (sheet) | Fast starts (sheet) | alos 16.9° raw | Afikomen "by" | chatzos layla raw |
|---|---|---|---|---|---|---|---|---|
| 5780 | Tue 7 Apr | 6:08 | 18:07:12 → 6:08 | 6:10 (weekly) | 4:54 | 4:54:51 | 11:57 | 23:56:56 |
| 5782 | Thu 14 Apr | 6:00 | 17:59:05 → 6:00 | **6:00** (rest of week 6:05) | 4:59 | 4:59:25 | 11:55 | 23:55:15 |
| 5783 | Tue 4 Apr | 6:13 | 18:12:00 → 6:13 | 6:15 (weekly) | 4:52 | 4:52:09 | 11:58 | 23:57:59 |
| 5784 | Sun 21 Apr | 5:51 | 17:50:22 → 5:51 | 5:51 | 5:04 | 5:04:31 | 11:54 | 23:53:36 |
| 5785 | **Thu** 10 Apr (E.P. on Shabbos) | 6:04 | 18:03:40 → 6:04 | **6:04** (Sun–Wed 6:09) | Thu 4:56 | 4:56:07 | 11:56 | 23:55:55 |
| 5786 | Tue 31 Mar | 7:17 | 19:16:55 → 7:17 | 7:20 (weekly) | 5:49 | 5:49:23 | 12:59am | 00:59:04 |

- Bedikah = `engine.tzeis(night, "ceil")` 6/6.
- Fast start = alos **floored** 6/6 (the engine's `fast_start_*` already matches).
- Afikomen = `engine.chatzos(erev_pesach, "nearest")` 6/6. 5784 also prints "Chatzot haYom 11:53am" (once only).
- Shvi'i-morning "Alos haShachar (dawn)": 4:59 / 5:04 / 4:57 / 5:09 / 5:02 / 4:54 = alos floored 6/6 (raw 4:59:45, 5:04:10, 4:57:10, 5:09:07, 5:02:20, 4:54:32). `engine.alos()` defaults to *nearest* and would print 5:00 and 4:55 in 5780/5786 — use floor.

### 1.4 Candle lighting / nightfall (all match the engine)

Erev Pesach candles (shkia−18): 5:23, 5:15, 5:28, 5:06, 6:33 ✓. Erev Shvi'i: 5:15, 5:08, 5:20, 4:59, 5:11 (Fri), 5:25 ✓.
2nd-night "not before" (tzeis 8.5°): 6:17, 6:09, 6:21, 6:00, 6:12, 7:26; Shvi'i→Acharon 6:09, **5:06 (5782: Friday → Shabbos, lit BEFORE shkia)**, 6:14, 5:54, 6:05, 6:19 ✓ except the 5782 case (engine bug, §2-A1).
Motzaei YT: 6:08, 6:01, 6:13, 5:53, 6:04, 6:17 ✓; end of day 2 when followed by chol: 6:08 (5782) ✓, 6:00 (5784; engine 5:59, sheet copied day 1's time), 6:11 (5785) ✓.
Motzaei Shabbos into Seder (5785): Maariv 6:13 and candles "not before 6:13" = tzeis 8.5° ✓ (engine prints something else, §2-A2).

### 1.5 Mincha on the Pesach sheet

"wk" = that week's printed weekday/Chol-Hamoed Mincha (= earliest shkia Sun–Thurs − 10).

| Year | Erev Pesach "Mincha & Seder Korban Pesach" | vs wk | vs shkia | Day 1 | Day 2 | Erev Shvi'i | Shvi'i | Acharon "followed by Seudas Moshiach" | shkia that day → −45 |
|---|---|---|---|---|---|---|---|---|---|
| 5780 | 5:15 | wk 5:30 −15 | −26 | 5:30 (=wk) | Fri 5:25 (candles+5) | 5:20 (=wk) | 5:20 (=wk) | 4:45 | 5:31 → 4:46 |
| 5782 | Fri 5:10 | wk 5:24 −14 | −23 | Shabbos 5:15 (=CH wk) | 5:15 (=wk) | 5:15 (=wk) | Fri 5:10 (candles+4) | Shabbos 4:40 | 5:23 → 4:38 |
| 5783 | 5:20 "(followed by a derosha)" | wk 5:34 −14 | −26 | 5:34 (=wk) | Fri 5:30 (candles+5) | 5:28 (candles+8) | 5:25 (=wk) | 4:50 | 5:35 → 4:50 |
| 5784 | 4:55 | wk 5:10 −15 | −29 | 5:10 (=wk) | 5:05 | 5:03 (=wk) | 5:03 (=wk) | 4:30 | 5:15 → 4:30 |
| 5785 | Shabbos 5:00 "followed by Haggadah, Seder Korban Pesach and shiur on laws of Korban Pesach" | — | −36 | 5:20 (=CH wk) | 5:20 (=wk) | Fri 5:19 (candles+8) | Shabbos 5:10 "and seder nigunim" | 4:40 | 5:26 → 4:41 |
| 5786 | **6:35** | wk 6:39 **−4** | −16 | 6:40 (wk 6:39) | Fri 6:35 (candles+5) | 5:30 (=wk) | 5:30 (=wk) | 4:55 | 5:40 → 4:55 |

- **Acharon Mincha = round5(shkia − 45): 6/6.**
- **YT-day Mincha (not Friday) = the week's weekday Mincha** (10/11; 5784 day 2 is 5 min earlier), not "that day's shkia − 10".
- **Friday YT day → Shabbos: Mincha = candles + 5** (5780, 5783, 5786; 5782 +4).
- Erev Shvi'i (not Friday) = the week's weekday Mincha 4/5 (5783 = candles+8).
- Erev Pesach Mincha = weekday Mincha − 15, rounded to 5, four years running (5780–5784); **5786 broke the pattern** (6:35, only 4 min earlier). See Q2.

### 1.6 Maariv / Kabbolas Shabbos on the Pesach sheet

| Year | 1st Seder night Maariv "(incl Hallel 1st & 2nd nights)" | tzeis 6° ceil | Erev Shvi'i Maariv | tzeis ceil | 2nd night: candles nb / Maariv | Shvi'i night: candles nb / Maariv |
|---|---|---|---|---|---|---|
| 5780 | 6:06 | 6:06 | 6:00 | 5:59 | 6:17 / 6:17 | 6:09 / 6:10 |
| 5782 | (Fri KS 6:00) | 5:58 | 5:50 | 5:51 | 6:09 / 6:10 | (Fri KS 5:50) |
| 5783 | 6:15 (= weekly Maariv) | 6:11 | 6:05 | 6:04 | 6:21 / 6:21 | 6:14 / 6:15 |
| 5784 | 5:50 | 5:50 | 5:45 | 5:44 | 6:00 / 6:00 | 5:54 / 5:54 |
| 5785 | (Motzaei Shabbos 6:13) | — | (Fri KS 5:55) | — | 6:12 / 6:12 | 6:05 / 6:05 |
| 5786 | 7:15 | 7:16 | 6:10 | 6:08 | 7:26 / **7:25** | 6:19 / 6:20 |

Erev-YT Maariv = tzeis rounded to the nearest 5 in 7/9 (all five Erev-Shvi'i cases; 5786 both). 2nd-night Maariv = the "not before" time rounded to nearest 5 in 6/11, exact in 5/11 — 5786 rounds both.

**"Kabbolas Shabbos (Mizmor l'Dovid) & Maariv"** — Friday night that is Yom Tov or Chol Hamoed (davening starts at Mizmor l'Dovid):

| Date | Occasion | Sheet | shkia | shkia+26 → round5 | Engine |
|---|---|---|---|---|---|
| Fri 10 Apr 20 | YT2 → Shabbos CH | 6:05 | 5:38 | 6:04 → 6:05 ✓ | 5:54 `yt_ks` |
| Fri 15 Apr 22 | Erev Pesach → Seder | 6:00 | 5:33 | 5:59 → 6:00 ✓ | 5:59 `es_kabbolas_shabbos` |
| Fri 22 Apr 22 | Shvi'i → Acharon (Shabbos) | 5:50 | 5:24 | 5:50 ✓ | "Maariv 6:02" |
| Fri 7 Apr 23 | YT2 → Shabbos CH | 6:10 | 5:43 | 6:09 → 6:10 ✓ | 5:59 `yt_ks` |
| Fri 26 Apr 24 | CH → Shabbos CH | 5:45 | 5:19 | 5:45 ✓ | 5:36 (regular rule) |
| Fri 18 Apr 25 | CH → Shvi'i (Shabbos) | 5:55 | 5:29 | 5:55 ✓ | 5:56 |
| Fri 3 Apr 26 | YT2 → Shabbos CH | 7:15 | 6:48 | 7:14 → 7:15 ✓ | 7:03 `yt_ks` |

**round5(shkia + 26): 7/7.**

### 1.7 Shacharis around Pesach

| Year | Erev Pesach | Chol Hamoed public-hol / Sunday | Chol Hamoed ordinary weekday | Isru Chag |
|---|---|---|---|---|
| 5780 | 6:15 & 7:30 "then a siyum" | 8:00, 9:00 | Tue 6:15, 7:30, 9:00 | Fri 6:15, 7:30, 9:00 |
| 5782 | Fri public hol: **8:00 only** "followed by a Siyum" | Mon 8:00 & 9:00 | Tue–Thu 6:15 & 7:30 (no late) | Sun |
| 5783 | 6:15 & 7:30 "(each followed by a siyum)" | Sun/Mon 8:00, 9:00 | Tue 6:15, 7:30, 9:00 | Fri 6:15, 7:30, 9:00 |
| 5784 | 6:15 & 7:30 "& siyum" | Thu (Anzac) 8:00 & 9:00; Sun 8:00 & 9:15 | Fri 6:15, 7:30, 9:00 | Wed 6:15, 7:30 "also Wed 9:00" (Thu: no late) |
| 5785 | Thu (fast) 6:15, 7:30, 9:15 "each followed by a Siyum"; Fri 6:15, 7:30; **Shabbos E.P. 7:00am "(note early start)"** | Fri (Good Fri) 8:00, 9:15 | **Tue–Thu 7:30, 9:15** (no 6:15) | Mon public hol 8:00, 9:15 |
| 5786 | 6:15, 7:30, 9:15 "(each Shacharis will be followed by a siyum)" | Sun/Mon 8:00, 9:15 | **Tue 8:00, 9:15** (not a public hol) | Fri 6:15, 7:30, 9:15 |

YT Shacharis 10:00 every day, every year. Yizkor "approx 11:30am" on Acharon 5782–5786 (5/5).

### 1.8 Shabbos HaGadol

| Year | Date | Shacharis line | Mincha line | time | shkia | engine `shab_mincha` |
|---|---|---|---|---|---|---|
| 5782 | 9 Apr 22 | "Shacharis (Shabbos HaGadol derosha before leining)" 10:00 | "Mincha, Haggadah (Avadim Hayinu…) and Seder Nigunim" | 5:10 | 5:41 | 5:20 |
| 5783 | 1 Apr 23 | "Shacharis¹ (kiddush & farbrengen² after Musaf)"; ¹ derosha before leining; ² "In honour of Shabbos HaGadol and the Rebbe's birthday" | same | 6:20 (shiur 5:50) | 6:51 | 6:35 (shiur 6:05) |
| 5784 | 20 Apr 24 | "Shacharis² (followed by Musaf)"; ² derosha before leining | same | 4:55 | 5:26 | 5:10 |
| 5785 | 12 Apr 25 | Erev Pesach: 7:00am | "Mincha followed by Haggadah, Seder Korban Pesach and shiur…" | 5:00 | 5:36 | 5:20 |
| 5786 | 28 Mar 26 | as 5783 (footnotes 1 & 2) | "Mincha, Haggadah (Avadim Hayinu…) and Seder Nigunim" | 6:30 (shiur 6:00) | 6:56 | 6:40 (shiur 6:10) |

HaGadol Mincha is 10–15 min earlier than the normal Shabbos Mincha every year (−10, −15, −15, −10); the halacha shiur stays 30 min before it.

### 1.9 Notes and labels that recur

| Line | 5780 | 5782 | 5783 | 5784 | 5785 | 5786 |
|---|---|---|---|---|---|---|
| "Birthday of the Rebbe: 11 Nisan" in the week header | ✓ | ✓ | ✓ | ✓ | ✓ "Yud-alef Nisan: the Rebbe's birthday" | ✓ |
| Farbrengen for 11 Nisan | online TBA | "Event … Tues at 8:00pm" (night after) | "Farbrengen after Maariv" Sun 11 Nisan (night after) | "Thurs. night – details TBA" (night before) | "Wed. evening. Details TBA" (night after) | folded into Shabbos HaGadol kiddush |
| "(Remember to make an Eruv Tavshilin)" | ✓ E.P. Wed | ✓ erev Shvi'i Thu | ✓ E.P. Wed | n/a | n/a | ✓ E.P. Wed |
| Musaf day 1: change to "Morid haTal" | ✓ | ✓ | — | ✓ | ✓ | — |
| "Maariv followed by the first counting of the Omer" (2nd night) | ✓ | ✓ "(incl VaTodienu)" Motzaei Shabbos | ✓ | ✓ | ✓ "Maariv & Hallel" | ✓ |
| "Day N of Omer" in every day heading from 16 Nisan | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Sotah shiur starts after Maariv at the end of day 2 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| "All night learning after Seudas Yom Tov" (Shvi'i night) + "Alos haShachar" next morning | ✓ | ✓ "starting 9:30pm" | ✓ | ✓ | ✓ (+ "Earliest tallis 5:35am") | ✓ |
| 18 Nisan: bris of the Rebbe / birthday of R' Levi Yitzchok | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| Kinus Torah pt 1 / pt 2 after Mincha | — | ✓ | ✓ | ✓ | ✓ | ✓ (decision 4k: confirm yearly) |
| "A Kosheren un Freilichen Pesach!" | ✓ | — | ✓ | ✓ | — | ✓ |
| Weekly sheet before: "Remember to order and pick up your Shmura Matzos"; "For … the entire Pesach schedule, see the additional sheet" | | | | | ✓ | ✓ |
| Chometz buy-back time after Pesach | never printed in any year |

### 1.10 Titles and layout

- The Pesach sheet is a separate two-column, day-by-day sheet headed "Schedule for Pesach 57xx (20xx) and surrounding days". It runs from the Sunday of the week containing Erev Pesach (5785: from Thurs 12 Nisan, because the weekly sheet carried the Erev-Pesach-Shabbos week) to the Shabbos after Pesach.
- Every day (or run of like days) gets its own heading: name, weekday + Hebrew + civil date, "Day N of Omer", public-holiday flag — e.g. "2nd & 3rd days Chol Hamoed / Sun. 18 & Mon. 19 Nisan (5 & 6 Apr. – public hols), Days 3 & 4 of Omer", "4th day Chol Hamoed: Erev Yom Tov", "Isru Chag, Erev Shabbos".
- Week titles: 5780/5783/5786 "The week of Parshas Shemini & Pesach" then "The week of Pesach (contd.) & Parshas Shemini" (5783: "Times for the week ahead: Pesach & Parshas Shemini"); 5784 "Times for the week ahead: Pesach" / "…Pesach & Acharei"; 5782 "The week of Parshas Acharei & 1st day Pesach"; 5785 weekly "The week of Parshas Tzav, Erev Pesach", then "Isru Chag and beyond".
- A fresh "Times for the week ahead" zmanim box is printed at each Sunday inside the sheet. In 5786 the box after Shabbos Chol Hamoed is in standard time and is preceded by "Daylight Saving Time ends overnight. Turn clocks back 1hr" at the foot of the Shabbos block.

---

## 2. Engine vs sheet diffs (grouped by cause)

### A. Wrong output (would mislead)

**A1. Candle lighting "not before tzeis" on a Friday Yom Tov going into a Shabbos Yom Tov.** `assemble_day`, branch `if next_yt:` emits `yt_candles_2nd` = tzeis 8.5° without checking that tomorrow is Shabbos. Fri 22 Apr 2022 (Shvi'i → Acharon on Shabbos): engine "Candle lighting 6:02pm not before" + "Maariv 6:02pm"; sheet "Candle lighting (shel Shabbos v'shel Yom Tov) 5:06pm", "Mincha … 5:10pm", "Shkia 5:24pm", "Kabbolas Shabbos (Mizmor L'Dovid) & Maariv 5:50pm". Lighting after shkia on Friday is chillul Shabbos. The same branch fires for **Shavuos 5787 (Fri 11 June 2027 — the next Shavuos)**: engine prints "Candle lighting 5:33pm not before". Next Pesach hit: 5789.

**A2. Erev Pesach on Shabbos (5785).** Engine day block for Shabbos 12 Apr 2025: "Candle lighting 5:18pm" (shkia−18, on Shabbos), "Mincha 5:26pm", "Maariv (Yom Tov) 6:02pm" (weekday tzeis). Sheet: "Motzaei Shabbos, Maariv (Yom Tov) 6:13pm", "Candle lighting (Yom Tov) not before 6:13pm", Mincha 5:00pm. The week block alongside still prints Shabbos Shacharis 10:00 (sheet 7:00am), "Mincha followed by Seder Nigunim 5:20pm" and "Motzaei Shabbos, Maariv 6:13pm", so the day appears twice with contradictory times. Taanis Bechorim is correctly moved to Thursday, but bedikah (Thurs night), "Selling & burning chometz finish by 10:58am" (Friday) and the Shabbos eating/nullifying deadlines are absent.

**A3. "Fast end" for Taanis Bechorim.** Engine prints "Fast end 7:16pm" (etc.) every year; no sheet ever prints an end time — the fast ends at the siyum after Shacharis (6/6 years print the siyum instead).

**A4. Public-holiday note on a Yom Tov.** "Fri. 3 Apr is a public holiday: Shacharis follows the Sunday schedule" (2026; also Fri 7 Apr 2023, Fri 10 Apr 2020) is printed for a day that is 2nd day Pesach with Shacharis 10:00. Suppress the note when the public holiday is Yom Tov (or Shabbos).

**A5. Acharon shel Pesach Mincha.** Engine 5:21 / 5:13 / 5:25 / 5:05 / 5:16 / 5:30 (shkia−10); sheet 4:45 / 4:40 / 4:50 / 4:30 / 4:40 / 4:55, labelled "Mincha followed by Seudas Moshiach". 35 min out every year. Decision 4j not implemented.

**A6. Kabbolas Shabbos on a Yom-Tov / Chol-Hamoed Friday.** `yt_ks` = tzeis−10 is 11–12 min early (5:54 vs 6:05; 5:59 vs 6:10; 7:03 vs 7:15); the ordinary `es_kabbolas_shabbos` on Friday of Chol Hamoed is 9 min early (2024: 5:36 vs 5:45) and lacks "(Mizmor l'Dovid)". Table 1.6.

### B. Lines the sheets print every year that the engine never emits

| Line | Years | Rule |
|---|---|---|
| Bedikas Chometz "not before …", "followed by saying the first Kol Chamira" | 6/6 | tzeis(night of 14 Nisan; Thurs night if 14 Nisan is Shabbos), ceil |
| "(each Shacharis will be followed by a siyum)" on Taanis Bechorim | 6/6 | text |
| "Finish eating chometz by" | 6/6 | §1.1 |
| "Finish burning chometz and saying the second Kol Chamira by" | 6/6 | §1.1 |
| "Sha'a asiris (time from which to not over-eat before the Seder)" | 6/6 | §1.2 |
| "Mincha & Seder Korban Pesach" (label and earlier time) | 6/6 | §1.5 |
| "Maariv (incl Hallel 1st & 2nd nights)" label | 6/6 | text |
| "Chatzot (finish eating Afikomen) by" | 6/6 | chatzos, nearest |
| "(Remember to make an Eruv Tavshilin)" | 4/4 applicable | erev YT is Wed or Thurs |
| "Maariv followed by the first counting of the Omer" | 6/6 | 2nd-night Maariv label |
| Sotah shiur note | 6/6 | decision 4l, not implemented |
| "All night learning after Seudas Yom Tov"; "Alos haShachar (dawn)" on Shvi'i | 6/6 | alos floor; decision 4i |
| "Yizkor approx 11:30am" on Acharon | 5/5 | engine has Yizkor only for YK (12:15) and Shemini Atzeres (11:45) |
| "Shkia" line on Acharon (between Mincha and Maariv) | 6/6 | shkia |
| "Shabbos HaGadol derosha before leining"; "Mincha, Haggadah (Avadim Hayinu…) and Seder Nigunim" | 4/4 | §1.8 |
| "Birthday of the Rebbe: 11 Nisan" header note | 6/6 | `chabad.py` has the day, the week block does not print it |
| "Day N of Omer" on Chol-Hamoed and Shabbos headings | 6/6 | engine sets `omer_day` only on day blocks; CH days have no day block |
| Shabbos Chol Hamoed / Shabbos-YT "Chassidus 9:15am" inside the Pesach sheet | all | present in week block only |

### C. Minyan-time differences (engine ≠ sheet)

| Cause | Engine rule | Sheets | Instances |
|---|---|---|---|
| C1 Erev Pesach Mincha | candles+8 (`erev_yt_mincha`) | 5:15 / 5:10 / 5:20 / 4:55 / 6:35 vs engine 5:31 / 5:23 / 5:36 / 5:14 / 6:41 | 5 |
| C2 Erev Shvi'i Mincha (not Fri) | candles+8 | 5:20 / 5:15 / 5:28 / 5:03 / 5:30 vs 5:23 / 5:16 / 5:28 / 5:07 / 5:33 | 4 of 5 |
| C3 YT-day Mincha | that day's shkia−10, unrounded | §1.5; engine 5:25 & 5:24 (2025, sheet 5:20 both), 5:13 & 5:12 (2024, sheet 5:10 / 5:05), 5:06 (sheet 5:03), 5:27 (5:25), 5:21 & 5:20 (2022, sheet 5:15), 6:39 (6:40), 5:31 (5:30) | ~12 |
| C4 Friday YT Mincha | shkia−10, listed *before* candle lighting | candles+5, listed after candles/shkia: 6:38 vs 6:35; 5:33 vs 5:30; 5:28 vs 5:25; 5:14 vs 5:10 | 4 |
| C5 Erev-YT Maariv | tzeis ceil | round5: 6:08 vs 6:10; 5:44 vs 5:45; 6:04 vs 6:05; 5:51 vs 5:50; 5:59 vs 6:00; 7:16 vs 7:15; 6:11 vs 6:15 | 7 of 9 |
| C6 2nd-night Maariv | = "not before" time | 7:26 vs 7:25; 6:19 vs 6:20; 6:14 vs 6:15; 6:09 vs 6:10 (×2) | 5 of 11 |
| C7 Shabbos HaGadol Mincha (and shiur) | normal Shabbos rule | 10–15 min earlier (§1.8) | 4 (+2 shiur) |
| C8 Chol Hamoed weekday Shacharis | 6:15, 7:30, 9:15 | 5786 Tue: 8:00, 9:15; 5785 Tue–Thu: 7:30, 9:15; 5782: 6:15, 7:30 | 3 years |
| C9 Isru Chag Shacharis | 6:15, 7:30 | late minyan added: 5780, 5783, 5784 ("also Wed 9:00"), 5786 (9:15) | 4 |
| C10 Erev Pesach Shacharis | 6:15, 7:30 (or Sunday pair on a public hol) | 5786 & 5785 add 9:15; 5782 (Good Friday) single 8:00 (engine 8:00 & 9:15) | 3 |
| C11 Erev Pesach on Shabbos | — | Shacharis 7:00, Mincha 5:00 (§A2) | 2 |
| C12 Bedikah-night Maariv | weekly Maariv | 5782 & 5785 (Thursday): moved to that night's tzeis (6:00 / 6:04, 5 min before the weekly time) | 2 |
| C13 Chol-Hamoed Maariv when the week opens with Yom Tov | max tzeis Sun–Thurs | 5785: "Tzeis (Tues.–Thurs.) 5:58", Maariv 5:58 (engine 6:00); 5782 & 5784 did not clip | 1 |
| C14 Late-minyan time | 9:15 | 9:00 in 5780–5784 CH/Isru-Chag lines; 9:15 from 5785 — historical only, engine is current |
| C15 School-holiday late minyan | operator-marked | 5786: Mon/Tue before Pesach and Mon–Fri after Pesach have 9:15; 5785 Tue–Thu after Pesach 9:15 — needs the school-holiday flag set (other theme) |

### D. Lines the engine emits that the sheets do not have

- D1 "Fast end" (A3). D2 public-holiday note on YT (A4).
- D3 "Halacha shiur 6:00pm" on Shabbos Chol Hamoed 4 Apr 2026: the sheet declared Shabbos HaGadol (28 Mar) "the last Shabbos halacha shiur until after Sukkos 5787" although one more DST Shabbos remained. No shiur on Shabbos Chol Hamoed.
- D4 "Morning Shema (for both days)" inside each YT day block: the Pesach sheets carry Shema in the "Times for the week ahead" box and on Shabbos; only 5785 repeats it per day. Harmless.
- D5 "Mincha followed by Seder Nigunim" on Shabbos Chol Hamoed (sheet: "Mincha followed by Kinus Torah pt 2" in 5783/5784/5786; plain "Mincha" 5780). Times agree.
- D6 Duplicate/consecutive identical week titles: engine titles both Pesach weeks "The week of Parshas Shemini:" (or "Acharei") — `assemble_week` line ~755 builds `f"The week of Parshas {parsha}:"` with no "& Pesach". Sheets: §1.10.

### E. Zmanim (all within tolerance)

Weekly boxes (misheyakir, netz, Shema, shkia, tzeis) match the engine to the minute in 5783, 5784, 5786 and to ±1 in 5780/5782. Only exceptions: C13, and 5784 day-2 "Maariv 6:00" (engine 5:59).

### F. DST and public holidays

- 5786 is the only year with the clock change inside Pesach. The engine's per-day clock times are right on both sides (Shvi'i-eve candles 5:25 ✓, bedikah 7:17 ✓, afikomen 12:59am ✓). Sheet wording: "Daylight Saving Time ends overnight. Turn clocks back 1hr" at the foot of Shabbos Chol Hamoed; the engine instead puts a "clocks change on Sun. 5 Apr" note on *both* weeks. Sheets put it once, on the Shabbos before (5783, 5784, 5786), and 5785 adds "All times following are for Eastern Standard Time" at the top of the new week.
- Good Friday / Easter Monday / Anzac inside Chol Hamoed correctly switch to the Sunday pair (5782, 5783, 5784, 5785, 5786 ✓). When the public holiday is a YT day it must be ignored (A4). Easter Monday as Isru Chag (5785) ✓.

### Sheet typos noticed (do not mine as rules)

5783: right-hand column dates for Shvi'i–Shabbos Mevorchim print "15/16/17/18 Apr" (5780 template; should be 12–15 Apr), and "Mincha followed by seder nigunim" omits "Pirkei Avos 1". 5786: "8:000am". 5785: "Earliest tallis & tefillin 5:39pm". 5784: day-2 Maariv 6:00 (copied from day 1). 5783 Erev Pesach lists candle lighting 5:28 above Mincha 5:20.

---

## 3. Proposed rule changes (ranked)

1. **Fix `yt_candles_2nd` when tomorrow is Shabbos** — in `assemble_day`, `if next_yt:` must first test `next_shabbos`: emit "Candle lighting (Shabbos & Yom Tov)" = `candle_lighting(d)`, Mincha = candles+5, Shkia, "Kabbolas Shabbos (Mizmor l'Dovid) & Maariv" = round5(shkia+26). Supports: 5782 Shvi'i. Affects Shavuos 5787 (June 2027). **HIGH (halachic correctness).**
2. **Erev Pesach on Shabbos / Motzaei Shabbos into Yom Tov** — when the erev-YT day is Shabbos: no shkia−18 candle line; "Candle lighting (Yom Tov) not before" and "Motzaei Shabbos, Maariv (Yom Tov)" both = `tzeis_shabbos`; suppress the week block's own Motzaei-Shabbos Maariv; bedikah Thursday night, "Selling & burning chometz finish by" on Friday (5th hour of Friday), Shabbos "Finish eating" / "Finish nullifying (e.g. flushing) chometz and saying the second Kol Chamira". One year of evidence (5785) but the halacha is not in doubt. **HIGH for the candle/Maariv fix; LOW for 7:00am Shacharis and 5:00pm Mincha (single instance, rare shape).**
3. **Chometz deadlines** — new `sof_zman_biur_chametz(d) = netz_amiti + 5·shaah`, floor; eating = `sof_zman_tfila(d, "floor")`. Labels: "Finish eating chometz … by", "Finish burning chometz and saying the second Kol Chamira … by". 12/12 values over 6 years. Implements decision 4d. **HIGH.**
4. **Bedikas chometz** — "Bedikas Chometz & saying the first Kol Chamira … not before" = `tzeis(d, "ceil")` on the night before 14 Nisan (two nights before when 14 Nisan is Shabbos). 6/6. **HIGH.**
5. **Taanis Bechorim** — keep "Fast of firstborn commences" = alos floor (already right); drop `fast_end_*` for this fast; add "(each Shacharis will be followed by a siyum)". 6/6. **HIGH.**
6. **Afikomen** — "Chatzot (finish eating Afikomen) … by" = `chatzos(erev_pesach, "nearest")`; only the first night carries it. 6/6. **HIGH.**
7. **Acharon shel Pesach** — "Yizkor approx 11:30am"; "Mincha followed by Seudas Moshiach" = round5(shkia − 45); a "Shkia" line; "Maariv & motzaei Yom Tov" = `tzeis_shabbos`. 6/6 for Mincha, 5/5 Yizkor. Change `yt_mincha` / add `yt_yizkor` for the label "Acharon Shel Pesach". **HIGH** (see Q4 on how this squares with "20 minutes earlier than normal").
8. **Mizmor-l'Dovid Kabbolas Shabbos** — any Friday night that is Yom Tov or Chol Hamoed (or erev YT): label "Kabbolas Shabbos (Mizmor l'Dovid) & Maariv", time round5(shkia + 26). Replaces `yt_ks` (tzeis−10) and the regular `es_kabbolas_shabbos` on a Chol-Hamoed Friday. 7/7 across 5780–5786. **HIGH.**
9. **Sha'a asiris** — "Sha'a asiris (time from which to not over-eat before the Seder)" = netz + 9/12·(shkia − netz) using the minute-rounded sea-level `netz`/`shkia`, floored. 6/6. Erev Pesach only (decision 6a: not at Shavuos). **HIGH on the formula**; needs the shul to confirm start-vs-end of the hour (Q3).
10. **Seder-night and Omer labels** — erev-Pesach Mincha label "Mincha & Seder Korban Pesach"; Maariv label "Maariv (incl Hallel 1st & 2nd nights)"; 2nd-night Maariv label "Maariv followed by the first counting of the Omer"; after the Maariv that ends day 2: "After Maariv: start of shiurim in Maseches Sotah – one daf per night" (decision 4l). 6/6 each. **HIGH.**
11. **Eruv Tavshilin** — "(Remember to make an Eruv Tavshilin)" under the heading of any erev Yom Tov that falls on Wednesday or Thursday (YT runs into Shabbos). 4/4 applicable Pesach instances (5780, 5782 erev Shvi'i, 5783, 5786). Generic to all festivals. **HIGH.**
12. **Shvi'i shel Pesach** — on the eve: "All night learning after Seudas Yom Tov"; on the day, first line "Alos haShachar (dawn)" = alos floor. 6/6 (decision 4i). **HIGH.**
13. **YT Mincha on Pesach** — weekday YT day: the week's weekday Mincha (`weekday_mincha` value: earliest shkia of the week − 10), not the day's own shkia−10; Friday YT day: candles + 5 and listed after candle lighting. 10/11 and 4/4. **HIGH.**
14. **Erev Shvi'i Mincha** (not Friday) = the week's weekday Mincha; Maariv = round5(tzeis). 4/5 and 5/5, incl. 5786. **MEDIUM-HIGH.**
15. **Isru Chag gets the late Shacharis** (third minyan, now 9:15). 5780, 5783, 5784 (explicitly "also Wed"), 5786; no counter-example (5785 was a public holiday, 5782 a Sunday). Add Isru Chag to the calendar-driven late-minyan days in `assemble.py` (~line 94, where Chol HaMoed is). **HIGH.**
16. **Shabbos HaGadol** — Shacharis footnote "Shabbos HaGadol derosha before leining"; Mincha label "Mincha, Haggadah (Avadim Hayinu…) and Seder Nigunim" and time = normal Shabbos Mincha − 15 (5786: −10), shiur 30 min before. 4/4 labels; timing 2×(−15), 2×(−10). **HIGH label, MEDIUM time.**
17. **Erev Pesach Mincha time** — weekday Mincha − 15, round5 (5780, 5782, 5783, 5784) versus 5786 (−4 → 6:35). **MEDIUM** pending Q2; whatever is chosen, never the current candles+8 (wrong 5/5).
18. **Week titles on the Pesach sheet** — first week "The week of Parshas {deferred sedra} & Pesach"; second "The week of Pesach (contd.) & Parshas {sedra}"; never two identical titles. 5780, 5783, 5786 identical wording. **MEDIUM-HIGH.**
19. **Day-per-heading layout for Chol Hamoed** — give each Chol-Hamoed day (or run of like days) a day block with "Nth day Chol Hamoed", dates, "Day N of Omer", "(public hol)" flag; currently CH days live in ranged week lines with no Omer day. 6/6. **MEDIUM** (layout).
20. **Suppress** the public-holiday note on Yom Tov, and the halacha shiur on Shabbos Chol Hamoed. **HIGH / MEDIUM.**
21. **11 Nisan header note** "Birthday of the Rebbe: 11 Nisan" in that week's block (6/6); farbrengen left as "details TBA" (Q7). **HIGH for the label.**
22. **Chol Hamoed weekday Shacharis** — see Q1. If no answer, default to the most recent year (5786: 8:00 & 9:15 every Chol-Hamoed weekday) and keep it prominent/editable per decision 4h. **LOW.**
23. **"Morid haTal" note** on day-1 Shacharis: "(in Musaf, change to Morid haTal)". 4/6, missing in the two most recent Wed-Erev-Pesach templates (5783, 5786). **MEDIUM.**
24. **DST note placement** — one line at the foot of the last DST Shabbos ("Daylight Saving Time ends overnight. Turn clocks back 1hr") rather than a note on both weeks. **MEDIUM.**

Decisions not yet implemented in the engine: 4d, 4e, 4i, 4j, 4l (all above). 4h is partly there (Chol-Hamoed late minyan) but see Q1. 4k (Kinus Torah) correctly not auto-printed; note the gabbai has printed pt 1 / pt 2 every year 5782–5786, always on the Mincha of day 2 and of the last Chol-Hamoed/YT afternoon available, so an optional toggle would save retyping.

---

## 4. Questions for the shul

1. **Chol Hamoed weekday Shacharis** (non-public-holiday days): 5786 printed 8:00 & 9:15; 5785 printed 7:30 & 9:15; earlier years 6:15, 7:30 & 9:00. Which is the standing arrangement?
2. **Erev Pesach "Mincha & Seder Korban Pesach"**: until 5784 it was 15 minutes before the weekday Mincha; in 5786 it was 6:35pm, 4 minutes before. Which should the sheet use?
3. **Sha'a asiris**: every sheet prints the *start* of the 10th hour (e.g. 3:55pm in 5786), worked from sunrise–sunset. The review answer said "end of the 10th hour". Keep printing the start, as on the sheets?
4. **Acharon shel Pesach Mincha**: the sheets are always 45 minutes before shkia (4:55pm in 5786), which is 35 minutes before that week's weekday Mincha. Is "45 minutes before shkia" the right rule ("20 minutes earlier than normal" would print 5:10pm)?
5. **Bedikas-chometz night**: should Maariv be moved to that night's exact tzeis so the bedikah follows immediately (done in 5782 and 5785), or stay at the week's Maariv time (5783, 5786)?
6. **2nd-night Yom Tov Maariv**: at the exact "not before" candle time, or rounded to 5 minutes (5786: Maariv 7:25 with candles not before 7:26)?
7. **Yud-Alef Nisan farbrengen**: is there a fixed night (the night before, or the night after), or should the sheet just say "details TBA"?
8. **Erev Pesach Shacharis**: is the 9:15 minyan with siyum (5785, 5786) standing, and on a public-holiday Erev Pesach is it one minyan at 8:00 (5782) or the usual 8:00 & 9:15?
9. **Shabbos HaGadol Mincha**: 10 or 15 minutes earlier than a normal Shabbos (5786 was 10; 5783/5784 were 15)?
10. **"Morid haTal" reminder** on the first day: print every year?
11. **Chometz buy-back**: no sheet has ever given a time after Pesach from which sold chometz may be used. Do you want one, and how long after Yom Tov ends?
12. **Kinus Torah**: printed every year 5782–5786 — still confirm yearly, or print by default with the option to remove?
