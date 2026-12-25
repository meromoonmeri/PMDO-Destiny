from pathlib import Path
import io
import struct
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
BG = ROOT / "game/Content/BG"


def _moon(name):
    raw = (BG / f"{name}.dir").read_bytes()
    length = struct.unpack_from("<q", raw, 0)[0]
    image = np.asarray(Image.open(io.BytesIO(raw[8:8 + length])).convert("RGB"))
    bright = (image[:, :, 0] > 155) & (image[:, :, 1] > 145) & (image[:, :, 2] > 95)
    y, x = np.where(bright)
    assert len(x) > 100
    return x.mean(), y.min(), y.max()


def test_lune_abaissee_et_miroir_visible_dans_les_deux_ciels_nocturnes():
    west_x, west_top, west_bottom = _moon("FALAISE_PROMONTOIRE_NUIT_CIEL")
    east_x, east_top, east_bottom = _moon("FALAISE_PROMONTOIRE_NUIT_CIEL_RIVE_EST")
    assert west_top >= 54 and west_bottom <= 112
    assert east_top == west_top and east_bottom == west_bottom
    assert abs((west_x + east_x) - 639) <= 1
