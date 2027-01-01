#!/usr/bin/env python3
"""Falaise de la guilde (guilde_cliff) : pose deux braseros de part et
d'autre de la porte de guilde, avec la lumière de nuit du Marché noir.

Mécanisme du Marché noir (reverie_marche_noir_<phase>) :
- les flammes et la coupe vivent dans le calque « Premier plan » ;
- la lumière au sol est peinte dans le calque « Lumières » — des tuiles
  de dégradé sombre adaptées au sol de grotte du Marché, INCPIABLES
  telles quelles sur l'herbe de la falaise (elles y feraient une dalle
  brune rectangulaire).

Ici, on reproduit l'effet à l'identique d'intensité, sans copier le
calque : pour chaque phase, on mesure les multiplicateurs de luminance
par canal du composite du Marché (anneaux de 1 tuile autour de son
brasero sud-ouest, médiane hors flammes), puis on applique le même
éclaircissement radial chaud aux tuiles du calque « Floor » de la
falaise autour des nouvelles coupes (ré-encodage en nouvelles tuiles
ajoutées en fin de banque, comme tools/fix_marhtile_marche_noir.py).

Les flammes/coupe sont copiées du calque « Premier plan » du Marché
(inondation depuis la coupe du brasero sud-ouest). Emprise de la coupe
bloquée au sol (Tags=1), flammes libres, comme au Marché.

Cibles : coupes centrées en tuiles (25, 36) et (34, 36), de part et
d'autre de la PorteGuilde (collider tuiles x28-31, y32-33).

Usage : python3 tools/poser_braseros_guilde_cliff.py [--check]
"""
import copy
import io
import struct
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from lib_tiles import load_map, save_map, read_tilesheet  # noqa: E402

PHASES = ("jour", "aube", "crepuscule", "nuit")
SEED_MARCHE = (29, 45)          # coupe du brasero sud-ouest du Marché
CIBLES = ((25, 36), (34, 36))   # coupes sur la falaise (tuiles)
Fenetre = (24, 38, 35, 51)      # x0, y0, x1, y1 (inclus) côté Marché
RAYON_HALO = 7.5                # tuiles : au-delà, multiplicateur = 1

# Multiplicateurs (R, G, B) mesurés sur le composite du Marché par phase,
# anneaux de 1 tuile (centre 0.5 en première position), médiane hors
# flammes, anneaux 0-1 remplacés par le pic (0-1 faussés par l'ombre de
# la coupe). Relevé le 2027-01-01 ; voir --check (re-mesure indicative).
PROFILS = {
    "jour":       [(1.07, 1.13, 1.20), (1.07, 1.13, 1.20), (1.07, 1.13, 1.20),
                   (1.08, 1.13, 1.20), (1.02, 1.06, 1.07), (1.01, 1.02, 1.02), (1.01, 1.02, 1.02)],
    "aube":       [(1.15, 1.18, 1.24), (1.15, 1.18, 1.24), (1.15, 1.18, 1.24),
                   (1.14, 1.24, 1.32), (1.04, 1.08, 1.11), (1.02, 1.03, 1.03), (1.02, 1.03, 1.03)],
    "crepuscule": [(1.21, 1.29, 1.48), (1.21, 1.29, 1.48), (1.21, 1.29, 1.48),
                   (1.19, 1.40, 1.64), (1.04, 1.14, 1.24), (1.00, 1.05, 1.04), (1.00, 1.03, 1.00)],
    "nuit":       [(2.07, 1.62, 1.41), (2.07, 1.62, 1.41), (2.07, 1.62, 1.41),
                   (1.96, 1.81, 1.56), (1.54, 1.49, 1.19), (1.07, 1.08, 1.00), (1.00, 1.03, 1.00)],
}


def multiplicateur(phase, d_tuiles):
    """(R, G, B) par interpolation sur les centres d'anneaux (r+0.5)."""
    profil = PROFILS[phase]
    if d_tuiles >= RAYON_HALO:
        return (1.0, 1.0, 1.0)
    pts = [(i + 0.5, profil[i]) for i in range(len(profil))] + [(RAYON_HALO, (1.0, 1.0, 1.0))]
    if d_tuiles <= pts[0][0]:
        return pts[0][1]
    for (x0, v0), (x1, v1) in zip(pts, pts[1:]):
        if x0 <= d_tuiles <= x1:
            t = (d_tuiles - x0) / (x1 - x0) if x1 > x0 else 0.0
            return tuple(max(1.0, v0[i] + (v1[i] - v0[i]) * t) for i in range(3))
    return (1.0, 1.0, 1.0)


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


def cellule_pleine(tiles, x, y):
    if not (0 <= x < len(tiles) and 0 <= y < len(tiles[x])):
        return None
    c = tiles[x][y]
    return c if c and c.get("Layers") else None


def inondation(tiles, seed):
    """Cells pleines connexes (4-dir) contenant la graine la plus proche."""
    x0, y0, x1, y1 = Fenetre
    cand = [(abs(x - seed[0]) + abs(y - seed[1]), (x, y))
            for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)
            if cellule_pleine(tiles, x, y)]
    assert cand, "aucune cellule dans la fenêtre"
    cand.sort()
    depart = cand[0][1]
    motif, file = {}, deque([depart])
    vu = {depart}
    while file:
        x, y = file.popleft()
        motif[(x - seed[0], y - seed[1])] = tiles[x][y]
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n not in vu and cellule_pleine(tiles, n[0], n[1]):
                vu.add(n)
                file.append(n)
    return motif, depart


def motif_ascii(motif):
    xs = [d[0] for d in motif]; ys = [d[1] for d in motif]
    return "\n".join("".join("#" if (x, y) in motif else "."
                             for x in range(min(xs), max(xs) + 1))
                     for y in range(min(ys), max(ys) + 1))


def cellule_vide_modele(tiles):
    for col in tiles:
        for c in col:
            if c and not c.get("Layers"):
                return copy.deepcopy(c)
    return {"AutoTileset": "", "Associates": [], "Layers": [], "NeighborCode": -1}


def traiter_phase(phase, check):
    _, mobj = load_map(ROOT / f"game/Data/Ground/reverie_marche_noir_{phase}.rsground")
    _, mcells = read_tilesheet(ROOT / f"game/Content/Tile/Destiny_reverie_marche_noir_{phase}.tile")
    mot_pp, graine_pp = inondation(mobj["Layers"][2]["Tiles"], SEED_MARCHE)
    print(f"--- {phase} : flammes {len(mot_pp)} cases (graine {graine_pp})")
    print(motif_ascii(mot_pp))

    gpath = ROOT / f"game/Data/Ground/guilde_cliff_{phase}.rsground"
    gdoc, gobj = load_map(gpath)
    sheet = f"Destiny_GuildeCliff_{phase.capitalize()}_059"
    bpath = ROOT / f"game/Content/Tile/{sheet}.tile"
    tile_size, entries = lire_banque(bpath.read_bytes())
    existantes = {(x, y) for x, y, _ in entries}
    max_y = max(y for _x, y in existantes)
    max_x = max(x for x, _y in existantes)
    largeur = max(64, max_x + 1)
    compteur = [0]
    nouvelles = {}

    def nouvel_emplacement():
        while True:
            pos = (compteur[0] % largeur, max_y + 1 + compteur[0] // largeur)
            compteur[0] += 1
            if pos not in existantes:
                return pos

    def append_image(im):
        pos = nouvel_emplacement()
        existantes.add(pos)
        entries.append((pos[0], pos[1], png_bytes(im)))
        return pos

    def recopier(cell):
        c = copy.deepcopy(cell)
        for sous in c.get("Layers") or []:
            for fr in sous.get("Frames") or []:
                cle = (fr["Sheet"], fr["TexLoc"]["X"], fr["TexLoc"]["Y"])
                if cle not in nouvelles:
                    nouvelles[cle] = append_image(mcells[(cle[1], cle[2])])
                fr["Sheet"] = sheet
                fr["TexLoc"] = {"X": nouvelles[cle][0], "Y": nouvelles[cle][1]}
        return c

    # Banco de la falaise (sol + mer éventuelle) pour le halo
    bancs = {}
    for nom in {sheet, sheet.replace("_059", "_Mer_059")}:
        p2 = ROOT / f"game/Content/Tile/{nom}.tile"
        if p2.exists():
            _, bancs[nom] = read_tilesheet(p2)

    idx_obj = next(i for i, l in enumerate(gobj["Layers"]) if l["Name"] == "Objects Over")
    grille_obj = gobj["Layers"][idx_obj]["Tiles"]
    nx, ny = len(gobj["obstacles"]), len(gobj["obstacles"][0])

    for cible in CIBLES:
        conf = []
        for (dx, dy), cell in mot_pp.items():
            x, y = cible[0] + dx, cible[1] + dy
            if not (0 <= x < nx and 0 <= y < ny):
                conf.append(((x, y), "hors grille")); continue
            if grille_obj[x][y] and grille_obj[x][y].get("Layers"):
                conf.append(((x, y), "déjà occupée")); continue
            if not check:
                grille_obj[x][y] = recopier(cell)
        print(f"  flammes -> coupe {cible} : {len(mot_pp)} cases"
              + (f", CONFLITS {conf}" if conf else ""))

    # --- Halo lumineux sur le calque Floor (éclaircissement radial calibré)
    centres_px = [((x + 0.5) * 8, (y + 0.5) * 8) for x, y in CIBLES]
    idx_floor = next(i for i, l in enumerate(gobj["Layers"]) if l["Name"] == "Floor")
    grille_floor = gobj["Layers"][idx_floor]["Tiles"]
    touchees = 0
    for cx in range(nx):
        for cy in range(ny):
            cell = grille_floor[cx][cy]
            if not cell or not cell.get("Layers"):
                continue
            # distance mini du centre de la case aux coupes (tuiles)
            ccx, ccy = (cx + 0.5) * 8, (cy + 0.5) * 8
            dmin = min((((ccx - px) ** 2 + (ccy - py) ** 2) ** 0.5) for px, py in centres_px) / 8
            if dmin > RAYON_HALO + 1:
                continue
            for sous in cell["Layers"]:
                for fr in sous.get("Frames") or []:
                    src = bancs[fr["Sheet"]][(fr["TexLoc"]["X"], fr["TexLoc"]["Y"])]
                    if check:
                        touchees += 1
                        continue
                    im = src.copy()
                    px_data = im.load()
                    change = False
                    for iy in range(8):
                        for ix in range(8):
                            gx, gy = cx * 8 + ix, cy * 8 + iy
                            d = min((((gx - px) ** 2 + (gy - py) ** 2) ** 0.5)
                                    for px, py in centres_px) / 8
                            m = multiplicateur(phase, d)
                            if m == (1.0, 1.0, 1.0):
                                continue
                            r, g, b, a = px_data[ix, iy]
                            nr = min(255, int(round(r * m[0])))
                            ng = min(255, int(round(g * m[1])))
                            nb = min(255, int(round(b * m[2])))
                            if (nr, ng, nb) != (r, g, b):
                                px_data[ix, iy] = (nr, ng, nb, a)
                                change = True
                    if change:
                        pos = append_image(im)
                        fr["TexLoc"] = {"X": pos[0], "Y": pos[1]}
                        touchees += 1
    print(f"  halo sol : {touchees} tuiles ré-encodées (pic R x{PROFILS[phase][2][0]})")

    # Obstacles : emprise de la coupe (lignes dy >= 0 du motif flammes)
    empreinte = set()
    for cible in CIBLES:
        for (dx, dy) in mot_pp:
            if dy >= 0:
                empreinte.add((cible[0] + dx, cible[1] + dy))
    for (x, y) in empreinte:
        if not check:
            gobj["obstacles"][x][y]["Tags"] = 1
    print(f"  obstacles coupe : {sorted(empreinte)}")

    if check:
        print("  [check] rien écrit")
        return
    ecrire_banque(bpath, tile_size, entries)
    save_map(gpath, gdoc)
    print(f"  écrit : {gpath.name} + {bpath.name} (banque {tile_size}px)")


def main():
    check = "--check" in sys.argv[1:]
    for phase in PHASES:
        traiter_phase(phase, check)
    print("terminé." + (" (check seul, rien écrit)" if check else ""))


if __name__ == "__main__":
    main()
