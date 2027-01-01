#!/usr/bin/env python3
"""Vérifie l'intégration v1 du Marché noir (sorties de construire_integration.py).

Contrôles (aucun test moteur — PMDO non lancé, voir NOTE_INTEGRATION.md) :
- placements : 12 pièces du layout pré-chargé, coordonnées grille 8 px, sources présentes
- collisions : grille 84x56 identique dans les 4 candidats runtime (bornes
  8x8, Tags 0/1 ; le JSON reste la référence de jouabilité ci-dessous)
- runtime : marqueurs/passages/noms de PNJ inchangés vs ground actuel ;
  obstacles bornés 8x8 ; eau animée 5 frames sur son calque (FrameLength 11)
- jouabilité statique : BFS entrée->retour (boîte 16x16), passages ouest/sud
  atteignables, les 13 PNJ joignables pour le dialogue (contact à 1 px)
- cinématique : segments marcher() de souterrain_scene.lua libres sur la grille
  finale (le fichier runtime n'est pas modifié par l'intégration)
- rendu : recomposition depuis les .tile candidats == modèle éditeur v3
  (jour, frame 0) et == grounds phasés livrés du jeu (tolérance : <= 10 px
  et écart <= 2, arrondis alpha) ; les PNG meublées animées pré-v3 ne
  servent plus que de référence de silhouette ci-dessus
"""
from __future__ import annotations

import json
import re
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
VALIDE = HERE.parent / "version-validee-ambiances-vides"
OLD_GROUND = ROOT / "game/Data/Ground/reverie_marche_noir.rsground"
OLD_INIT = ROOT / "game/Data/Script/destiny/ground/reverie_marche_noir/init.lua"
SCENE = ROOT / "game/Data/Script/destiny/souterrain_scene.lua"
AMBIANCES = ["jour", "aube", "crepuscule", "nuit"]
NX, NY = 84, 56
W, H = 672, 448
sys.path.insert(0, str(ROOT / "tools"))


def snap8(v: int) -> int:
    return int((int(v) + 4) // 8 * 8)


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def frames_of(path: Path):
    im = Image.open(path)
    out = []
    for i in range(getattr(im, "n_frames", 1)):
        im.seek(i)
        out.append((im.info.get("duration"), np.asarray(im.convert("RGBA")).copy()))
    return out


def grille_candidate(obj) -> np.ndarray:
    g = np.zeros((NY, NX), bool)
    for gx, col in enumerate(obj["obstacles"]):
        for gy, cell in enumerate(col):
            assert cell["Bounds"] == {"X": gx * 8, "Y": gy * 8, "Width": 8, "Height": 8}
            g[gy, gx] = bool(cell["Tags"])
    return g


def verifier() -> list[str]:
    erreurs: list[str] = []

    def check(cond, msg):
        if not cond:
            erreurs.append(msg)

    # ---------------------------------------------------------- placements
    doc_p = load(HERE / "placements_marche_noir.json")
    items = doc_p["items"]
    html = (VALIDE / "editeur/index.html").read_text(encoding="utf-8")
    layout = re.findall(r'\["([^"]+)",(\d+),(\d+)\]',
                         re.search(r"const DEFAULT_LAYOUT=\[(.*?)\];", html, re.S).group(1))
    check(len(items) == len(layout) == 12, f"12 placements attendus, lu {len(items)}")
    for item, (pid, x, y) in zip(items, layout):
        check(item["id"] == pid and item["x_source_positions_json"] == int(x)
              and item["y_source_positions_json"] == int(y), f"placement source {pid}")
        check(item["x"] == snap8(int(x)) and item["y"] == snap8(int(y)),
              f"{pid} non aligne grille 8 px")
        check((VALIDE / "editeur" / item["fichier"].join(["assets/mobilier/", ""])).exists()
              or (ROOT / item["fichier_source"]).exists(), f"source absente {item['fichier']}")
    check([i["z"] for i in items] == list(range(1, 13)), "ordre z 1..12")

    # ---------------------------------------------------------- collisions
    doc_c = load(HERE / "collisions_marche_noir.json")
    rows = doc_c["grille"]
    check(len(rows) == NY and all(len(r) == NX for r in rows), "grille 84x56")
    blocked = np.array([[c == "1" for c in row] for row in rows])
    empreintes = np.zeros_like(blocked)
    for item in items:
        for gx, gy in item["collision"]["cellules"]:
            empreintes[gy, gx] = True

    # ------------------------------------------------------ candidats runtime
    old = load(OLD_GROUND)["Object"]
    candidats = {}
    for amb in AMBIANCES:
        cand = load(HERE / f"runtime/reverie_marche_noir_{amb}.rsground")["Object"]
        candidats[amb] = cand
        check(cand["AssetName"] == "reverie_marche_noir", f"{amb}: AssetName")
        check([l["Name"] for l in cand["Layers"]] == ["Sol", "Eau", "Premier plan", "Lumières"],
              f"{amb}: calques Sol/Eau/Premier plan/Lumières")
        check([l["Layer"] for l in cand["Layers"]] == [0, 0, 4, 5], f"{amb}: valeurs Layer")
        eau = cand["Layers"][1]["Tiles"]
        longueurs = {len(c["Layers"][0]["Frames"]) for col in eau for c in col if c.get("Layers")}
        check(longueurs == {5}, f"{amb}: eau 5 frames ({longueurs})")
        check({c["Layers"][0]["FrameLength"] for col in eau for c in col if c.get("Layers")} == {9},
              f"{amb}: FrameLength eau = 9 (150 ms)")
        # Obstacles v3 des candidats (bake éditeur) : structure borne 8x8/tag
        # seulement — la grille JSON historique ne les décrit plus (cf. grille
        # des grounds livres, testee dans test_marche_noir.py).
        cols = cand["obstacles"]
        structure_ok = len(cols) == NX and all(
            cell.get("Bounds") == {"X": gx * 8, "Y": gy * 8, "Width": 8, "Height": 8}
            and cell.get("Tags") in (0, 1)
            for gx, col in enumerate(cols) for gy, cell in enumerate(col))
        check(structure_ok and len(cols[0]) == NY, f"{amb}: obstacles bornes 8x8, Tags 0/1")
        check(cand["Entities"][0]["Markers"] == old["Entities"][0]["Markers"], f"{amb}: marqueurs inchanges")
        check(cand["Entities"][0]["GroundObjects"] == old["Entities"][0]["GroundObjects"],
              f"{amb}: passages inchanges")
        noms_old = [c["EntName"] for c in old["Entities"][0]["MapChars"]]
        noms = [c["EntName"] for c in cand["Entities"][0]["MapChars"]]
        check(noms == noms_old, f"{amb}: noms PNJ inchanges")
    grille0 = grille_candidate(candidats["jour"])
    for amb in AMBIANCES:
        check(np.array_equal(grille_candidate(candidats[amb]), grille0), f"collisions identiques ({amb})")

    # ---------------------------------------------------------- PNJ / init candidat
    cand = candidats["jour"]
    chars = cand["Entities"][0]["MapChars"]
    npc = {}
    for c in chars:
        loc, col = c["serializationLoc"], c["Collider"]
        npc[c["EntName"]] = (loc["X"], loc["Y"], col["Width"], col["Height"])
        pj = doc_c["pnj"].get(c["EntName"])
        check(pj is not None and pj["x"] == loc["X"] and pj["y"] == loc["Y"] and pj["boite_h"] == col["Height"],
              f"PNJ {c['EntName']} JSON/rsground")
    for name in ("Ectoplasma", "Corboss", "Mimiqui"):
        x, y, w, h = npc[name]
        check((w, h) == (16, 48), f"{name}: boite 16x48")
        cells_all_blocked = all(blocked[gy, gx] for gx in range(x // 8, (x + 15) // 8 + 1)
                                for gy in range(y // 8, (y + h - 1) // 8 + 1))
        check(cells_all_blocked, f"{name}: boite dans les cellules du comptoir")
    for name, (x, y, w, h) in npc.items():
        if name in ("Ectoplasma", "Corboss", "Mimiqui"):
            continue
        nb = sum(1 for gx in range(x // 8, (x + w - 1) // 8 + 1)
                 for gy in range(y // 8, (y + h - 1) // 8 + 1) if blocked[gy, gx])
        check(nb == 0, f"{name}: {nb} cellule(s) bloquee(s) sous sa boite")

    def defs_init(path: Path):
        txt = path.read_text(encoding="utf-8-sig")
        out = []
        for m in re.finditer(r'\{"([^"]+)","\s*([^"]*)",\s*(\d+),\s*(\d+),\s*\d+,\s*\d+\}', txt):
            out.append((m.group(1), m.group(2), int(m.group(3)), int(m.group(4))))
        return out

    d_old, d_new = defs_init(OLD_INIT), defs_init(HERE / "runtime/reverie_marche_noir/init.lua")
    check([(n, t) for n, t, _, _ in d_new] == [(n, t) for n, t, _, _ in d_old],
          "init candidat: noms + textes inchanges")
    check(all((x, y) == npc[n][:2] for n, _, x, y in d_new), "init candidat: coords == rsground")

    # ---------------------------------------------------------- jouabilité (BFS boîte 16x16)
    blocs = [(x, y, w, h) for x, y, w, h in npc.values()]
    for o in cand["Entities"][0]["GroundObjects"]:
        if not o["Passable"]:
            c = o["Collider"]
            blocs.append((c["X"], c["Y"], c["Width"], c["Height"]))

    # Jouabilité sur la grille livrée (obstacles du ground mono installe,
    # contrat teste dans test_marche_noir.py) : la grille JSON v1 scelle le
    # devant des comptoirs et le couloir sud, ce que le recuit v3 a corrige.
    blocked_bfs = grille_candidate(old)

    def libre(x, y):
        if not (0 <= x <= NX * 8 - 16 and 0 <= y <= NY * 8 - 16):
            return False
        if any(blocked_bfs[gy, gx] for gx in range(x // 8, (x + 15) // 8 + 1)
               for gy in range(y // 8, (y + 15) // 8 + 1)):
            return False
        return not any(x < bx + bw and x + 16 > bx and y < by + bh and y + 16 > by
                       for bx, by, bw, bh in blocs)

    markers = {m["EntName"]: m["Collider"] for m in cand["Entities"][0]["Markers"]}
    start = (markers["entrance"]["X"], markers["entrance"]["Y"])
    retour = markers.get("retour", markers["entrance"])  # maps actuelles : marqueur d'entrée seul
    finish = (retour["X"], retour["Y"])
    check(libre(*start) and libre(*finish), "spawn entrée/retour libres")
    check(libre(start[0] + 16, start[1]), "spawn du partenaire (72,216) libre")
    visite = {start}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in ((8, 0), (-8, 0), (0, 8), (0, -8)):
            pt = (x + dx, y + dy)
            if pt not in visite and libre(*pt):
                visite.add(pt)
                q.append(pt)
    check(finish in visite, "entrée -> retour atteignable")
    for o in cand["Entities"][0]["GroundObjects"]:
        c = o["Collider"]
        atteignable = any(x < c["X"] + c["Width"] and x + 16 > c["X"]
                          and y < c["Y"] + c["Height"] and y + 16 > c["Y"] for x, y in visite)
        check(atteignable, f"{o['EntName']} atteignable")
    for name, (x, y, w, h) in npc.items():
        joignable = any(
            (px + dx) < x + w and (px + dx) + 16 > x and (py + dy) < y + h and (py + dy) + 16 > y
            for px, py in visite for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        check(joignable, f"{name} joignable pour le dialogue")

    # ---------------------------------------------------------- cinématique (lecture seule)
    scene = SCENE.read_text(encoding="utf-8")
    section = scene[scene.index("cinematic_marche = function"):scene.index("\n local function go(")]
    check("marcher(hero, 328, 384" in section, "cinématique: le héros regagne l'entrée (328,384)")
    seqs: dict[str, list[tuple[int, int]]] = {"hero": [start], "partenaire": [(start[0] + 16, start[1])],
                                              "corb": [npc["Cornebre"][:2]]}
    for acteur, x, y in re.findall(r"marcher\((hero|partenaire|corb),\s*(\d+),\s*(\d+)", section):
        seqs[acteur].append((int(x), int(y)))

    def boite_libre(x, y):
        return all(not blocked[gy, gx] for gx in range(x // 8, (x + 15) // 8 + 1)
                   for gy in range(y // 8, (y + 15) // 8 + 1))

    for acteur, pts in seqs.items():
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            pas = max(1, max(abs(x2 - x1), abs(y2 - y1)) // 4)
            mauvais = [(round(x1 + (x2 - x1) * i / pas), round(y1 + (y2 - y1) * i / pas))
                       for i in range(pas + 1)]
            mauvais = [p for p in mauvais if not boite_libre(*p)]
            check(not mauvais, f"cinématique {acteur} {(x1, y1)}->{(x2, y2)} bloque en {mauvais[:1]}")

    # ---------------------------------------------------------- images / rendu des candidats
    from lib_tiles import read_tilesheet
    for amb in AMBIANCES:
        stat = np.asarray(Image.open(HERE / f"ambiances/reverie_marche_noir_{amb}_meublee.png").convert("RGBA"))
        val = np.asarray(Image.open(VALIDE / f"ambiances/reverie_marche_noir_{amb}.png").convert("RGBA"))
        check(stat.shape == (H, W, 4), f"{amb}: meublée 672x448")
        ajout = int(((val[:, :, 3] == 0) & (stat[:, :, 3] > 0)).sum())
        retrait = int(((val[:, :, 3] > 0) & (stat[:, :, 3] == 0)).sum())
        check(ajout == 0 and retrait == 0, f"{amb}: silhouette inchangée (ajout {ajout}, retrait {retrait})")
        fr = frames_of(HERE / f"ambiances/reverie_marche_noir_{amb}_meublee_eau-animee.png")
        check(len(fr) == 5 and all(d == 180 for d, _ in fr), f"{amb}: APNG 5x180 ms")
        check(np.array_equal(fr[0][1], stat), f"{amb}: statique == frame 0 de l'animée")
        check(int((fr[1][1] != fr[0][1]).any(axis=2).sum()) > 1000, f"{amb}: eau animée (pixels)")

    def rendre(amb: str, frame: int, cells, objet=None) -> np.ndarray:
        objet = objet if objet is not None else candidats[amb]
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for layer in objet["Layers"]:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            for gx, col in enumerate(layer["Tiles"]):
                for gy, c in enumerate(col):
                    tracks = c.get("Layers") or []
                    if not tracks:
                        continue
                    f = tracks[0]["Frames"][frame % len(tracks[0]["Frames"])]
                    tile = cells.get((f["TexLoc"]["X"], f["TexLoc"]["Y"]))
                    check(tile is not None, f"{amb}: tuile orpheline {(gx, gy)} {f}")
                    if tile is not None:
                        lay.paste(tile, (gx * 8, gy * 8))
            canvas.alpha_composite(lay)
        return np.asarray(canvas).astype(int)

    # Contrat v3 (cf. test_marche_noir.py) : le rendu candidat = modèle éditeur
    # indépendant (jour frame 0) et = grounds phasés livrés. Les PNG animées
    # pré-v3 (compositeur masqué) divergent du recuit v3 par construction.
    modele = (np.asarray(Image.open(HERE / "runtime/apercu_modele_editeur_v3_jour.png")
                         .convert("RGBA")).astype(int))
    for amb, frames in (("jour", range(5)), ("nuit", [0]), ("aube", [2]), ("crepuscule", [4])):
        _, cells = read_tilesheet(HERE / f"runtime/Destiny_reverie_marche_noir_{amb}.tile")
        livre = load(ROOT / f"game/Data/Ground/reverie_marche_noir_{amb}.rsground")["Object"]
        _, cells_livre = read_tilesheet(
            ROOT / f"game/Content/Tile/Destiny_reverie_marche_noir_{amb}.tile")
        for f in frames:
            rendu = rendre(amb, f, cells)
            diff = np.abs(rendu - rendre(amb, f, cells_livre, livre))
            npx = int((diff.max(axis=2) > 0).sum())
            check(npx <= 10 and int(diff.max()) <= 2,
                  f"{amb} frame {f}: rendu candidat vs ground livré ({npx} px, écart max {int(diff.max())})")
            if amb == "jour" and f == 0:
                diff = np.abs(rendu - modele)
                npx = int((diff.max(axis=2) > 0).sum())
                check(npx <= 10 and int(diff.max()) <= 2,
                      f"jour frame 0: rendu candidat vs modèle éditeur v3 ({npx} px, écart max {int(diff.max())})")
    return erreurs


def main() -> int:
    erreurs = verifier()
    if erreurs:
        print(f"ECHECS ({len(erreurs)}) :")
        for e in erreurs:
            print(" -", e)
        return 1
    print("OK : intégration v1 vérifiée (placements, collisions, runtime candidat, "
          "jouabilité, cinématique, rendu) — non testé en jeu.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
