#!/usr/bin/env python3
"""Carte tunnel v4 — générée DIRECTEMENT sur fond magenta (NON testé en jeu).

Méthode projet-creation-pmdo (METHODE_MAGENTA_ET_GENERATEUR.md) :
- §2 contrat générateur : décor complet sur magenta, référence passée en
  images=, « pure magenta exterior; no characters or UI » ;
- §3 key() exact : fond = (r>70)&(b>70)&(r>1.45g)&(b>1.45g), frange
  antialiasée dilatée 1 px (r>1.05g & b>1.05g) -> alpha 0 ;
- §5 classify() simplifié au tunnel : matières sol / roche (bordure,
  distance à la silhouette) / sombre (ouverture nord), seuils mesurés ;
- §6 réduction 2×2 par classe sans mélange (exclusive, vote >=2/4),
  facteur uniforme, puis resize final uniforme prémultiplié ;
- palette commune : 208 couleurs de la salle brute du Marché noir +
  48 couleurs fréquentes du décor réduit, sans dither ;
- §9 ground_project adapté : gabarit réel (actuel reverie_lacets),
  TexSize=1, obstacles par case 8 px, marqueurs entrance/retour,
  calque Top vide Layer=4.
La sortie nord n'est PAS une grotte en monticule : le chemin atteint la
bordure haute et continue vers le Marché noir. Aucun cristal.
Asset reverie_defile (rang 1) : Passage0 sud -> village, Passage1 au
seuil nord -> reverie_marche_noir.
"""
from __future__ import annotations

import copy
import io
import json
import sys
from collections import Counter, deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = HERE / "carte_v7"
SHEET = "Destiny_reverie_defile"
SRC = HERE / "bruts/carte_tunnel_magenta_brute_v7.png"
REF_JOUR = (REPO / "artwork/reverie-marche-noir/version-validee-ambiances-vides"
            / "ambiances/reverie_marche_noir_jour.png")
TEMPLATE = HERE / "bruts/template_reverie_lacets.rsground"

sys.path.insert(0, str(REPO / "tools"))
from lib_tiles import read_tilesheet, render_map, write_tilesheet  # noqa: E402


# ------------------------------------------------------------------- §3 key
def dilate(m: np.ndarray) -> np.ndarray:
    d = m.copy()
    d[1:, :] |= m[:-1, :]; d[:-1, :] |= m[1:, :]
    d[:, 1:] |= m[:, :-1]; d[:, :-1] |= m[:, 1:]
    return d


def erode(m: np.ndarray) -> np.ndarray:
    e = np.ones_like(m)
    e[1:, :] &= m[:-1, :]; e[:-1, :] &= m[1:, :]
    e[:, 1:] &= m[:, :-1]; e[:, :-1] &= m[:, 1:]
    e[[0, -1], :] = False; e[:, [0, -1]] = False
    return e


def key(im_rgb: np.ndarray) -> np.ndarray:
    """Détourage magenta exact (MD §3) : rapport de canaux + frange 1 px."""
    r, g, b = [im_rgb[:, :, i].astype(float) for i in range(3)]
    bg = (r > 70) & (b > 70) & (r > g * 1.45) & (b > g * 1.45)
    fringe = dilate(bg) & (r > g * 1.05) & (b > g * 1.05)
    alpha = np.where(bg | fringe, 0, 255).astype(np.uint8)
    return np.dstack([im_rgb, alpha])


def distance_bord(masque: np.ndarray, max_iter: int) -> np.ndarray:
    dist = np.full(masque.shape, max_iter + 5, dtype=int)
    cur = masque.copy()
    for i in range(max_iter + 1):
        er = erode(cur)
        dist[cur & ~er] = i
        cur = er
        if not cur.any():
            break
    return dist


# ------------------------------------------------------- §5 classify + §6
def classify(rgba: np.ndarray, rim_px: int) -> np.ndarray:
    """0 transparent, 1 sol, 2 roche (bordure), 3 sombre."""
    a = rgba[:, :, 3] > 0
    lum = rgba[:, :, :3].astype(float) @ np.array([0.299, 0.587, 0.114])
    dist = distance_bord(a, rim_px)
    cls = np.zeros(a.shape, dtype=np.uint8)
    cls[a] = 1
    cls[a & (dist <= rim_px)] = 2
    cls[a & (lum < 58)] = 3
    return cls


def down_class(rgba: np.ndarray, cls: np.ndarray):
    """MD §6 : vote 2×2 par classe, couleur moyenne de la classe gagnante."""
    h, w = cls.shape
    ph, pw = h % 2, w % 2
    if ph or pw:
        rgba = np.pad(rgba, ((0, ph), (0, pw), (0, 0)))
        cls = np.pad(cls, ((0, ph), (0, pw)))
    H2, W2 = cls.shape[0] // 2, cls.shape[1] // 2
    blocs = cls.reshape(H2, 2, W2, 2)
    comptes = np.stack([(blocs == k).sum(axis=(1, 3)) for k in (1, 2, 3)], axis=-1)
    gagnant = comptes.argmax(axis=-1) + 1
    valide = comptes.max(axis=-1) >= 2
    rgb = rgba[:, :, :3].astype(float).reshape(H2, 2, W2, 2, 3)
    out_rgb = np.zeros((H2, W2, 3))
    for k in (1, 2, 3):
        m = (blocs == k)[..., None]
        moy = (rgb * m).sum(axis=(1, 3)) / np.maximum(m.sum(axis=(1, 3)), 1)
        sel = (gagnant == k) & valide
        out_rgb[sel] = moy[sel]
    out_a = np.where(valide, 255, 0).astype(np.uint8)
    out_cls = np.where(valide, gagnant, 0).astype(np.uint8)
    out = np.dstack([np.clip(out_rgb, 0, 255).astype(np.uint8), out_a])
    return out, out_cls



def regulariser(rgba: np.ndarray) -> np.ndarray:
    """Dimensions régulières : centre et largeur lissés par rangée, largeur
    bridée à ±8 % de la médiane ; la silhouette ne garde que ses pixels
    d'origine dans cet intervalle (aucun tracé inventé)."""
    a = rgba[:, :, 3] > 0
    h, w = a.shape
    centres = np.full(h, np.nan); largeurs = np.full(h, np.nan)
    for y in range(h):
        xs = np.where(a[y])[0]
        if len(xs):
            centres[y] = (xs.min() + xs.max()) / 2
            largeurs[y] = xs.max() - xs.min() + 1
    idx = np.arange(h)
    ok = ~np.isnan(centres)
    centres = np.interp(idx, idx[ok], centres[ok])
    largeurs = np.interp(idx, idx[ok], largeurs[ok])
    def lisse(v, fen=31):
        pad = np.pad(v, fen // 2, mode="edge")
        return np.convolve(pad, np.ones(fen) / fen, mode="valid")
    centres = lisse(centres)
    med = np.median(largeurs)
    largeurs = np.clip(lisse(largeurs), med * 0.92, med * 1.08)
    xx = np.arange(w)[None, :]
    intervalle = np.abs(xx - centres[:, None]) <= (largeurs[:, None] / 2)
    out = rgba.copy()
    # silhouette = intervalle régulier (aussi aux entrées : largeur constante
    # jusqu'aux bordures, aucun étranglement) ; les textures repeignent ensuite
    out[:, :, 3] = np.where(intervalle & ok[:, None], 255, 0).astype(np.uint8)
    out[~intervalle] = 0
    return out


def reduction_complete(rgba: np.ndarray, rim_final: int = 18):
    echelle = max(1.0, rgba.shape[1] / 440.0)
    rim = int(round(rim_final * echelle))
    cls = classify(rgba, rim)
    while rgba.shape[1] > 440:
        rgba, cls = down_class(rgba, cls)
        print(f"  down_class -> {rgba.shape[1]}x{rgba.shape[0]}")
    rgba = regulariser(rgba)
    H = 576
    W = int(round(H * rgba.shape[1] / rgba.shape[0] / 8) * 8)
    af = rgba.astype(float)
    alf = af[..., 3:4] / 255.0
    prem = np.concatenate([af[..., :3] * alf, af[..., 3:4]], axis=2).astype(np.uint8)
    red = np.asarray(Image.fromarray(prem, "RGBA").resize((W, H), Image.LANCZOS)).astype(float)
    alr = red[..., 3:4] / 255.0
    rgb = np.where(alr > 0, red[..., :3] / np.maximum(alr, 1e-6), 0)
    out = np.dstack([np.clip(rgb, 0, 255), red[..., 3]])
    out[:, :, 3] = np.where(out[:, :, 3] < 35, 0, np.where(out[:, :, 3] > 220, 255, out[:, :, 3]))
    return out.astype(np.uint8), W, H



def distance_cotes(a: np.ndarray) -> np.ndarray:
    """Distance aux bords latéraux de la silhouette, rangée par rangée
    (les entrées sud/nord en bord de map ne sont pas des bords)."""
    h, w = a.shape
    d = np.zeros((h, w), dtype=int)
    for y in range(h):
        xs = np.where(a[y])[0]
        if len(xs):
            d[y, xs] = np.minimum(xs - xs.min(), xs.max() - xs)
    return d


def mirror_tile(patch: np.ndarray, W: int, H: int, ox: int = 0, oy: int = 0) -> np.ndarray:
    ph, pw = patch.shape[:2]
    xs = (np.arange(W) + ox) % (2 * pw); xs = np.where(xs < pw, xs, 2 * pw - 1 - xs)
    ys = (np.arange(H) + oy) % (2 * ph); ys = np.where(ys < ph, ys, 2 * ph - 1 - ys)
    return patch[np.ix_(ys, xs)]


def recompose_bords(rgba: np.ndarray) -> np.ndarray:
    """Vue 3/4 PMD : pas de profondeur de mur, seulement les bords.
    Sol texturé (échantillon central du brut) jusqu'à 14 px des bords
    latéraux, liseré rocheux (échantillon de bande du brut) sur les bords,
    linteau + ouverture sombre d'origine conservés en sortie nord (24 px),
    entrée sud libre jusqu'à la bordure basse."""
    H, W = rgba.shape[:2]
    a = rgba[:, :, 3] > 128
    lum = rgba[:, :, :3].astype(float) @ np.array([0.299, 0.587, 0.114])
    dist = distance_cotes(a)
    sombre = a & (lum < 58) & (np.arange(H)[:, None] < 30)
    ref_mn = np.asarray(Image.open(REF_JOUR).convert("RGB")).astype(float)
    tex_sol = mirror_tile(ref_mn[180:320, 200:340], W, H, 37, 61)   # même sol que le Marché noir
    tex_roche = mirror_tile(ref_mn[0:140, 40:180], W, H, 17, 29)    # même roche que le Marché noir
    out = rgba.astype(float).copy()
    bord = a & (dist <= 14) & ~sombre
    solm = a & (dist > 14) & ~sombre
    for masque, tex in ((bord, tex_roche), (solm, tex_sol)):
        ys, xs = np.where(masque)
        out[ys, xs, :3] = tex[ys, xs]
    # aucun relief aux entrées : ni linteau nord ni seuil sud, sol plat jusqu'aux bords
    out[:, :, 3] = np.where(a, 255, 0)
    out[out[:, :, 3] == 0] = 0
    return np.clip(out, 0, 255).astype(np.uint8)


def palette_commune(rgba: np.ndarray) -> np.ndarray:
    """MD §6 : palette commune sans dither (208 Marché noir + fréquentes sprite)."""
    refq = Image.open(REF_JOUR).convert("RGB").quantize(colors=208, method=Image.MEDIANCUT)
    pal = list(refq.getpalette()[:208 * 3])
    op = rgba[rgba[:, :, 3] > 0][:, :3].astype(int)
    for rgb_c, _ in Counter(map(tuple, op)).most_common(48):
        pal += list(rgb_c)
    pal = np.array(pal[:256 * 3], dtype=float).reshape(-1, 3)
    while len(pal) < 256:
        pal = np.vstack([pal, pal[:1]])
    plat = rgba.reshape(-1, 4).copy()
    m = plat[:, 3] > 0
    flat_idx = np.where(m)[0]
    px = plat[m, :3]
    for i in range(0, len(px), 20000):
        chunk = px[i:i + 20000]
        idx = ((chunk[:, None, :] - pal[None, :, :]) ** 2).sum(axis=2).argmin(axis=1)
        plat[flat_idx[i:i + 20000], :3] = pal[idx]
    return plat.reshape(rgba.shape)


# ------------------------------------------------------------------- tuiles
class Banque:
    def __init__(self, sheet: str, nx: int, ny: int):
        self.sheet, self.nx, self.ny = sheet, nx, ny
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
        for gx in range(self.nx):
            col = []
            for gy in range(self.ny):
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
            if 0 <= gx < blocked.shape[1] and 0 <= gy < blocked.shape[0]:
                blocked[gy, gx] = False


def bfs(blocked, departs, cibles):
    vu, q, dist = set(departs), deque(departs), {d: 0 for d in departs}
    while q:
        gx, gy = q.popleft()
        if (gx, gy) in cibles:
            return dist[(gx, gy)]
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (gx + dx, gy + dy)
            if 0 <= n[0] < blocked.shape[1] and 0 <= n[1] < blocked.shape[0] \
                    and not blocked[n[1], n[0]] and n not in vu:
                vu.add(n); q.append(n); dist[n] = dist[(gx, gy)] + 1
    return None


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    brute = np.asarray(Image.open(SRC).convert("RGB"))
    print(f"brut généré : {brute.shape[1]}x{brute.shape[0]}")
    detouree = key(brute)
    Image.fromarray(detouree, "RGBA").save(HERE / "bruts/carte_tunnel_detouree.png")
    ap_noir = Image.new("RGBA", (detouree.shape[1], detouree.shape[0]), (0, 0, 0, 255))
    ap_noir.alpha_composite(Image.fromarray(detouree, "RGBA"))
    ap_noir.resize((420, int(420 * ap_noir.height / ap_noir.width)), Image.LANCZOS).convert("RGB") \
        .save(HERE / "bruts/carte_tunnel_detouree_apercu.png")
    print("magenta retiré (key §3) : aperçu bruts/carte_tunnel_detouree_apercu.png")

    finale, W, H = reduction_complete(detouree)
    finale = recompose_bords(finale)
    finale = palette_commune(finale)
    finale[finale[:, :, 3] == 0] = 0  # RGB nul sous alpha 0 (comme le rendu moteur)
    NX, NY = W // 8, H // 8
    print(f"peinture finale : {W}x{H} ({NX}x{NY} cases)")

    # classes finales -> obstacles (sol libre, roche/bordure/sombre bloqués)
    a = finale[:, :, 3] > 0
    lum = finale[:, :, :3].astype(float) @ np.array([0.299, 0.587, 0.114])
    dist = distance_cotes(a)
    sol = a & (lum >= 58) & (dist > 14)
    blocked = np.ones((NY, NX), dtype=bool)
    for gy in range(NY):
        for gx in range(NX):
            blocked[gy, gx] = sol[gy * 8:(gy + 1) * 8, gx * 8:(gx + 1) * 8].mean() < 0.5

    lignes_libres = [gy for gy in range(NY) if not blocked[gy].all()]
    bas, haut = lignes_libres[-1], lignes_libres[0]
    cols_bas = np.where(~blocked[bas])[0]
    cols_haut = np.where(~blocked[haut])[0]
    sud_cx = int((cols_bas.min() + cols_bas.max()) * 4 + 4)
    nord_cx = int((cols_haut.min() + cols_haut.max()) * 4 + 4)

    def boite(cx, cy, w, h):
        return {"X": int(min(max(cx - w // 2, 0), W - w)),
                "Y": int(min(max(cy - h // 2, 0), H - h)), "Width": w, "Height": h}

    passage0 = boite(sud_cx, H - 12, 64, 24)
    passage1 = boite(nord_cx, haut * 8 + 12, 64, 24)
    marqueurs = {
        "entrance": {"X": int(min(max(sud_cx - 8, 0), W - 16)), "Y": H - 48, "Width": 16, "Height": 16, "Direction": 4},
        "retour": {"X": int(min(max(nord_cx - 8, 0), W - 16)), "Y": int(min(max(haut * 8 + 16, 0), H - 16)),
                   "Width": 16, "Height": 16, "Direction": 0},
    }
    for b in (passage0, passage1):
        liberer(blocked, b["X"], b["Y"], b["Width"], b["Height"])
    for m in marqueurs.values():
        liberer(blocked, m["X"], m["Y"], m["Width"], m["Height"])

    departs = [(gx, NY - 1) for gx in range(NX) if not blocked[NY - 1, gx]]
    cibles = {(gx, gy) for gy in (haut, haut + 1) for gx in range(NX)
              if not blocked[gy, gx] and abs(gx * 8 + 4 - nord_cx) < 40}
    chemin = bfs(blocked, departs, cibles)
    if chemin is None:
        print("ALERTE BFS : dégagement du couloir central par centroïde de silhouette")
        for gy in range(NY):
            cols = np.where(a[gy * 8:(gy + 1) * 8].any(axis=0))[0]
            if len(cols):
                cx = int(cols.mean())
                for gx in range(cx // 8 - 1, cx // 8 + 2):
                    if 0 <= gx < NX:
                        blocked[gy, gx] = False
        chemin = bfs(blocked, departs, cibles)
    assert chemin is not None, "BFS sud→nord impossible"

    # fidélité indicative (§8) : distance des moyennes sol/roche vs Marché noir
    ref = np.asarray(Image.open(REF_JOUR).convert("RGB")).astype(float)
    if sol.any():
        d_sol = float(np.linalg.norm(finale[:, :, :3][sol].mean(axis=0) - ref[180:320, 200:340].reshape(-1, 3).mean(axis=0)))
    else:
        d_sol = -1
    roche = a & ~sol
    d_roche = float(np.linalg.norm(finale[:, :, :3][roche].mean(axis=0) - ref[0:140, 40:180].reshape(-1, 3).mean(axis=0))) if roche.any() else -1
    print(f"fidélité indicative : sol {d_sol:.1f} · roche {d_roche:.1f} (seuil MD 35)")

    rgba = Image.fromarray(finale, "RGBA")
    bank = Banque(SHEET, NX, NY)
    doc = json.loads(TEMPLATE.read_text(encoding="utf-8-sig"))
    obj = copy.deepcopy(doc["Object"])
    obj["AssetName"] = "reverie_defile"
    obj["Name"] = "reverie_defile"
    obj["Comment"] = ("Rêverie · souterrains — carte tunnel v7 courbe douce bords fins 3/4 générée sur magenta puis "
                      "détournée (key MD), candidat non testé en jeu")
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
    diff = int(np.abs(np.asarray(rendu).astype(int) - finale.astype(int)).max())
    assert diff == 0, f"rendu divergent: {diff}"

    noir_final = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    noir_final.alpha_composite(rgba)
    noir_final.convert("RGB").save(OUT / "apercu_carte_v7.png")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = ov.load()
    for gy in range(NY):
        for gx in range(NX):
            if blocked[gy, gx]:
                for yy in range(gy * 8, gy * 8 + 8):
                    for xx in range(gx * 8, gx * 8 + 8):
                        if a[yy, xx]:
                            px[xx, yy] = (255, 30, 30, 110)
    ap = noir_final.copy()
    ap.alpha_composite(ov)
    d = ImageDraw.Draw(ap)
    for boîte in (passage0, passage1):
        d.rectangle([boîte["X"], boîte["Y"], boîte["X"] + boîte["Width"], boîte["Y"] + boîte["Height"]],
                    outline=(255, 220, 0, 255), width=3)
    for m, coul in ((marqueurs["entrance"], (0, 255, 0, 255)), (marqueurs["retour"], (0, 180, 255, 255))):
        d.rectangle([m["X"], m["Y"], m["X"] + 16, m["Y"] + 16], outline=coul, width=3)
    ap.convert("RGB").save(OUT / "apercu_collisions_carte_v7.png")

    print(f"tuiles uniques: {len(bank.cells)} | bloquées: {int(blocked.sum())}/{NX*NY} | BFS sud→nord: {chemin} cases")
    print(f"Passage0={passage0} Passage1={passage1}")
    print(f"marqueurs={marqueurs}")
    print(f"rendu moteur: diff max {diff} (0 attendu)")
    print("écrits:", ground_path.name, tile_path.name, "aperçus, init.lua")


if __name__ == "__main__":
    main()
