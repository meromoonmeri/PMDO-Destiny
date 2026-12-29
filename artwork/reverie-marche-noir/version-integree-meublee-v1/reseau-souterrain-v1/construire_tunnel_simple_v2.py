#!/usr/bin/env python3
"""Tunnel simple sud→nord vers la grotte — candidat v2 (NON testé en jeu).

Choix utilisateur : tunnel presque droit sud→nord (PAS de zigzag/lacets,
PAS de salle), silhouette irrégulière sur fond noir comme les actuels
reverie_defile / reverie_lacets (rendus dans bruts/actuel_*.png).

Construction par échantillonnage strict, aucun décor IA pour sol/roche :
- sol : patch 140×140 copié 1:1 de la salle brute validée du Marché noir
  (jour, sans mobilier), répété en miroir (jointures invisibles) ;
- bordure rocheuse du tunnel : patch roche de la même map, miroir ;
- bouche de grotte nord : arche sombre (intérieur échantillonné dans la
  bouche générée v4, cadrée par la référence d'entrée image-6) ;
- cristaux turquoise : pixels réellement générés dans la v4, détournés
  par couleur et reposés aux pieds de l'arche (aucun tracé inventé).
Dimensions 320×480 (40×60 cases) comme l'actuel reverie_lacets, dont le
.rsground sert de gabarit (BlankBG noir). Asset reverie_defile (rang 1
de souterrain_scene.lua) : Passage0 sud → village, Passage1 au seuil de
la grotte → reverie_marche_noir ; marqueurs entrance (sud) / retour (nord).
"""
from __future__ import annotations

import copy
import io
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = HERE / "tunnel_v2"
W, H = 320, 480
NX, NY = W // 8, H // 8
SHEET = "Destiny_reverie_defile"
REF_JOUR = (REPO / "artwork/reverie-marche-noir/version-validee-ambiances-vides"
            / "ambiances/reverie_marche_noir_jour.png")
TEMPLATE = HERE / "bruts/template_reverie_lacets.rsground"
SRC_V4 = HERE / "bruts/decor_tunnel_simple_v4.png"

sys.path.insert(0, str(REPO / "tools"))
from lib_tiles import read_tilesheet, render_map, write_tilesheet  # noqa: E402


def mirror_tile(patch: np.ndarray, ox: int = 0, oy: int = 0) -> np.ndarray:
    ph, pw = patch.shape[:2]
    xs = (np.arange(W) + ox) % (2 * pw)
    xs = np.where(xs < pw, xs, 2 * pw - 1 - xs)
    ys = (np.arange(H) + oy) % (2 * ph)
    ys = np.where(ys < ph, ys, 2 * ph - 1 - ys)
    return patch[np.ix_(ys, xs)]


def bord_irregulier(rng: np.random.Generator, amplitude: float = 8.0) -> np.ndarray:
    brut = rng.normal(0, 1, H)
    lisse = np.convolve(brut, np.ones(17) / 17, mode="same")
    return lisse / (np.abs(lisse).max() + 1e-9) * amplitude


def cristaux_v4() -> list[Image.Image]:
    """Clusters turquoise gauche/droite de la bouche v4, détournés par couleur."""
    im = np.asarray(Image.open(SRC_V4).convert("RGB")).astype(int)
    crop = im[40:300, 430:780]
    R, G, B = crop[:, :, 0], crop[:, :, 1], crop[:, :, 2]
    turq = (G > R + 40) & (B > 100) & (G > 120)
    centre = crop.shape[1] // 2
    sprites = []
    for moitie in (turq[:, :centre], turq[:, centre:]):
        ys, xs = np.where(moitie)
        if len(xs) < 50:
            continue
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        bloc = crop[y0:y1 + 1, x0:x1 + 1]
        m = moitie[y0:y1 + 1, x0:x1 + 1]
        dil = m.copy()
        dil[1:, :] |= m[:-1, :]; dil[:-1, :] |= m[1:, :]; dil[:, 1:] |= m[:, :-1]; dil[:, :-1] |= m[:, 1:]
        spr = np.zeros((*m.shape, 4), dtype=np.uint8)
        spr[dil, :3] = np.clip(bloc[dil], 0, 255)
        spr[dil, 3] = 255
        img = Image.fromarray(spr, "RGBA").resize((x1 - x0 + 1, y1 - y0 + 1))
        sprites.append(img)
    return sprites


def classeurs_v4() -> list[Image.Image]:
    return cristaux_v4()


def construire_peinture():
    rng = np.random.default_rng(7)
    ref = np.asarray(Image.open(REF_JOUR).convert("RGB")).astype(float)
    patch_sol = ref[180:320, 200:340]          # 140×140 sol propre, std_lum ~13
    patch_roche = ref[0:140, 40:180]           # 140×140 roche haute
    tex_sol = 0.65 * mirror_tile(patch_sol, ox=37, oy=61) + 0.35 * mirror_tile(ref[250:390, 380:520], ox=91, oy=23)
    tex_roche = mirror_tile(patch_roche, ox=113, oy=19)

    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    cx = 160 + 18 * np.sin(2 * np.pi * yy / H)                    # presque droit
    demi = 92 + 12 * np.sin(np.pi * yy / H)                       # 184→208 px de large
    bruit_g = bord_irregulier(rng)[:, None]
    bruit_d = bord_irregulier(rng)[:, None]
    limite = demi + np.where(xx < cx, bruit_g, bruit_d)
    dist_edge = limite - np.abs(xx - cx)
    dedans = dist_edge > 0
    sol = dedans & (dist_edge >= 20)
    roche = dedans & (dist_edge < 20)

    # galets rocheux au sol, collés à la bordure (ne barrent jamais le centre)
    galet = np.zeros((H, W), dtype=bool)
    pass  # aucun galet : tunnel simple et propre

    # bouche de grotte nord : arche centrée sur l'axe du couloir à y=104, base y=104, faîte y=18
    acx = int(round(160 + 18 * np.sin(2 * np.pi * 104 / H)))
    arch = np.zeros((H, W), dtype=bool)
    for y in range(18, 105):
        hw = 54.0 if y >= 64 else 54.0 * np.sqrt(max(0.0, 1 - ((y - 64) / 54) ** 2))
        arch[y, acx - int(round(hw)):acx + int(round(hw))] = True
    anneau = np.zeros((H, W), dtype=bool)
    for y in range(2, 121):
        hw = 54.0 if y >= 64 else 54.0 * np.sqrt(max(0.0, 1 - ((y - 64) / 54) ** 2))
        anneau[y, acx - int(round(hw)) - 16:acx + int(round(hw)) + 16] = True
    anneau &= ~arch
    haut_roche = dedans & (yy < 18) | (anneau & dedans)

    sol &= ~(galet | arch | anneau | (yy < 18))
    roche = (roche | galet | haut_roche) & ~arch
    roche |= dedans & (yy < 104) & ~arch
    sol &= yy >= 104

    img = np.zeros((H, W, 3), dtype=float)
    img[roche] = tex_roche[roche]
    img[sol] = tex_sol[sol]
    # ombre portée diffuse au pied des parois + liseré sombre côté noir
    facteur = np.clip(dist_edge / 12.0, 0.72, 1.0)
    img[sol] = img[sol] * facteur[sol][:, None]
    img[dedans & (dist_edge < 4)] *= 0.65
    # ombre des galets (décalée, avant le galet lui-même)
    ombre = np.roll(np.roll(galet, 4, axis=1), 5, axis=0) & sol
    img[ombre] *= 0.7
    # zones de lumière douce au sol (comme les lacets actuels)
    for py, off, rx, ry in ((170, -18, 52, 30), (265, 22, 58, 34), (360, -14, 54, 32), (445, 14, 48, 28)):
        pcx = 160 + 18 * np.sin(2 * np.pi * py / H) + off
        r2 = ((xx - pcx) / rx) ** 2 + ((yy - py) / ry) ** 2
        zone = sol & (r2 < 1)
        img[zone] = np.clip(img[zone] * (1 + 0.14 * (1 - r2[zone]))[:, None], 0, 255)

    # intérieur de la bouche : texture sombre échantillonnée dans la v4
    v4 = np.asarray(Image.open(SRC_V4).convert("RGB")).astype(float)
    patch_sombre = v4[80:220, 540:680]
    ph, pw = patch_sombre.shape[:2]
    xs = np.arange(W) % (2 * pw); xs = np.where(xs < pw, xs, 2 * pw - 1 - xs)
    ys = np.arange(H) % (2 * ph); ys = np.where(ys < ph, ys, 2 * ph - 1 - ys)
    sombre = patch_sombre[np.ix_(ys, xs)] * 0.5
    img[arch] = sombre[arch]
    # ombre interne de l'arche
    interieur = np.zeros_like(arch)
    interieur[1:-1, 1:-1] = arch[1:-1, 1:-1] & arch[:-2, 1:-1] & arch[2:, 1:-1] & arch[1:-1, :-2] & arch[1:-1, 2:]
    bord_arch = arch & ~interieur
    img[bord_arch] *= 0.55

    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgba[..., :3] = np.clip(img, 0, 255).astype(np.uint8)
    rgba[..., 3] = np.where(dedans, 255, 0).astype(np.uint8)

    # cristaux v4 détournés, aux pieds de l'arche
    masque_cristal = np.zeros((H, W), dtype=bool)
    pil = Image.fromarray(rgba, "RGBA")
    for i, spr in enumerate(classeurs_v4()):
        facteur = 46 / spr.width
        spr = spr.resize((46, max(10, int(spr.height * facteur))), Image.NEAREST)
        x = (acx - 54 - 42) if i == 0 else (acx + 54 - 10)
        y = 118 - spr.height
        pil.alpha_composite(spr, (x, y))
        a = np.asarray(spr)[:, :, 3] > 0
        masque_cristal[y:y + spr.height, x:x + spr.width] |= a
    rgba = np.asarray(pil)
    sol_block = sol & ~masque_cristal
    return rgba, sol_block, dedans


class Banque:
    def __init__(self, sheet: str):
        self.sheet = sheet
        self.by_bytes: dict[bytes, tuple[int, int]] = {}
        self.cells: dict[tuple[int, int], Image.Image] = {}

    def texloc(self, crop: Image.Image):
        if np.asarray(crop)[:, :, 3].max() == 0:
            return None
        buf = io.BytesIO()
        crop.save(buf, format="PNG", optimize=False)
        raw = buf.getvalue()
        if raw in self.by_bytes:
            return self.by_bytes[raw]
        idx = len(self.by_bytes)
        loc = (idx % 64, idx // 64)
        self.by_bytes[raw] = loc
        self.cells[loc] = crop.copy()
        return loc

    def calque(self, im: Image.Image) -> list[list[dict]]:
        cols = []
        for gx in range(NX):
            col = []
            for gy in range(NY):
                crop = im.crop((gx * 8, gy * 8, gx * 8 + 8, gy * 8 + 8))
                loc = self.texloc(crop)
                if loc is None:
                    col.append({"AutoTileset": "", "Associates": [], "Layers": [], "NeighborCode": -1})
                else:
                    col.append({"AutoTileset": "", "Associates": [], "NeighborCode": -1,
                                "Layers": [{"Frames": [{"Sheet": self.sheet,
                                                         "TexLoc": {"X": loc[0], "Y": loc[1]}}],
                                            "FrameLength": 1}]})
            cols.append(col)
        return cols


def liberer(blocked, x, y, w, h):
    for gy in range(y // 8, (y + h - 1) // 8 + 1):
        for gx in range(x // 8, (x + w - 1) // 8 + 1):
            blocked[gy, gx] = False


def bfs(blocked, departs, cibles):
    vu, q, dist = set(departs), deque(departs), {d: 0 for d in departs}
    while q:
        gx, gy = q.popleft()
        if (gx, gy) in cibles:
            return dist[(gx, gy)]
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (gx + dx, gy + dy)
            if 0 <= n[0] < NX and 0 <= n[1] < NY and not blocked[n[1], n[0]] and n not in vu:
                vu.add(n); q.append(n); dist[n] = dist[(gx, gy)] + 1
    return None


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rgba_np, sol, dedans = construire_peinture()
    rgba = Image.fromarray(rgba_np, "RGBA")
    rgba.save(OUT / "apercu_tunnel_v2.png")

    blocked = np.ones((NY, NX), dtype=bool)
    for gy in range(NY):
        for gx in range(NX):
            blocked[gy, gx] = sol[gy * 8:(gy + 1) * 8, gx * 8:(gx + 1) * 8].mean() < 0.5

    passage0 = {"X": 128, "Y": H - 24, "Width": 64, "Height": 24}
    passage1 = {"X": 146, "Y": 104, "Width": 64, "Height": 24}
    marqueurs = {
        "entrance": {"X": 152, "Y": H - 48, "Width": 16, "Height": 16, "Direction": 4},
        "retour": {"X": 170, "Y": 128, "Width": 16, "Height": 16, "Direction": 0},
    }
    for b in (passage0, passage1):
        liberer(blocked, b["X"], b["Y"], b["Width"], b["Height"])
    for m in marqueurs.values():
        liberer(blocked, m["X"], m["Y"], m["Width"], m["Height"])

    departs = [(gx, NY - 1) for gx in range(NX) if not blocked[NY - 1, gx]]
    cibles = {(gx, gy) for gy in (16, 17) for gx in range(NX) if not blocked[gy, gx]}
    chemin = bfs(blocked, departs, cibles)
    assert chemin is not None, "BFS sud→seuil impossible"
    for nom, m in marqueurs.items():
        gx, gy = m["X"] // 8, m["Y"] // 8
        assert not (blocked[gy, gx] or blocked[gy, gx + 1] or blocked[gy + 1, gx] or blocked[gy + 1, gx + 1]), nom

    doc = json.loads(TEMPLATE.read_text(encoding="utf-8-sig"))
    obj = copy.deepcopy(doc["Object"])
    obj["AssetName"] = "reverie_defile"
    obj["Name"] = "reverie_defile"
    obj["Comment"] = ("Rêverie · souterrains — tunnel simple sud→nord v2 candidat "
                      "(échantillonnage Marché noir, silhouette noire), non testé en jeu")
    bank = Banque(SHEET)
    vide = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    obj["Layers"] = [
        {"Name": "Sol", "Layer": 0, "Visible": True, "Tiles": bank.calque(rgba)},
        {"Name": "Premier plan", "Layer": 4, "Visible": True, "Tiles": bank.calque(vide)},
    ]
    obj["obstacles"] = [[{"Tags": int(bool(blocked[gy, gx])),
                          "Bounds": {"X": gx * 8, "Y": gy * 8, "Width": 8, "Height": 8}}
                         for gy in range(NY)] for gx in range(NX)]
    ent = copy.deepcopy(obj["Entities"][0])
    ent["MapChars"] = []
    ent["Spawners"] = []
    gos = []
    for nom, boîte in (("Passage0", passage0), ("Passage1", passage1)):
        g = copy.deepcopy(ent["GroundObjects"][0])
        g["EntName"] = nom
        g["Collider"] = boîte
        gos.append(g)
    ent["GroundObjects"] = gos
    mks = []
    for nom, m in marqueurs.items():
        mk = copy.deepcopy(ent["Markers"][0])
        mk["EntName"] = nom
        mk["Direction"] = m["Direction"]
        mk["Collider"] = {k: m[k] for k in ("X", "Y", "Width", "Height")}
        mks.append(mk)
    ent["Markers"] = mks
    obj["Entities"] = [ent]

    tile_path = OUT / f"{SHEET}.tile"
    write_tilesheet(tile_path, bank.cells)
    ground_path = OUT / "reverie_defile.rsground"
    ground_path.write_bytes(json.dumps({"Version": doc.get("Version"), "Object": obj},
                                       ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    (OUT / "reverie_defile").mkdir(exist_ok=True)
    (OUT / "reverie_defile/init.lua").write_text(
        "require 'origin.common'\nreturn require('destiny.souterrain_scene').make(1,{\n})\n",
        encoding="utf-8")

    _, cells = read_tilesheet(tile_path)
    rendu = render_map(obj, {SHEET: cells}, NX, NY)
    diff = int(np.abs(np.asarray(rendu).astype(int) - rgba_np.astype(int)).max())
    assert diff == 0, f"rendu divergent: {diff}"

    ap = rgba.copy()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = ov.load()
    for gy in range(NY):
        for gx in range(NX):
            if blocked[gy, gx]:
                for yy in range(gy * 8, gy * 8 + 8):
                    for xx in range(gx * 8, gx * 8 + 8):
                        if dedans[yy, xx]:
                            px[xx, yy] = (255, 30, 30, 110)
    ap.alpha_composite(ov)
    d = ImageDraw.Draw(ap)
    for boîte in (passage0, passage1):
        d.rectangle([boîte["X"], boîte["Y"], boîte["X"] + boîte["Width"], boîte["Y"] + boîte["Height"]],
                    outline=(255, 220, 0, 255), width=3)
    d.rectangle([152, H - 48, 168, H - 32], outline=(0, 255, 0, 255), width=3)
    d.rectangle([170, 128, 186, 144], outline=(0, 180, 255, 255), width=3)
    ap.save(OUT / "apercu_collisions_tunnel_v2.png")

    print(f"tuiles uniques: {len(bank.cells)} | bloquées: {int(blocked.sum())}/{NX*NY} | BFS sud→seuil: {chemin} cases")
    print(f"Passage0={passage0} Passage1={passage1} marqueurs={marqueurs}")
    print(f"rendu moteur: diff max {diff} (0 attendu) | BlankBG={obj.get('BlankBG')}")
    print("écrits:", ground_path.name, tile_path.name, "aperçus, init.lua")


if __name__ == "__main__":
    main()
