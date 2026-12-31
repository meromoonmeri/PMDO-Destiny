#!/usr/bin/env python3
"""Marché noir — lumière des braseros (même traitement que le couloir).

Lit editeur-complet/disposition_validee_8124.json (ordre de dessin de
l'éditeur) et produit, par ambiance, un aperçu meublé 672x448 :
- nuit ADAPTÉE à l'intérieur : fond/pièces du jour + filtre doux
  (brightness .62, saturate .82, hue 6deg, contrast 1.05) + multiply
  (24,34,66) à 30 % — au lieu des anciennes variantes bleu foncé ;
- aube/crépuscule : fonds et variantes pré-teintées de l'éditeur (inchangés) ;
- près de chaque brasero (rayon par ambiance, chute douce, scintillement
  de phase par quadrant comme les bassins de l'éditeur) : interpolation
  vers la pile JOUR exacte, puis voile chaud screen léger.

Les Pokémon ne sont PAS cuits dans le sol (ce sont des MapChars du
moteur) : seuls les meubles sont composités. L'eau est dessinée juste
après le fond (1re frame), approximation de l'ordre de l'éditeur.
Aucun fichier de jeu n'est modifié : sorties dans runtime_8124_lumiere/.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ED = HERE / "editeur-complet"
OUT = HERE / "runtime_8124_lumiere"
W, H = 672, 448

CFG = {
    "aube":       {"restore": 0.35, "rayon": 95,  "glow": 0.08},
    "crepuscule": {"restore": 0.55, "rayon": 100, "glow": 0.12},
    "nuit":       {"restore": 0.92, "rayon": 110, "glow": 0.18},
}
PHASES = {"haut_gauche": 0, "haut_droit": 2, "bas_gauche": 4, "bas_droit": 3}
TINT_NUIT = np.array([24, 34, 66], np.float32) / 255.0


def load_frames(path: Path) -> list[Image.Image]:
    im = Image.open(path)
    frames = []
    for i in range(getattr(im, "n_frames", 1)):
        im.seek(i)
        frames.append(im.convert("RGBA").copy())
    return frames


def mat_saturate(v: float) -> np.ndarray:
    return np.array([[0.213 + 0.787 * v, 0.715 - 0.715 * v, 0.072 - 0.072 * v],
                     [0.213 - 0.213 * v, 0.715 + 0.285 * v, 0.072 - 0.072 * v],
                     [0.213 - 0.213 * v, 0.715 - 0.715 * v, 0.072 + 0.928 * v]], np.float32)


def mat_hue(deg: float) -> np.ndarray:
    a = np.radians(deg)
    c, sn = float(np.cos(a)), float(np.sin(a))
    return np.array([[0.213 + 0.787 * c - 0.213 * sn, 0.715 - 0.715 * c - 0.715 * sn, 0.072 - 0.072 * c + 0.072 * sn],
                     [0.213 - 0.213 * c + 0.787 * sn, 0.715 + 0.285 * c + 0.285 * sn, 0.072 - 0.072 * c - 0.072 * sn],
                     [0.213 - 0.213 * c - 0.787 * sn, 0.715 - 0.715 * c + 0.715 * sn, 0.072 + 0.928 * c + 0.072 * sn]], np.float32)


def nuit_adaptee(im: Image.Image) -> Image.Image:
    """Filtre nuit du couloir appliqué à une image droite (fond jour)."""
    a = np.asarray(im).astype(np.float32)
    alpha = a[:, :, 3:4] / 255.0
    rgb = a[:, :, :3] / 255.0
    rgb = rgb * alpha * 0.62
    rgb = rgb @ mat_saturate(0.82).T
    rgb = rgb @ mat_hue(6.0).T
    rgb = 1.05 * rgb + (0.5 - 0.5 * 1.05) * alpha
    # multiply teinté (opacité .30) sur la couleur droite
    straight = np.where(alpha > 0, rgb / np.maximum(alpha, 1e-6), 0.0)
    straight = straight * (0.70 + 0.30 * TINT_NUIT[None, None, :])
    rgb = straight * alpha
    out = np.dstack([np.clip(rgb, 0, 1) * 255.0, alpha[:, :, 0] * 255.0])
    return Image.fromarray(np.clip(np.floor(out + 0.5), 0, 255).astype(np.uint8), "RGBA")


def screen_over(dst: np.ndarray, src: np.ndarray) -> np.ndarray:
    """Fondu screen d'une pièce (RGBA droite) sur dst (RGBA droite, régions alignées)."""
    sa = src[:, :, 3:4].astype(np.float32) / 255.0
    srgb = src[:, :, :3].astype(np.float32) / 255.0
    drgb = dst[:, :, :3].astype(np.float32) / 255.0
    screened = 1.0 - (1.0 - drgb) * (1.0 - srgb)
    out = drgb * (1.0 - sa) + screened * sa
    dst[:, :, :3] = np.clip(out * 255.0, 0, 255)
    return dst


def composite(amb: str, items: list[dict], catalogue: dict) -> Image.Image:
    fond_amb = "jour" if amb == "nuit" else amb
    canvas = Image.open(ED / f"assets/maps/reverie_marche_noir_{fond_amb}_sans-eau.png").convert("RGBA")
    assert canvas.size == (W, H), canvas.size
    water = load_frames(ED / f"assets/maps/calque_eau_{fond_amb}.gif")[0]
    canvas.alpha_composite(water, (0, 0))
    arr = np.asarray(canvas).copy()
    for it in items:
        if it.get("type") == "pokemon" or str(it.get("id", "")).startswith("pokemon_"):
            continue  # MapChars du moteur : pas cuits dans le sol
        rel = it.get("fichier_complet") or ""
        if amb != "nuit":
            cand = rel.replace("assets/", f"assets/amb/{amb}/", 1)
            path = ED / cand if (ED / cand).is_file() else ED / rel
        else:
            path = ED / rel
        if not path.is_file():
            print(f"  [ignoré] introuvable : {path.name}")
            continue
        im = load_frames(path)[0]
        lw, lh = int(it.get("largeur") or im.width), int(it.get("hauteur") or im.height)
        if im.size != (lw, lh):
            im = im.resize((lw, lh), Image.NEAREST)
        if it.get("retourne"):
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        x, y = int(it["x"]), int(it["y"])
        blend = (catalogue.get(it["id"]) or {}).get("blend")
        if blend == "screen":
            x0, y0 = max(0, x), max(0, y)
            x1, y1 = min(W, x + lw), min(H, y + lh)
            if x1 <= x0 or y1 <= y0:
                continue
            crop = np.asarray(im)[y0 - y:y1 - y, x0 - x:x1 - x]
            region = arr[y0:y1, x0:x1]
            arr[y0:y1, x0:x1] = screen_over(region, crop)
        else:
            tmp = Image.fromarray(arr, "RGBA")
            tmp.alpha_composite(im, (x, y))
            arr = np.asarray(tmp).copy()
    out = Image.fromarray(arr, "RGBA")
    if amb == "nuit":
        out = nuit_adaptee(out)
    return out


def phase_brasero(it: dict) -> int:
    m = re.match(r"brasero_(haut|bas)_(gauche|droit)", it["id"])
    if m:
        return PHASES[f"{m.group(1)}_{m.group(2)}"]
    cx = it["x"] + (it.get("largeur") or 0) / 2
    cy = it["y"] + (it.get("hauteur") or 0) / 2
    haut, gauche = cy < H / 2, cx < W / 2
    return {(True, True): 0, (True, False): 2, (False, True): 4, (False, False): 3}[(haut, gauche)]


FENETRE_MASK = None
FENETRE_NUIT = None


def _init_fenetre():
    """Vitres de la fenetre ronde (derriere Corboss) : masque depuis le fond
    jour (pixels quasi blancs) + couleurs de l'ancienne nuit (bleu clair de
    lune), restaurees telles quelles dans l'ambiance nuit adaptee."""
    global FENETRE_MASK, FENETRE_NUIT
    jbg = np.asarray(Image.open(ED / "assets/maps/reverie_marche_noir_jour_sans-eau.png").convert("RGBA")).astype(np.float32)
    nbg = np.asarray(Image.open(ED / "assets/maps/reverie_marche_noir_nuit_sans-eau.png").convert("RGBA")).astype(np.float32)
    lum = jbg[:, :, :3].mean(axis=2)
    mn = jbg[:, :, :3].min(axis=2)
    pane = np.zeros(lum.shape, bool)
    pane[20:110, 300:390] = (lum[20:110, 300:390] > 170) & (mn[20:110, 300:390] > 110)
    m = pane.astype(np.float32)
    for _ in range(2):
        m = (m + np.roll(m, 1, 0) + np.roll(m, -1, 0) + np.roll(m, 1, 1) + np.roll(m, -1, 1)) / 5.0
    FENETRE_MASK = np.clip(m, 0.0, 1.0)
    na = nbg[:, :, 3:4] / 255.0
    FENETRE_NUIT = np.where(na > 0, nbg[:, :, :3] / 255.0 / np.maximum(na, 1e-6), 0.0)


def lumiere(amb_img: Image.Image, jour_img: Image.Image, amb: str, items: list[dict]) -> Image.Image:
    cfg = CFG[amb]
    a = np.asarray(amb_img).astype(np.float32)
    j = np.asarray(jour_img).astype(np.float32)
    alpha = a[:, :, 3:4] / 255.0
    rgb = np.where(alpha > 0, a[:, :, :3] / 255.0 / np.maximum(alpha, 1e-6), 0.0)
    jr = np.where(alpha > 0, j[:, :, :3] / 255.0 / np.maximum(alpha, 1e-6), 0.0)
    yy, xx = np.mgrid[0:H, 0:W]
    mask = np.zeros((H, W), np.float32)
    warm = np.zeros((H, W, 3), np.float32)
    chaud = np.array([1.0, 0.60, 0.20], np.float32)
    for it in items:
        _id = str(it.get("id", ""))
        _torche = _id.startswith("town_home_fire_06")
        _esc = 0.55 if _torche else 1.0
        if not (_id.startswith("brasero_") or _torche):
            continue
        cx = it["x"] + (it.get("largeur") or 0) / 2
        cy = it["y"] + (it.get("hauteur") or 0) * 0.40
        fac = 1.0 + 0.12 * float(np.sin(2.0 * np.pi * (phase_brasero(it) % 6) / 6.0 - np.pi / 2))
        d2 = (xx - cx) ** 2 + (yy - cy) ** 2
        r = float(cfg["rayon"]) * _esc
        tt = np.clip(1.0 - d2 / (r * r), 0.0, 1.0)
        fall = tt * tt * (3.0 - 2.0 * tt)
        mask = np.maximum(mask, np.clip(cfg["restore"] * fac * fall, 0.0, 1.0))
        fall_g = np.exp(-d2 / (2.0 * (34.0 * _esc) ** 2))
        warm += (chaud * (cfg["glow"] * fac * _esc)) * fall_g[:, :, None]
    m = mask[:, :, None]
    rgb = (1.0 - m) * rgb + m * jr
    if amb == "nuit" and FENETRE_MASK is not None:
        fm = (FENETRE_MASK * 0.95)[:, :, None]
        rgb = (1.0 - fm) * rgb + fm * FENETRE_NUIT
    warm = np.clip(warm, 0.0, 1.0)
    rgb = 1.0 - (1.0 - np.clip(rgb, 0, 1)) * (1.0 - warm)
    out = np.dstack([np.clip(rgb, 0, 1) * alpha * 255.0, alpha[:, :, 0] * 255.0])
    return Image.fromarray(np.clip(np.floor(out + 0.5), 0, 255).astype(np.uint8), "RGBA")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    doc = json.loads((ED / "disposition_validee_8124.json").read_text(encoding="utf-8-sig"))
    items = doc["items"]
    catalogue = {d["id"]: d for d in json.loads((ED / "catalogue.json").read_text(encoding="utf-8-sig"))}
    jour = composite("jour", items, catalogue)
    jour.save(OUT / "reverie_marche_noir_jour_meublee.png")
    print("jour (référence) sauvé")
    _init_fenetre()
    for amb in ("aube", "crepuscule", "nuit"):
        img = lumiere(composite(amb, items, catalogue), jour, amb, items)
        img.save(OUT / f"reverie_marche_noir_{amb}_lumiere.png")
        img.resize((W * 2, H * 2), Image.NEAREST).save(OUT / f"reverie_marche_noir_{amb}_lumiere_x2.png")
        print(f"{amb}: aperçu lumière sauvé")
    print("OK :", OUT)


if __name__ == "__main__":
    main()
