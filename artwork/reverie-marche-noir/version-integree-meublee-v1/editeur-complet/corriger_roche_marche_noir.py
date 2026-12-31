#!/usr/bin/env python3
"""Correction des textures de roche du Marché noir (« mixel » de roche).

Diagnostic (zoom) : cailloutis répété très bruité, ombres incohérentes d'une
pierre à l'autre, frange verte semi-transparente du détourage sur les
silhouettes, fenêtre rosée abîmée par les premiers essais.
Objectif : qualité équivalente à la map du couloir — grandes masses
rocheuses lisses au dégradé continu, palette par ambiance conservée,
contours nets sombres, cascades/fenêtre/sol/silhouette inchangés.

Méthode :
- masque sol principal = plus grande composante lisse (variance locale
  faible) ; roche = opaque hors sol dilaté, hors eau (bleu), hors vitres
  roses (critère couleur + rectangle de la fenêtre) ;
- luminance lissée dans le masque (sigma 3.5, convolution normalisée) ;
- palette CONTINUE : 8 points médians (quantiles de la luminance lissée,
  couleurs médianes d'origine) interpolés linéairement — aucun palier ;
- détail fin d'origine atténué (x0.15, ±8) ;
- crevasses discrètes sur les très forts gradients (p97, fondu 0.38) ;
- contour sombre sur le bord du masque (silhouette + contact sol) ;
- frange verte (pixels semi-transparents du bord) repeinte en ton roche.

Alpha inchangé partout. Usage :
  python3 corriger_roche_marche_noir.py --proto   # prototype aube sans-eau
  python3 corriger_roche_marche_noir.py           # applique aux copies vides
Les fichiers composés meublés (*_meublee*, calques *_sol*/*_premier-plan*)
ne sont PAS traités (mobilier incrusté) : recomposition depuis la base
corrigée nécessaire. Sauvegardes .avant-roche-2026-12-31.bak.
"""
from __future__ import annotations
import hashlib
import shutil
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[0]  # version-integree-meublee-v1
ROOT = HERE.parents[1]  # reverie-marche-noir
SIGMA = 2.8
NPTS = 8
DETAIL = 0.30
# fenêtre ronde rose en haut au centre (même géométrie toutes ambiances)
WINDOW_RECT = (308, 14, 362, 82)


def masks(rgb, alpha):
    r = rgb[..., 0].astype(np.int16)
    g = rgb[..., 1].astype(np.int16)
    b = rgb[..., 2].astype(np.int16)
    opaque = alpha > 200
    gray = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    mean = ndimage.uniform_filter(gray, size=9)
    var = ndimage.uniform_filter(gray * gray, size=9) - mean * mean
    std = np.sqrt(np.maximum(var, 0))
    water = (b > r + 12) & (b > g + 6) & (b > 70)
    pane = (r > 200) & (g > 120) & (b > 110) & (r > g + 55) & (r > b + 70)
    rect = np.zeros(gray.shape, bool)
    x0, y0, x1, y1 = WINDOW_RECT
    rect[y0:y1, x0:x1] = True
    pane |= rect
    # zones de cascades protégées : les pixels d'eau semi-transparents sur
    # roche claire ne passent pas le critère « bleu strict » ; on protège
    # le rectangle élargi de chaque composante d'eau (chute + bassin)
    protect = np.zeros(gray.shape, bool)
    wlab, wn = ndimage.label(water)
    if wn:
        wsizes = ndimage.sum(water, wlab, range(1, wn + 1))
        for i, s in enumerate(wsizes, 1):
            if s > 40:
                ys, xs = np.where(wlab == i)
                y0p, y1p = max(0, ys.min() - 10), min(gray.shape[0], ys.max() + 11)
                x0p, x1p = max(0, xs.min() - 10), min(gray.shape[1], xs.max() + 11)
                protect[y0p:y1p, x0p:x1p] = True
    # sol principal : plus grande composante lisse
    smooth = opaque & ~water & (std < 5.0)
    lab, n = ndimage.label(smooth)
    if n:
        sizes = ndimage.sum(smooth, lab, range(1, n + 1))
        floor_main = lab == (1 + int(np.argmax(sizes)))
    else:
        floor_main = smooth
    near_floor = ndimage.binary_dilation(floor_main, structure=np.ones((5, 5)))
    rock = opaque & ~water & ~pane & ~protect & ~near_floor
    rock = ndimage.binary_closing(rock, structure=np.ones((3, 3)), iterations=1)
    # garder le cadre principal + îlots collés (franges, éclats de bordure)
    lab, n = ndimage.label(rock)
    if n:
        sizes = ndimage.sum(rock, lab, range(1, n + 1))
        main = lab == (1 + int(np.argmax(sizes)))
        near = ndimage.binary_dilation(main, structure=np.ones((9, 9)))
        rock = (main | (rock & near)) & opaque & ~water & ~pane & ~protect
    # petits trous intérieurs du masque (pierres claires lisses exclues à tort)
    inv_lab, inv_n = ndimage.label(~rock)
    if inv_n:
        inv_sizes = ndimage.sum(~rock, inv_lab, range(1, inv_n + 1))
        border_ids = set(np.unique(np.concatenate(
            [inv_lab[0, :], inv_lab[-1, :], inv_lab[:, 0], inv_lab[:, -1]])).tolist())
        for i, s in enumerate(inv_sizes, 1):
            if s <= 80 and i not in border_ids:
                comp = inv_lab == i
                if not (comp & floor_main).any() and not (comp & water).any() \
                        and not (comp & rect).any() and not (comp & protect).any():
                    rock |= comp & opaque
    green = (g > r + 18) & (g > b + 8) & (alpha > 0)
    return rock, green, gray, (protect | rect)


def process(im):
    a = np.array(im).astype(np.float32)
    rgb = a[..., :3]
    alpha = a[..., 3]
    rock, green, gray, protect_all = masks(rgb.astype(np.uint8), alpha.astype(np.uint8))
    if rock.sum() < 1000:
        raise ValueError("masque roche vide ou quasi vide (overlay sans roche ?)")
    w = rock.astype(np.float32)
    sm = ndimage.gaussian_filter(gray * w, SIGMA)
    den = ndimage.gaussian_filter(w, SIGMA)
    smoothed = np.where(den > 0.01, sm / np.maximum(den, 1e-6), gray)
    # palette continue : points quantiles -> couleurs médianes d'origine
    qs = np.percentile(smoothed[rock], np.linspace(0, 100, NPTS + 2)[1:-1])
    band = np.digitize(smoothed, qs)
    pts_x, pts_c = [], []
    for i in range(NPTS):
        m = rock & (band == i)
        if m.sum() < 10:
            continue
        pts_x.append(float(np.median(smoothed[m])))
        pts_c.append(np.median(rgb[m], axis=0))
    pts_x = np.array(pts_x)
    pts_c = np.array(pts_c)
    mapped = np.stack([np.interp(smoothed, pts_x, pts_c[:, c]) for c in range(3)],
                      axis=-1)
    out = mapped.copy()
    detail = np.clip(gray - smoothed, -50, 50) * DETAIL
    out = out + detail[..., None]
    # relief léger façon couloir : lumière haut-gauche sur le champ lissé
    gy, gx = np.gradient(smoothed)
    emb = np.clip(-(gx + gy) * 0.055, -0.20, 0.20)
    out = out * (1.0 + emb[..., None])
    # crevasses discrètes
    grad = np.hypot(gx, gy)
    thr = np.percentile(grad[rock], 96)
    crev = (grad > thr) & rock
    dark = pts_c[0] * 0.55
    out[crev] = out[crev] * 0.55 + dark * 0.45
    # contour du masque
    eroded = ndimage.binary_erosion(rock, structure=np.ones((3, 3)))
    edge = rock & ~eroded
    out[edge] = out[edge] * 0.5 + (pts_c[0] * 0.65) * 0.5
    # netteté locale dans la roche (anti-flou des raccords/lissages)
    blur_out = ndimage.gaussian_filter(out, sigma=(1.2, 1.2, 0))
    out = out + 0.35 * (out - blur_out)
    out = np.clip(out, 0, 255)
    res = a.copy()
    res[..., :3][rock] = out[rock]
    # fondu de raccord autour des zones protégées (cascades, fenêtre)
    dist = ndimage.distance_transform_edt(~protect_all)
    band = rock & (dist > 0) & (dist < 5)
    if band.any():
        f = (dist[band] / 5.0)[..., None].astype(np.float32)
        res[..., :3][band] = a[..., :3][band] * (1.0 - f) + res[..., :3][band] * f
    # frange verte semi-transparente au bord : repeinte (alpha conservé)
    near_rock = ndimage.binary_dilation(rock, structure=np.ones((11, 11)))
    left = green & near_rock & ~rock
    if left.any():
        res[..., :3][left] = (mapped[left] * 0.75).astype(np.float32)
    return Image.fromarray(res.astype(np.uint8), "RGBA"), rock


def targets():
    files = []
    maps = HERE / "assets" / "maps"
    for amb in ("jour", "aube", "crepuscule", "nuit"):
        for suffix in ("", "_sans-eau", "_eau-animee"):
            files.append(maps / f"reverie_marche_noir_{amb}{suffix}.png")
    amb_vi = ROOT / "version-validee-ambiances-vides"
    for amb in ("jour", "aube", "crepuscule", "nuit"):
        files.append(amb_vi / "ambiances" / f"reverie_marche_noir_{amb}.png")
        files.append(amb_vi / "ambiances" / f"reverie_marche_noir_{amb}_eau-animee.png")
        files.append(amb_vi / "editeur" / "assets" / "maps" / f"reverie_marche_noir_{amb}.png")
        # runtime/calques/*_eau-animee.png = overlays d'eau sans roche : exclus
    return [f for f in files if f.exists()]


def main():
    import sys
    if "--proto" in sys.argv:
        src = HERE / "assets" / "maps" / "reverie_marche_noir_aube_sans-eau.png"
        out_im, rock = process(Image.open(src).convert("RGBA"))
        dst = Path("/home/user/crops_v25/proto_roche_aube.png")
        out_im.save(dst)
        print(f"proto -> {dst} ; masque roche {100*rock.mean():.1f}% des pixels")
        return
    cache = {}
    for f in targets():
        im = Image.open(f).convert("RGBA")
        h = hashlib.md5(im.tobytes()).hexdigest()
        if h not in cache:
            cache[h], _ = process(im)
        bak = f.with_suffix(".png.avant-roche-2026-12-31.bak")
        if not bak.exists():
            shutil.copy2(f, bak)
        cache[h].save(f)
        print("corrigé:", f.relative_to(ROOT))


if __name__ == "__main__":
    main()
