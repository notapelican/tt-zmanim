# TTCC Zmanim Timesheet Generator

## ⚠ Follow-ups needed (action required)

- [x] **Confirm chabad.org's exact Sydney coordinate/elevation** — ✅ resolved
  (2026-07-14) against 8 chabad.org Sydney readouts (locationId 523, ~100 readings,
  Jul–Oct 2026 incl. DST): coordinate **(−33.88, 151.22) at SEA LEVEL** (the fitted 10 m
  elevation was an artifact), motzaei tzeis is the standard **8.5°** (the 8.4° fit was an
  artifact of assuming ceil display rounding — chabad displays nearest), and the sheets
  copy chabad's *displayed* per-row roundings (documented in `engine/zmanim.py`).
  The engine now reproduces 94/98 of the readings exactly; the 4 misses are raw values
  within ~5 s of a minute boundary.
- [ ] **Rov's written sign-off** on the recovered definitions and the confirmed-errata
  rulings (Tishrei Shema outliers, 9 Av am/pm slip) listed in `phase0/PHASE0-FINDINGS.md`.
  (The 8.4°-vs-8.5° question is now settled empirically at 8.5° — see above.)
  The warplan makes this the halachic gate: nothing ships without it.
- [x] **Confirm whether ttcc.info runs WordPress** — ✅ confirmed WordPress
  (2026-07-12): Phase 4 will be the WP-plugin route (WARPLAN.md §2, Option A).

Neither open item blocks Phases 3–4 (each is a one-line constant in
`engine/zmanim.py`), but **both must land before the Phase 5 pilot** — no sheet
is used in production without the confirmed coordinate and the Rov's sign-off.

Tracked as a GitHub issue as well; tick items off in both places.

---

Generates the weekly / yom-tov "times" sheets for the Tzemach Tzedek Community Centre
(Bondi, Sydney) per the Alter Rebbe's zmanim, matching the established TTCC sheet format.
See `WARPLAN.md` for the full plan and phase gates.

## Layout

- `WARPLAN.md` — plan, system design, phased delivery.
- `RENDERER-CONTRACT.md` — field-by-field spec of the generated block data;
  the .docx/PDF renderer (next session) is built from this document alone.
- `phase0/` — fixture corpus (all 27 historical sheets transcribed to JSON), extraction
  and fitting scripts (`fit_zmanim.py` for zmanim, `fit_rules.py` for minyan rules),
  and `PHASE0-FINDINGS.md` (recovered zmanim definitions + errata).
- `phase3/PHASE3-FINDINGS.md` — recovered schedule rules (minyan-time policies),
  seasonal-profile conditions, and the triage of every residual.
- `engine/` — Phase 1+ code:
  - `solar.py` — NOAA solar calculator (KosherJava-compatible).
  - `zmanim.py` — zmanim engine (Baal HaTanya definitions, explicit rounding policies).
  - `hebcal.py` — Hebrew calendar core (year arithmetic, Hebrew↔civil, molad),
    plus Hebrew-letter rendering (gematria numerals, Chabad month names,
    Adar I/II) for the display screens — `hebrew_date_letters()` gives
    `ה׳ מנחם־אב תשפ״ו`.
  - `chabad.py` — the canonical Chabad-days table (25 dates: the Rebbeim's
    yahrtzeits and birthdays, the liberations, Didan Notzach, Chai Elul …) with a
    **source per date** and Adar dates resolving to Adar II in a leap year.
    Deliberately separate from `luach.holidays()`, which feeds the printed
    sheets: the sheets mark only five of these, and folding twenty more labels
    into `holidays()` would silently change what prints.
  - `luach.py` — luach layer: diaspora parsha cycle (doubled sedras, Chazak),
    special Shabbosos, yomim tovim, fasts (with commencement kinds), Rosh Chodesh
    & molad announcements, Omer, Pirkei Avos (Chabad cycle), DST detection,
    NSW public holidays.
  - `rules.py` — schedule-rules engine: `ScheduleProfile` (seasonal minyan sets
    with date-range/DST/zman activation conditions), `ScheduleRule` (zman-anchored
    with rounding + halachic bound / fixed-clock / manual override — overrides
    always win), `NoteTemplate`, `Timesheet`.
  - `chanukah.py` — Chanukah on the weekly sheet: the boxed notice (when to
    light at home), "Mincha and Chanukah candles in shule" before plag with
    Maariv at 9:00pm on the weeknights of lighting, the single Erev Shabbos
    Mincha with both minyanim's lighting order, and the Motzaei Shabbos line.
    Follows the *lighting* (`luach.chanukah_night`), not the day, across all
    six weekdays 25 Kislev can fall on. Applied from `special_days.py`; every
    line is an `sd_chanukah_*` id and removable per sheet.
  - `assemble.py` — `generate(start, end)`: combines zmanim + luach + rules into
    plain-data week/day blocks (no layout/styling; see RENDERER-CONTRACT.md).
  - `highlights.py` — per-week Shabbos/Yom Tov headline times (candle lighting,
    Shabbos/YT ends, fast begin/end) extracted from the assembled blocks for the
    public banner widget and the piSignage Shabbos screen; served by the
    service's `/highlights` endpoint.
  - `dayview.py` — per-day payload for the display screens (zmanim + luach +
    Hebrew date + Chabad days), served by `/day`. Neutral, not display-shaped;
    the screens compose their own panes. Two deliberate omissions: candle
    lighting (ask `/highlights`, so one number has one source) and mincha gedola
    (no such zman exists in the engine — adding one is a halachic decision, not a
    formatting one). Publishes `chatzos` as **`chatzos_halayla`**, since in this
    engine it is halachic midnight, and lists which zmanim fall on the next civil
    date — which side of midnight chatzos halayla lands on is seasonal.
  - `day_minyanim()` in `assemble.py` — minyan lines for one civil date,
    resolved by the *same* rules engine and profile set `generate()` uses for
    the printed sheets (served by `/davening`), so the display screens' davening
    pane can never disagree with the sheet beside it. Reads a week's own
    `friday`/`shabbos` dates to place Shabbos-day and Erev Shabbos lines, rather
    than trusting each entry to carry its own date — several of those rules
    (Tehillim, Chassidus, Shabbos Shacharis) carry neither a `date` nor a
    `day_spec`, only a section, and a first attempt that filtered on
    entry-level fields silently dropped all of them.
  - `validate_chanukah.py` — Chanukah against the shul's own sheets
    (5782–5787), a century's sweep of every calendar shape, and the late
    (school-holiday / Chol HaMoed) Shacharis.
  - `validate.py` / `validate_luach.py` / `validate_rules.py` /
    `validate_dayview.py` / `validate_davening.py` — golden regressions
    against all 27 fixtures (Phase 1 zmanim: 782/895 exact with every residual
    triaged; Phase 2 luach: 352/352; Phase 3 schedule lines: 796/861 with every
    residual triaged, incl. seasonal-profile switching 62/62).
  - `validate_corpus_review.py` — the email-corpus review's fixes
    (`phase0/mining/email-corpus-review/`), each pinned to the sheet dates it
    was found on: Friday Yom Tov and Motzaei-Shabbos Yom Tov candle lighting,
    Erev Yom Kippur on Friday, the early-minyan season (Friday candle lighting
    ≥ 6:45pm, from Shabbos Noach, not on 10 Teves), Shabbos Mincha (Friday's
    candle-lighting time to the nearest 5 minutes), Selichos a week early when
    Rosh Hashana is Monday/Tuesday, Pirkei Avos skipping an 8/9 Av Shabbos,
    NSW substitute public holidays.
  - `render_html.py` — **primary renderer.** Turns `assemble.generate()`
    block data into self-contained HTML/CSS matching the house style (בס״ד
    header, blue/purple section bars, dotted leaders, boxed fast notices),
    choosing single-week / multi-week-two-column / yom-tov day-by-day layout
    from the data. Prints to PDF (and PNG) via headless Chromium and powers
    the in-plugin live preview + web surfaces. Layout-only; see
    RENDERER-CONTRACT.md. **Decision (2026-07-12):** HTML is the rendering
    target — editing happens in the plugin, so the export only has to look
    right (WARPLAN §2). CSS reaches the house style far more faithfully than
    hand-built OOXML; the docx path was trialled and demoted.
  - `render_docx.py` — optional secondary "Word copy" export (python-docx).
    Same block data, same shared line-merge/section-order logic. Requires
    `python-docx` (`pip install -r requirements.txt`).
- `wp-plugin/ttcc-zmanim/` — Phase 4 WordPress plugin (calls the sheet service;
  never recomputes a time). Surfaces:
  - the wp-admin dashboard / archive / schedule profiles / settings;
  - the front-end clergy generator, `[ttcc_generator]` — pick week(s), Classic or
    Modern, adjust times and add lines, then export a PDF, a 1:1 WhatsApp image
    (the sheet laid out on a square page, house layout unchanged), a 3:4 image or
    the WhatsApp text. Edits can be saved per week for the next person. No
    styling controls and no writes to the archive;
  - the read-only `[ttcc_week]` / `[ttcc_browse]` / `[ttcc_shabbos]` embeds and
    the piSignage screens.

  See `PHASE4-OPERATOR-GUIDE.md`.
- `samples/` — original PDFs.

## Running the golden regressions

```sh
python3 engine/validate.py         # zmanim engine; exits nonzero on regression
python3 engine/validate_luach.py   # luach layer; exits nonzero on regression
python3 engine/validate_rules.py   # schedule rules + profiles; exits nonzero on regression
python3 -m engine.validate_dayview  # display layer: hebrew letters, chabad days, /day payload
python3 -m engine.validate_davening # per-day minyan resolution behind /davening
python3 -m engine.validate_chanukah # Chanukah weeks + the late (school-holiday) Shacharis

# validate_dayview.py, validate_davening.py and validate_chanukah.py use package-relative imports, so
# they need `-m engine.<name>` (run from the repo root); the -py invocation
# above will fail with "attempted relative import with no known parent package".
```

---

## Shipping: three independent levers

This repo is easy to misread as "the timesheets plugin". It is three separate
things that ship three separate ways, and **the screens are a fourth thing in
another repo**. Nothing here has to move in step with anything else.

| What changed | What ships | How |
|---|---|---|
| `engine/` or `service/` | the **Cloud Run service** | merge to `main`, then `gcloud run deploy`. **No tag.** |
| `wp-plugin/ttcc-zmanim/` | the **timesheets plugin** | bump its version, tag `v…`, push the tag |
| Nothing here — `notapelican/ttcc-display` | the **display plugin** (the screens) | bump its version, tag `v…` in *that* repo |

**The trap:** the release workflow in this repo fires on any `v*` tag and builds
a **timesheets plugin** release. So never tag this repo just because you deployed
the service — you would publish a plugin update nobody asked for. Deploying the
service involves no tag at all.

### Deploying the service (engine changes)

Adding an endpoint or changing a zman means a service deploy. There is only ever
**one** service; you are replacing its code, never creating a second one.

```sh
git checkout main && git pull    # 1. get the merged code
./deploy-service.sh              # 2. runs the regressions, deploys, verifies /health
```

`deploy-service.sh` is the supported way in. It runs the six golden
regressions, deploys with the flags below, and then checks `/health` actually
answers — so a broken deploy fails in front of you instead of silently taking
the plugin offline. `--skip-tests` skips step one; `SERVICE=` / `REGION=`
override the defaults (`ttcc-sheet-service`, `australia-southeast1`).

It exists because two silent traps have taken this service down in production,
and the script makes both impossible:

- **Deploying from the wrong directory.** `--source .` uploads the current
  directory, and Cloud Shell's `~ (tt-zmanim)` prompt shows the GCP *project*,
  not a folder — so it is easy to deploy an empty home directory. gcloud finds
  no Dockerfile, silently falls back to Buildpacks, and ships a static file
  server that answers every path with `404 File not found.`. The symptom is the
  plugin reporting "Sheet service: OFFLINE — HTTP 404" with nothing wrong in
  the code. Tell the two apart in the build log: it must say **"Building using
  Dockerfile"**, never "Building using Buildpacks".
- **Forgetting `--clear-base-image`.** After a Buildpacks deploy the service
  carries automatic base-image tracking, which a Dockerfile build rejects, and
  every later deploy fails until the flag clears it.

**Never pass `--set-env-vars` on a redeploy** (the script does not). On an
existing service that flag *replaces* the whole environment, so it would wipe or
rotate `TTCC_SERVICE_TOKEN` and break both plugins until you updated their
settings. Only set it when you genuinely mean to change the token — and then
update both plugins' settings pages.

### Deploying from GitHub (no terminal)

The deploy needs a shell with gcloud credentials, which is not always available
— a phone, a Cloud Shell session that will not authorize, someone else covering.
**Actions → Deploy service → Run workflow** does the same thing from a browser:
it runs the same `deploy-service.sh`, so the same regressions, the same flags,
the same `/health` check. Manual only; merging to `main` never deploys by itself.

It needs credentials configuring once, either way below.

**Keyless (preferred).** No long-lived secret exists to leak. Set the repo
*variables* (Settings → Secrets and variables → Actions → Variables):

| Variable | Value |
|---|---|
| `GCP_WORKLOAD_IDENTITY_PROVIDER` | `projects/<project-number>/locations/global/workloadIdentityPools/<pool>/providers/<provider>` |
| `GCP_SERVICE_ACCOUNT` | the deploy service account's email |
| `GCP_PROJECT_ID` | e.g. `tt-zmanim` |

Google's setup for the pool and provider is at
<https://github.com/google-github-actions/auth#preferred-direct-workload-identity-federation>.
Restrict the provider to this repository, or any repo could assume the account.

**Service account key (simpler, and it is a real credential).** Console → IAM →
Service Accounts → Keys → Add key → JSON, then paste the whole file into the
`GCP_SA_KEY` repo *secret* and set `GCP_PROJECT_ID`. It can be created entirely
in a browser, which is the point, but it is a standing key to a production
deploy: restrict its roles, and rotate it if it is ever pasted anywhere else.

Either way the service account needs enough to run `gcloud run deploy --source`:

- `roles/run.admin` — create the revision
- `roles/cloudbuild.builds.editor` — `--source` builds through Cloud Build
- `roles/storage.admin` — `--source` stages the upload in a GCS bucket
  (`run-sources-<project>-<region>`) before Cloud Build sees it, and needs to
  read the bucket itself, not just write objects. Missing this is the first
  thing that bites: everything authenticates, the regressions pass, the build
  says "Building using Dockerfile", and it fails on `storage.buckets.get`.
- `roles/artifactregistry.writer` — the built image has to land somewhere
- `roles/iam.serviceAccountUser` on the service's **runtime** service account

`CLOUD_RUN_SERVICE` and `CLOUD_RUN_REGION` variables override the script's
defaults (`ttcc-sheet-service`, `australia-southeast1`) if they ever change.

**This does not change how the token is handled.** The workflow never passes
`--set-env-vars`, exactly as the script never does, so `TTCC_SERVICE_TOKEN`
survives a deploy from here the same as from a terminal.

<details><summary>The equivalent by hand</summary>

```sh
cd /path/to/tt-zmanim                          # NOT your home directory
python3 engine/validate.py && python3 engine/validate_luach.py \
  && python3 engine/validate_rules.py && python3 -m engine.validate_dayview \
  && python3 -m engine.validate_davening && python3 -m engine.validate_chanukah   # must pass
gcloud run services list                       # find your region if unsure
gcloud run deploy ttcc-sheet-service --source . --region <region> \
  --allow-unauthenticated --memory 2Gi --cpu 1 --concurrency 4 \
  --min-instances 0 --max-instances 2 --timeout 120 --clear-base-image
```
</details>

Check it worked:

```sh
SVC=$(gcloud run services describe ttcc-sheet-service --region <region> --format='value(status.url)')
curl -s "$SVC/health"
```

`engine_version` in the response should match your latest commit. A stale value
means the new revision is not serving yet.

Nothing else is needed: both plugins call the service live, so a deploy reaches
the screens and the sheets within their normal cache window.

### Releasing the timesheets plugin (`wp-plugin/` changes only)

```sh
# 1. bump BOTH the Version: header and TTCC_ZMANIM_VERSION
#    in wp-plugin/ttcc-zmanim/ttcc-zmanim.php, then commit
git tag v0.7.0 && git push origin v0.7.0        # 2. tag must match that version
```

The GitHub Action builds the plugin zip and attaches it to the release; the site
then offers the usual one-click update. Full detail and the failure modes are in
[`RELEASING.md`](RELEASING.md).

The version you tag must be **higher** than what is installed, or the update will
not register.

## Weekly check against the emailed sheet

`tools/week_sheet.py` reads the emailed times sheet (PDF), puts its times over the engine's for one
week, prints only what differed or couldn't be read, and writes the tall image and the WhatsApp text.

    pip install -r tools/requirements.txt
    python -m tools.week_sheet sheet.pdf [correction.pdf] --week 2026-12-27 --out out

`--week` is the Sunday. Run it with `--help` for the options that settle a printed line by hand.
No browser is needed: `tools/draw_sheet.py` draws the image itself, from the same laid-out lines as
`engine/render_html.py`. A new kind of line there needs drawing here too.
