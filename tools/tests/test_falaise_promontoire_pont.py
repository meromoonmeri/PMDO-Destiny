from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from preview_maps import GroundRenderer

AMBIANCES = ("aube", "jour", "crepuscule", "nuit")


def _points(layer):
    return [(x, y) for x, col in enumerate(layer["Tiles"])
            for y, cell in enumerate(col) if cell.get("Layers")]


def test_pont_et_chemin_visibles_sur_les_quatre_falaises():
    renderer = GroundRenderer()
    for mood in AMBIANCES:
        path = ROOT / "game/Data/Ground" / f"falaise_promontoire_{mood}.rsground"
        obj = json.loads(path.read_text(encoding="utf-8-sig"))["Object"]
        layers = {layer["Name"]: layer for layer in obj["Layers"]}
        road = _points(layers["Sentier vers le pont Rive Est"])
        bridge = _points(layers["Pont vers Rive Est"])
        front = _points(layers["Avant-plan du pont Rive Est"])
        assert len(road) >= 75
        assert len(bridge) >= 150
        assert len(front) >= 4
        assert min(x for x, _ in road) == 48 and max(x for x, _ in road) == 61
        assert min(x for x, _ in bridge) == 61 and max(x for x, _ in bridge) == 79
        assert any(x == 61 for x, _ in road) and any(x == 61 for x, _ in bridge)
        image, _ = renderer.render(path)
        assert image.size == (640, 512)
        assert renderer.missing_tiles == 0
        assert renderer.missing_sheets == set()


def test_les_huit_cartes_rive_est_et_promontoire_se_rendent_sans_ressource_manquante():
    renderer = GroundRenderer()
    for coast in ("falaise_promontoire", "rive_est_reverie"):
        for mood in AMBIANCES:
            path = ROOT / "game/Data/Ground" / f"{coast}_{mood}.rsground"
            image, _ = renderer.render(path)
            assert image.size == (640, 512)
            assert renderer.missing_tiles == 0
            assert renderer.missing_sheets == set()
