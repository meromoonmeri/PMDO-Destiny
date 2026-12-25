from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from preview_maps import GroundRenderer

AMBIANCES = ("aube", "jour", "crepuscule", "nuit")
GROUND = ROOT / "game/Data/Ground"


def _active(layer):
    return sum(bool(cell.get("Layers")) for col in layer["Tiles"] for cell in col)


def test_les_quatre_rives_est_reprennent_promontoire_et_pont():
    renderer = GroundRenderer()
    for ambiance in AMBIANCES:
        path = GROUND / f"rive_est_reverie_{ambiance}.rsground"
        image, meta = renderer.render(path)
        data = __import__("json").loads(path.read_text(encoding="utf-8"))
        obj = data["Object"]
        layers = {layer["Name"]: layer for layer in obj["Layers"]}
        assert image.size == (640, 512)
        assert renderer.missing_tiles == 0
        assert renderer.missing_sheets == set()
        assert "Promontoire (miroir)" in layers
        assert "Chemin Promontoire" in layers
        assert "Pont Rive Est" in layers
        assert _active(layers["Promontoire (miroir)"]) > 2000
        road = layers["Chemin Promontoire"]
        assert _active(road) >= 320
        road_x = [x for x, col in enumerate(road["Tiles"]) for cell in col if cell.get("Layers")]
        assert min(road_x) == 18 and max(road_x) == 79
        assert _active(layers["Pont Rive Est"]) > 100
        # Static one-frame foam stamps were removed from the underlay; live sea animation remains.
        for x in (1, 2, 5, 6, 9, 10, 13, 14, 17):
            assert not layers["Terrain"]["Tiles"][x][50].get("Layers")
            frames = layers["00_Mer_Sharpedo_Animes"]["Tiles"][x][50]["Layers"][0]["Frames"]
            assert len(frames) == 12
        assert any("FALAISE_PROMONTOIRE" in layer.get("BG", {}).get("BGAnim", {}).get("AnimIndex", "")
                   for layer in obj["Background"].get("Layers", []))
