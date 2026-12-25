from __future__ import annotations

import json
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GROUND = ROOT / "game/Data/Ground/dojo_ossatueur.rsground"


def test_ossatueur_room_has_no_isolated_walkable_pad_behind_north_gate() -> None:
    obj = json.loads(GROUND.read_text(encoding="utf-8-sig"))["Object"]
    obstacles = obj["obstacles"]
    width, height = len(obstacles), len(obstacles[0])

    # Le sol sombre derrière le seuil nord est un cul-de-sac inaccessible;
    # les cinq cellules qui formaient un îlot libre sont donc bloquées.
    assert all(obstacles[x][13]["Tags"] != 0 for x in range(35, 40))

    solid_objects = []
    markers = []
    for group in obj.get("Entities", []):
        markers.extend(group.get("Markers", []))
        for item in group.get("GroundObjects", []):
            if item.get("Passable") is False:
                solid_objects.append(item["Collider"])

    def free(x: int, y: int) -> bool:
        if not (0 <= x <= width * 8 - 16 and 0 <= y <= height * 8 - 16):
            return False
        for gx in range(x // 8, (x + 15) // 8 + 1):
            for gy in range(y // 8, (y + 15) // 8 + 1):
                if obstacles[gx][gy].get("Tags", 0):
                    return False
        return not any(
            x < box["X"] + box["Width"]
            and x + 16 > box["X"]
            and y < box["Y"] + box["Height"]
            and y + 16 > box["Y"]
            for box in solid_objects
        )

    walkable = {
        (x * 8, y * 8)
        for x in range((width * 8 - 16) // 8 + 1)
        for y in range((height * 8 - 16) // 8 + 1)
        if free(x * 8, y * 8)
    }
    assert walkable
    remaining = set(walkable)
    queue = deque([remaining.pop()])
    while queue:
        x, y = queue.popleft()
        for point in ((x + 8, y), (x - 8, y), (x, y + 8), (x, y - 8)):
            if point in remaining:
                remaining.remove(point)
                queue.append(point)
    assert not remaining, "une zone praticable est isolée du chemin principal"

    # Les marqueurs restent approchables après le correctif.
    for marker in markers:
        box = marker["Collider"]
        assert any(
            x < box["X"] + box["Width"] + 8
            and x + 16 > box["X"] - 8
            and y < box["Y"] + box["Height"] + 8
            and y + 16 > box["Y"] - 8
            for x, y in walkable
        ), marker.get("EntName")
