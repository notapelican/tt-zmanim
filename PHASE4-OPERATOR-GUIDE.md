# Phase 4 — operator guide (TTCC Zmanim Timesheets)

One page for whoever runs the sheets each week. Architecture: a small Python
**sheet service** (wraps the fixture-validated engine, owns Chromium) runs off
SiteGround; the **WordPress plugin** on ttcc.org.au calls it. Halachic times are
always the engine's — the plugin never recomputes them.

## ⛔ Before production use — two halachic gates (not yet closed)

No sheet goes out to the public until **both** land (see `README.md`):

1. **The Rov's written sign-off** on the recovered zmanim definitions (esp. the
   8.4° motzaei-Shabbos/YT tzeis) and the confirmed errata.
2. **chabad.org's exact Sydney coordinate/elevation** pasted into
   `engine/zmanim.py` (currently fit-derived; source of the ±1-minute residuals).

Staging and review are fine now; distribution is not.

## Deploy

**Sheet service** (once, on a small host off SiteGround — a ~$5/mo VPS or a
container PaaS):
```sh
docker build -f service/Dockerfile -t ttcc-sheet-service .
docker run -d --restart=unless-stopped -e TTCC_SERVICE_TOKEN='<long-random-secret>' \
  -p 8000:8000 ttcc-sheet-service
```
Put it behind HTTPS (reverse proxy / the PaaS's TLS). Confirm `GET /health`
returns `{"status":"ok", ... "chromium":true}`.

**Plugin** (on ttcc.org.au): copy `wp-plugin/ttcc-zmanim/` into
`wp-content/plugins/` and activate. Then `Timesheets → Settings`: set the
service URL and the same token; the banner should go green (and show Chromium
available). Open `Timesheets → Schedule profiles` once to seed the schedule from
the engine defaults.

After the first install the plugin updates **over the air**: add a GitHub
read-only token in `Timesheets → Settings → GitHub update token`, and thereafter
new releases appear as one-click updates on the Plugins screen — no more
zip/upload. Cutting a release is a tag push; see `RELEASING.md`.

## Weekly workflow

1. `Timesheets → Dashboard`. Pick the week's Sunday (and end date for a
   multi-week sheet), press **Generate**.
2. Edit in the left panel; the right panel previews live with page-boundary
   guides so you can see it fit. Minyan times are editable; astronomical times
   (blue "zman" badge) are not. A ⚠ appears if an edit crosses a halachic bound
   — allowed, but check. **Revert** returns a line to the calculated value.
3. Add/remove lines and notes as needed. Give it a **Title**, set status, **Save**.
   - **School holidays** (the tick-boxes under each week's heading): tick the
     weekdays school is out and that week prints the 9:15am Shacharis on those
     days — "Mon.–Thurs. 6:15am & 7:30am; Fri. 6:15am, 7:30am & 9:15am". **All
     week** ticks all five. Nothing is ticked by default: term dates are not
     something the generator can know, so this is set per sheet and saved with
     it. Public holidays, Chol HaMoed and 11–21 Tishrei need no ticking — the
     9:15am is already there.
   - **Chanukah** needs nothing from you: the yellow notice, "Mincha and
     Chanukah candles in shule", the 9:00pm Maariv, the single Friday Mincha
     and the lighting order for both Friday minyanim are generated. Every one
     of those lines can still be edited or removed like any other (e.g. a
     Sunday whose time is not settled: remove or retime that line by hand).
4. **Export**: PDF (print), PNG square (a 1:1 2160×2160 WhatsApp image — the
   shape WhatsApp shows in full, padded so a crop cannot clip a time), PNG
   portrait (3:4 for social/screens), or Word. Both images cover the first
   printed sheet; see **Share images** below for what they look like.
5. Past sheets live in **Archive** (edit/regenerate/re-export). Each records the
   engine version it was made with — regenerating after an engine update may
   change times; the stored snapshot reprints exactly as approved.

## Clergy self-service page

Put `[ttcc_generator]` on a normal page and any clergy member can produce a
sheet themselves — no wp-admin login, no styling decisions:

1. The page opens on this week: its parsha, **Different this week** (public
   holidays, fasts, Yom Tov, Rosh Chodesh, notes, changes made by hand) and the
   sheet itself. The arrows move a week; tap the dates to start from any day.
2. **Copy tall image** puts the picture on the clipboard, ready to paste into a
   chat. The button follows the preview: switch it to Square to copy that, or to
   A4 to download the PDF. **Download**, **Share** (phones), the WhatsApp text
   and the other formats are beside it, or on a phone under **Other ways to
   send**. A browser that cannot copy pictures downloads them instead. When a
   range fills more than one printed sheet the page says so: the images show the
   first, the PDF has them all.
3. **Change a time**, or tap a time on the sheet. Pick **All days** or one day,
   then step the time or press it to type. **Add a time**, **No minyan**,
   **Hide this line** (it moves to "Hidden lines" so it can come back) and
   **Back to calculated** are there too. **The rest of the sheet** at the foot
   has school holidays, **Add a line** and **Notes**. Astronomical times cannot
   be changed, so they are not listed.
4. **Set up sheet**: weeks (1 to 6), Regular or Holiday minyanim (Holiday adds
   the 9:15am Shacharis, Mon. to Fri.), Weekly or One page, and Classic or
   Modern. That is the only styling choice: the rest comes from the default
   style preset, otherwise `Settings → Modern layout defaults`.
5. **Save changes** keeps the edits for whoever opens that week next. **Saved
   weeks** lists them, and **Earlier versions** at the foot of a week's changes
   brings back one of its last 10. Until you save, changes are yours alone, but
   what you send does include them. Saved changes stay on this page: they do not
   alter the website or the screens.
6. **Tall / Square / A4** above the sheet switches the preview. It is laid out
   exactly as the finished image is, without waiting for one to be made.

Sheets on this page always **fill their page**: the design comes from the house
preset, but content sizing is forced to Fill, so the block is scaled up
uniformly — same fonts, same proportions — until it reaches the page. A preset
saved in `Fixed size` mode would otherwise print at its base font size and end
halfway down, which reads as dead paper on the PDF and a half-empty WhatsApp
image. (The dashboard keeps its Fixed option for an operator who wants it.)
In a wide space the controls sit to the **left** of the sheet and the whole
sheet is kept inside the window, so its foot (where the Shabbos times are) is
never cut off. Use &minus;/+ to go in closer; the percentage between them fits it
again. In a narrow space or on a phone, one screen shows at a time.

The page never writes to the archive: edits made there are for that page
only, and are lost on reload unless saved. Any corrections **you** saved in the dashboard for those
weeks are applied first, so a clergy member's sheet matches what the shul
published. Requests are capped at 6 weeks and rate-limited per visitor;
`Settings → Clergy generator` can restrict the page to signed-in users (or turn
it off), and unedited sheets are cached for 30 minutes so browsing weeks is
cheap.

## Share images (square 1:1 and tall 3:4)

Both come out of the same renderer as the PDF — same house layout, same fonts,
same section bars, same margins. What changes is the shape of the paper:

- **Square 1:1** puts the sheet on a *square page*. A week's rows are wide and
  short, so a square sheet is the natural shape for them; letterboxing the A4
  page into a square instead would spend a third of the frame on white bars and
  leave the type ~40% smaller. Two weeks land as two full-height columns and
  three or four as a 2×2 grid — exactly what the printed layout does with them —
  so the whole 4-week range still fits one readable square.
- **Tall 3:4** keeps the A4 page and centres it. A4 is 1:1.41 against the
  canvas's 1:1.33, so the bars cost almost nothing. Two weeks stack one above
  the other rather than standing side by side: half a tall frame's width starves
  the rows.

Both are padded so nothing is drawn near an edge — a centre-ward crop, or a
circular avatar crop, only ever eats white — and the page is centred on the
canvas exactly.

Content is scaled up to fill the frame, and it stops at the point where a row
would run out of room for its label; whatever height is left over is then split
above and below, so a light week reads as a centred sheet rather than one pinned
to the top. (The same rule now governs the A4 preview and PDF, where it also
stops a dense two-column page from spilling a time off the edge of its column.)

## Public surfaces

- Current-week widget: put `[ttcc_week]` on any page/Elementor block.
- Browse page: `[ttcc_browse]` (read-only).
- Shabbos & Yom Tov banner: `[ttcc_shabbos]`.
- Clergy generator: `[ttcc_generator]` (see above).
- piSignage: the URL shown on the Settings page (`/ttcc-signage/<slug>/`) — the
  current week's sheet, sized to whatever panel it is on. There is nothing to
  configure per screen: the sheet is laid out to fill the display, so the same
  URL suits a screen hung portrait or landscape, 1080p or 4K, at the largest
  type that fits. Portrait gets you more of it; a landscape panel puts the
  week's times in long lines. It reloads every 30 minutes, which is also how it
  rolls over to the next week. A week that needs more than one sheet (Sukkos,
  where the yom-tov days push it past four blocks) cycles through them every
  20 seconds.
- piSignage, Shabbos screen: `/ttcc-signage/<slug>/shabbos/` — the dark
  large-type Shabbos & Yom Tov board, self-refreshing. Built for the screen
  rather than derived from the sheet, so it sizes itself.

### Checking a screen without waiting for the week

Both signage screens can be previewed for any week at `/ttcc-signage/preview/`
— the same renderers, handed a week instead of "now", so what you see is what
will hang up. It is admin-only (the `manage_ttcc_timesheets` capability plus a
nonce), so the link is not one you can paste to someone; open it from the
display plugin's **Display → Preview** page, which offers both screens beside
its own and gives you the date box, the panel orientation and the jump list of
the coming yomim tovim.

The sheet screen shows a week, so the time of day changes nothing on it; on the
Shabbos board it sets the clock in the corner. Neither preview writes to the
cache a live screen reads, and neither falls back to the last-good copy — a
week that cannot be rendered says so rather than quietly showing you a
different one.

## If the service is down

The dashboard banner turns red and Generate/preview/export are disabled; edits
you already have stay editable and save. Public pages keep serving the last
good copy. Restart the service container; the banner returns to green on the
next 30-second poll.

## Guardrails

- `engine/` and `phase0/fixtures/` are never modified by Phase 4. The three
  golden regressions must stay green after any change:
  `python3 engine/validate.py && python3 engine/validate_luach.py && python3 engine/validate_rules.py`.
- The service token is the only shared secret; rotate it by updating both the
  container env and the plugin Settings.
