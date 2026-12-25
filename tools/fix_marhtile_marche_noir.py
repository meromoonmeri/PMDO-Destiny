#!/usr/bin/env python3
"""Marché noir (reverie_marche_noir) : collisions des objets solides et
réparation de l'enclos est (ombre sud-est / caisse tronquée).

Contexte (retour de jeu après la 0.9.2) : les piliers rocheux, les deux
braseros du sud, les tabourets du tapis central et la clôture ouest de
l'enclos est étaient traversables, et l'enclos est contenait un rectangle
d'ombre noire opaque tronquant un tonneau et une caisse contre le mur.

Ce script, de façon reproductible :
1. pose les collisions (`obstacles[].Tags`) sur les emprises au sol de ces
   objets, puis vérifie par parcours en grille que la route
   entrée -> retour et l'approche des 13 personnages restent possibles ;
2. répare l'image du calque « Sol » dans l'enclos est : sol restauré par
   tuilage miroir d'une bande de sol propre voisine, mur est restauré
   depuis le mur au nord, tonneau et caisse entiers (clones des objets
   intacts de l'enclos sud-ouest, non tronqués par le bas de l'ombre),
   puis ombre douce dégradée vers l'est, adoucie au nord et au sud ;
3. ré-encode les cases touchées dans une copie de la banque
   `Destiny_reverie_marche_noir.tile` (nouveaux TexLoc ajoutés en fin de
   planche, octets des autres tuiles inchangés) et met à jour le
   `.rsground` (format compact d'origine conservé).

Usage : python3 tools/fix_marhtile_marche_noir.py [--check]
  --check : calcule et vérifie tout, sans rien écrire.
"""
from __future__ import annotations

import copy
import io
import json
import struct
import sys
from collections import deque
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from lib_tiles import read_tilesheet, render_layer  # noqa: E402

GROUND = ROOT / "game/Data/Ground/reverie_marche_noir.rsground"
TILE = ROOT / "game/Content/Tile/Destiny_reverie_marche_noir.tile"
SHEET = "Destiny_reverie_marche_noir"
NX, NY = 84, 56

# Zone réparée visuellement : enclos est, x 575..672, y 208..282 (pixels).
EDIT_X0, EDIT_Y0, EDIT_X1, EDIT_Y1 = 575, 208, 672, 282


def bloc(obstacles, x0, x1, y0, y1):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            obstacles[x][y]["Tags"] = 1


def poser_collisions(obstacles):
    """Emprises au sol (cases de 8 px) des objets solides du marché.

    Les caisses des enclos sud-ouest/sud-est, les comptoirs et les palissades
    sud sont déjà dans la zone bloquée du plan : rien à ajouter de ce côté.
    """
    # Pilier sud-ouest (rocher + racines + pierres de base)
    bloc(obstacles, 22, 28, 33, 36)
    bloc(obstacles, 21, 29, 37, 43)
    bloc(obstacles, 21, 30, 44, 45)
    bloc(obstacles, 25, 30, 46, 46)
    # Pilier sud-est
    bloc(obstacles, 56, 63, 33, 36)
    bloc(obstacles, 54, 63, 40, 43)
    bloc(obstacles, 53, 63, 44, 45)
    bloc(obstacles, 54, 58, 46, 46)
    # Braseros du sud (pieds et coupe, la flamme du premier plan reste libre)
    bloc(obstacles, 31, 33, 43, 46)
    bloc(obstacles, 51, 54, 43, 46)
    # Tabourets autour du tapis central (les deux tables étaient déjà bloquées)
    bloc(obstacles, 26, 27, 24, 25)
    bloc(obstacles, 26, 27, 32, 33)
    bloc(obstacles, 54, 55, 24, 25)
    bloc(obstacles, 54, 55, 32, 33)
    bloc(obstacles, 24, 25, 27, 28)
    bloc(obstacles, 55, 56, 27, 28)
    # Clôture ouest de l'enclos est (mur et clôtures sud/nord déjà bloqués)
    bloc(obstacles, 67, 68, 25, 34)


def verifier_parcours(obj, obstacles):
    """Même modèle que tools/tests/test_marche_noir.py (boîte 16x16, pas de 8)."""
    entities = obj["Entities"][0]
    blocks = [
        (o["Collider"]["X"], o["Collider"]["Y"], o["Collider"]["Width"], o["Collider"]["Height"])
        for o in entities["GroundObjects"] if not o["Passable"]
    ]

    def free(x, y):
        if not (0 <= x <= NX * 8 - 16 and 0 <= y <= NY * 8 - 16):
            return False
        for gx in range(x // 8, (x + 15) // 8 + 1):
            for gy in range(y // 8, (y + 15) // 8 + 1):
                if obstacles[gx][gy]["Tags"]:
                    return False
        return not any(
            x < bx + bw and x + 16 > bx and y < by + bh and y + 16 > by
            for bx, by, bw, bh in blocks
        )

    markers = {m["EntName"]: m for m in entities["Markers"]}
    start = (markers["entrance"]["Collider"]["X"], markers["entrance"]["Collider"]["Y"])
    finish = (markers["retour"]["Collider"]["X"], markers["retour"]["Collider"]["Y"])
    assert free(*start) and free(*finish), "marqueur entrée/retour bloqué"
    visited = {start}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((8, 0), (-8, 0), (0, 8), (0, -8)):
            point = (x + dx, y + dy)
            if point not in visited and free(*point):
                visited.add(point)
                queue.append(point)
    assert finish in visited, "le passage entrée -> retour est bloqué"
    for character in entities["MapChars"]:
        npc = character["serializationLoc"]
        close = any(
            max(0, abs(x - npc["X"]) - 16) + max(0, abs(y - npc["Y"]) - 16) <= 24
            for x, y in visited
        )
        assert close, f"personnage inaccessible : {character['EntName']}"


def feather_paste(base, patch, pos, feather=6):
    w, h = patch.size
    mask = Image.new("L", (w, h), 0)
    mp = list(mask.getdata())
    for yy in range(h):
        for xx in range(w):
            d = min(xx, yy, w - 1 - xx, h - 1 - yy)
            mp[yy * w + xx] = 255 if d >= feather else int(255 * (d + 1) / (feather + 1))
    mask.putdata(mp)
    base.paste(patch, pos, mask)


def reparer_sol(sol):
    """Répare l'enclos est sur l'image du calque Sol (672x448, RGBA)."""
    orig = sol.copy()
    # 1) Sol : tuilage miroir (deux axes) d'une bande propre à l'ouest de
    #    l'enclos (x 500..536, y 212..278, sans tapis ni clôture).
    strip = orig.crop((500, 212, 536, 278))  # 36x66
    base = Image.new("RGBA", (EDIT_X1 - EDIT_X0, EDIT_Y1 - EDIT_Y0), (0, 0, 0, 0))

    def mir_x(v):
        pp = v % 72
        return pp if pp < 36 else 71 - pp

    def mir_y(v):
        pp = v % 132
        return pp if pp < 66 else 131 - pp

    for xx in range(base.width):
        sx = mir_x(xx)
        for yy in range(base.height):
            base.putpixel((xx, yy), strip.getpixel((sx, mir_y(yy - 4))))
    feather_paste(sol, base, (EDIT_X0, EDIT_Y0), 8)
    # 2) Mur est : bande du mur au nord de l'enclos, adoucie.
    feather_paste(sol, orig.crop((640, 134, 672, 208)), (640, 208), 6)
    # 3) Tonneau et caisse entiers (clones des objets intacts sud-ouest),
    #    posés entièrement dans l'enclos, au-dessus de la clôture sud.
    feather_paste(sol, orig.crop((118, 326, 150, 362)), (588, 230), 5)
    feather_paste(sol, orig.crop((78, 325, 118, 355)), (624, 228), 5)
    # 4) Ombre douce : dégradé horizontal vers l'est, adouci au nord et au sud
    #    (aucun bord droit qui tronque les objets).
    ov = Image.new("RGBA", sol.size, (0, 0, 0, 0))
    op = list(ov.getdata())
    for yy in range(EDIT_Y0, EDIT_Y1):
        fy = 1.0
        if yy < EDIT_Y0 + 8:
            fy = (yy - EDIT_Y0) / 8
        if yy > EDIT_Y1 - 14:
            fy = max(0.0, (EDIT_Y1 - yy) / 14)
        for xx in range(EDIT_X0, EDIT_X1):
            op[yy * sol.width + xx] = (0, 0, 0, int(52 * ((xx - EDIT_X0) / (EDIT_X1 - EDIT_X0)) * fy))
    ov.putdata(op)
    sol.alpha_composite(ov)
    return sol


def lire_banque(raw):
    tile_size, count = struct.unpack_from("<ii", raw, 0)
    entries = []
    for i in range(count):
        x, y, off = struct.unpack_from("<iiq", raw, 8 + 16 * i)
        (ln,) = struct.unpack_from("<q", raw, off)
        entries.append((x, y, raw[off + 8: off + 8 + ln]))
    return tile_size, entries


def ecrire_banque(path, tile_size, entries):
    out = io.BytesIO()
    out.write(struct.pack("<ii", tile_size, len(entries)))
    header_at = out.tell()
    for _ in entries:
        out.write(b"\0" * 16)
    offsets = []
    for _x, _y, png in entries:
        offsets.append(out.tell())
        out.write(struct.pack("<q", len(png)))
        out.write(png)
    body = out.getvalue()
    out = io.BytesIO(body)
    for i, ((x, y, _png), off) in enumerate(zip(entries, offsets)):
        out.seek(8 + 16 * i)
        out.write(struct.pack("<iiq", x, y, off))
    path.write_bytes(out.getvalue())


def png_bytes(im):
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=False)
    return buf.getvalue()


def main():
    check_only = "--check" in sys.argv[1:]
    doc = json.loads(GROUND.read_text(encoding="utf-8-sig"))
    obj = doc["Object"]
    assert obj["AssetName"] == "reverie_marche_noir"

    obstacles = copy.deepcopy(obj["obstacles"])
    poser_collisions(obstacles)
    verifier_parcours(obj, obstacles)
    print("collisions posées ; parcours entrée->retour et PNJ vérifiés (modèle statique)")

    _ts, cells = read_tilesheet(TILE)
    banks = {SHEET: cells}
    sol = render_layer(obj, 0, banks, NX, NY).convert("RGBA")
    sol = reparer_sol(sol)

    # Cases touchées : intersection de la zone réparée avec la grille.
    cx0, cx1 = EDIT_X0 // 8 - 1, (EDIT_X1 - 1) // 8
    cy0, cy1 = EDIT_Y0 // 8, (EDIT_Y1 - 1) // 8
    sol_tiles = obj["Layers"][0]["Tiles"]
    template = None
    for col in sol_tiles:
        for cell in col:
            if cell.get("Layers"):
                template = copy.deepcopy(cell["Layers"][0])
                break
        if template:
            break
    assert template is not None

    _tile_size, entries = lire_banque(TILE.read_bytes())
    existing = {(x, y) for x, y, _png in entries}
    max_y = max(y for _x, y in existing)
    next_pos = 0

    def new_texloc():
        nonlocal next_pos
        while True:
            pos = (next_pos % 64, max_y + 1 + next_pos // 64)
            next_pos += 1
            if pos not in existing:
                return pos

    changed = 0
    for cx in range(cx0, cx1 + 1):
        for cy in range(cy0, cy1 + 1):
            crop = sol.crop((cx * 8, cy * 8, cx * 8 + 8, cy * 8 + 8))
            if not any(p[3] > 0 for p in crop.getdata()):
                continue
            cell = sol_tiles[cx][cy]
            if not cell.get("Layers"):
                track = copy.deepcopy(template)
                track["Frames"] = [{"Sheet": SHEET, "TexLoc": {"X": 0, "Y": 0}}]
                track["FrameLength"] = 1
                cell["Layers"] = [track]
            tx, ty = new_texloc()
            entries.append((tx, ty, png_bytes(crop)))
            cell["Layers"][0]["Frames"][0]["TexLoc"] = {"X": tx, "Y": ty}
            changed += 1
    print(f"enclos est réparé : {changed} cases ré-encodées en fin de planche")

    # Contrôle visuel statique : plus aucune case quasi noire dans l'enclos.
    for cx in range(72, 82):
        for cy in range(26, 35):
            crop = sol.crop((cx * 8, cy * 8, cx * 8 + 8, cy * 8 + 8))
            opaque = [p for p in crop.getdata() if p[3] > 200]
            dark = sum(1 for p in opaque if p[0] < 25 and p[1] < 25 and p[2] < 30)
            assert dark < 40, f"case encore quasi noire après réparation : {(cx, cy)}"
    print("enclos est : aucune case quasi noire résiduelle")

    if check_only:
        print("--check : aucun fichier écrit")
        return 0

    obj["obstacles"] = obstacles
    GROUND.write_bytes(json.dumps(doc, separators=(",", ":")).encode("utf-8"))
    ecrire_banque(TILE, _tile_size, entries)
    print(f"écrit : {GROUND.relative_to(ROOT)} et {TILE.relative_to(ROOT)} "
          f"({len(entries)} tuiles)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
