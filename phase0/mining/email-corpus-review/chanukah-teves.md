# Findings: chanukah-teves (Chanukah + December–January period)

Sheets read (column-cropped from the PDFs, not the side-by-side text):
5781 wk12–14, wk18–20 · 5782 wk13–15 · 5783 wk07–09, wk13–15 (from `phase0/pdfs-archive`, not in my list but
covers Chanukah/Christmas 2022), wk16–18 · 5784 wk11–13, wk14–16, wk20–22 · 5785 wk15 · 5786 wk11–13, wk14–16,
wk17–19 · **5787 wk08–10, wk11–13, wk14–16 (new)**. Engine: `tools/dump.py` over the same weeks, default
profiles, no operator overrides.

Headline: the Chanukah engine (`engine/chanukah.py`) reproduces the two 5787 Chanukah weeks **with zero time
differences**. Almost everything wrong in this period is around it: the `summer_holidays` profile, the late
Shacharis / 6:15 handling, one public-holiday bug, 10 Teves on a Friday, and note wording/placement.

---------------------------------------------------------------------------------------------------

## 1. Evidence tables

### 1.1 Chanukah weeknights — "Mincha and Chanukah candles in shule", Maariv, "light at home from"

Engine rule: Mincha = round5(earliest plag of the nights covered − 10); Maariv 9:00pm; home = latest shkia of nights covered.

| Year | Nights (weekday) | Sheet Mincha | min plag | Engine | Sheet Maariv | Sheet "light at home from" | max shkia | Engine |
|---|---|---|---|---|---|---|---|---|
| 5781 | Thu 10 Dec 20 (1st) | Thurs 6.23pm | 6:33 | 6:25 (−2) | Thurs 9.00pm | 8.03pm | 7:59 | 7:59 (sheet +4, COVID yr) |
| 5781 | Sun–Thu 13–17 Dec 20 | Sun–Thurs 6.25pm | 6:35 | 6:25 ✓ | 9.00pm | 8.03pm | 8:03 | ✓ |
| 5782 | Sun–Thu 28 Nov–2 Dec 21 | Sun–Fri 6.15pm | 6:24 | 6:15 ✓ | 9.00pm | 7.52pm | 7:52 | ✓ |
| 5782 | Sun 5 Dec 21 (last) | Sun 6.20pm | 6:29 | 6:20 ✓ | Sun 9.00pm | 7.55pm | 7:55 | ✓ |
| 5783 | Sun–Thu 18–22 Dec 22 | Sun–Fri 6:30pm | 6:38 | 6:30 ✓ | 9:00pm | 8:06pm | 8:06 | ✓ |
| 5783 | Sun 25 Dec 22 (last) | Sun 6:30pm | 6:41 | 6:30 ✓ | Sun 9:00pm | 8:07pm | 8:07 | ✓ |
| 5784 | Thu 7 Dec 23 (1st) | Thurs 6:20pm | 6:30 | 6:20 ✓ | Thurs 9:00pm | 7:56pm | 7:56 | ✓ |
| 5784 | Sun–Thu 10–14 Dec 23 | Sun–Thurs 6:20pm | 6:32 | 6:20 ✓ | 9:00pm | 8:01pm | 8:01 | ✓ |
| 5786 | Sun–Thu 14–18 Dec 25 | Sun.–Thurs. 6:25pm | 6:35 | 6:25 ✓ | 9:00pm | 8:04pm | 8:04 | ✓ |
| 5786 | Sun 21 Dec 25 (last) | Sun. 6:25pm | 6:39 | **6:30** (known residual) | Sun. 9:00pm | (no time printed) | 8:06 | engine prints 8:06 |
| 5787 | Fri 4 Dec 26 (1st) | — (no weeknight) | | ✓ none | | "See below for details." | | ✓ |
| 5787 | Sun–Thu 6–10 Dec 26 | **Sun. TBA**; Mon.–Thurs. 6:20pm | 6:30 | Sun.–Thurs. 6:20 ✓ | Sun. TBA; Mon.–Thurs. 9:00pm | 7:58pm | 7:58 | ✓ |

Label: 5781–5784 plain "Mincha"; 5786, 5787 "Mincha and Chanukah candles in shule" (engine ✓).
"Sun. TBA" (5787, 3rd night, Sun 6 Dec 26) has no precedent — every earlier Chanukah Sunday printed the
normal time. Treat as a one-off (probably a public menorah event).

### 1.2 Erev Shabbos Chanukah

| Year | Friday | Plag | Sheet "only Mincha" | Engine (plag−10) | Sheet early: "completed by" / KS | Reg. candles | Engine | Sheet regular KS | Fri tzeis | Engine KS |
|---|---|---|---|---|---|---|---|---|---|---|
| 5781 | 11 Dec 20 | 6:33 | "for everyone" 6.20pm | 6:23 | approx 7.40 / 7.30 | 7:41 | 7:40/7:30 ✓ | 8.20pm | 8:29 | 8:19 |
| 5782 | 3 Dec 21 | 6:27/28 | "for everyone" 6.15pm | 6:18 | approx 7.40 / 7.30 | 7:35 | **7:35/7:25** | 8.20pm | 8:22 | 8:12 |
| 5783 | 23 Dec 22 | 6:40 | "for everyone" 6:30pm | 6:30 ✓ | approx 7:40 / 7:30 | 7:48 | ✓ | 8:30pm | 8:36 | 8:26 |
| 5784 | 8 Dec 23 | 6:31 | "for everyone" 6:15pm | 6:21 | approx 7:40 / 7:30 | 7:39 | **7:35/7:25** | 8:20pm | 8:26 | 8:16 |
| 5786 | 19 Dec 25 | 6:38 | "(This is the only Mincha)" 6:28pm | 6:28 ✓ | **approx** 7:40 / 7:30 | 7:46 | ✓ | 8:25pm | 8:34 | 8:24 (noise) |
| 5787 | 4 Dec 26 | 6:28 | "(This is the only Mincha)" 6:18pm | 6:18 ✓ | 7:35 / 7:25 | 7:36 | ✓ | 8:13pm | 8:23 | 8:13 ✓ |
| 5787 | 11 Dec 26 | 6:33 | "(This is the only Mincha)" 6:23pm | 6:23 ✓ | 7:40 / 7:30 | 7:41 | ✓ | 8:19pm | 8:29 | 8:19 ✓ |

Before 5786 the gabbai used round numbers (Mincha plag−12…−16; 7:40/7:30 fixed even when candle lighting
was 7:35/7:39; regular KS rounded up to :20/:30). 5786 and both 5787 Fridays are exact: Mincha = plag−10,
"completed by" = min(7:40, candles↓5), early KS = that −10, regular KS = tzeis−10. The engine implements the
5787 form; the older-year diffs are superseded practice, not errors.

Fridays that are the 8th DAY (no lighting that night) print an ordinary Erev Shabbos: 5781 (18 Dec 20),
5784 (15 Dec 23) — engine ✓. Motzaei Shabbos line: "Chanukah candle lighting – light at home after Havdalah"
(5781–5784) → "Chanukah candles on Motzaei Shabbos – light at home after Havdalah" (5786, 5787) — engine ✓.
Shabbos Chanukah / Shabbos Rosh Chodesh Teves davening: nothing special printed in any year (Shacharis 10:00,
or 10:10/10:15 when Mevorchim) — engine ✓.

### 1.3 Late (school-holiday) Shacharis and the 6:15

Mon–Fri non-public-holiday days only. "—" = no sheet for that week in the corpus.

| Year | Week (Sun) | Sheet Mon–Fri Shacharis | 6:15? | Late minyan | Engine default |
|---|---|---|---|---|---|
| 5783 | 18 Dec 22 | 6:15 & 7:30, "Also Mon–Fri 9:00am" | yes | 9:00 | 6:15, 7:30 |
| 5783 | 25 Dec 22 | Wed–Fri 7:30 & 9:00 | **no** | 9:00 | Tues–Fri 6:15, 7:30 |
| 5783 | 1 Jan 23 | Tues–Fri 6:15 & 7:30 | yes | none | ✓ |
| 5783 | 8, 15, 22 Jan 23 | Mon–Fri 7:30 (only) | **no** | none | 6:15, 7:30 |
| 5784 | 10 Dec 23 | 6:15 & 7:30 | yes | none | ✓ |
| 5784 | 17 Dec 23 | 6:15, 7:30, 9:00 | yes | 9:00 | 6:15, 7:30 |
| 5784 | 24 Dec 23 | Wed–Fri 7:30 & 9:00 | **no** | 9:00 | 6:15, 7:30 |
| 5784 | 31 Dec 23 | Tues–Fri 6:15, 7:30, 9:00 | yes | 9:00 | 6:15, 7:30 |
| 5784 | 28 Jan 24 | 6:15 & 7:30 | yes | none | ✓ |
| 5785 | 5 Jan 25 | 6:15, 7:30, 9:00 | yes | 9:00 | 6:15, 7:30 |
| 5785 | Feb–Mar 25 | 6:15 & 7:30; "also Mon, Wed, Thurs 9:00am" | yes | 9:00 (3 days, term time) | 6:15, 7:30 |
| 5786 | 30 Nov, 7 Dec 25 | 6:15 & 7:30 | yes | none | ✓ |
| 5786 | 14 Dec 25 | 6:15, 7:30, 9:15 | yes | 9:15 | 6:15, 7:30 |
| 5786 | 21 Dec 25 | Mon–Wed 6:15, 7:30, 9:15 | yes | 9:15 | 6:15, 7:30 |
| 5786 | 28 Dec 25 | Mon–Wed & Fri 7:30, 9:15 | **no** | 9:15 | 6:15, 7:30 |
| 5786 | 4 Jan 26 | 6:15, 7:30, 9:15 | yes | 9:15 | 6:15, 7:30 |
| 5786 | 11, 18 Jan 26 | Mon–Fri 7:30, **9:45** (Sun 8:00 & **9:45**) | **no** | 9:45 | 6:15, 7:30 (Sun 8:00 & 9:15) |
| 5786 | 25 Jan 26 | Sun & Mon(PH) 8:00 & 9:45; Tues & Wed 6:15, 7:30, 9:45; Thurs & Fri 6:15, 7:30 | yes | 9:45 to Wed 28 Jan | Tues–Fri 6:15, 7:30; Sun/Mon 8:00 & 9:15 |
| 5786 | Feb 26 | 6:15 & 7:30 | yes | none | ✓ |
| 5787 | 22, 29 Nov 26 | 6:15 & 7:30 | yes | none | ✓ |
| 5787 | 6 Dec 26 | Mon–Thurs 6:15 & 7:30; **Fri. 6:15, 7:30, 9:15** | yes | 9:15 from Fri 11 Dec | 6:15, 7:30 |
| 5787 | 13 Dec 26 | Mon–Fri 6:15, 7:30, 9:15 | yes | 9:15 | 6:15, 7:30 |
| 5787 | 20 Dec 26 | Mon–Thurs 7:30 & 9:15 | **no** | 9:15 | Mon–Thurs 6:15, 7:30 |
| 5787 | 27 Dec 26 | Mon–Thurs 7:30 & 9:15 | **no** | 9:15 | Tues–Thurs 6:15, 7:30 (Mon as PH) |

Patterns:
* Late minyan first day: Mon 19 Dec 22, Mon 18 Dec 23, Mon 15 Dec 25, Fri 11 Dec 26 (then Mon 14 Dec). In all
  four years it is running from **the first Monday on/after 13 Dec** (5787 adds the preceding Friday).
  Last day: 30 Dec 22 (none in Jan 23); ≥5 Jan 24; running 6–10 Jan 25; Wed 28 Jan 26.
* Late minyan time: 9:00 (5783–5785) → 9:15 (5786, 5787 December) → 9:45 (11–28 Jan 26, and Sundays/public
  holiday too in those weeks).
* **6:15 is dropped in the week between Christmas and New Year in 4 of 4 years** (28–30 Dec 22; 27–29 Dec 23;
  29–31 Dec 25 + Fri 2 Jan 26; 28–31 Dec 26), and in 5787 also 21–24 Dec. It is back in the first week of
  January in every year (3–6 Jan 23, 2–5 Jan 24, 6–10 Jan 25, 5–9 Jan 26), then dropped again mid-January
  in 5783 (9–27 Jan) and 5786 (12–23 Jan) but not 5781/5785.

### 1.4 "Summer holiday extras": 2:00pm Mincha and 9:00pm Maariv (`summer_holidays`, 14 Dec – 27 Jan)

| Year | Weeks inside 14 Dec–27 Jan with a sheet | 2:00pm Mincha printed | 9:00pm Maariv printed (non-Chanukah night) |
|---|---|---|---|
| 5781 | 13 Dec 20; 10, 17, 24 Jan 21 | 0 / 4 | 0 / 4 |
| 5782 | 12 Dec 21 | 0 / 1 | 0 / 1 |
| 5783 | 18, 25 Dec 22; 1, 8, 15, 22 Jan 23 | 0 / 6 | 0 / 6 |
| 5784 | 10, 17, 24, 31 Dec 23 | 0 / 4 | 0 / 4 |
| 5785 | 5 Jan 25 | **1 / 1** ("Sun–Thurs 2:00pm & 8:00pm") | 0 / 1 |
| 5786 | 14, 21, 28 Dec 25; 4, 11, 18 Jan 26 | 0 / 6 | 0 / 6 |
| 5787 | 13, 20, 27 Dec 26 | 0 / 3 | 0 / 3 |

Where the 2:00pm Mincha IS printed (whole corpus, 5784–5787): 5 Jan 25; 9 Feb–22 Mar 25 (5 of 6 weeks);
8–28 June 25; **30 Nov–11 Dec 25** (the two weeks *before* the window; it stops the week Chanukah/school
holidays begin); 14–27 June 26. Never in 5784, never in 5787 so far (18 Oct 26 – 2 Jan 27). It is a
term-time/daytime minyan that comes and goes, not a summer-holiday extra.
A 9:00pm Maariv is printed **only on Chanukah nights**, in every year. There is no other 9:00pm Maariv anywhere.

### 1.5 Public holidays (25/26 Dec, 1 Jan, 26 Jan)

| Year | Holiday days in the week | Sheet Shacharis on those days | Sheet note | Engine |
|---|---|---|---|---|
| 5781 | Tue 26 Jan 21 | Sun & Tues 8.00 & 9.00 | "Public holiday on Tues." | ✓ days |
| 5783 | Sun 25, Mon 26, **Tue 27 Dec 22** | Sun–Tues 8:00 & 9:00 | "Public holidays: Sun, Mon & Tues." | **Mon only — Tue 27 Dec missing** |
| 5783 | Sun 1, Mon 2 Jan 23 | Sun & Mon 8:00 & 9:00 | "Public holidays: Sun & Mon." | ✓ |
| 5783 | Thu 26 Jan 23 | Sun & Thurs 8:00 & 9:00 | "Public holiday: Thurs 26/1." | ✓ |
| 5784 | Mon 25, Tue 26 Dec 23 | Sun–Tues 8:00 & 9:15 | "Public holidays on Mon & Tues." | ✓ |
| 5784 | Mon 1 Jan 24 | Sun & Mon 8:00 & 9:15 | "Public holiday on Mon." | ✓ |
| 5786 | Thu 25, Fri 26 Dec 25 | Thurs. & Fri. 8:00 & 9:15 | (none) | ✓ |
| 5786 | Thu 1 Jan 26 | Thurs. 8:00 & 9:15 | (none) | ✓ |
| 5786 | Mon 26 Jan 26 | Sun. & Mon. 8:00 & 9:45 | "Mon. public holiday" | ✓ days (9:15 vs 9:45) |
| 5787 | Fri 25 Dec 26 | Fri. 8:00 & 9:15 | "Public holiday on Friday" | ✓ |
| 5787 | **Mon 28 Dec 26** (Boxing Day additional day), Fri 1 Jan 27 | **Mon.–Thurs. 7:30 & 9:15**; Fri. 8:00 & 9:15 | "Public holiday on Friday" (only) | Sun. & Mon., Fri. 8:00 & 9:15 — **Mon differs** |

### 1.6 Fast of 10 Teves

| Year | Date | Sheet line | Engine start/end | Sheet fast-day Mincha | Regular Mincha that week | Engine | Maariv |
|---|---|---|---|---|---|---|---|
| 5782 | Tue 14 Dec 21 | "Fast of 10 Teves is on Tues. Fast starts at 4.01am, ends at 8.31pm." | 4:01 / 8:31 ✓ | Tues 7.35pm | 7.50 (−15) | 7:35 ✓ | Sun–Thurs 8.32 |
| 5783 | Tue 3 Jan 23 | "…Fast starts at 4:12am, ends at 8:39pm." | 4:12 / 8:39 ✓ | Tues 7:45pm | 7:59 (−14) | 7:45 ✓ | Sun–Thurs 8:39 |
| 5784 | **Fri** 22 Dec 23 | "Fast of 10 Teves is on Friday. Starts at 4:04am, ends at 8:35pm." | 4:04 / 8:35 ✓ | ES Mincha **7:40pm** | (ES normal 7:56) | **7:56** | — |
| 5785 | **Fri** 10 Jan 25 | "Fast of 10 Tevet is on Friday. Starts at 4:20am, ends at 8:39pm" | 4:20 / 8:39 ✓ | ES Mincha **7:45pm** | (ES normal 8:00) | **8:00** | — |
| 5786 | Tue 30 Dec 25 | "Fast of 10 Tevet is on Tues. Starts at 4:09am, ends at 8:38pm." | ✓ | Tues. 7:45pm | 7:58 (−13) | 7:45 ✓ | Sun.–Thurs. 8:39 |
| 5787 | Sun 20 Dec 26 | "Fast of 10 Teves is on Sunday. Starts at 4:03am; finishes at 8:35pm." | 4:03 / 8:35 ✓ | Sun. 7:40pm | 7:55 (−15) | 7:40 ✓ | **Sun. 8:35pm; Mon.–Thurs. 8:36pm** |

10 Teves on Friday, both years identical in structure:
* early-minyan section removed entirely and replaced by: "No early minyanim for Erev Shabbos. (Due to the Fast
  not finishing until Tzeis Hachochavim, and other considerations, there is little benefit to bring in Shabbos
  early this week.)" + "Note that Mincha for Erev Shabbos today is earlier than usual and includes Kerias
  Hatorah, but see also below."
* key-times row relabelled "Tzeis hachochavim and end of Fast .. 8:35pm / 8:39pm";
* regular section re-ordered: **Mincha first** — 7:40pm (candles 7:48, shkia 8:06) / 7:45pm (candles 7:52,
  shkia 8:10) — with the sub-line "(including Kerias Hatorah, but no Tachanun or Avinu Malkenu)", then Candle
  lighting, then Kabbolas Shabbos 8:25 / 8:30.

### 1.7 Notes: V'sein tal u'matar, Nittel, 19 Kislev, Rosh Chodesh

| Year | Tal u'matar — first Maariv | Sheet | Placement |
|---|---|---|---|
| 5781 | Motzaei Shabbos 5 Dec 20 | "Motzaei Shabbos, Maariv (“…v’sein tal umatar…) .. 8.38pm" | on the Motzaei Shabbos Maariv line |
| 5782 | Motzaei Shabbos 4 Dec 21 | "Motzaei Shabbos, Maariv (start saying “V’sein tal u’matar…”) 8.37pm" | on the Motzaei Shabbos Maariv line |
| 5784 | Tue 5 Dec 23 | "Starting in Maariv on Tues night (5 Dec): say “v’ten tal umatar…”" | zmanim block |
| 5786 | Thu 4 Dec 25 | "Starting on Thurs. 4/12 in Maariv, change to “v’sein tal u’matar…”" | directly under the weekday Maariv line |
| 5787 | Motzaei Shabbos 5 Dec 26 | "Motzaei Shabbos, Maariv Change to “v’sein tal u’matar” ... 8:38pm" | on the Motzaei Shabbos Maariv line |

Engine dates all ✓. Engine always emits a top note ("Start saying V'sein Tal U'Matar in Shemoneh Esrei from
Maariv on Motzaei Shabbos (5 Dec).").

| Year | 24 Dec night | Sheet Nittel line | Engine |
|---|---|---|---|
| 5783 | Motzaei Shabbos 24 Dec 22 | none | "Nittel (**Shabbos night**): …until chatzos (12:54am)" |
| 5784 | Sun 24 Dec 23 | "“Nittel nacht” from shkia on Sun (8:07pm) to chatzot (Mon at 12:55am)" | "Nittel (Sun. night): the custom is not to study Torah from shkia until chatzos (12:54am)." |
| 5786 | Wed 24 Dec 25 | "Wed. 24 Dec.: Nittel from 8:07pm to Thurs 12:55am." | "Nittel (Wed. night): … until chatzos (12:55am)." |
| 5787 | Thu 24 Dec 26 | **none** | "Nittel (Thurs. night): … (12:54am)." |

19 Kislev: printed once — 5784 "19 Kislev: Chag HaGeulah. Rosh HaShanah for Chabad. Events TBA" (Shabbos
2 Dec 23). Not printed 5781 (Shabbos), 5786 (Tue 9 Dec 25), 5787 (Sun 29 Nov 26). Engine prints no line ✓ (most
recent two years).

Rosh Chodesh note wording in this period (engine: "Rosh Chodesh: from X night to Y afternoon."):
5781 "Rosh Chodesh: from Tues night to Wed evening" · 5782 "Rosh Chodesh: Fri night to Sun evening." /
"Rosh Chodesh: Sunday through to evening." · 5783 "Rosh Chodesh: Fri night to Sun evening." / "Rosh Chodesh
continues to Sunday evening." · 5784 "Rosh Chodesh Tevet: Tues night to Wed evening." · 5786 "Rosh Chodesh
1 Tevet is on Sun." / "Rosh Chodesh Shevat: from Sun. evening to Mon. evening." · 5787 "Rosh Chodesh Kislev:
from Mon. evening to Wed. evening" / "Rosh Chodesh: from Wed. evening to Fri. evening". Every one of these
ends on "evening"; none says "afternoon".

---------------------------------------------------------------------------------------------------

## 2. Engine vs sheet diffs, grouped by cause

Counts are lines/weeks across the sheets above. ±1 min zman noise ignored.

**A. `summer_holidays` profile prints minyanim the shul does not hold (≈45 spurious lines; 2 omissions).**
Engine emits "Mincha Sun.–Thurs. 2:00pm" and "Maariv Sun.–Thurs. 9:00pm" in every week from 14 Dec to 27 Jan.
Sheets: 2:00pm in 1 of 25 in-window weeks (5 Jan 25); 9:00pm (non-Chanukah) in 0 of 25. In 5787: 6 spurious
lines (weeks of 13, 20, 27 Dec 26). In 5786: 11. Conversely the engine omits the 2:00pm Mincha the sheet does
print on 30 Nov and 7 Dec 25. Side effect: in a week Chanukah ends on Sunday the leftover prints as
"Maariv Mon.–Thurs. 9:00pm" beside the real "Mon.–Thurs. 8:37pm" (weeks of 25 Dec 22, 21 Dec 25).

**B. Late Shacharis absent without operator input (17 weeks).** Every school-holiday week in 1.3: the sheet
has the third minyan, the engine default has none (by design — operator marks days). In 5787: Fri 11 Dec, and
the weeks of 13, 20, 27 Dec.

**C. 6:15 printed where the sheet drops it (10 weeks).** 5783: 25 Dec, 8/15/22 Jan. 5784: 24 Dec. 5786: 28 Dec,
11/18 Jan. 5787: **20 Dec, 27 Dec**. The engine has no way to drop `shacharis_wk_1` except a per-line removal.

**D. Late-minyan time (3 weeks + older years).** 11–28 Jan 26 the late minyan is 9:45, and the Sunday /
public-holiday second minyan is also 9:45 (engine 9:15). 5783–5785 weekday late minyan was 9:00 (superseded).

**E. Public-holiday calendar.**
 1. `luach.nsw_public_holidays`: when 25 Dec is a Saturday or Sunday the two "observed" days collide on one
    Monday and the **Tuesday additional day is lost**. 2022: engine has Mon 26 only; sheet "Public holidays:
    Sun, Mon & Tues." with Sun–Tues 8:00 & 9:00. Same bug for 27–28 Dec 2021 and — next year — **Tue 28 Dec
    2027**, then 2032/2033.
 2. Mon 28 Dec 2026 (Boxing Day additional day): engine gives the Sunday schedule (8:00 & 9:15); the 5787 sheet
    prints Mon.–Thurs. 7:30 & 9:15 and notes only "Public holiday on Friday". See question Q3.
 3. Note wording: engine "Fri. 25 Dec is a public holiday: Shacharis follows the Sunday schedule." (one per
    day). Sheets: "Public holiday on Friday" (5787 ×2), "Mon. public holiday" (5786), "Public holidays on Mon &
    Tues." (5784), nothing at all for 25/26 Dec 25 and 1 Jan 26.

**F. 10 Teves on Friday (2 sheets, ~7 lines each).** Engine adds the two notes but: still prints the whole early
minyan section (Mincha / candle window / Kabbolas Shabbos / Kiddush / Shema / kezayis) under a note saying
there is none; leaves ES Mincha at the normal time after candle lighting (7:56 vs sheet 7:40; 8:00 vs 7:45);
does not put Mincha before Candle lighting; does not relabel tzeis "and end of Fast"; folds the
"(including Kerias Hatorah, but no Tachanun or Avinu Malkenu)" sub-line into the note.

**G. Wording / placement.**
 1. Tal u'matar starting on Motzaei Shabbos: sheet decorates the Motzaei Shabbos Maariv line (3 of 3 such
    years incl. 5787); engine prints a separate top note.
 2. Nittel: engine prints it every year; the sheet printed it in 2 of 4 years and not in 5787. Engine says
    "Shabbos night" when 24 Dec is a Saturday (means Motzaei Shabbos) and will say "Fri. night" in 2027. Engine
    omits the start time the sheets give.
 3. Last-night notice: 5786 "Sun. night is the last night of lighting Chanukah candles." (no time); engine
    "Sun. evening is the last Chanukah lighting. Light at home from 8:06pm." (5782/5783 wording). Either is fine.
 4. Erev Shabbos Chanukah, regular minyan: sheet folds the time into the sentence — "…but before regular
    Shabbos candle lighting which is at 7:36pm." — and prints no separate "Candle lighting" row; the section
    is headed "Erev Shabbos regular minyan[: candle lighting and davening]". Engine prints the sentence without
    the time plus the ordinary Candle lighting row (documented as deliberate, for the banner/screens).
 5. Rosh Chodesh span: "…to Fri. afternoon" (engine) vs "…to Fri. evening" (all sheets here); 5786/5787 also
    use "evening" for the start ("from Wed. evening").
 6. Early minyan Kabbolas Shabbos label: sheet "Kabbolas Shabbos (L’chu Ne’ranena)", engine "Kabbolas Shabbos
    (followed by Maariv)" — every week, all years (belongs to the regular-minyan theme; noted here because on
    Erev Shabbos Chanukah it is one of only two lines in the section).
 7. Fast week with the fast on Sunday (5787): sheet splits Maariv "Sun. 8:35pm; Mon.–Thurs. 8:36pm" so Sunday
    Maariv equals the printed end of the fast. Engine prints one line 8:36. One year only, 1 minute.

**H. Chanukah times.** 5787: none. 5786: last night Sun 21 Dec, Mincha 6:25 vs engine 6:30 (already a listed
residual); regular KS 8:25 vs 8:24. 5781–5784: the superseded round-number practice in table 1.2 (5 lines).
5787 "Sun. TBA" for Mincha/Maariv on Sun 6 Dec: one-off, operator edit.

**I. Outside this theme, seen in passing.** Shabbos Mevorchim Shacharis: sheet 10:15 on 7 Nov 26 and 13 Dec 25
but 10:10 on 5 Dec 26, 2 Jan 27, 17 Jan 26; engine always 10:10. Shabbos 13 Dec 25: Mincha 7:40 / shiur 7:10
vs engine 7:45 / 7:15. Parsha spellings "Toldot", "Shemot", "Va’era" vs engine "Toldos", "Shemos", "Va'eira".
"Shacharis, then Musaf" (5787 wk14–15) vs "(followed by Musaf)".

Total: roughly **95 differing lines** across the 14 sheets — ≈45 from cause A, ≈27 week-lines from B+C, ≈14 from
F, the rest wording. Chanukah proper accounts for 2 (5786) and 0 (5787).

---------------------------------------------------------------------------------------------------

## 3. Proposed rule changes, ranked

**P1. Remove `holiday_late_maariv` outright; take `holiday_early_mincha` out of the default date window.**
(`engine/rules.py`: `_SUMMER_HOLIDAY_RULES`, `DEFAULT_PROFILES` "summer_holidays".)
* 9:00pm Maariv: delete the rule. It exists only as `sd_chanukah_maariv`. Support: 0 of 25 in-window weeks in
  7 years; contradicting: none. **HIGH.**
* 2:00pm Mincha: make it an operator on/off switch (a profile with `Condition("never")` by default, or an
  override key like `school_holidays`), not a 14 Dec–27 Jan range. When on, print it as the sheet does, on the
  ordinary Mincha line: "Mincha .. Sun.–Thurs. 2:00pm & 7:40pm". Support for "not a summer rule": 24 of 25
  in-window weeks lack it, incl. all of 5786 and 5787; it appears Feb–Mar, June and late Nov instead.
  Contradicting: 5 Jan 25 (inside the window, but part of a Jan–Mar 2025 run). **HIGH** that the window is
  wrong; when it is on is a shul question (Q1).

**P2. Fix the Christmas/Boxing Day additional-day collision.** (`luach.nsw_public_holidays`.)
Rule (NSW Public Holidays Act): 25 Dec Sat → additional day Mon 27; 25 Dec Sun → additional day **Tue 27**;
26 Dec Sat → additional day Mon 28; 26 Dec Sun → additional day **Tue 28**. I.e. Christmas Sat ⇒ Mon 27 + Tue 28;
Christmas Sun ⇒ Mon 26 (Boxing Day itself) + Tue 27; Christmas Fri ⇒ Mon 28. Support: 5783 sheet "Public
holidays: Sun, Mon & Tues." (25–27 Dec 22), Sun–Tues on the Sunday schedule. Affects 2027 next. **HIGH.**

**P3. Drop the 6:15 for the Christmas–New Year week by default; give the operator a per-week switch.**
(`assemble.generate`, beside `school_holiday_days`; e.g. override key `no_early_shacharis` scoped to the week.)
Default ON for the Sun–Shabbos week that contains 27–31 Dec (non-public-holiday weekdays print 7:30 & late
only). Support: 5783 (28–30 Dec 22), 5784 (27–29 Dec 23), 5786 (29 Dec 25–2 Jan 26), 5787 (28–31 Dec 26) — 4 of
4. Contradicting: none for that week. The week *before* (containing 21–24 Dec) is dropped in 5787 but kept in
5786 (22–24 Dec 25) and 5784 (18–22 Dec 23): leave to the switch. Mid-January drops (5783, 5786) likewise.
**HIGH** for the default week; the rest is Q2.

**P4. Pre-fill the school-holiday days for the summer break (operator can still edit).**
(`assemble._late_shacharis_days` / the `school_holidays` setting's default.) Default late-Shacharis days:
Mon–Fri from the **first Monday on/after 13 December** until the operator turns it off (suggest pre-fill
through the last weekday before 28 Jan). Support for the start: 19 Dec 22, 18 Dec 23, 15 Dec 25, 14 Dec 26
(4 of 4; 5787 also adds Fri 11 Dec). End date varies (30 Dec 22; ≥5 Jan 24; 28 Jan 26) → **MEDIUM** start,
**LOW** end. Shul decision 11c stands (it is a school-holiday condition, not Chanukah): this only supplies a
starting guess. Note the dates track the Jewish day schools, which finish about a week before NSW state
schools (2026: 11 Dec vs 17 Dec), so the NSW term calendar is not the right feed.

**P5. Let the operator set the late-minyan time for a week.** (`rules.LATE_SHACHARIS`, `shacharis_sun_2`.)
9:15 default stands (5786 Dec, 5787). 11–28 Jan 26 used 9:45 for the weekday late minyan *and* for the Sunday /
public-holiday second minyan. One year → **LOW** as a rule; needed as an edit path that moves both lines
together (Q4).

**P6. 10 Teves on Erev Shabbos: restructure the block, not just add notes.**
(`special_days._minor_fast_mincha`, the `d.weekday() == 4` branch.)
 * delete every `early_es_*` entry for that Friday (the note already says there is no early minyan);
 * `es_mincha` time = round5(candle lighting − 8) (7:48→7:40, 7:52→7:45; equivalently round5(shkia − 25)),
   moved **above** `z_candles_fri`, with sub-line "(including Kerias Hatorah, but no Tachanun or Avinu Malkenu)";
 * second note text as printed: "Note that Mincha for Erev Shabbos today is earlier than usual and includes
   Kerias Hatorah, but see also below.";
 * `z_tzeis_fri` label → "Tzeis hachochavim and end of Fast";
 * Kabbolas Shabbos unchanged (8:25 ✓; 8:30 vs 8:29 noise).
 Support: 5784 and 5785, identical. Contradicting: none. Shul decision 1e ("confirmed") covers the notes; this
 implements the rest of the same two sheets. **MEDIUM-HIGH** (2 consistent years, the only two in the corpus;
 next occurrences 22 Dec 2034, 18 Dec 2037).

**P7. Tal u'matar on Motzaei Shabbos goes on the Maariv line.** (`special_days._december_notes`.)
When the first weekday Maariv is Motzaei Shabbos: no top note; relabel `motzaei_maariv` to
"Motzaei Shabbos, Maariv Change to “v’sein tal u’matar”" (5787 wording). Otherwise keep a note, worded as 5786:
"Starting on Thurs. 4/12 in Maariv, change to “v’sein tal u’matar…”", placed under the weekday Maariv line.
Support: 5781, 5782, 5787 (line decoration); 5784, 5786 (note). **HIGH.**

**P8. Public-holiday note: one short line.** (`assemble._notes`.) "Public holiday on Fri." / "Public holidays
on Mon. & Tues." — one line for the week, no "Shacharis follows the Sunday schedule" (the Shacharis line shows
it). Support: 5781, 5783, 5784, 5786 (Jan), 5787. Contradicting: 5786 printed nothing for 25/26 Dec and 1 Jan.
**MEDIUM.**

**P9. Nittel wording, and don't call Saturday night "Shabbos night".** (`special_days._december_notes`.)
Text as 5786: "Wed. 24 Dec.: Nittel from 8:07pm to Thurs. 12:55am." (shkia of 24 Dec → chatzos). When 24 Dec is
Saturday say "Motzaei Shabbos 24 Dec.". Whether to print at all, and on a Friday night, is Q5. **MEDIUM** on
wording (2 years).

**P10. Rosh Chodesh span ends "evening".** (`assemble` RC note.) "Rosh Chodesh: from Wed. evening to Fri.
evening"; with the month name when the sheet has room ("Rosh Chodesh Kislev: …"). 9 of 9 instances in this
period end "evening"; 5786–5787 also start "evening". Catalog 12i records "afternoon" from a shul-supplied
5786 Elul sheet, so this is a wording question for whoever owns the RC theme. **MEDIUM.**

**P11. Erev Shabbos Chanukah regular line carries the time.** (`chanukah._erev_shabbos`, `sd_chanukah_es_regular`.)
"…but before regular Shabbos candle lighting which is at 7:36pm." Support: 5783, 5784, 5786, 5787 ("which is
at"), 5781, 5782 ("at"). Keeping the separate Candle lighting row for the screens is harmless; the sentence
should still state the time. **HIGH** for the wording.

**P12 (no change).** Chanukah weeknight Mincha, 9:00pm Maariv, home-lighting time, "only Mincha", early
"completed by"/Kabbolas Shabbos, Motzaei Shabbos line, first-night-on-Friday notice, 8th-day Friday,
fast-day Mincha (regular −15), fast start/end: all match 5787 exactly and 5786 within the one listed residual.

---------------------------------------------------------------------------------------------------

## 4. Questions for the shul

Q1. The 2:00pm weekday Mincha: what turns it on and off? (Printed Jan–Mar 2025, June 2025, 30 Nov–11 Dec 2025,
    June 2026; not printed at all so far in 5787.) Is it running now?
Q2. The 6:15am Shacharis is left off between Christmas and New Year every year. In 5787 it is also off
    21–24 Dec; in Jan 2023 and Jan 2026 it was off for two–three more weeks. Is there a rule (e.g. "off
    whenever …"), or do you decide each week?
Q3. Mon 28 Dec 2026 is a NSW public holiday (Boxing Day falls on Shabbos). The sheet has Monday at 7:30 & 9:15
    like an ordinary holiday weekday, not 8:00 & 9:15. Intended, or should a substitute-day holiday get the
    Sunday times (as Tue 27 Dec 2022 and Mon 2 Jan 2023 did)?
Q4. In Jan 2026 the late Shacharis (weekdays, Sundays and Australia Day) was 9:45 instead of 9:15. Will that
    recur each January, or was it one year?
Q5. Nittel: printed in 5784 and 5786, not in 5787 (Thurs. night 24 Dec 2026) or 5783 (Motzaei Shabbos). Print
    it every year? And when 24 Dec is a Friday night (2027)?
Q6. When does the summer late Shacharis stop — the day before the Jewish schools go back? (It ran to Wed 28 Jan
    in 2026, but stopped at the end of December in 2022.)
Q7. Fast on a Sunday (5787): Maariv was printed "Sun. 8:35pm; Mon.–Thurs. 8:36pm". Should fast-day Maariv
    always be printed at the end-of-fast time, or is one Maariv line for the week fine?
