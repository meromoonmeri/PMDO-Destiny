#!/usr/bin/env python3
"""Intègre en jeu les collisions peintes dans l'éditeur du Marché noir.

Source (autorité) : editeur-complet/disposition_validee_8124.json
  - murs_peints        : cellules ["x,y", ...] (peinture mode dev + rectangles)
  - collisions_libres  : rectangles {x, y, largeur, hauteur} (inclut les murs fusionnés)
  - items[].extra.col  : collisions tracées par objet (rectangle local, flip géré)

Règles appliquées sur Object.obstacles du .rsground (grille 84x56, cellules 8 px) :
  - les cellules visées passent à bloqué (Tags=1) ;
  - l'espace des PNJ reste LIBRE : les cellules couvrant leur serializationLoc
    (16x16) sont forcées à libre, pour ne jamais bloquer/déplacer un Pokémon
    assis ou derrière son comptoir (le comptoir, lui, reste bloqué) ;
  - aucun autre obstacle n'est modifié ;
  - contrôle d'accessibilité : flood-fill depuis le marqueur "entrance"
    jusqu'à chaque PNJ et aux passages Passage0/Passage1.

Usage :
  python3 tools/integrer_collisions_marche_noir.py           # dry-run, rien n'est écrit
  python3 tools/integrer_collisions_marche_noir.py --apply   # écrit le .rsground (sauvegarde horodatée)
"""
import copy
import datetime
import json
import pathlib
import shutil
import sys
from collections import deque

ROOT = pathlib.Path(__file__).resolve().parents[1]
EDITEUR = ROOT / "artwork/reverie-marche-noir/version-integree-meublee-v1/editeur-complet"
DISPO = EDITEUR / "disposition_validee_8124.json"
CATALOGUE = EDITEUR / "catalogue.json"
RSG = ROOT / "game/Data/Ground/reverie_marche_noir.rsground"
CELL = 8


def rect_cells(x, y, w, h, gw, gh):
    """Cellules (cx, cy) couvertes par un rectangle en pixels monde."""
    cx0 = max(0, int(x) // CELL)
    cy0 = max(0, int(y) // CELL)
    cx1 = min(gw - 1, (int(x) + max(1, int(w)) - 1) // CELL)
    cy1 = min(gh - 1, (int(y) + max(1, int(h)) - 1) // CELL)
    return {(cx, cy) for cx in range(cx0, cx1 + 1) for cy in range(cy0, cy1 + 1)}


def tag_value(cell, value):
    """Écrit un Tag en conservant le type (int/str) déjà présent dans la grille."""
    old = cell.get("Tags", 0)
    cell["Tags"] = str(value) if isinstance(old, str) else int(value)


def tag_read(cell):
    t = cell.get("Tags", 0)
    return int(str(t).split()[0]) if str(t).strip() != "" else 0


def main():
    apply = "--apply" in sys.argv
    dispo = json.loads(DISPO.read_text(encoding="utf-8"))
    catalogue = {}
    if CATALOGUE.exists():
        for ent in json.loads(CATALOGUE.read_text(encoding="utf-8")):
            if isinstance(ent, dict) and "id" in ent:
                catalogue[ent["id"]] = ent

    raw = RSG.read_bytes()
    data = json.loads(raw.decode("utf-8"))
    obj = data["Object"]
    obstacles = obj["obstacles"]
    gw, gh = len(obstacles), len(obstacles[0])
    print(f"Grille du jeu : {gw}x{gh} cellules de {CELL} px")

    blocked = set()
    murs = dispo.get("murs_peints") or []
    for k in murs:
        try:
            cx, cy = str(k).split(",")
            blocked.add((int(cx), int(cy)))
        except ValueError:
            print("  ! cellule murs_peints illisible ignorée :", k)
    rects = dispo.get("collisions_libres") or []
    for r in rects:
        w = r.get("largeur", r.get("w", 0))
        h = r.get("hauteur", r.get("h", 0))
        blocked |= rect_cells(r.get("x", 0), r.get("y", 0), w, h, gw, gh)
    n_extra = 0
    for it in dispo.get("items") or []:
        col = (it.get("extra") or {}).get("col")
        if not col:
            continue
        deff = catalogue.get(it.get("id"), {})
        if deff.get("type") == "pokemon":
            continue  # les marqueurs Pokémon ne bloquent jamais leur propre case
        lx = deff.get("w", col.get("w", 0)) - (col.get("x", 0) + col.get("w", 0)) if it.get("flip") else col.get("x", 0)
        blocked |= rect_cells(it.get("x", 0) + lx, it.get("y", 0) + col.get("y", 0),
                              col.get("w", 0), col.get("h", 0), gw, gh)
        n_extra += 1
    blocked = {(x, y) for (x, y) in blocked if 0 <= x < gw and 0 <= y < gh}
    print(f"Source éditeur : {len(murs)} cellules murs_peints, {len(rects)} rectangles libres, "
          f"{n_extra} collisions tracées par objet -> {len(blocked)} cellules visées")
    if not blocked:
        print("!! Aucune collision dans le fichier serveur : cliquez « Sauvegarder la disposition "
              "(serveur) » dans l'éditeur après avoir peint vos murs, puis relancez.")

    # Espace des PNJ : toujours libre (case du Pokémon, pas le comptoir).
    pnj_cells = {}
    for ch in obj["Entities"][0].get("MapChars") or []:
        loc = ch.get("serializationLoc") or {}
        if "X" not in loc:
            continue
        cells = rect_cells(loc["X"], loc["Y"], 16, 16, gw, gh)
        pnj_cells[ch.get("EntName", "?")] = cells
    protected = set().union(*pnj_cells.values()) if pnj_cells else set()
    rets = blocked & protected
    blocked -= protected
    if rets:
        names = sorted(n for n, cells in pnj_cells.items() if cells & rets)
        print(f"PNJ protégés : {len(rets)} cellule(s) de mur retirée(s) de l'espace des Pokémon ({', '.join(names)})")

    grid = [[tag_read(obstacles[x][y]) for y in range(gh)] for x in range(gw)]
    new_blocked = [(x, y) for (x, y) in sorted(blocked) if grid[x][y] == 0]
    freed_pnj = [(x, y) for (x, y) in sorted(protected) if grid[x][y] != 0]
    print(f"Nouvelles cellules bloquées en jeu : {len(new_blocked)}")
    print(f"Cellules PNJ actuellement bloquées en jeu (seront libérées) : {len(freed_pnj)} {freed_pnj[:20]}")

    # Grille après intégration (simulation)
    sim = [row[:] for row in grid]
    for (x, y) in blocked:
        sim[x][y] = 1
    for (x, y) in protected:
        sim[x][y] = 0

    # Accessibilité depuis l'entrée
    markers = {m.get("EntName"): m for m in obj["Entities"][0].get("Markers") or []}
    ent = markers.get("entrance") or {}
    ecol = ent.get("Collider") or {"X": 56, "Y": 216}
    start = (ecol["X"] // CELL, ecol["Y"] // CELL)
    seen = {start}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < gw and 0 <= ny < gh and (nx, ny) not in seen and sim[nx][ny] == 0:
                seen.add((nx, ny))
                q.append((nx, ny))
    problems = []
    for name, cells in sorted(pnj_cells.items()):
        # Interaction PMDO : une case libre atteignable devant le PNJ suffit —
        # jusqu'à 6 cellules au sud pour les marchands derrière leur comptoir
        # (comptoir bloqué entre le joueur et le Pokémon, comme à Rêverie Town).
        reachable = bool(cells & seen) or any(
            (x + dx, y + dy) in seen
            for (x, y) in cells
            for dx in (-2, -1, 0, 1, 2) for dy in range(0, 7))
        if not reachable:
            problems.append(f"PNJ injoignable (aucune case d'interaction atteignable) : {name}")
    for go in obj["Entities"][0].get("GroundObjects") or []:
        c = go.get("Collider") or {}
        cen = ((c.get("X", 0) + c.get("Width", 0) // 2) // CELL,
               (c.get("Y", 0) + c.get("Height", 0) // 2) // CELL)
        if cen not in seen and not any((cen[0] + dx, cen[1] + dy) in seen
                                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            problems.append(f"Passage inaccessible : {go.get('EntName')} (centre {cen})")
    if problems:
        print("ATTENTION accessibilité :")
        for p in problems:
            print("  -", p)
    else:
        print("Accessibilité OK : entrée -> tous les PNJ et les deux passages.")

    if not apply:
        print("\nDry-run : aucune écriture. Relancez avec --apply pour intégrer en jeu.")
        return 0

    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_dir = ROOT / "artwork/reverie-marche-noir/version-integree-meublee-v1/runtime"
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup = backup_dir / f"reverie_marche_noir.rsground.bak-avant-integration-{stamp}"
    shutil.copyfile(RSG, backup)
    for (x, y) in blocked:
        tag_value(obstacles[x][y], 1)
    for (x, y) in protected:
        tag_value(obstacles[x][y], 0)
    RSG.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"OK intégré en jeu : {len(new_blocked)} nouvelle(s) cellule(s) bloquée(s), "
          f"{len(freed_pnj)} cellule(s) PNJ libérée(s).")
    print(f"Sauvegarde pré-intégration : {backup.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
