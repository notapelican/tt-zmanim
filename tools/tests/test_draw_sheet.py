"""The drawn image has to hold every kind of week, with nothing off the page."""
import io
from datetime import date, timedelta

import pytest
from PIL import Image, ImageChops

from engine.assemble import generate
from tools import draw_sheet as ds


@pytest.mark.parametrize("sunday", [
    date(2026, 12, 27),   # ordinary, early minyan
    date(2026, 12, 6),    # Chanukah
    date(2026, 9, 20),    # Yom Kippur and Succos
    date(2026, 3, 29),    # Pesach
    date(2026, 7, 19),    # Tisha B'Av
])
def test_everything_stays_inside_the_margins(sunday):
    image = Image.open(io.BytesIO(ds.draw_png(generate(sunday, sunday + timedelta(days=6)))))
    assert image.size == (2160, 2880)
    ink = ImageChops.difference(image, Image.new("RGB", image.size, "white")).getbbox()
    assert ink[0] >= ds.LEFT - ds.BAND and ink[2] <= ds.RIGHT + ds.BAND + 1
    assert ink[1] >= ds.TOP and ink[3] <= ds.BOTTOM + 20
