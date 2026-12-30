#!/usr/bin/env python3
"""Vérifie les candidats d'intégration 8124 du Marché noir (sorties de
construire_integration_8124.py — disposition validée de l'éditeur complet 8124).
Il ne contrôle PAS le runtime installé (voir tools/tests/test_marche_noir.py).

Contrôles (aucun test moteur — PMDO non lancé) :
- placements : 24 pièces cuites == disposition_validee_8124.json (les 13
  pokemon_* sont les PNJ, pas des meubles), coordonnées exactes, sources présentes
- collisions : grille 84x56 identique dans les 4 candidats runtime et le JSON
- runtime candidat : marqueurs/passages candidats (entrée ouest + sortie sud
  vers les lacets, avant retrait 1.0.0), obstacles bornés 8x8, eau animée
  5 frames FrameLength 11, premier plan brasiers 4 frames FrameLength 3
- jouabilité statique : BFS entrée->retour (boîte 16x16), passages atteignables,
  les 13 PNJ joignables pour le dialogue (contact à 1 px)
- cinématique : segments de visite de souterrain_scene.lua (runtime, entrée
  sud, guide Crocorible temporaire) libres sur la grille runtime installée
- rendu : recomposition Sol+Eau+Premier plan depuis les .tile candidats ==
  maps meublées (premier plan figé frame 0 ; tolérance <= 10 px et écart <= 2)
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
EDITEUR124 = HERE / "editeur-complet"
# Les candidats runtime_8124/ et placements_marche_noir_8124.json sont les
# sorties historiques de la disposition 37 items figée en 1.0.0. La
# disposition courante de l'éditeur (42 items) est la source du recuit v3
# 1.0.1 ; ce vérificateur de candidats doit donc lire le snapshot figé.
DISPO124 = EDITEUR124 / "disposition_validee_8124_v100.json"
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
    doc_p = load(HERE / "placements_marche_noir_8124.json")
    items = doc_p["items"]
    dispo = load(DISPO124)
    attendus = [q for q in sorted(dispo["items"], key=lambda i: i.get("z", 0))
                if not q["id"].startswith("pokemon_")]
    check(len(items) == len(attendus) == 24, f"24 pièces cuites attendues, lu {len(items)} / disposition {len(attendus)}")
    check(len(dispo["items"]) == 37, f"disposition 8124 : 37 items attendus, lu {len(dispo['items'])}")
    for item, src in zip(items, attendus):
        check(item["id"] == src["id"] and item["fichier"] == src["fichier"]
              and item["x"] == src["x"] and item["y"] == src["y"]
              and item["largeur"] == src["largeur"] and item["hauteur"] == src["hauteur"]
              and bool(item["retourne"]) == bool(src.get("retourne")) and item["z"] == src.get("z", 0),
              f"placement disposition {src['id']}")
        check((EDITEUR124 / item["fichier"]).is_file(), f"source absente {item['fichier']}")
    check([i["z"] for i in items] == [q.get("z", 0) for q in attendus], "ordre z de la disposition (PNJ exclus)")

    # ---------------------------------------------------------- collisions
    doc_c = load(HERE / "collisions_marche_noir_8124.json")
    rows = doc_c["grille"]
    check(len(rows) == NY and all(len(r) == NX for r in rows), "grille 84x56")
    blocked = np.array([[c == "1" for c in row] for row in rows])
    empreintes = np.zeros_like(blocked)
    for item in items:
        for gx, gy in item["collision"]["cellules"]:
            empreintes[gy, gx] = True

    # ------------------------------------------------------ candidats runtime
    # Attentes du candidat AVANT installation 1.0.0 (le runtime installé retire
    # Passage1/retour et renomme la planche jour — contrôlé par le test dépôt).
    marqueurs_attendus = [(m["EntName"], m["Direction"], m["Collider"])
                          for m in load(HERE / "runtime_8124/reverie_marche_noir_jour.rsground")["Object"]["Entities"][0]["Markers"]]
    passages_attendus = [(g["EntName"], g["Collider"])
                         for g in load(HERE / "runtime_8124/reverie_marche_noir_jour.rsground")["Object"]["Entities"][0]["GroundObjects"]]
    noms_attendus = list(load(HERE / "collisions_marche_noir_8124.json")["pnj"].keys())
    candidats = {}
    for amb in AMBIANCES:
        cand = load(HERE / f"runtime_8124/reverie_marche_noir_{amb}.rsground")["Object"]
        candidats[amb] = cand
        check(cand["AssetName"] == "reverie_marche_noir", f"{amb}: AssetName")
        check([l["Name"] for l in cand["Layers"]] == ["Sol", "Eau", "Premier plan"],
              f"{amb}: calques Sol/Eau/Premier plan")
        check([l["Layer"] for l in cand["Layers"]] == [0, 0, 4], f"{amb}: valeurs Layer")
        eau = cand["Layers"][1]["Tiles"]
        longueurs = {len(c["Layers"][0]["Frames"]) for col in eau for c in col if c.get("Layers")}
        check(longueurs == {5}, f"{amb}: eau 5 frames ({longueurs})")
        check({c["Layers"][0]["FrameLength"] for col in eau for c in col if c.get("Layers")} == {11},
              f"{amb}: FrameLength eau = 11 (180 ms)")
        premier = cand["Layers"][2]["Tiles"]
        longueurs_p = {len(c["Layers"][0]["Frames"]) for col in premier for c in col if c.get("Layers")}
        check(longueurs_p == {4}, f"{amb}: premier plan brasiers 4 frames ({longueurs_p})")
        check({c["Layers"][0]["FrameLength"] for col in premier for c in col if c.get("Layers")} == {3},
              f"{amb}: FrameLength premier plan = 3 (50 ms)")
        feuilles = {fr["Sheet"] for lay in cand["Layers"] for col in lay["Tiles"] for c in col
                    for tr in (c.get("Layers") or []) for fr in tr["Frames"]}
        check(feuilles == {f"Destiny_reverie_marche_noir_{amb}"}, f"{amb}: planche unique ({feuilles})")
        check(np.array_equal(grille_candidate(cand), blocked), f"{amb}: obstacles == grille JSON")
        marqueurs = [(m["EntName"], m["Direction"], m["Collider"]) for m in cand["Entities"][0]["Markers"]]
        check(marqueurs == marqueurs_attendus, f"{amb}: marqueurs candidats")
        passages = [(g["EntName"], g["Collider"]) for g in cand["Entities"][0]["GroundObjects"]]
        check(passages == passages_attendus, f"{amb}: passages candidats")
        noms_old = noms_attendus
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
        for m in re.finditer(r'\{"([^"]+)",\s*"([^"]*)",\s*(\d+),\s*(\d+),\s*\d+,\s*\d+\}', txt):
            out.append((m.group(1), m.group(2), int(m.group(3)), int(m.group(4))))
        return out

    d_old, d_new = defs_init(OLD_INIT), defs_init(HERE / "runtime_8124/reverie_marche_noir/init.lua")
    check([(n, t) for n, t, _, _ in d_new] == [(n, t) for n, t, _, _ in d_old],
          "init candidat: noms + textes inchanges")
    check(all((x, y) == npc[n][:2] for n, _, x, y in d_new), "init candidat: coords == rsground")

    # ---------------------------------------------------------- jouabilité (BFS boîte 16x16)
    blocs = [(x, y, w, h) for x, y, w, h in npc.values()]
    for o in cand["Entities"][0]["GroundObjects"]:
        if not o["Passable"]:
            c = o["Collider"]
            blocs.append((c["X"], c["Y"], c["Width"], c["Height"]))

    def libre(x, y):
        if not (0 <= x <= NX * 8 - 16 and 0 <= y <= NY * 8 - 16):
            return False
        if any(blocked[gy, gx] for gx in range(x // 8, (x + 15) // 8 + 1)
               for gy in range(y // 8, (y + 15) // 8 + 1)):
            return False
        return not any(x < bx + bw and x + 16 > bx and y < by + bh and y + 16 > by
                       for bx, by, bw, bh in blocs)

    markers = {m["EntName"]: m["Collider"] for m in cand["Entities"][0]["Markers"]}
    start = (markers["entrance"]["X"], markers["entrance"]["Y"])
    finish = (markers["retour"]["X"], markers["retour"]["Y"])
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
    # Runtime installé (entrée sud) : routes de visite libres sur sa grille.
    scene = SCENE.read_text(encoding="utf-8")
    section = scene[scene.index("cinematic_marche = function"):scene.index("\n local function go(")]
    check("CreateCharacterFromCharData('CrocoribleGuide'" in section
          and "RemoveCharacter('CrocoribleGuide')" in section,
          "cinématique: guide Crocorible temporaire créé puis retiré")
    rt = load(OLD_GROUND)["Object"]
    blocked_rt = np.array([[rt["obstacles"][gx][gy]["Tags"] != 0 for gx in range(NX)]
                           for gy in range(NY)])
    markers_rt = {m["EntName"]: m["Collider"] for m in rt["Entities"][0]["Markers"]}
    start_rt = (markers_rt["entrance"]["X"], markers_rt["entrance"]["Y"])
    check(start_rt == (328, 384), "cinématique: entrée sud (328,384)")
    seqs: dict[str, list[tuple[int, int]]] = {"hero": [start_rt],
                                              "partenaire": [(start_rt[0] + 16, start_rt[1])],
                                              "croco": [(336, 360)]}
    for acteur, x, y in re.findall(r"marcher\((hero|partenaire),\s*(\d+),\s*(\d+)", section):
        seqs[acteur].append((int(x), int(y)))
    routes = re.findall(r"\{(?:\{\d+,\d+\},?)+\}", section)
    check(len(routes) == 9, f"cinématique: 9 routes de visite ({len(routes)} trouvées)")
    for i, route in enumerate(routes):
        pts = [(int(a), int(b)) for a, b in re.findall(r"\{(\d+),(\d+)\}", route)]
        seqs[("croco", "hero", "partenaire")[i % 3]].extend(pts)

    def boite_libre(x, y):
        return all(not blocked_rt[gy, gx] for gx in range(x // 8, (x + 15) // 8 + 1)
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
        stat = np.asarray(Image.open(HERE / f"ambiances_8124/reverie_marche_noir_{amb}_meublee.png").convert("RGBA"))
        val = np.asarray(Image.open(VALIDE / f"ambiances/reverie_marche_noir_{amb}.png").convert("RGBA"))
        check(stat.shape == (H, W, 4), f"{amb}: meublée 672x448")
        ajout = int(((val[:, :, 3] == 0) & (stat[:, :, 3] > 0)).sum())
        retrait = int(((val[:, :, 3] > 0) & (stat[:, :, 3] == 0)).sum())
        check(ajout == 0 and retrait == 0, f"{amb}: silhouette inchangée (ajout {ajout}, retrait {retrait})")
        fr = frames_of(HERE / f"ambiances_8124/reverie_marche_noir_{amb}_meublee_eau-animee.png")
        check(len(fr) == 5 and all(d == 180 for d, _ in fr), f"{amb}: APNG 5x180 ms")
        check(np.array_equal(fr[0][1], stat), f"{amb}: statique == frame 0 de l'animée")
        check(int((fr[1][1] != fr[0][1]).any(axis=2).sum()) > 1000, f"{amb}: eau animée (pixels)")

    def rendre(amb: str, frame: int, cells, premier_idx: int = 0) -> np.ndarray:
        objet = candidats[amb]
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for layer in objet["Layers"]:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            for gx, col in enumerate(layer["Tiles"]):
                for gy, c in enumerate(col):
                    tracks = c.get("Layers") or []
                    if not tracks:
                        continue
                    idx = premier_idx if layer["Name"] == "Premier plan" else frame
                    f = tracks[0]["Frames"][idx % len(tracks[0]["Frames"])]
                    tile = cells.get((f["TexLoc"]["X"], f["TexLoc"]["Y"]))
                    check(tile is not None, f"{amb}: tuile orpheline {(gx, gy)} {f}")
                    if tile is not None:
                        lay.paste(tile, (gx * 8, gy * 8))
            canvas.alpha_composite(lay)
        return np.asarray(canvas).astype(int)

    for amb, frames in (("jour", range(5)), ("nuit", [0]), ("aube", [2]), ("crepuscule", [4])):
        _, cells = read_tilesheet(HERE / f"runtime_8124/Destiny_reverie_marche_noir_{amb}.tile")
        anim = frames_of(HERE / f"ambiances_8124/reverie_marche_noir_{amb}_meublee_eau-animee.png")
        for f in frames:
            diff = np.abs(rendre(amb, f, cells) - anim[f][1].astype(int))
            npx = int((diff.max(axis=2) > 0).sum())
            check(npx <= 10 and int(diff.max()) <= 2,
                  f"{amb} frame {f}: rendu candidat vs meublée animée ({npx} px, écart max {int(diff.max())})")
    # brasiers animés : changer la frame du premier plan change l'image
    _, cells_jour = read_tilesheet(HERE / "runtime_8124/Destiny_reverie_marche_noir_jour.tile")
    r0 = rendre("jour", 0, cells_jour, premier_idx=0)
    r1 = rendre("jour", 0, cells_jour, premier_idx=1)
    diff_premier = int((np.abs(r0 - r1).max(axis=2) > 0).sum())
    check(diff_premier > 100, f"premier plan animé (brasiers) : {diff_premier} px changent frame 0->1")
    return erreurs


def main() -> int:
    erreurs = verifier()
    if erreurs:
        print(f"ECHECS ({len(erreurs)}) :")
        for e in erreurs:
            print(" -", e)
        return 1
    print("OK : intégration 8124 vérifiée (placements, collisions, runtime candidat, "
          "jouabilité, cinématique, rendu) — non testé en jeu.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
