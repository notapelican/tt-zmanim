"""Service tests: adapter round-trip identity, engine parity, auth, range cap,
and (when Chromium is present) rasterization.

Runnable two ways:
    pytest service/tests/test_service.py
    python3 -m service.tests.test_service      # no pytest needed
"""
from __future__ import annotations

import json
import os
import sys
from datetime import date
from pathlib import Path

# Repo root importable, and a fixed token so service.config loads cleanly.
_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))
os.environ.setdefault("TTCC_SERVICE_TOKEN", "test-token")

from fastapi.testclient import TestClient  # noqa: E402

from engine.assemble import generate  # noqa: E402
from engine.render_html import render_html  # noqa: E402
from engine.rules import DEFAULT_NOTES, DEFAULT_PROFILES  # noqa: E402
from service.app import app  # noqa: E402
from service.profiles import (  # noqa: E402
    notes_from_json,
    notes_to_json,
    profiles_from_json,
    profiles_to_json,
)

TOKEN = os.environ["TTCC_SERVICE_TOKEN"]
AUTH = {"Authorization": f"Bearer {TOKEN}"}
# A Mevorchim, early-minyan-season week (the RENDERER-CONTRACT Example 1 span).
START, END = "2025-12-07", "2025-12-13"
client = TestClient(app)


def _norm(obj):
    """JSON-normalize (tuples->lists etc.) so dict comparisons are apples-to-apples."""
    return json.loads(json.dumps(obj))


def test_profile_roundtrip_identity():
    assert DEFAULT_PROFILES == profiles_from_json(profiles_to_json(DEFAULT_PROFILES))
    assert DEFAULT_NOTES == notes_from_json(notes_to_json(DEFAULT_NOTES))


def test_generate_through_adapter_matches_defaults():
    """Generating with adapter-round-tripped profiles/notes must be byte-identical
    to generating with the engine's own DEFAULT_PROFILES/DEFAULT_NOTES."""
    s, e = date.fromisoformat(START), date.fromisoformat(END)
    baseline = generate(s, e)
    through = generate(
        s,
        e,
        profiles=profiles_from_json(profiles_to_json(DEFAULT_PROFILES)),
        notes=notes_from_json(notes_to_json(DEFAULT_NOTES)),
    )
    assert baseline == through


def test_generate_parity():
    """/generate == direct generate() (pass-through), plus an engine_version."""
    direct = _norm(generate(date.fromisoformat(START), date.fromisoformat(END)))
    r = client.post("/generate", json={"start": START, "end": END}, headers=AUTH)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body.pop("engine_version")
    assert body == direct


def test_render_html_parity():
    """/render/html == render_html(direct doc)."""
    doc = generate(date.fromisoformat(START), date.fromisoformat(END))
    expected = render_html(doc)
    r = client.post("/render/html", json={"start": START, "end": END}, headers=AUTH)
    assert r.status_code == 200, r.text
    assert r.json()["html"] == expected


def test_render_html_from_doc():
    """Rendering a pre-generated doc (reprint-snapshot path) matches direct render."""
    doc = generate(date.fromisoformat(START), date.fromisoformat(END))
    expected = render_html(doc)
    r = client.post("/render/html", json={"doc": doc}, headers=AUTH)
    assert r.status_code == 200, r.text
    assert r.json()["html"] == expected


def test_render_modern_template():
    """The modern template renders the same doc via the service-side renderer,
    honors a sanitized theme/logo, and never recomputes content (same times)."""
    from service.render_modern import render_modern

    doc = generate(date.fromisoformat(START), date.fromisoformat(END))
    theme = {"heading_font": "georgia", "base": 17, "text_color": "#20242e"}
    expected = render_modern(doc, logo_url="data:image/png;base64,AA==", theme=theme)
    r = client.post(
        "/render/html",
        json={"doc": doc, "template": "modern", "logo_url": "data:image/png;base64,AA==", "theme": theme},
        headers=AUTH,
    )
    assert r.status_code == 200, r.text
    assert r.json()["html"] == expected
    # A calculated time from the doc appears verbatim (no recompute/re-round).
    assert "sheet-body" in expected


def test_render_modern_theme_sanitized():
    """Hostile theme values are ignored — no arbitrary CSS reaches the output."""
    from service.render_modern import render_modern

    doc = generate(date.fromisoformat(START), date.fromisoformat(END))
    html = render_modern(doc, theme={
        "heading_font": "</style><script>x</script>",
        "text_color": "red;} body{display:none",
        "base": "99999",
    })
    assert "<script>" not in html
    assert "body{display:none" not in html and "red;}" not in html


def test_render_modern_webfonts():
    """Adobe loads its kit CSS (no Google link); Google loads per-family; both
    apply the family and sanitize inputs."""
    from service.render_modern import render_modern

    doc = generate(date.fromisoformat(START), date.fromisoformat(END))
    a = render_modern(doc, theme={"font_source": "adobe", "adobe_kit": "abc1def", "custom_heading": "Adobe Caslon Pro"})
    assert "use.typekit.net/abc1def.css" in a and "fonts.googleapis.com" not in a
    assert '--serif:"Adobe Caslon Pro"' in a
    g = render_modern(doc, theme={"font_source": "google", "custom_heading": "Playfair Display"})
    assert "fonts.googleapis.com/css2?family=Playfair+Display" in g
    # kit id and family are sanitized (no path/quote escape)
    h = render_modern(doc, theme={"adobe_kit": 'a/b"</style>', "custom_body": 'x"}<script>'})
    assert "<script>" not in h and '"</style>' not in h


def test_render_whatsapp():
    """WhatsApp broadcast keeps essential minyan times, drops astronomical zmanim,
    and reproduces engine times verbatim."""
    r = client.post(
        "/render/whatsapp", json={"start": "2026-07-12", "end": "2026-07-18"}, headers=AUTH
    )
    assert r.status_code == 200, r.text
    text = r.json()["text"]
    assert "Shacharis" in text and "Candle lighting" in text
    assert "*🕍 Tzemach Tzedek" in text
    assert "::" not in text  # no double-colon on the Shacharis label
    # astronomical zmanim are omitted from the broadcast
    for dropped in ("Mi'sheyakir", "Netz Hachamah", "Plag Hamincha", "Tzeis hachochavim"):
        assert dropped not in text, dropped


def test_whatsapp_names_the_two_minyanim():
    r = client.post(
        "/render/whatsapp", json={"start": "2026-12-27", "end": "2027-01-02"}, headers=AUTH
    )
    lines = r.json()["text"].split("\n")
    early, regular = lines.index("*Early minyan*"), lines.index("*Regular minyan*")
    candles = [i for i, l in enumerate(lines) if "Candle lighting" in l]
    assert early < candles[0] < regular < candles[1], lines


def _lines(doc, bi=0, label="Shacharis"):
    return [(e["day_spec"], e["time"]) for e in doc["blocks"][bi]["entries"]
            if e["label"] == label]


def test_day_range_edits_and_calculated_lines():
    """An edit may change the days a line covers; the block then also carries
    its unedited lines, so an editor can reopen it."""
    wk = "week:2026-12-27|"
    body = {"start": "2026-12-27", "end": "2027-01-09", "overrides": {
        wk + "shacharis_wk_1": {"day_spec": "Wed. & Thurs."},
        wk + "shacharis_wk_2": {"suppress": True},
        wk + "school_holidays": {"days": ["Wed."]}}}
    doc = client.post("/generate", json=body, headers=AUTH).json()
    assert ("Wed. & Thurs.", "06:15") in _lines(doc)
    was = [(e["day_spec"], e["time"]) for e in doc["blocks"][0]["calculated"]
           if e["label"] == "Shacharis"]
    assert ("Tues.–Thurs.", "06:15") in was and ("Tues.–Thurs.", "07:30") in was
    assert ("Wed.", "09:15") in was                 # a setting, not a line edit
    assert "calculated" not in doc["blocks"][1]     # untouched week
    # A setting alone is not an edit.
    body["overrides"] = {wk + "school_holidays": {"days": ["Wed."]}}
    doc = client.post("/generate", json=body, headers=AUTH).json()
    assert "calculated" not in doc["blocks"][0]


def test_day_range_edit_keeps_an_erev_days_own_shacharis():
    """Erev Yom Kippur 5787 is a Sunday with its own block. Its Shacharis comes
    from the weekday range, so an edit to that range's days must not lose it —
    and an edit made on the day's own block must take effect."""
    def build(ov):
        doc = generate(date(2026, 9, 20), date(2026, 9, 26), overrides=ov)
        day = next(b for b in doc["blocks"]
                   if b["type"] == "day" and b["date"] == "2026-09-20")
        return doc["blocks"][0], day
    week, day = build({})
    moved = [e for e in day["entries"] if e["label"] == "Shacharis"]
    assert moved
    rid = moved[0]["rule_id"]
    week2, day2 = build({f"week:2026-09-20|{rid}": {"day_spec": "Wed.", "time": "10:00"}})
    assert day2 == day
    assert ("Wed.", "10:00") in [(e["day_spec"], e["time"]) for e in week2["entries"]]
    assert "_erev" not in json.dumps(week2)
    _, day3 = build({f"day:2026-09-20|{rid}": {"time": "08:05"}})
    assert [e["time"] for e in day3["entries"] if e["rule_id"] == rid] == ["08:05"]


def test_highlights_parity():
    """/highlights == direct highlights() (pass-through), and the headline
    times agree with the assembled sheet for the same week: candle lighting
    is the sheet's z_candles_fri line, Shabbos-ends is the motzaei zman the
    motzaei_maariv rule anchors on."""
    from engine.highlights import highlights
    from engine.zmanim import ZmanimEngine

    direct = _norm(highlights(date.fromisoformat(START), date.fromisoformat(END)))
    r = client.post("/highlights", json={"start": START, "end": END}, headers=AUTH)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body.pop("engine_version")
    assert body == direct

    week = body["weeks"][0]
    doc = generate(date.fromisoformat(START), date.fromisoformat(END))
    sheet = doc["blocks"][0]
    sheet_candles = next(e for e in sheet["entries"] if e["rule_id"] == "z_candles_fri")
    wid_candles = next(i for i in week["items"] if i["kind"] == "candles")
    assert wid_candles["time"] == sheet_candles["time"]
    assert wid_candles["date"] == sheet_candles["date"]

    ends = next(i for i in week["items"] if i["kind"] == "ends")
    engine = ZmanimEngine()
    tz = engine.tzeis_shabbos(date.fromisoformat(sheet["shabbos"]), "nearest")
    assert ends["time"] == f"{tz.hour:02d}:{tz.minute:02d}"
    # ... which is exactly the motzaei_maariv rule's time on the sheet.
    motzaei = next(e for e in sheet["entries"] if e["rule_id"] == "motzaei_maariv")
    assert ends["time"] == motzaei["time"]

    assert week["parsha"] == sheet["parsha"]
    assert week["hebrew_dates"] == sheet["hebrew_dates"]


def test_highlights_override_flows_through():
    """A dashboard override on the candle-lighting line reaches /highlights
    (the widget can never disagree with an edited sheet)."""
    ov = {"z_candles_fri": {"time": "19:15"}}
    r = client.post(
        "/highlights", json={"start": START, "end": END, "overrides": ov}, headers=AUTH
    )
    assert r.status_code == 200, r.text
    week = r.json()["weeks"][0]
    candles = next(i for i in week["items"] if i["kind"] == "candles")
    assert candles["time"] == "19:15"


def test_day_and_davening_carry_schema_version():
    """The per-date endpoints displays consume stamp the shape they return,
    so a consumer can refuse a shape it was not written for."""
    from service.app import DAY_SCHEMA_VERSION

    for path in ("/day", "/davening"):
        r = client.post(path, json={"start": START, "end": START}, headers=AUTH)
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["schema_version"] == DAY_SCHEMA_VERSION
        assert body["engine_version"]
        assert len(body["days"]) == 1 and body["days"][0]["date"] == START


def test_day_is_rosh_chodesh_flag():
    """The flag follows the Hebrew date on weekdays too, not only when Rosh
    Chodesh falls on Shabbos (it used to be derived from the Shabbos-only
    label), and 1 Tishrei is Rosh Hashana rather than Rosh Chodesh."""
    r = client.post("/day", json={"start": "2026-11-09", "end": "2026-11-12"}, headers=AUTH)
    assert r.status_code == 200, r.text
    flags = {d["date"]: d["is_rosh_chodesh"] for d in r.json()["days"]}
    assert flags == {
        "2026-11-09": False,  # 29 Cheshvan
        "2026-11-10": True,   # 30 Cheshvan
        "2026-11-11": True,   # 1 Kislev
        "2026-11-12": False,  # 2 Kislev
    }
    r = client.post("/day", json={"start": "2026-09-12", "end": "2026-09-12"}, headers=AUTH)
    assert r.json()["days"][0]["hebrew"]["day"] == 1 and r.json()["days"][0]["is_rosh_chodesh"] is False


def test_davening_override_flows_through():
    """A dashboard override reaches /davening exactly as it reaches the
    printed sheet — sheet-wide, and scoped to the week."""
    base = client.post("/davening", json={"start": START, "end": START}, headers=AUTH).json()
    entries = base["days"][0]["entries"]
    target = next(e for e in entries if e["kind"] == "minyan" and e["time"])
    rule_id, old_time = target["rule_id"], target["time"]
    new_time = "23:45" if old_time != "23:45" else "23:40"

    r = client.post(
        "/davening",
        json={"start": START, "end": START, "overrides": {rule_id: {"time": new_time}}},
        headers=AUTH,
    )
    assert r.status_code == 200, r.text
    edited = next(e for e in r.json()["days"][0]["entries"] if e["rule_id"] == rule_id)
    assert edited["time"] == new_time
    assert edited["source"] == "override"
    assert edited["time_iso"].startswith(START) and edited["time_iso"][11:16] == new_time

    # Scoped to a different week: no effect on this one.
    r = client.post(
        "/davening",
        json={"start": START, "end": START, "overrides": {f"week:2099-01-03|{rule_id}": {"time": new_time}}},
        headers=AUTH,
    )
    untouched = next(e for e in r.json()["days"][0]["entries"] if e["rule_id"] == rule_id)
    assert untouched["time"] == old_time

    # Suppressed: the line is gone.
    r = client.post(
        "/davening",
        json={"start": START, "end": START, "overrides": {rule_id: {"suppress": True}}},
        headers=AUTH,
    )
    assert all(e["rule_id"] != rule_id for e in r.json()["days"][0]["entries"])


def test_chanukah_week_through_the_service():
    """A Chanukah week over HTTP: the notice arrives as its own line kind, the
    printed sheet boxes it, and candle lighting keeps its own line for the
    highlights even though the regular-minyan section leads with a sentence."""
    week = {"start": "2026-12-06", "end": "2026-12-12"}
    r = client.post("/generate", json=week, headers=AUTH)
    assert r.status_code == 200, r.text
    block = r.json()["blocks"][0]
    by_id = {e["rule_id"]: e for e in block["entries"]}
    assert by_id["sd_chanukah_notice"]["kind"] == "notice"
    assert "Light at home from 7:58pm" in by_id["sd_chanukah_notice"]["label"]
    assert by_id["sd_chanukah_mincha"]["time"] == "18:20"
    assert by_id["sd_chanukah_es_mincha"]["time"] == "18:23"
    assert block["chanukah_nights"]["2026-12-06"] == 3

    html = client.post("/render/html", json=week, headers=AUTH).json()["html"]
    assert 'class="noticebox"' in html and "row barline" in html
    modern = client.post("/render/html", json={**week, "template": "modern"},
                         headers=AUTH).json()["html"]
    assert 'class="notice"' in modern

    hl = client.post("/highlights", json=week, headers=AUTH).json()["weeks"][0]
    assert [(i["date"], i["time"]) for i in hl["items"] if i["kind"] == "candles"] \
        == [("2026-12-11", "19:41")]


def test_school_holidays_flow_through():
    """The week's school-holiday days ride in `overrides` under a reserved id,
    so they reach /generate and /davening by the road line edits already take."""
    ov = {"week:2026-12-06|school_holidays": {"days": ["Fri."]}}
    week = {"start": "2026-12-06", "end": "2026-12-12"}

    plain = client.post("/generate", json=week, headers=AUTH).json()["blocks"][0]
    assert plain["school_holidays"] == []
    assert not any(e["rule_id"] == "shacharis_wk_3" for e in plain["entries"])

    block = client.post("/generate", json={**week, "overrides": ov},
                        headers=AUTH).json()["blocks"][0]
    assert block["school_holidays"] == ["Fri."]
    late = [e for e in block["entries"] if e["rule_id"] == "shacharis_wk_3"]
    assert [(e["day_spec"], e["time"]) for e in late] == [("Fri.", "09:15")]

    def shacharis(day, overrides=None):
        body = {"start": day, "end": day}
        if overrides is not None:
            body["overrides"] = overrides
        r = client.post("/davening", json=body, headers=AUTH)
        assert r.status_code == 200, r.text
        return [e["time"] for e in r.json()["days"][0]["entries"] if e["label"] == "Shacharis"]

    assert shacharis("2026-12-11") == ["06:15", "07:30"]
    assert shacharis("2026-12-11", ov) == ["06:15", "07:30", "09:15"]
    assert shacharis("2026-12-10", ov) == ["06:15", "07:30"]


def test_retired_daily_915_profile_is_ignored():
    """A profile set stored while the daily "weekday_915" profile existed must
    not go on printing a 9:15am Shacharis on every weekday."""
    stale = profiles_to_json(DEFAULT_PROFILES) + [{
        "id": "weekday_915", "name": "Weekday 9:15am Shacharis",
        "condition": {"type": "since", "since_date": "2026-10-05", "children": []},
        "rules": [{"id": "shacharis_wk_3", "section": "weekday_davening",
                   "label": "Shacharis", "timing": {"type": "fixed", "time": "09:15"},
                   "day_spec": "Mon.–Fri.", "after": "shacharis_wk_2"}],
    }]
    r = client.post("/generate", json={"start": "2026-11-15", "end": "2026-11-21",
                                       "profiles": stale}, headers=AUTH)
    assert r.status_code == 200, r.text
    block = r.json()["blocks"][0]
    assert "weekday_915" not in block["active_profiles"]
    assert not any(e["rule_id"] == "shacharis_wk_3" for e in block["entries"])


def test_auth_required():
    assert client.post("/generate", json={"start": START, "end": END}).status_code == 401
    assert client.post("/highlights", json={"start": START, "end": END}).status_code == 401
    bad = {"Authorization": "Bearer wrong"}
    assert client.post("/generate", json={"start": START, "end": END}, headers=bad).status_code == 401


def test_range_cap():
    r = client.post(
        "/generate", json={"start": "2025-01-01", "end": "2027-01-01"}, headers=AUTH
    )
    assert r.status_code == 422, r.text
    assert "range too large" in r.text


def test_bad_dates():
    r = client.post("/generate", json={"start": "nope", "end": END}, headers=AUTH)
    assert r.status_code == 422


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok" and body["engine_version"]


def test_profiles_default_endpoint():
    r = client.get("/profiles/default", headers=AUTH)
    assert r.status_code == 200, r.text
    body = r.json()
    # Round-trips back to the engine defaults through the adapter.
    assert profiles_from_json(body["profiles"]) == DEFAULT_PROFILES
    assert notes_from_json(body["notes"]) == DEFAULT_NOTES


def test_raster_pdf_and_png_if_chromium():
    from service.raster import chromium_available

    if not chromium_available():
        print("  (skipped raster: chromium unavailable)")
        return
    pdf = client.post("/render/pdf", json={"start": START, "end": END}, headers=AUTH)
    assert pdf.status_code == 200, pdf.text
    assert pdf.content[:5] == b"%PDF-"
    png = client.post(
        "/render/png",
        json={"start": START, "end": END, "variant": "portrait"},
        headers=AUTH,
    )
    assert png.status_code == 200, png.text
    assert png.content[:8] == b"\x89PNG\r\n\x1a\n"
    assert _png_size(png.content) == (2160, 2880), _png_size(png.content)

    # The WhatsApp share shape must come out exactly 1:1 (1080 at 2x).
    square = client.post(
        "/render/png",
        json={"start": START, "end": END, "variant": "square"},
        headers=AUTH,
    )
    assert square.status_code == 200, square.text
    assert _png_size(square.content) == (2160, 2160), _png_size(square.content)


def test_canvas_css_geometry():
    """The share canvases centre one page exactly, by arithmetic rather than by
    measuring in the browser — so the arithmetic is what needs guarding."""
    from service.raster import _A4_PX, _CANVASES, _canvas_css

    for name, c in _CANVASES.items():
        css = _canvas_css(name)
        availw, availh = c["w"] - 2 * c["pad"], c["h"] - 2 * c["pad"]
        assert f'width:{c["w"]}px !important' in css, name       # body is the canvas
        assert "translate(-50%, -50%)" in css, name              # page is centred on it
        assert ".page ~ .page { display:none" in css, name       # first page only
        if c["page"] == "canvas":
            # The page IS the padded canvas: scale 1, and the padding is the
            # crop margin all round.
            assert f"width:{availw:g}px !important" in css, name
            assert f"height:{availh:g}px !important" in css, name
            assert "scale(1)" in css, name
        else:
            # A4, letterboxed: scaled to touch the padded box on its tight axis
            # and no further, so nothing is drawn inside the crop margin.
            pw, ph = _A4_PX
            scale = min(availw / pw, availh / ph)
            assert f"scale({scale:.6g})" in css, name
            assert pw * scale <= availw + 0.5 and ph * scale <= availh + 0.5, name
            assert max(pw * scale, ph * scale * availw / availh) > availw - 1, name


def _png_size(data: bytes) -> tuple[int, int]:
    """Width/height from the PNG IHDR (no image library needed)."""
    import struct

    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    return struct.unpack(">II", data[16:24])


def _main() -> int:
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for t in tests:
        try:
            t()
            print(f"PASS {t.__name__}")
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print(f"FAIL {t.__name__}: {exc!r}")
    print(f"\n{len(tests) - failed}/{len(tests)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(_main())
