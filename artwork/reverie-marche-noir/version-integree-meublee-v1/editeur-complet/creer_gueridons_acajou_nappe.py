#!/usr/bin/env python3
"""Guéridons dorés PMU DecB_261/262 : acajou + nappe casino façon 1.0.0.

Sources (banque PMU) : assets/mobilier/pmu/Guilde_PMU_DecB_{261,262}.png
(45x46, guéridons ronds dorés). Demandes utilisateur 2026-12-31 :
recolorer en bois d'acajou et poser une nappe « exactement comme les
tables de la 1.0.0 de PMDO Destiny du Marché noir », style casino.

La première version (nappe ovale en retrait) a été rejetée : la
référence 1.0.0 (anciennes tables nappe rouge) porte un tissu
rectangulaire posé en bande sur le dessus, du bord arrière au tombé
avant à franges, avec liserés dorés sur les deux côtés et bois visible
en croissants latéraux. C'est ce modèle qui est appliqué ici :
- tout le bois/doré -> rampe bois échantillonnée sur la référence
  1.0.0 (mêmes tons que les anciennes tables nappe rouge) ;
- nappe = bande verticale |x-21|<=11 couvrant tout le plateau dans
  la bande, du bord arrière (aucun bout de table nu en haut — écarts
  signalés par l'utilisateur) au tombé avant de 4 px ; contour sombre
  1 px tout autour du tissu (comme la référence) ; rampe rouge casino
  foncé par luminance lissée ; liserés dorés 1 px le long des deux
  côtés ; franges verticales sombres sur les 3 dernières lignes du tombé.
Sorties : assets/mobilier/pmu/Guilde_PMU_DecB_26X_acajou_nappe_rouge.png
+ variantes assets/amb/<amb>/mobilier/pmu/ (gains canoniques validés)
+ entrées catalogue.json après les originales (sauvegarde unique
catalogue.json.avant-gueridons.bak).
"""
from __future__ import annotations
import json
import shutil
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
PMU = HERE / "assets" / "mobilier" / "pmu"
GAINS = {"jour": (1.05, 1.02, 0.98), "aube": (1.07, 0.89, 0.96),
         "crepuscule": (1.10, 0.85, 0.69), "nuit": (0.52, 0.62, 0.94)}
# Bois : palette échantillonnée sur les tables de référence 1.0.0
# (anciennes tables nappe rouge) — mêmes tons que la référence,
# demandés par l'utilisateur (remplace l'acajou des premières versions).
REF_DIR = HERE / "assets" / "mobilier" / "ancien-nappe-rouge"


def ref_wood_stops():
    cols = []
    for name in ("ancienne_table_nappe_rouge_gauche",
                 "ancienne_table_nappe_rouge_droite"):
        a = np.array(Image.open(REF_DIR / (name + ".png")).convert("RGBA")).astype(float)
        rgb, alpha = a[..., :3], a[..., 3]
        opaque = alpha > 128
        cloth = (rgb[..., 0] > 100) & (rgb[..., 0] > rgb[..., 1] + 55) \
            & (rgb[..., 1] < 95) & opaque
        cols.append(rgb[opaque & ~cloth])
    wood = np.vstack(cols)
    lum = 0.299 * wood[:, 0] + 0.587 * wood[:, 1] + 0.114 * wood[:, 2]
    stops = []
    for lo, hi in ((0, 10), (45, 55), (90, 100)):
        a_, b_ = np.percentile(lum, [lo, hi])
        stops.append(tuple(np.median(wood[(lum >= a_) & (lum <= b_)], axis=0)))
    print("tons bois référence 1.0.0:", [tuple(round(float(x)) for x in s) for s in stops])
    return stops


WOOD = ref_wood_stops()
RED = [(88, 12, 20), (138, 28, 38), (174, 54, 60)]
GOLD = (217, 164, 65)
# plateau du guéridon (mesuré : bbox lumineuse x1..41, y1..30)
CX, CY, PRX, PRY = 21.0, 15.5, 20.5, 15.0
HALF_STRIP, DRAPE = 11.0, 4.0


def ramp(t, stops):
    xs = np.linspace(0, 1, len(stops))
    return np.stack([np.interp(t, xs, [s[c] for s in stops]) for c in range(3)],
                    axis=-1)


def nappe_mask(shape):
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w]
    strip = np.abs(xx - CX) <= HALF_STRIP
    # bord avant du plateau (ellipse) ; la nappe couvre la bande entière
    # du bord arrière au tombé avant (bottom + DRAPE) : aucun bout nu en haut
    bottom = CY + PRY * np.sqrt(np.clip(1 - ((xx - CX) / PRX) ** 2, 0, 1))
    drape = strip & (yy > bottom) & (yy <= bottom + DRAPE)
    zone = strip & (yy <= bottom + DRAPE)
    return zone, drape, bottom


def recolor(im):
    a = np.array(im).astype(np.float32)
    rgb, alpha = a[..., :3], a[..., 3]
    opaque = alpha > 128
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    lo, hi = np.percentile(lum[opaque], [3, 97])
    t = np.clip((lum - lo) / max(hi - lo, 1), 0, 1)
    out = rgb.copy()
    out[opaque] = ramp(t, WOOD)[opaque]
    zone, drape, bottom = nappe_mask(lum.shape)
    zone &= opaque
    sm = ndimage.gaussian_filter(lum, 1.0)
    zlo, zhi = np.percentile(sm[zone], [5, 95])
    tz = np.clip((sm - zlo) / max(zhi - zlo, 1), 0, 1)
    cloth = ramp(tz, RED)
    # franges du tombé : 3 dernières lignes, bandes verticales sombres
    yy, xx = np.indices(lum.shape)
    fringe = drape & (yy > bottom + DRAPE - 3) & ((xx // 3) % 2 == 0) & zone
    out[zone] = cloth[zone]
    # contour sombre 1 px : sépare nettement le tissu du bois (modèle 1.0.0)
    outline = zone & ~ndimage.binary_erosion(zone)
    out[outline] *= 0.55
    out[fringe] *= 0.66
    # liserés dorés le long des deux côtés de la bande (modèle 1.0.0)
    side = zone & ((xx == int(CX - HALF_STRIP + 1)) | (xx == int(CX + HALF_STRIP - 1)))
    out[side] = out[side] * 0.45 + np.array(GOLD, dtype=np.float32) * 0.55
    res = a.copy()
    res[..., :3] = np.clip(out, 0, 255)
    return Image.fromarray(res.astype(np.uint8), "RGBA")


def variante(im, gains):
    a = np.array(im).astype(np.float32)
    m = a[..., 3] > 0
    for c in range(3):
        a[..., c][m] = np.clip(np.rint(a[..., c][m] * gains[c]), 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def main():
    made = []
    for num in ("261", "262"):
        fname = f"Guilde_PMU_DecB_{num}.png"
        out_name = f"Guilde_PMU_DecB_{num}_acajou_nappe_rouge.png"
        base = recolor(Image.open(PMU / fname).convert("RGBA"))
        base.save(PMU / out_name)
        made.append((fname, out_name))
        for amb, gains in GAINS.items():
            p = HERE / "assets" / "amb" / amb / "mobilier" / "pmu" / out_name
            p.parent.mkdir(parents=True, exist_ok=True)
            variante(base, gains).save(p)
        print("créé:", out_name, base.size)
    cat_path = HERE / "catalogue.json"
    bak = cat_path.with_suffix(".json.avant-gueridons.bak")
    if not bak.exists():
        shutil.copy2(cat_path, bak)
    cat = json.loads(cat_path.read_text(encoding="utf-8"))
    ids = {it["id"] for it in cat}
    for fname, out_name in made:
        new_id = out_name[:-4]
        if new_id in ids:
            print("déjà au catalogue:", new_id)
            continue
        orig = next(it for it in cat if it["src"].endswith("/" + fname))
        entry = dict(orig)
        entry["id"] = new_id
        entry["name"] = orig["name"] + " — acajou, nappe rouge"
        entry["src"] = "assets/mobilier/pmu/" + out_name
        entry.pop("source_dir", None)
        entry["note"] = ("Guéridon doré PMU recoloré acajou + nappe rouge façon "
                         "tables 1.0.0 du Marché noir (creer_gueridons_acajou_nappe.py).")
        cat.insert(cat.index(orig) + 1, entry)
        print("catalogue +:", new_id)
    cat_path.write_text(json.dumps(cat, ensure_ascii=False, indent=2),
                        encoding="utf-8")


if __name__ == "__main__":
    main()
