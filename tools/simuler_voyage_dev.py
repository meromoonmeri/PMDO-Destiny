#!/usr/bin/env python3
"""Simulation du voyage Dev : warp direct couloir -> Marché noir (et retour).

Le binaire PMDO Dev ne tourne pas dans le sandbox : cette simulation rejoue
fidèlement le chemin de données du moteur pour chaque saut de la chaîne
réelle (GAME:EnterGroundMap('reverie', <carte>, 'entrance')) :

1. chargement du ground installé (parse JSON) ;
2. pour CHAQUE tuile référencée : recherche de l'offset dans l'index des
   planches (game/Content/Tile/index.idx, format TileGuide du moteur),
   seek dans le .tile, lecture de la longueur int64, décodage du PNG —
   exactement GraphicsManager.GetTile -> BaseSheet.Load, le code qui
   levait les erreurs « Error retrieving tile ... » (index périmé) ;
3. rendu moteur tick 0 (render_ground_moteur) : 0 orphelin exigé ;
4. traversabilité réelle : BFS dans la grille d'obstacles installée,
   entrée -> portail (fermé, puis ouvert) -> PassageNord, côté couloir ;
   entrée MN -> Passage0 + points de cinématique, côté Marché noir.

Chaîne simulée (script destiny.couloir_scene / souterrain_scene) :
  warp 'reverie'/'reverie_couloir_<amb>' entrance
    -> marche nord, cinématique du portail, PassageNord_Touch
  warp 'reverie'/'reverie_marche_noir[_<amb>]' entrance   (arrivée MN)
    -> salle complète, sortie sud Passage0
  (retour par Passage0_Touch)

Sortie : /home/user/simulation_voyage_dev.txt. Code retour 1 si un saut échoue.
"""
from __future__ import annotations

import io
import json
import struct
import sys
from collections import deque
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import render_ground_moteur as rgm  # noqa: E402

CELL = 8
SHEETS = (["reverie_couloir_jour", "reverie_couloir_aube",
           "reverie_couloir_crepuscule", "reverie_couloir_nuit"]
          + ["Destiny_reverie_marche_noir", "Destiny_reverie_marche_noir_jour",
             "Destiny_reverie_marche_noir_aube",
             "Destiny_reverie_marche_noir_crepuscule",
             "Destiny_reverie_marche_noir_nuit"])
MN_PAR_AMB = {"jour": "reverie_marche_noir", "aube": "reverie_marche_noir_aube",
              "crepuscule": "reverie_marche_noir_crepuscule",
              "nuit": "reverie_marche_noir_nuit"}


def index_offsets(cibles: set[str]) -> dict[str, dict[tuple[int, int], int]]:
    """Offsets (TileGuide) des planches cibles, lus en streaming dans l'index."""
    out: dict[str, dict[tuple[int, int], int]] = {}
    with open(ROOT / "game/Content/Tile/index.idx", "rb") as f:
        cnt, = struct.unpack("<i", f.read(4))
        for _ in range(cnt):
            shift = slen = 0
            while True:
                b = f.read(1)[0]
                slen |= (b & 0x7F) << shift
                shift += 7
                if not b & 0x80:
                    break
            name = f.read(slen).decode("utf-8")
            _ts, tct = struct.unpack("<ii", f.read(8))
            if name in cibles:
                d = {}
                for _ in range(tct):
                    x, y, off = struct.unpack("<iiq", f.read(16))
                    d[(x, y)] = off
                out[name] = d
            else:
                f.seek(tct * 16, 1)
    return out


class PlanchesMoteur:
    """Rejoue GetTile : seek index -> longueur -> PNG (comme BaseSheet.Load)."""

    def __init__(self, index: dict):
        self.index = index
        self.raw: dict[str, bytes] = {}

    def sheet_raw(self, nom: str) -> bytes:
        if nom not in self.raw:
            self.raw[nom] = (ROOT / f"game/Content/Tile/{nom}.tile").read_bytes()
        return self.raw[nom]

    def tuile_ok(self, sheet: str, tx: int, ty: int) -> bool:
        node = self.index.get(sheet)
        if node is None:
            return False
        off = node.get((tx, ty), 0)
        if not off:
            return False
        raw = self.sheet_raw(sheet)
        if off + 8 > len(raw):
            return False
        ln, = struct.unpack_from("<q", raw, off)
        if ln <= 0 or off + 8 + ln > len(raw):
            return False
        try:
            Image.open(io.BytesIO(raw[off + 8:off + 8 + ln])).load()
        except Exception:
            return False
        return True


def grille_obstacles(obj: dict) -> list[list[bool]]:
    obs = obj["obstacles"]
    return [[bool(obs[gx][gy].get("Tags")) for gy in range(len(obs[gx]))]
            for gx in range(len(obs))]


def cellules_rect(col: dict) -> list[tuple[int, int]]:
    x, y, w, h = col["X"], col["Y"], col["Width"], col["Height"]
    return [(gx, gy) for gx in range(x // CELL, (x + w - 1) // CELL + 1)
            for gy in range(y // CELL, (y + h - 1) // CELL + 1)]


def bfs(grille, departs, cibles, bloques_extra=frozenset()):
    nx, ny = len(grille), len(grille[0])
    seen = set()
    q = deque()
    for c in departs:
        if 0 <= c[0] < nx and 0 <= c[1] < ny and not grille[c[0]][c[1]] \
                and c not in bloques_extra:
            seen.add(c)
            q.append(c)
    while q:
        gx, gy = q.popleft()
        if (gx, gy) in cibles:
            return True, seen
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (gx + dx, gy + dy)
            if 0 <= n[0] < nx and 0 <= n[1] < ny and n not in seen \
                    and not grille[n[0]][n[1]] and n not in bloques_extra:
                seen.add(n)
                q.append(n)
    return False, seen


def marqueur(obj: dict, nom: str) -> dict:
    for m in obj["Entities"][0].get("Markers", []):
        if m.get("EntName") == nom:
            return m["Collider"]
    raise KeyError(nom)


def objet(obj: dict, nom: str) -> dict:
    for o in obj["Entities"][0].get("GroundObjects", []):
        if o.get("EntName") == nom:
            return o
    raise KeyError(nom)


def simuler_saut(planches: PlanchesMoteur, stem: str, lignes: list[str]) -> dict:
    """Charge la map comme le moteur : tuiles GetTile + rendu tick 0."""
    obj = rgm.charge(stem)
    refs = set()
    for layer in obj.get("Layers") or []:
        for col in layer.get("Tiles") or []:
            for c in col:
                for sub in c.get("Layers") or []:
                    for fr in sub.get("Frames") or []:
                        refs.add((fr.get("Sheet") or "", fr["TexLoc"]["X"], fr["TexLoc"]["Y"]))
    echecs = [r for r in refs if not planches.tuile_ok(*r)]
    _rendu, orph = rgm.rendu(rgm.prepare(obj), 0)
    lignes.append(f"  planches référencées : {len({r[0] for r in refs})} "
                  f"({len(refs)} tuiles uniques) — échecs GetTile : {len(echecs)}"
                  + (f" ex. {echecs[:3]}" if echecs else ""))
    lignes.append(f"  rendu moteur tick 0 : orphelins {orph}")
    return {"obj": obj, "ok": not echecs and orph == 0}


def main() -> int:
    lignes = [
        "SIMULATION DE VOYAGE DEV — warp direct couloir <-> Marché noir",
        "Chaîne réelle (Lua) : reverie_couloir_<amb> entrance -> PassageNord ->",
        "EnterGroundMap('reverie', CarteMarcheNoir(), 'entrance') -> salle MN",
        "-> Passage0. Rejouée ici sur les données installées : seek index",
        "TileGuide + décodage PNG de chaque tuile (GetTile/BaseSheet.Load),",
        "rendu moteur tick 0, BFS dans les obstacles installés.",
        "",
    ]
    index = index_offsets(set(SHEETS))
    lignes.append(f"index TileGuide lu : {len(index)} planches cibles présentes")
    planches = PlanchesMoteur(index)
    ok_global = len(index) == len(SHEETS)

    for amb in ("jour", "aube", "crepuscule", "nuit"):
        stem_c = f"reverie_couloir_{amb}"
        stem_m = MN_PAR_AMB[amb]
        lignes.append(f"[{amb}] SAUT 1 — warp reverie/{stem_c} @ entrance")
        r_c = simuler_saut(planches, stem_c, lignes)
        obj_c = r_c["obj"]
        grille_c = grille_obstacles(obj_c)
        dep_c = cellules_rect(marqueur(obj_c, "entrance"))
        portail = objet(obj_c, "PortailCouloir")
        cellules_portail = set(cellules_rect(portail["Collider"]))
        sud_portail = {(gx, max(cellules_portail, key=lambda c: c[1])[1] + 1)
                       for gx in range(min(c[0] for c in cellules_portail),
                                       max(c[0] for c in cellules_portail) + 1)}
        atteints, _ = bfs(grille_c, dep_c, sud_portail, cellules_portail)
        lignes.append(f"  à pied entrance -> face sud du portail (fermé, déclenchement "
                      f"cinématique) : {'OK' if atteints else 'ÉCHEC'}")
        nord = set(cellules_rect(objet(obj_c, "PassageNord")["Collider"]))
        atteints2, _ = bfs(grille_c, dep_c, nord)
        lignes.append(f"  portail ouvert -> PassageNord touchable : "
                      f"{'OK' if atteints2 else 'ÉCHEC'}")
        sud_c = set(cellules_rect(objet(obj_c, "PassageSud")["Collider"]))
        atteints_sud, _ = bfs(grille_c, dep_c, sud_c, cellules_portail)
        lignes.append(f"  retour sud entrance -> PassageSud : {'OK' if atteints_sud else 'ÉCHEC'}")

        lignes.append(f"[{amb}] SAUT 2 — warp reverie/{stem_m} @ entrance (arrivée MN)")
        r_m = simuler_saut(planches, stem_m, lignes)
        obj_m = r_m["obj"]
        grille_m = grille_obstacles(obj_m)
        dep_m = cellules_rect(marqueur(obj_m, "entrance"))
        p0 = set(cellules_rect(objet(obj_m, "Passage0")["Collider"]))
        atteints3, _ = bfs(grille_m, dep_m, p0)
        lignes.append(f"  à pied entrance MN -> Passage0 (sortie sud) : "
                      f"{'OK' if atteints3 else 'ÉCHEC'}")
        creneau = {(328 // CELL, 384 // CELL), (328 // CELL, 360 // CELL)}
        atteints4, _ = bfs(grille_m, dep_m, creneau)
        lignes.append(f"  départ cinématique MN (328,384)->(328,360) libres : "
                      f"{'OK' if atteints4 else 'ÉCHEC'}")
        lignes.append("")
        ok_global &= r_c["ok"] and r_m["ok"] and atteints and atteints2 \
            and atteints_sud and atteints3 and atteints4

    lignes.append(f"VERDICT : {'VOYAGE SIMULÉ OK — aucun échec GetTile, trajets libres' if ok_global else 'ÉCHEC(S) — voir ci-dessus'}")
    txt = Path("/home/user/simulation_voyage_dev.txt")
    txt.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    lignes.append(f"rapport -> {txt}")
    print("\n".join(lignes))
    return 0 if ok_global else 1


if __name__ == "__main__":
    sys.exit(main())
