# Findings: Elul → Rosh Hashana → Yom Kippur (theme `elul-rh-yk`)

Sheets read: 5783/5784/5785/5786/5787 Tishrei Times; lead-in sheets "5782 wk 50–53" (Av/early Elul 2022),
"5784 wk 48–51" (RC Elul 2024), "5784 wk 52–55" (Sept 2024 → RH 5785), "5785 wk 51 to 8601 incl RH"
(Sept 2025 → RH 5786), "5786 wk 45–48" (RC Elul 2026), "5786 wk 49–51" (Aug/Sept 2026 → RH 5787).
Note the sheet names are by the OLD year: e.g. "5786 wk 49–51" leads into RH 5787 (Sept 2026).

Calendar shapes covered:

| Tishrei | civil | RH day 1 | Erev RH | Tzom Gedaliah | Erev YK | YK | DST at YK? |
|---|---|---|---|---|---|---|---|
| 5783 | 2022 | Mon 26 Sep | Sun | Wed 28 Sep | Tue 4 Oct | Wed 5 Oct | yes (from 2 Oct) |
| 5784 | 2023 | Shabbos 16 Sep | Fri | Mon 18 Sep | Sun 24 Sep | Mon 25 Sep | no |
| 5785 | 2024 | Thu 3 Oct | Wed | Sun 6 Oct (nidche) | Fri 11 Oct | Shabbos 12 Oct | yes (from 6 Oct) |
| 5786 | 2025 | Tue 23 Sep | Mon | Thu 25 Sep | Wed 1 Oct | Thu 2 Oct | no |
| 5787 | 2026 | Shabbos 12 Sep | Fri | Mon 14 Sep | Sun 20 Sep | Mon 21 Sep | no |

General result: the pure zmanim (alos, shkia, candle lighting, tzeis/2nd-night candles, end of YT/fast, weekly
"General times" strips) match the sheets to ±1 min in every year checked. The 5787 sheet is reproduced almost
line for line (6 small diffs, §2.9). The real problems are (a) the Selichos start date when RH is Mon/Tue,
(b) YK on Shabbos / Erev YK on Friday, (c) RH day 2 afternoon and RH-on-Friday, (d) weekday Erev RH block content,
(e) week headings.

---

## 1. Evidence tables

Engine zmanim per day are from `ZmanimEngine` (shkia nearest, tzeis ceil, tzeis_shabbos nearest, candles = shkia−18).

### 1.1 Rosh Chodesh Elul notes (L'David, shofar, Tehillim)

| Year | RC Elul | Sheet wording | Engine |
|---|---|---|---|
| 2022 | Shab 27 Aug + Sun 28 Aug | Re'eh week (Shabbos = 30 Av): `Rosh Chodesh: from Shabbos (Fri) night to Sun night`; Shabbos line `Shacharis (first day of including L'David Hashem ori…) 10:00am`. Shoftim week: `Rosh Chodesh: Sun. First day of blowing the shofar and saying three extra Tehillim. (Today say Tehillim 1–3; tomorrow say 4–6 and so on.)` | Nothing in Re'eh week. All three notes in the SHOFTIM week: `From Shabbos add "L'David…"`, `From Sun. sound the shofar…`, `Rosh Chodesh: from Shabbos to Sun. afternoon` — i.e. the L'David note is printed a week late, after the Shabbos it refers to |
| 2024 | Tue 3 + Wed 4 Sep | `Rosh Chodesh: Tues is first day of including L'David ori in Shacharis and Minchah. We also practise blowing shofar. Wed is first day of blowing the shofar and saying three extra Tehillim. (on Wed say Tehillim 1–3; on Thurs say Tehillim 4–6 and so on.)` | `From Tues. add…`, `From Wed. sound the shofar…(On Wed.… on Thurs.…)`, `Rosh Chodesh: from Mon. night to Wed. afternoon` — matches in substance |
| 2026 | Thu 13 + Fri 14 Aug | `Rosh Chodesh: from Wed. night to Fri. afternoon. From Thurs. add "L'David Adn.. Ori" in Shacharis and Mincha. From Fri. sound the shofar at the end of Shacharis (excl. Shabbos) and say three extra Tehillim. (On Fri. say Tehillim 1–3; on Shabbos say Tehillim 4–6 and so on.)` | identical |

Chai Elul: 2024 sheet (Ki Tavo week, 18 Elul = Shabbos 21 Sep) prints `18 Elul: birthday of the Baal Shem Tov & Alter Rebbe. Special events TBA`
and that Shabbos has `Shacharis (Kiddush / farbrengen after Musaf) 10:00am`. 2026 sheet (18 Elul = Mon 31 Aug) prints nothing. Engine prints nothing.

### 1.2 Last Shabbos of Elul (Shabbos before RH) and first Selichos night

| Year | RH day 1 | Last Shabbos of Elul | Sheet on that Shabbos | First Selichos (Motzaei Shabbos) | Sheet lines | chatzos (engine, ±12h) |
|---|---|---|---|---|---|---|
| 2024 | Thu | 28 Sep (Nitzavim–Vayelech, labelled `Mevorchim`) | Tehillim 8:15; Shema 8:39; `Shacharis (Kiddush / farbrengen after Musaf) 10:10am`; Molad for Tishrei + "we do not bench Tishrei" note | same night, 28 Sep | `Farbrengen leading up to Selichos 11:00pm`; `Selichos followed by Goral to the Rebbe 11:45pm`; Goral contact Moishe Amzalak | 11:46pm |
| 2025 | Tue | 20 Sep (Nitzavim) | Tehillim **8:30**; Shema 8:46; `Shacharis (Kiddush / farbrengen after Musaf) 10:10am`; Molad + note. **No Selichos/farbrengen lines that night** | **13 Sep (a week earlier)** — sheet for that week not in corpus, but the 14–20 Sep sheet already has Selichos Mon–Fri | (not in corpus) | 11:51pm |
| 2026 | Shabbos | 5 Sep (Nitzavim–Vayelech, labelled `Mevorchim`) | Tehillim 8:15; Shema 8:59; `Shacharis (kiddush & farbrengen after Musaf) 10:10am`; Molad + note | same night, 5 Sep | `Farbrengen leading up to Selichos 11:00pm`; `Selichos followed by Goral to the Rebbe 11:55pm`; Goral contact Yitzchok Barber 0411 422 770 | 11:54pm |

→ Selichos = chatzos halayla rounded to the nearest 5 min (11:46→11:45, 11:54→11:55). Farbrengen fixed 11:00pm.

### 1.3 Weekday Selichos (the days between first Selichos and RH)

| Year | Days (per sheet) | Sunday(s) | Mon–Fri regular | Erev RH |
|---|---|---|---|---|
| 2022 (RH Mon) | sheet for 18–24 Sep not in corpus | Erev RH is Sun 25 Sep: `Selichos 7.15am & 8.00am`; `Shacharis followed by Hatoras Nedorim 8.00am & 8.45am` | — | (Sunday, see left) |
| 2024 (RH Thu) | Sun 29 Sep – Wed 2 Oct | Sun 29 Sep (morning after first Selichos): `Shacharis 8:00am & 9:15am`, NO Selichos | Mon & Tues: `Selichos 5:50am, Shacharis 6:15am / Selichos 7:00am, Shacharis 7:30am` | Wed: `Selichos 5:30am, Shacharis 6:15am / Selichos 6:30am, Shacharis 7:30am`, `Hatoras Nedarim after each Shacharis` |
| 2025 (RH Tue) | **Sun 14 Sep – Mon 22 Sep (9 days)** | Sun 14 Sep (morning after first Selichos): `Shacharis 8:00am & 9:15am`, no Selichos. Sun 21 Sep: `Selichos 7:30am, Shacharis 8:00am / Selichos 8:45am, Shacharis 9:15am` | Mon–Thurs 15–18 Sep AND Fri 19 Sep: Selichos 5:50 / 7:00 (Shacharis 6:15 / 7:30) | Mon 22 Sep: `Selichos 5:30am followed by Shacharis 6:15am / Selichos 6:30am followed by Shacharis 7:30am`, `Hatoras Nedarim after each Shacharis` |
| 2026 (RH Shabbos) | Sun 6 – Fri 11 Sep | Sun 6 Sep: `Shacharis 8:00am & 9:15am`, no Selichos | Mon–Thurs: Selichos 5:50 / 7:00 | Fri: Selichos 5:30 / 6:30, `Hatoras Nedarim after each Shacharis` |

Pattern: Shacharis times never move. Selichos = 5:50 & 7:00 (weekday), 5:30 & 6:30 (weekday Erev RH), 30 min before each
Shacharis on an ordinary Sunday (7:30 / 8:45), none on the Sunday morning straight after the midnight Selichos.
Sunday Erev RH (2022 only): Selichos 7:15 & 8:00, Shacharis 8:00 & 8:45.

### 1.4 Erev Rosh Hashana

| Year | Day | Candle lighting | Mincha (label) | shkia | Mincha − shkia | Maariv / KS | tzeis (engine) | Extras |
|---|---|---|---|---|---|---|---|---|
| 2022 | Sun 25 Sep | 5:35 `("Yom Hazikaron")` | 5:30 `Mincha (the last one for the year) followed by Tehillim` | 5:53 | −23 | `Maariv 6:20` | 6:19 | — |
| 2023 | Fri 15 Sep | 5:28 `(Shabbos kodesh & Yom Hazikaron)` | 5:35 same label | 5:46 | −11 | `Drosha, then Kabbolas Shabbos (Mizmor l'David) & Maariv 6:00pm` | 6:12 | — |
| 2024 | Wed 2 Oct | 5:41 `("Yom HaZikaron")` | 5:45 same label | 5:59 | −14 | `Derosha before Maariv`; `Maariv 6:25` | 6:24 | `Morning Shema finish by 8:34am`; `>>> MAKE AN ERUV TAVSHILLIN <<<` (RH Thu–Fri) |
| 2025 | Mon 22 Sep | 5:33 `("Yom HaZikaron")` (lead-in sheet: `("Yom tov")`) | 5:35 same label | 5:51 | −16 | `Maariv 6:20` | 6:17 | `Morning Shema finish by 8:44am` |
| 2026 | Fri 11 Sep | 5:26 `(Shabbos & Yom HaZikaron)` | 5:30 same label | 5:44 | −14 | `Kabbolas Shabbos (Mizmor l'David) & Maariv 6:10pm` | 6:09 | — |

Mincha: round5(shkia − 15) fits 2024/2025/2026 (5:44→5:45, 5:36→5:35, 5:29→5:30); 2023 (5:35) and 2022 (5:30) are ±5 off.
Weekday Maariv: ceil5(tzeis) fits all three weekday years (6:19→6:20, 6:24→6:25, 6:17→6:20).

### 1.5 Rosh Hashana day 1

| Year | Day | Shema (both days) | Shacharis | Shofar | Mincha line | Night: Tehillim/Maariv | 2nd-night candles | engine tzeis_shabbos |
|---|---|---|---|---|---|---|---|---|
| 2022 | Mon | 8:40 | 9:00 (marquee 9:15) | approx 11:15 | `Mincha, then Tashlich: after Musaf (Mincha Gedola is 12:18pm) & 5:00pm` | `Tehillim before Maariv, then Maariv at 6:31pm` | not before 6:31 | 6:31 |
| 2023 | Shabbos | 8:49 | 9:00 | — | `Mincha: after Musaf (Mincha Gedolah is 12:21pm) & 5:30pm` | Maariv 6:24 | not before 6:24 | 6:24 |
| 2024 | Thu | 8:34 | 9:00 | approx 11:10 | `Mincha, then Tashlich: after Musaf (Mincha Gedolah 12:16pm) & 5:10pm` | `Tehillim before Maariv`; Maariv 6:37 | not before 6:37 | 6:37 |
| 2025 | Tue | 8:43 | 9:00 | approx 11:10 | `Mincha, then Tashlich: after Musaf (Mincha Gedolah 12:19pm) & 5:00pm` | `Tehillim before Maariv`; Maariv 6:30 | not before 6:29 | 6:29 |
| 2026 | Shabbos | 8:52 | 9:00 | — | `Mincha: after Musaf (Mincha Gedolah is 12:22pm)` (no second Mincha) | `Tehillim before Maariv, then Maariv at 6:20pm` | not before 6:21 | 6:21 |

Second ("& h:mm") Mincha on a weekday day 1: 5:00 / 5:10 / 5:00 with shkia 5:54 / 5:59 / 5:52 → (shkia − 50) rounded to the nearest 10 min fits all three (5:04→5:00, 5:09→5:10, 5:02→5:00); no 5-min rounding of a single offset fits all three.
Mincha Gedolah: sheet is 1–2 min later than the engine every year (12:18/12:21/12:16/12:19/12:22 vs 12:17/12:20/12:15/12:18/12:20).

### 1.6 Rosh Hashana day 2

| Year | Day | Shacharis | Shofar | Midday Mincha line | Afternoon line | shkia | End |
|---|---|---|---|---|---|---|---|
| 2022 | Tue | 9:00 | approx 11:15 | — (none) | `Mincha followed by farbrengen & nigunim of the Rebbeim 5:15pm` | 5:55 | `Maariv and end of Yom Tov 6:32` |
| 2023 | Sun | 9:00 | approx 11:10 | `Mincha, then Tashlich: after Musaf (Mincha Gedolah is 12:21pm)` | `Farbrengen & nigunim of the Rebbeim 5:30pm` | 5:48 | `Maariv and end of Yom Tov 6:25` |
| 2024 | **Fri** | **8:30** `Note earlier start this day` | **approx 10:40** | — (none) | `Candle lighting ("Shabbos Kodesh") 5:42`; `Mincha followed by nigunim of the Rebbeim 5:45pm`; `Shkia 6:00` | 6:00 | `Kabbolas Shabbos ("Mizmor l'Dovid") & Maariv 6:30pm` (tzeis 6:26) |
| 2025 | Wed | 9:00 | approx 11:10 | — (none) | `Mincha followed by nigunim of the Rebbeim 5:30pm` | 5:53 | `Maariv and end of RH 6:30` |
| 2026 | Sun | 9:00 | approx 11:10 | `Mincha, then Tashlich: after Musaf (Mincha Gedolah is 12:22pm)` | `Nigunim of the Rebbeim 5:35pm` | 5:45 | `Maariv and end of Yom Tov 6:22` |

Two distinct shapes:
* **Day 1 was a weekday** (2022, 2024, 2025): day 2 has NO "after Musaf" Mincha; the single Mincha is the late-afternoon one, "followed by nigunim of the Rebbeim" (5:15 / 5:45 Fri / 5:30).
* **Day 1 was Shabbos** (2023, 2026): day 2 has "Mincha, then Tashlich: after Musaf", and the nigunim stand alone (5:30 / 5:35).

### 1.7 Tzom Gedaliah

| Year | Day | Alos (sheet / engine) | Shacharis with Selichos | Mincha | fast-day shkia | Mincha − shkia | Maariv & end of fast (sheet / engine tzeis) |
|---|---|---|---|---|---|---|---|
| 2022 | Wed 28 Sep | 4:18 / 4:18 | 5:55 & 7:00 | 5:30 | 5:55 | −25 | 6:21 / 6:21 |
| 2023 | Mon 18 Sep | 4:33 / 4:33 | 5:55 & 7:00 | 5:25 | 5:48 | −23 | 6:14 / 6:14 |
| 2024 | Sun 6 Oct (nidche, DST day 1) | 5:06 / 5:06 | **8:00 & 9:15** (Sunday times, still labelled `Shacharis with Selichos`) | 6:35 | 7:02 | −27 | 7:27 / 7:27 |
| 2025 | Thu 25 Sep | 4:22 / 4:22 | 5:55 & 7:00 | 5:30 | 5:53 | −23 | 6:19 / 6:19 |
| 2026 | Mon 14 Sep | 4:39 / 4:38 | 5:55 & 7:00 | 5:20 | 5:46 | −26 | **6:14** / 6:11 |

Mincha = round5(fast-day shkia − 25) fits all five (5:30, 5:23→5:25, 6:37→6:35, 5:28→5:30, 5:21→5:20). This is the
shul's rule 1c ("regular Mincha ~15 min earlier") applied to the FAST DAY's own regular Mincha (shkia−10).
2026 "6:14" is identical to the 5784 sheet's line (same Monday layout) while tzeis is 6:11 — looks like a carried-over value.
Sheet headings: `Tzom Gedaliah: 3 Tishrei (Mon. 14 Sept.)`; `Tzom Gedaliah (Nidche): 4 Tishrei (Sun 6 Oct.)`.

### 1.8 Aseres Yemei Teshuva weekdays, Shabbos Shuva

Weekdays: Shacharis stays 6:15 & 7:30 (Sun 8:00 & 9:15); no extra Selichos; Mincha/Maariv regular. The Tishrei sheet
prints these as small dated blocks (`4–7 Tishrei (Tues. 15 to Fri. 18 Sept.)`, `6–8 Tishrei (Sun 28 – Tues. 30 Sept.)`).
Labour Day Monday inside AYT: 2022 `Shacharis (Public Holiday on Mon) 8:00am & 9:00am`; 2024 `Mon 8:00am & 9:00am` (Sunday that year was 8:00 & 9:15).

| Year | Erev Shabbos Shuva: candles / Mincha / KS (sheet) | engine | Shabbos Shuva sheet | Mincha / Maariv (sheet vs engine) |
|---|---|---|---|---|
| 2022 (Vayelech, 1 Oct) | 5:39 / 5:45 / 6:15 | 5:39 / 5:47 / 6:12 | Chassidus 9:15; `Shacharis (farbrengen after Musaf) 10:00am`; `Shabbos Shuva drosha before Krias Hatorah` | 5:40 / 6:35 vs 5:40 / 6:35 |
| 2023 (Ha'azinu, 23 Sep) | 5:33 / 5:40 / 6:10 | 5:33 / 5:41 / 6:06 | `Shacharis (Kiddush / farbrengen after Musaf) 10:00am`; `Shabbos Shuva drosha before Krias Hatorah` | 5:35 / 6:29 vs 5:35 / 6:29 |
| 2024 (Ha'azinu, 5 Oct; straight after RH Thu–Fri) | (RH day 2: 5:42 / 5:45 / 6:30) | see 2.5 | `Shacharis (Shabbos Shuva derasha before Krias Hatorah) 10:00am`; `Kiddush / farbrengen after Musaf` | **5:40** / 6:38 vs 5:45 / 6:38 |
| 2025 (Vayelech, 27 Sep) | 5:36 / 5:45 / 6:10 | 5:36 / 5:44 / 6:10 | same two lines as 2024 | 5:35 / 6:32 vs 5:35 / 6:32 |
| 2026 (Ha'azinu, 19 Sep) | 5:30 / 5:35 / 6:05 | 5:30 / 5:38 / 6:04 | `Shacharis followed by Musaf 10:00am`; `Shabbos Shuva drosha before Krias Hatorah` (no kiddush line) | 5:30 / 6:26 vs 5:30 / 6:26 |

On the Tishrei sheet the Friday Mincha is on a 5-min mark: ceil5(candles + 5) fits every Friday of every Tishrei sheet in
range (5:45, 5:40, 5:45, 5:50 [3 Oct 2025], 6:50 [7 Oct 2022], 5:35); Kabbolas Shabbos = ceil5(tzeis − 10) (6:15, 6:10, 6:10, 6:15, 7:20, 6:05).
The regular weekly sheets keep candles+8 unrounded (5:24, 5:29…), which the engine reproduces.

### 1.9 Erev Yom Kippur

| Year | Day | Shacharis | Early Mincha + lekach | Candles "Fast begins" (sheet/engine) | Shkia "Fast begins for men" | Kol Nidrei | KN − shkia |
|---|---|---|---|---|---|---|---|
| 2022 | Tue 4 Oct (DST) | 6:15 & 7:30 | **4:30pm** | 6:42 / 6:42 | 7:00 | `Kol Nidrei, then a drosha followed by Maariv 7:10pm` | +10 |
| 2023 | Sun 24 Sep | 8:00 & 9:15 | 3:15pm | 5:34 / 5:34 | 5:52 | `Kol Nidrei, followed by a drosha 6:10pm` | +18 |
| 2024 | **Fri** 11 Oct (DST) | 6:15, 7:30, 9:00 | **4:30pm** | 6:47 / 6:47 `(Shabbos & Yom HaKippurim)` | 7:05 | 7:15pm | +10 |
| 2025 | Wed 1 Oct | 6:15 & 7:30 | 3:15pm | 5:40 / 5:40 | 5:58 | 6:10pm | +12 |
| 2026 | Sun 20 Sep | 8:00 & 9:15 | 3:15pm | 5:32 / 5:32 | 5:50 | 6:00pm | +10 |

Early Mincha: 3:15pm in all three Standard-Time years; 4:30pm in both Daylight-Saving years.
Kol Nidrei: round5(shkia + 10) fits 4 of 5 (2023 is +10 min later).

### 1.10 Yom Kippur

| Year | Day | Shema | Shacharis | Yizkor | Mincha + drosha | Neilah | shkia | Mincha−shkia / Neilah−shkia | End of fast (sheet / engine) |
|---|---|---|---|---|---|---|---|---|---|
| 2022 | Wed (DST) | — | 9:30 (marquee 9:45) | approx 12:15 | 4:50 | 6:25 | 7:00 | −130 / −35 | 7:38 / 7:38 |
| 2023 | Mon | — | 9:30 | — (not printed) | 3:40 | 5:15 | 5:53 | −133 / −38 | 6:30 / 6:30 |
| 2024 | **Shabbos** (DST) | 9:27 | **10:00** | **approx 12:45** | 5:00 | 6:20 | 7:06 | −126 / −46 | 7:44 / 7:44 |
| 2025 | Thu | 8:36 | 9:30 | approx 12:15 | 3:45 | 5:20 | 5:58 | −133 / −38 | 6:36 / 6:36 |
| 2026 | Mon | — | 9:30 | — (not printed) | 3:40 | 5:10 | 5:51 | −131 / −41 | 6:28 / 6:28 |

Engine's floor5(shkia−130) Mincha and round5(shkia−40) Neilah reproduce 2023, 2025, 2026 exactly; 2022 Neilah is +5, 2024 Mincha +5 / Neilah −5.
End-of-fast label: `Maariv and end of Fast, then refreshments & Kiddush Levana` (2022, 2023, 2026) / `…then Kiddush Levana & refreshments` (2025);
2024 (Motzaei Shabbos) splits it: `Maariv and end of Fast 7:44pm` + `Kiddush Levana & refreshments after Maariv`.

### 1.11 Headings used for this period

Lead-in (weekly-format) sheets:

| Week | Sheet title | Engine title |
|---|---|---|
| 29 Sep–5 Oct 2024 (RH Thu–Fri, Shabbos Shuva Ha'azinu) | `The week of Parshas Ha'azinu & Rosh HaShanah:` / `26 Elul 5784 – 3 Tishrei 5785` | `The week of Parshas Ha'azinu:` |
| 21–27 Sep 2025 (RH Tue–Wed, TG Thu, Shabbos Shuva Vayelech) | `The week of Rosh HaShanah, Fast of Gedaliah, Parshas Vayelech and Shabbos Shuva:` / `28 Elul 5785 – 5 Tishrei 5786`; laid out day by day (`SUNDAY 21 Sept.`, `MONDAY: 29 Elul, Erev Rosh Hashanah (22 Sept.)`, `TUESDAY: 1st day Rosh Hashanah (23 Sept.)`, `THURSDAY: 3 Tishrei, Fast of Gedaliah (25 Sept.)`, `FRIDAY 4 Tishrei (26 Sept.)`) | `The week of Parshas Vayelech:` |
| 6–12 Sep 2026 (Shabbos = RH day 1) | `The week of Parshas Ha'azinu / Rosh Hashanah day 1:` / `24 Elul 5786 – 1 Tishrei 5787`; sub-heads `Erev Shabbos & Shabbos Kodesh: Rosh Hashanah day 1`, `Erev Shabbos & Rosh Hasahanah candle lighting and davening`; footer `For the entire Tishrei schedule, see the special sheet, to be sent out shortly.` | `The week of Parshas Ha'azinu:` (and the NEXT week, 13–19 Sep, is also `The week of Parshas Ha'azinu:`) |
| last Shabbos of Elul 2024, 2026 | `Shabbos Kodesh: Nitzavim–Vayelech, Mevorchim` | `shabbos_labels: []` (no Mevorchim) |

Tishrei sheet (all five years): there are NO "The week of Parshas …" titles at all. The sheet is a run of dated
day/range blocks, with a zmanim strip at each week boundary:

* `Erev Rosh Hashana: 29 Elul (Mon. 22 Sept.)` / `Erev Shabbos & Erev Rosh Hashanah: 29 Elul (Fri 11 Sept.)`
* `Rosh Hashana Day 1: 1 Tishrei (Tues. 23 Sept.)` / `Shabbos Kodesh, Rosh Hashanah Day 1: 1 Tishrei (Shab. 12 Sept)`
* `Rosh Hashana Day 2: 2 Tishrei (Wed. 24 Sept.)` / `Rosh Hashana Day 2: 2 Tishrei, Erev Shabbos (Fri 4 Oct.)`
* `Tzom Gedaliah: 3 Tishrei (Thurs. 25 Sept.)` / `Tzom Gedaliah (Nidche): 4 Tishrei (Sun 6 Oct.)`
* `4–7 Tishrei (Tues. 15 to Fri. 18 Sept.)`, `6–8 Tishrei (Sun 28 – Tues. 30 Sept.)`, `5-8 Tishrei (Mon 7 – Thurs 10 Oct.) [Public Holiday on Mon.]`
* `Erev Shabbos: 4 Tishrei (Fri. 26 Sept.)` / `Erev Shabbos Kodesh: 7 Tishrei (Fri. 18 Sept.)`
* `Shabbos Kodesh, Vayelech/Shuvah: 5 Tishrei (27 Sept.)` / `Shabbos Kodesh: Shuvah, Ha'azinu: 8 Tishrei (19 Sept.)`
* `General times for the week ahead: 6–12 Tishrei` (5786) / `General times for the week 2–8 Tishrei 5787` / `General times for the week ahead. Aseres Yemei Teshuvah` (5785) — content: `Mi'sheyakir (earliest tallis & tefillin) Sun.-Fri. approx …`, `Hanetz (sunrise) Sun.-Fri. …. Morning Shema finish by …`, `Shkia Sun.-Thurs. …. Tzeis Sun.-Thurs. …` (plus `Mincha Gedolah` from the DST/Succos weeks on)
* `9 Tishrei, Erev Yom Kippur (Wed. 1 Oct.)` / `Erev Shabbos, Erev Yom Kippur: 9 Tishrei (Fri 11 Oct.)`
* `Yom Kippur: 10 Tishrei (Thurs. 2 Oct.)` / `Shabbos Kodesh, Yom Kippur: 10 Tishrei (12 Oct.)`
* `11–13 Tishrei (Tues. to Thurs. 22–24 Sept.)`

Engine: parsha-titled week blocks plus day blocks only for yom tov / erev yom tov. Tzom Gedaliah, the Friday
before a Shabbos yom tov, and Shabbos Shuva never get a dated heading of their own. Weeks whose Shabbos is a yom tov
are titled by the next parsha actually read, which in Tishrei gives `The week of Parshas Bereishis:` for the week of
Yom Kippur 5785 (6–12 Oct 2024) and for the week of Succos 5784/5787 — three and a half weeks before Bereishis.

---

## 2. Engine vs sheet diffs (grouped by cause)

### 2.1 Selichos start date wrong when RH is Monday or Tuesday  [BUG]
`luach.elul_selichos_shabbos()` always returns the last Shabbos before RH. When RH falls on Mon/Tue, Selichos begin
the Motzaei Shabbos a week earlier (at least four days are needed).
* 2025 (RH Tue): sheet has Selichos Mon–Thu **and Fri** 15–19 Sep (5:50 / 7:00) and Sun 21 Sep (7:30 / 8:45).
  Engine prints none of these (week 14–20 Sep has plain Shacharis; Sun 21 Sep plain 8:00 & 9:15).
* 2025: engine prints `Farbrengen leading up to Selichos 11:00pm` / `Selichos followed by Goral to the Rebbe 11:55pm` + Goral
  contact note on Motzaei Shabbos 20 Sep; the sheet for that Shabbos has neither (first Selichos was 13 Sep).
* 2022 (RH Mon): Sunday Erev RH — sheet `Selichos 7.15am & 8.00am`; engine has no Selichos at all that day (it treats the
  day as the "first day, already said at midnight").
* Knock-on: the engine ties the 8:15 Tehillim / 10:10 Shacharis / Molad / "do not bench Tishrei" to "Selichos Shabbos".
  The sheets tie those to the LAST Shabbos of Elul (2025: 20 Sep) — correct today only because the engine's
  "Selichos Shabbos" is in fact the last Shabbos. When 2.1 is fixed these must stay on the last Shabbos.

### 2.2 First-Selichos time fixed at 11:55pm
Sheet: 11:45pm (2024, chatzos 11:46), 11:55pm (2026, chatzos 11:54). Engine `selichos_goral` = FixedTime 23:55 → 2024 off by 10.
(Shul decision 8c says to leave the farbrengen + Goral OUT pending yearly confirmation; the engine still emits both lines
and the Goral contact note, and the 2026 sheet — the newest — still prints all three.)

### 2.3 Weekday Erev RH day block (2022, 2024, 2025)
| Line | Sheet | Engine |
|---|---|---|
| Mincha | `Mincha (the last one for the year) followed by Tehillim` 5:30 / 5:45 / 5:35 | `Mincha` at candles+8 = 5:43 / 5:49 / 5:41 (label only decorated on a Friday Erev RH) |
| Maariv | 6:20 / 6:25 / 6:20 | `Maariv (Yom Tov)` 6:19 / 6:24 / 6:17 |
| Candle label | `Candle lighting ("Yom HaZikaron")` | `Candle lighting` |
| Hatoras Nedarim | `Shacharis followed by Hatoras Nedorim 6:15am & 7:30am` on the Erev RH block | freetext `Hatoras Nedarim after each Shacharis on Erev Rosh Hashana.` left behind in the WEEK block (the Shacharis/Selichos lines were re-homed to the day block; in 2022 the week block has no Erev RH Shacharis at all) |
| Eruv Tavshilin | 2024 (RH Thu–Fri): `>>> MAKE AN ERUV TAVSHILLIN <<<`, and on the lead-in sheet `Remember to make an Eruv Tavshilin before Rosh HaShanah` | nothing (no eruv tavshilin logic anywhere in `engine/`) |
| Morning Shema | 2024, 2025 print it on Erev RH | omitted |
| Sunday Erev RH (2022) | Shacharis 8:00 & **8:45**, Selichos 7:15 & 8:00 | Shacharis 8:00 & 9:15, no Selichos |
| `Derosha before Maariv` | 2024 only (2023: `Drosha, then Kabbolas Shabbos…`) | omitted |

### 2.4 Friday Erev RH (2023, 2026) — lives in the week block
2026 matches exactly (5:26 / 5:30 / 6:10). 2023: Mincha 5:35 vs 5:33; `Drosha, then Kabbolas Shabbos (Mizmor l'David) & Maariv 6:00pm`
vs 6:13 (one-off drosha). No dated heading (`Erev Shabbos & Erev Rosh Hashanah: 29 Elul`) because the Friday gets no day block.

### 2.5 RH day 2
* Weekday-day-1 years (2022, 2024, 2025): engine emits `Mincha: after Musaf (Mincha Gedolah …)` — the sheet has NO such line on day 2.
* Same years: engine emits `Nigunim of the Rebbeim` at shkia−10 (5:45 / 5:50 / 5:43); sheet has `Mincha followed by nigunim of the Rebbeim`
  at 5:15 / 5:45 (Fri) / 5:30. 2025: 13 min apart and the engine line is not a Mincha.
* 2023 (Sun): `Farbrengen & nigunim of the Rebbeim 5:30pm` vs engine 5:38. 2026 (Sun): 5:35 = engine.
* **RH day 2 on Friday (2024)**: Shacharis 8:30 `Note earlier start this day` (engine 9:00); Tekias Shofar approx 10:40 (engine 11:10);
  `Kabbolas Shabbos ("Mizmor l'Dovid") & Maariv 6:30pm` (engine `Kabbolas Shabbos & Maariv` 6:16 = tzeis−10 — the yom-tov-into-Shabbos
  case should be at/after tzeis like the Friday-erev-YT rule); `Shkia 6:00` line missing; candle label `("Shabbos Kodesh")`.
* Label: `Maariv and end of Yom Tov` / `Maariv and end of RH` vs engine `Yom Tov ends; Maariv`.

### 2.6 RH day 1 second Mincha
Sheet has `& 5:00pm` / `& 5:10pm` / `& 5:00pm` (weekday years) and `& 5:30pm` (Shabbos 2023); none in 2026 (Shabbos).
Engine never prints a second Mincha.

### 2.7 Tzom Gedaliah
* Mincha 2025: sheet 5:30, engine 5:25. Cause: `_minor_fast_mincha` shifts the WEEK's ranged Mincha (5:41, which is Sunday 21 Sep before RH);
  the fast day's own Mincha would be 5:43 → 5:30.
* Nidche on Sunday (2024): sheet `Shacharis with Selichos 8:00am & 9:15am`; engine prints plain `Shacharis Sun. & Mon. 8:00 / 9:15`
  (the `sd_tg_shacharis_*` splice only handles the `shacharis_wk_*` rows) — the Selichos is lost.
* Maariv: sheet prints `Maariv and end of Fast` at the fast-end time and excludes the fast day from the ranged Maariv
  (`Maariv (Tues.–Thurs.) 6:13pm`). Engine keeps the fast day inside `Maariv Mon.–Thurs.` at the weekly-latest tzeis (2023: 6:16 vs 6:14;
  2024: 7:31 vs 7:27; 2026: 6:13 vs 6:14) and prints `Fast start` / `Fast end` in a separate "Fast of Tzom Gedaliah" box.
* 2026: sheet end of fast 6:14, engine 6:11 (see Q4); sheet alos 4:39 vs 4:38 (noise).

### 2.8 Yom Kippur on Shabbos / Erev YK on Friday (2024)  [BUG]
`generate()` skips the day block for any Friday before a Shabbos yom tov, so Erev YK 5785 has no block. The week block prints
`Candle lighting (Shabbos Kodesh & Yom Kippur) 6:47pm`, `Mincha 6:55pm`, `Kabbolas Shabbos (Mizmor l'Dovid…) & Maariv 7:32pm`.
Sheet: `Shacharis 6:15am, 7:30am, 9:00am`; `Early Mincha followed by lekach 4:30pm`; `Candle lighting (Shabbos & Yom HaKippurim); Fast begins 6:47pm`;
`Shkia: Fast begins for men… 7:05pm`; Ashamnu line; `Kol Nidrei, followed by a Derosha 7:15pm`; `Maariv after the derosha`.
A Mincha at 6:55pm on Erev YK and no Kol Nidrei is materially wrong. YK day itself: Shacharis 10:00 (engine 9:30), Yizkor approx 12:45
(engine 12:15), Mincha 5:00 (4:55), Neilah 6:20 (6:25); week title `The week of Parshas Bereishis:`.

### 2.9 Erev YK / YK, other years
* Early Mincha in DST: sheet 4:30pm (2022, 2024); engine fixed 3:15pm.
* Kol Nidrei 2023: 6:10 vs engine 6:00. Neilah 2022: 6:25 vs 6:20.
* 2023 & 2026 sheets print no `Morning Shema` and no `Yizkor` line on YK; engine prints both (Yizkor approx 12:15).
* Erev YK 2024 9:00am third Shacharis missing in engine (and no late minyan printed in the sheet on Erev YK 2025 Wed — consistent with engine).

### 2.10 Shabbos Shuva
`Kiddush / farbrengen after Musaf` printed 2022–2025 (4 of 5 years; not 2026); engine prints only the derasha.
Shabbos Mincha 2024: 5:40 vs engine 5:45.

### 2.11 Headings (see 1.11)
* Weeks containing RH: engine title lacks the yom tov (`& Rosh HaShanah` / `/ Rosh Hashanah day 1`), and 5787 gets two consecutive
  weeks both titled `The week of Parshas Ha'azinu:`.
* Weeks whose Shabbos is YK/Succos: `The week of Parshas Bereishis:`.
* No `Mevorchim` label on the last Shabbos of Elul.
* Tishrei-sheet structure (dated day/range blocks + "General times for the week ahead" strips) has no engine equivalent for
  Tzom Gedaliah, the plain weekday runs, Erev Shabbos and Shabbos Shuva.

### 2.12 Rosh Chodesh Elul when 30 Av is Shabbos (2022)
The L'David note (`From Shabbos add…`) and the RC span are printed in the week AFTER that Shabbos; the sheet put L'David on the Shabbos
Shacharis line of the Re'eh week.

### 2.13 Small / noise (listed once)
Mincha Gedolah +1–2 min on the sheet every year; RH 2nd-night Maariv 6:30 vs 6:29 (2025), 6:20 vs 6:21 (2026); Tishrei-sheet Friday
Mincha / Kabbolas Shabbos on 5-min marks (§1.8) vs engine 5:38 / 6:04 etc.; Tehillim 8:30 (2025) vs 8:15; shofar 11:15 (2022);
Chai Elul note (2024 only); Goral contact name changed between 2024 and 2026.

### 2.14 The 5787 sheet specifically (never compared before)
Everything from Erev RH to YK matches except: (1) Mincha Gedolah 12:22 vs 12:20 (both RH days); (2) RH night Maariv 6:20 vs 6:21;
(3) Tzom Gedaliah end 6:14 vs 6:11 and alos 4:39 vs 4:38, and Monday not excluded from ranged Maariv; (4) Fri 18 Sep Mincha 5:35 vs 5:38,
KS 6:05 vs 6:04; (5) YK: engine adds Morning Shema 8:45 and Yizkor 12:15 that the sheet does not print; (6) headings (2.11).
Two typos in the sheet itself, outside my range but worth knowing: Succos day 2 `Mincha 5:45am`; `Chol Hamoed … (Mon.–Thurs. 21 Sep.t–1 Oct)` (should be 28 Sept).

Diff count: 14 distinct causes above, ≈45 individual line-level diffs across the nine sheets (≈12 are ±1–3 min noise).

---

## 3. Proposed rule changes (ranked)

1. **Selichos start date — HIGH.** `luach.elul_selichos_shabbos(hy)`: last Shabbos before RH, **minus 7 days when RH(hy+1) falls on Monday or Tuesday**.
   Keep a separate `last_shabbos_of_elul` for `shab_tehillim_selichos` / `shab_shacharis_selichos` / Molad / "do not bench" note
   (rules.py `when="selichos_shabbos"` → split into `last_elul_shabbos` and `first_selichos_night`).
   Then in `special_days._selichos_season`: the Sunday immediately after the first Selichos night has none; any later ordinary Sunday gets
   Selichos 30 min before each Sunday Shacharis (7:30 / 8:45); **Friday is a regular Selichos day** (5:50 / 7:00) unless it is Erev RH.
   Supports: 2025 sheet (explicit), 2022 Erev RH; 2024/2026 unaffected. Contradicts: none.

2. **Erev YK on Friday / YK on Shabbos — HIGH (single year, but the current output is plainly wrong).** In `generate()` do not skip the Friday
   day block when Shabbos is Yom Kippur; emit the Erev YK sequence (early Mincha, candles `(Shabbos & Yom HaKippurim); Fast begins`, shkia,
   Ashamnu, Kol Nidrei round5(shkia+10), Maariv after the drosha) and suppress `es_mincha` / `es_kabbolas_shabbos` in the week block.
   YK-on-Shabbos day values from 5785 (Shacharis 10:00, Yizkor approx 12:45) — see Q6. Evidence: 5785.

3. **RH day 2 afternoon — HIGH for shape, MEDIUM for time.** `assemble_day` (`yt_mincha` / `yt_nigunim`):
   * if day 1 was a weekday: drop the day-2 `Mincha: after Musaf` line; emit ONE line `Mincha followed by nigunim of the Rebbeim`, default 5:30pm
     (2025; 2022 was 5:15) — see Q2;
   * if day 1 was Shabbos: keep `Mincha, then Tashlich: after Musaf (Mincha Gedolah …)` + standalone `Nigunim of the Rebbeim` (5:30 in 2023, 5:35 in 2026).
   Supports: all 5 years for the shape.

4. **Weekday Erev RH block — HIGH.** In `assemble_day` add an Erev-RH branch (mirroring the Erev-YK one):
   `Shacharis followed by Hatoras Nedarim` (move `sd_hatoras_nedarim` out of the week block);
   `Candle lighting ("Yom HaZikaron")`; `Mincha (the last one for the year) followed by Tehillim` at **round5(shkia − 15)** (2024/25/26; 2022 −10, 2023 +5);
   `Shkia`; `Maariv` at **ceil5(tzeis)** (2022/24/25 all fit). Use the same Mincha formula for the Friday case (`es_mincha` override) — it gives 5:30 for 2026 (=sheet) and 5:30 for 2023 (sheet 5:35).

5. **Eruv Tavshilin — HIGH.** When a yom tov day falls on Friday (RH Thu–Fri here), print `>>> MAKE AN ERUV TAVSHILLIN <<<` on the erev-YT block
   (and `Remember to make an Eruv Tavshilin before Rosh HaShanah` in a weekly-format sheet). Evidence in range: 5785 Erev RH (same sheet repeats it for Erev Succos and Hoshana Rabba).

6. **Tzom Gedaliah — HIGH.** (a) `_minor_fast_mincha`: compute from the fast day itself: round5(shkia(fast day) − 25) (= that day's regular Mincha − 15; honours decision 1c). Fits 5/5 years; fixes 2025.
   (b) `_tishrei_weekdays`: when the fast is on Sunday (nidche) relabel the Sunday rows `Shacharis with Selichos` at the Sunday times (8:00 & 9:15) instead of leaving them plain (2024).
   (c) exclude the fast day from `weekday_maariv` and print `Maariv and end of Fast` at `tzeis(fast day)`; print `Alos Hashachar (fast begins)` — on the Tishrei sheet these sit in a dated `Tzom Gedaliah: 3 Tishrei (…)` block. Fits 5/5.

7. **First Selichos time — HIGH** (given it is printed): `selichos_goral` = round5(chatzos halayla of that Motzaei Shabbos) instead of 23:55 (2024 11:45, 2026 11:55). Farbrengen stays 11:00pm.
   Separately, decision 8c (leave out unless confirmed) is not implemented: `selichos_farbrengen`, `selichos_goral` and the Goral note in `week_notes` are all auto-emitted. Suggest emitting them flagged "confirm" / off by default; note the 2026 sheet still printed them.

8. **RH day 2 on Friday — MEDIUM (one year).** Shacharis 8:30, Tekias Shofar approx 10:40 (both 30 min early); add `Shkia`; `Mincha followed by nigunim of the Rebbeim` ≈ candles+3 → 5:45;
   `Kabbolas Shabbos ("Mizmor l'Dovid") & Maariv` at ceil5(tzeis) (6:26→6:30) instead of tzeis−10 (`yt_ks`). The tzeis-not-tzeis−10 part is also supported by Succos day 2 / Simchas Torah on Friday in the same sheet (7:37, 7:45).

9. **RH day 1 second Mincha — MEDIUM.** Weekday day 1: append `& h:mm pm` = (shkia − 50) rounded to the nearest 10 min to the `Mincha, then Tashlich: after Musaf (…)` line (2022 5:00, 2024 5:10, 2025 5:00 all fit; effectively "5:00pm, 5:10 in a late year"). Shabbos day 1: see Q3.

10. **Erev YK early Mincha in Daylight Saving — MEDIUM.** 3:15pm in Standard Time (decision 9a; 2023/25/26), **4:30pm when Erev YK is in DST** (2022, 2024 — 2 of 2). Confirm (Q5).

11. **Week titles — MEDIUM.** `assemble_week` title: when the week contains RH, append it: `The week of Parshas Ha'azinu & Rosh HaShanah:` (RH midweek) /
    `The week of Parshas Ha'azinu / Rosh Hashanah day 1:` (RH on its Shabbos). When the week's Shabbos is YK or Succos do not title by Bereishis — title by the yom tov
    (the Tishrei sheet uses no parsha title for these weeks at all). Add `Mevorchim` to `shabbos_labels` for the last Shabbos of Elul (2024, 2026).
    Wording varies each year (2024 "&", 2025 long form, 2026 "/"), hence MEDIUM.

12. **Shabbos Shuva — MEDIUM.** Add `Kiddush / farbrengen after Musaf` under the Shacharis line (2022–2025; absent 2026) — Q7.

13. **Tishrei-sheet rounding of Friday davening — MEDIUM.** On the Tishrei sheet: Erev Shabbos Mincha = ceil5(candles + 5); Kabbolas Shabbos = ceil5(tzeis − 10). Fits all 6 ordinary Fridays in the five sheets. (Weekly sheets stay candles+8 / tzeis−10 unrounded.)

14. **YK day — LOW/MEDIUM.** Keep floor5(shkia−130) Mincha and round5(shkia−40) Neilah (3 most recent non-Shabbos years exact; consistent with 9b: 5787 = shkia−41). Whether to print `Morning Shema` and `Yizkor` — Q8.

15. **RC Elul when 30 Av is Shabbos — LOW.** `_elul`: trigger the L'David note in the week containing 30 Av (not 1 Elul), ideally on the Shabbos Shacharis line (`Shacharis (first day of including L'David Hashem ori…)`). One instance (2022).

16. **Mincha Gedolah — LOW.** Sheet is consistently 1–2 min later than `mincha_gedola()`; rounding the result up (ceil) plus the gabbai's source would close most of it. Noise-level.

17. **Chai Elul — LOW.** Optional note `18 Elul: birthday of the Baal Shem Tov & Alter Rebbe.` (2024 only; not 2026).

---

## 4. Questions for the shul

1. **Sunday Selichos.** In 5785 (Sun 21 Sept 2025) the sheet had Selichos 7:30am & 8:45am before the Sunday minyanim. Is "30 minutes before each Sunday Shacharis" the standing rule for any Sunday in the Selichos days (other than the morning right after the midnight Selichos)? And when Erev RH is a Sunday (as in 5783: Selichos 7:15 & 8:00, Shacharis 8:00 & 8:45) are those the times to use?
2. **RH day 2 afternoon.** "Mincha followed by nigunim of the Rebbeim" was 5:15 (5783), 5:30 (5784, 5786), 5:35 (5787). Is it a fixed 5:30pm, or a set time before shkia (how many minutes)?
3. **RH day 1 on Shabbos.** 5784 had a second Mincha "& 5:30pm"; 5787 has only "after Musaf". Is there a late-afternoon Mincha when day 1 is Shabbos?
4. **Tzom Gedaliah 5787.** The sheet says the fast ends 6:14pm; tzeis that day computes to 6:11pm (6:14 is exactly what the 5784 sheet said). Typo, or deliberate?
5. **Erev Yom Kippur early Mincha when clocks are on Daylight Saving.** 5783 and 5785 printed 4:30pm, the Standard-Time years 3:15pm. Should DST years be 4:30pm (not 3:15 and not 4:15)?
6. **Yom Kippur on Shabbos (5785).** Shacharis was 10:00am and Yizkor approx 12:45pm instead of 9:30 / 12:15. Is that the rule whenever YK is on Shabbos, or was it a one-off?
7. **Shabbos Shuva kiddush/farbrengen after Musaf** — printed 5783–5786, not on the 5787 sheet. Print by default?
8. **Yom Kippur "Morning Shema" and "Yizkor approx 12:15pm"** — printed 5785/5786 (and Yizkor 5783), absent from 5784 and 5787 (which share a layout). Should they always be printed?
9. **First Selichos night.** Decision 8c said to leave the farbrengen + Goral out unless confirmed, yet the Elul 5786 sheet prints them (11:00pm / 11:55pm, Yitzchok Barber). Should the generator print them by default with Selichos at chatzos rounded to 5 min, and only the Goral contact be confirmed yearly?
10. **RH day 2 on Friday (5785: Shacharis 8:30, shofar 10:40).** Is the 30-minute-earlier start the rule whenever RH day 2 is Erev Shabbos?
11. **Week heading for the week containing Rosh Hashana** — three different wordings in three years. Preferred fixed form?
