#!/usr/bin/env python3
"""Version 1.0.0 — bodyguards devant la grille du chemin sud→nord v19.

Dérive `carte_v19_bodyguards/` du candidat validé v19 SANS toucher au sol, à la
grille ni aux obstacles : seuls les MapChars sont ajoutés (le template de
MapChar est cloné du candidat Marché noir 8124 jour, même format moteur).

Gardes (noms FR du jeu, espèces dans base/Data/Monster) :
- Mascaïman  (sandile)    en (160,104), regarde bas-droite (7)
- Crocorible (krookodile) en (184,104), regarde bas (0)
- Escroco    (krokorok)   en (208,104), regarde bas-gauche (1)
La grille régénérée occupe (148,16,88x80) : les gardes sont juste au sud,
devant son bord bas (y=96), sur des cases libres du couloir.

Contrôles statiques (aucun test moteur) : cases des gardes libres, BFS boîte
16x16 entrée sud -> déclencheur Passage1 avec les boîtes des gardes comme
blocs, spawn retour libre, contact dialogue à 1 px pour chaque garde.
Non testé en jeu. La levée de la grille reste non branchée (pose v19).
"""
from __future__ import annotations

import copy
import json
import shutil
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
SRC_DIR = HERE / "carte_v19"
OUT = HERE / "carte_v19_bodyguards"
TEMPLATE_GROUND = (HERE.parent / "runtime_8124" / "reverie_marche_noir_jour.rsground")
GRILLE = (148, 16, 88, 80)  # x, y, w, h (v16/v19)

GUARDS = [
    ("Mascaïman", "sandile", 160, 104, 7,
     "Halte. Derrière cette grille, c’est le marché noir. On ne passe pas sans se tenir correctement."),
    ("Crocorible", "krookodile", 184, 104, 0,
     "La grille ne s’ouvre pas pour tout le monde. Lui seul décide qui entre."),
    ("Escroco", "krokorok", 208, 104, 1,
     "Reste poli, reste loin de la grille… et tout ira bien."),
]


def blocked_grid(obj: dict) -> np.ndarray:
    """Grille [gy][gx] depuis obstacles[gx][gy] du .rsground."""
    obs = obj["obstacles"]
    nx, ny = len(obs), len(obs[0])
    blocked = np.zeros((ny, nx), dtype=bool)
    for gx, col in enumerate(obs):
        for gy, cell in enumerate(col):
            assert cell["Bounds"] == {"X": gx * 8, "Y": gy * 8, "Width": 8, "Height": 8}
            blocked[gy, gx] = bool(cell["Tags"])
    return blocked


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    doc = json.loads((SRC_DIR / "reverie_defile.rsground").read_text(encoding="utf-8-sig"))
    obj = doc["Object"]
    assert obj["AssetName"] == "reverie_defile"
    ent = obj["Entities"][0]
    assert ent.get("MapChars") in ([], None), "v19 doit arriver sans MapChars"
    blocked = blocked_grid(obj)
    ny, nx = blocked.shape

    template = json.loads(TEMPLATE_GROUND.read_text(encoding="utf-8-sig"))["Object"][
        "Entities"][0]["MapChars"][0]
    chars = []
    for i, (name, species, x, y, direction, _texte) in enumerate(GUARDS):
        for gx in range(x // 8, (x + 15) // 8 + 1):
            for gy in range(y // 8, (y + 15) // 8 + 1):
                assert not blocked[gy, gx], f"{name} sur case bloquée {(gx, gy)}"
        c = copy.deepcopy(template)
        c["EntName"] = name
        c["EntOrder"] = i
        c["InteractOrder"] = i
        c["Direction"] = direction
        c["serializationDir"] = direction
        c["serializationLoc"] = {"X": x, "Y": y}
        c["Collider"] = {"X": 0, "Y": 0, "Width": 16, "Height": 16}
        c["Data"]["BaseForm"] = {"Species": species, "Form": 0, "Skin": "normal", "Gender": 0}
        c["CollisionDisabled"] = False
        chars.append(c)
    ent["MapChars"] = chars
    obj["Comment"] = (
        (obj.get("Comment") or "").rstrip()
        + " + bodyguards 1.0.0 devant la grille : Mascaïman (sandile) (160,104) dir7,"
          " Crocorible (krookodile) (184,104) dir0, Escroco (krokorok) (208,104) dir1 ;"
          " sol/grille/obstacles v19 inchangés, non testé en jeu"
    )

    # --- BFS boîte 16x16, boîtes des gardes bloquantes -------------------
    markers = {m["EntName"]: m["Collider"] for m in ent["Markers"]}
    passages = {g["EntName"]: g["Collider"] for g in ent["GroundObjects"]}
    start = (markers["entrance"]["X"], markers["entrance"]["Y"])
    retour = (markers["retour"]["X"], markers["retour"]["Y"])
    p1 = passages["Passage1"]
    guard_blocks = [(x, y, 16, 16) for _n, _s, x, y, _d, _t in GUARDS]
    # Les GroundObjects non Passable bloquent aussi (même modèle que le test marché).
    for g in ent["GroundObjects"]:
        if not g.get("Passable"):
            c = g["Collider"]
            guard_blocks.append((c["X"], c["Y"], c["Width"], c["Height"]))

    def free(x: int, y: int) -> bool:
        if not (0 <= x <= nx * 8 - 16 and 0 <= y <= ny * 8 - 16):
            return False
        if blocked[y // 8:(y + 15) // 8 + 1, x // 8:(x + 15) // 8 + 1].any():
            return False
        return not any(x < bx + bw and x + 16 > bx and y < by + bh and y + 16 > by
                       for bx, by, bw, bh in guard_blocks)

    assert free(*start) and free(*retour), "spawns entrée/retour bloqués"
    visited = {start}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in ((8, 0), (-8, 0), (0, 8), (0, -8)):
            pt = (x + dx, y + dy)
            if pt not in visited and free(*pt):
                visited.add(pt)
                q.append(pt)
    def touche(px: int, py: int, c: dict) -> bool:
        return px < c["X"] + c["Width"] and px + 16 > c["X"] and py < c["Y"] + c["Height"] and py + 16 > c["Y"]

    assert any(touche(x, y, p1) for x, y in visited), "Passage1 inatteignable (gardes trop bloquants ?)"
    for name, _s, x, y, _d, _t in GUARDS:
        contact = any(
            (px + dx) < x + 16 and (px + dx) + 16 > x and (py + dy) < y + 16 and (py + dy) + 16 > y
            for px, py in visited for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        assert contact, f"{name} injoignable pour le dialogue"
    print(f"BFS entrée sud -> Passage1 OK ({len(visited)} positions), retour libre, "
          f"3 gardes joignables")

    # --- écritures --------------------------------------------------------
    (OUT / "reverie_defile.rsground").write_bytes(
        json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    shutil.copyfile(SRC_DIR / "Destiny_reverie_defile.tile", OUT / "Destiny_reverie_defile.tile")
    (OUT / "reverie_defile").mkdir(exist_ok=True)
    lignes = "\n".join(
        '{{"{name}","{texte}",{x},{y},{x},{y}}}'.format(name=name, texte=texte, x=x, y=y)
        for name, _s, x, y, _d, texte in GUARDS)
    (OUT / "reverie_defile" / "init.lua").write_text(
        "require 'origin.common'\n"
        "return require('destiny.souterrain_scene').make(1,{\n" + lignes + "\n})\n",
        encoding="utf-8")

    # --- aperçus : mêmes images que v19 + boîtes des gardes ----------------
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 11)
    except Exception:
        font = ImageFont.load_default()
    for src_name, out_name in (("apercu_carte_v19.png", "apercu_bodyguards_v19.png"),
                               ("apercu_collisions_carte_v19.png", "apercu_collisions_bodyguards_v19.png")):
        im = Image.open(SRC_DIR / src_name).convert("RGB")
        d = ImageDraw.Draw(im)
        gx, gy, gw, gh = GRILLE
        d.rectangle([gx, gy, gx + gw, gy + gh], outline=(0, 220, 255), width=2)
        for i, (name, _s, x, y, _dir, _t) in enumerate(GUARDS):
            d.rectangle([x, y, x + 16, y + 16], outline=(255, 80, 255), width=2)
            # étiquettes décalées en quinconce (les noms sont plus larges que l'espacement)
            dx, dy = ((-34, -30), (-26, -14), (2, -30))[i]
            d.text((x + dx, y + dy), name, fill=(255, 80, 255), font=font)
        im.save(OUT / out_name)
        if out_name.startswith("apercu_bodyguards"):
            nord = im.crop((80, 0, 304, 176)).resize((672, 528), Image.NEAREST)
            nord.save(OUT / "crop_nord_bodyguards_v19_x3.png")
    print("écrits:", OUT)
    print("gardes:", [(g[0], g[1], g[2], g[3], g[4]) for g in GUARDS])


if __name__ == "__main__":
    main()
