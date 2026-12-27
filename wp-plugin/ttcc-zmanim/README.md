# TTCC Zmanim Timesheets (WordPress plugin)

The wp-admin dashboard, public surfaces and exports for the TTCC times sheets.
It owns storage, UI, auth and publishing; **all halachic times are computed by
the Python engine** via the sheet service (`../../service/`) — the plugin never
computes or re-rounds a time. See the plan record and `../../WARPLAN.md` §4.

## What it provides

- **Dashboard** (`Timesheets → Dashboard`): pick a week/range → Generate → a
  block-level editor over a live HTML preview. Edit any minyan time, remove/add
  lines, add/remove notes; each line shows its source (rule / override / manual)
  with Revert-to-calculated. **"+ Add line"** opens an inline form (label, time,
  section, and — on week blocks — an optional day qualifier) to add a one-off
  custom minyan to a specific block. Zman-anchored edits that cross the halachic
  bound warn (never block). Multi-page A4 preview with zoom / fit-width; edits
  are scoped per block, so a change on one week never leaks to another.
- **School holidays (0.10.0)**: tick-boxes under each week's heading, in the
  dashboard and on the clergy generator, mark which of Mon.–Fri. are school
  holidays; the engine prints the 9:15am Shacharis on those days. Stored with
  the sheet's line edits under the reserved id `week:<sunday>|school_holidays`,
  so a saved week carries its setting to the public pages and to anyone who
  opens that week in the generator.
- **Clergy generator edits (0.11.0)**: `[ttcc_generator]` can save. Edits are
  kept per week (table `ttcc_week_edits`, with the 10 previous versions), and
  whoever opens that week starts from them. They show on the generator page only,
  not on the public week pages or screens. Whoever may use the page may save:
  restrict it under Settings if the page is public. Weekday tefillos are edited
  by day (`public/js/day-times.js`, tests in `wp-plugin/tests/`), and
  Regular / Holiday switches every week on the sheet at once. Needs a sheet
  service that knows `day_spec` overrides: deploy the service first.
- **Clergy generator redesign (0.12.0)**: opens on the week's parsha, what is
  different about it, and one button to copy the tall image; changing a time and setting up
  the sheet are screens of their own (beside the sheet when there is room).
  Previews are drawn in the browser from the sheet's HTML with the service's own
  canvas CSS (`public/js/share-canvas.js`, a copy of `_canvas_css()` in
  `service/raster.py`: `wp-plugin/tests/share-canvas.test.js` fails if they
  drift), and the weeks either side are fetched ahead. Images can be
  copied to the clipboard, downloaded or, on phones, shared. No change to saved data, routes or the service. The
  `eyebrow` shortcode attribute is gone and `title` is now for screen readers.
- **Design + style presets**: per-sheet layout (classic / modern), per-type
  fonts, sizes and justification (header / subheader / content), logo + logo
  size (modern). Save a design as a named **preset**, apply it to any sheet, and
  mark one as the default for new sheets.
- **Archive**: saved sheets; edit/regenerate/export. Each row stores the engine
  version it was generated with.
- **Schedule profiles**: edit the seasonal minyan sets and note templates. Use
  **"Add a recurring minyan"** to append a fixed-time davening line to a schedule
  so it appears on every sheet that schedule covers (the full set is still
  editable as JSON below; reset restores the engine defaults).
- **Settings**: sheet-service URL + token, service health, piSignage URL.
- **Public surfaces**:
  - `[ttcc_week]` — current-week widget (auto-rolls), embeddable on any Elementor page.
  - `[ttcc_browse]` — browse any week (read-only; editing stays in wp-admin).
  - `[ttcc_week]`, `[ttcc_browse]` and the weekly signage page apply the
    dashboard edits (line overrides + note edits) of the most-recently-updated
    saved sheet overlapping the displayed week, so the public pages match the
    edited sheet; re-saving a sheet takes effect on the next page load. The
    Shabbos highlights surfaces below stay rule-generated.
  - `[ttcc_shabbos]` — Shabbos & Yom Tov times banner (candle lighting,
    Shabbos/Yom Tov ends, fast begin/end) with Prev / This Week / Next /
    jump-to-date navigation. Attributes: `location="Bondi · Sydney NSW"`,
    `footer="..."`, `nav="no"` (hide the navigation). Data comes from the
    engine's `/highlights` endpoint — the identical assembled times as the
    printed sheet, never Hebcal or a client-side calculation.
  - piSignage page at `/ttcc-signage/<slug>/` — current week, large-type, auto-refresh.
    The half-hourly refresh timer is registered once per Window (0.9.1): the
    swapped-in document re-runs the same script, and Chromium keeps the old
    Window's timers across `document.open()`, so each swap used to add another
    live timer and the screen's requests doubled every half hour.
  - piSignage Shabbos screen at `/ttcc-signage/<slug>/shabbos/` — portrait
    (1080×1920-first) large-type screen with the same highlights data plus a
    live clock (site timezone). Non-interactive; re-fetches every 3 hours,
    retries every 5 minutes after a failure, and keeps the last-good times on
    screen through an outage. Both URLs show on the Settings page.
  - `GET /wp-json/ttcc/v1/shabbos-times[?week=YYYY-MM-DD]` — the public
    read-only JSON behind both (server-cached per week, ±2-year window).
- **Exports**: PDF, PNG (3:4 portrait social), optional .docx — streamed from the service.

## Install

1. Deploy and run the sheet service (`../../service/README.md`).
2. Copy `ttcc-zmanim/` into `wp-content/plugins/` (or zip and upload) and activate.
   Activation creates the tables, grants `manage_ttcc_timesheets` to administrators,
   and registers the signage rewrite.
3. In `Timesheets → Settings`, set the service URL + token; confirm the health banner is green.
4. Open `Timesheets → Schedule profiles` once to seed the active profile set from the engine defaults.

## Architecture / storage

- Custom tables: `{prefix}ttcc_timesheets` (range, blocks snapshot, overrides,
  `engine_version`, export history) and `{prefix}ttcc_profile_sets` (active
  profiles + notes JSON). Mirrors the `Timesheet` model in `engine/rules.py`.
- Line edits go through the engine's override mechanism (keyed by `rule_id`);
  block-note edits are applied plugin-side to the generated doc before rendering
  (`class-ttcc-sheet.php`), because notes are not engine lines.
- The service token is only ever sent server-side (bearer token); it never
  reaches the browser. All admin routes require `manage_ttcc_timesheets` and the
  REST nonce; public surfaces are read-only and cached with a last-good fallback.

## Degraded mode

If the service is unreachable, the dashboard health banner turns red and
Generate/preview/export are disabled; edits already loaded stay editable and
save. Public pages serve the cached last-good HTML.

## Note

Two halachic gates remain open before production use (Rov's written sign-off on
the recovered definitions; chabad.org's exact Sydney coordinate). They don't
block building or staging, but no sheet is used in production until both land.

## Bundles for the TT Luach (0.9.0)

The two signage screens are also published as downloadable bundles for the
shul's TT Luach (a Windows display app that keeps working offline), listed in
the display plugin's luach feed (`notapelican/ttcc-display`, `docs/luach-feed.md`):

- `/ttcc-signage/<slug>/bundle/sheet.zip` — a small loader plus
  `sheets/index.json` and `sheets/<sunday>.html` for this week and the next
  two (the signage HTML exactly as the wall shows it). The loader picks the
  week by the device's date in the site timezone.
- `/ttcc-signage/<slug>/bundle/shabbos.zip` — the Shabbos & Yom Tov board
  with its style and script as files (no web fonts), reading
  `weeks/index.json` and `weeks/<sunday>.json` (the public `shabbos-times`
  JSON) the same way.

The dated files are served at `/ttcc-signage/<slug>/sheets/…` and
`/ttcc-signage/<slug>/weeks/…` for the luach to refresh, slug-gated like the
screens. Also in 0.9.0: the live sheet screen re-fetches itself every half
hour and swaps the document only on success (a `<meta refresh>` used to strand
it on the browser's error page during an outage), and the Shabbos board's
last-good copy is kept per week, so a Saturday-night rollover during an
outage no longer shows the previous week.
