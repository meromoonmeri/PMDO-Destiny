#!/usr/bin/env python3
"""Preuve moteur : les maps du Marché noir installées == l'éditeur 8124.

Pour chaque ambiance (jour, aube, crépuscule, nuit) :
- référence ÉDITEUR : composite reconstruit pixel pour pixel comme
  l'export PNG de l'éditeur (btnPNG : fond sans-eau de l'ambiance,
  calque eau frame 0 inséré avant les objets, puis les items dans
  l'ordre de l'éditeur avec les sprites `assets/amb/<ambiance>/`) ;
- rendu MOTEUR : ground installé rendu par tools/render_ground_moteur.py
  (rejoue le pipeline de RogueEssence : Background, calques aux phases
  d'animation réelles, damier d'erreur compté) au tick 0 ;
- écart mesuré sur le masque du composite éditeur (alpha > 0), plus une
  variante masquant les zones des halos `lumiere_*` (suivi séparé).

Exclusion de la référence (avec le moteur, qui ne dessine que des
tuiles) : les items `pokemon` sont des MapChars (entités, pas la map).
Les halos `lumiere_*` sont eux aussi comparés (brut) : l'export PNG de
l'éditeur les dessine en alpha normal et le cuiseur les cuit au Premier
plan. La nuit, l'éditeur
applique un filtre écran (NUIT_FILTER) que son export PNG n'applique
pas : la référence nuit = meubles jour sur fond nuit, comme l'export.

Sorties : /home/user/preuve_moteur_marche_noir.png (montage comparatif)
et .txt (chiffres), à côté du dépôt. Usage :
    python3 tools/cuire_marche_noir_8124.py   # d'abord re-cuire
    python3 tools/preuve_moteur_marche_noir.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "artwork/reverie-marche-noir/version-integree-meublee-v1"
ED = ART / "editeur-complet"
DISPO = ED / "disposition_validee_8124.json"
GROUND_DIR = ROOT / "game/Data/Ground"
OUT_PNG = ROOT.parent / "preuve_moteur_marche_noir.png"
OUT_TXT = ROOT.parent / "preuve_moteur_marche_noir.txt"
LAYERS_IDX = {"sol": 0, "objets": 1, "premier_plan": 2}
W, H = 672, 448
AMBIANCES = [
    ("jour", "reverie_marche_noir"),
    ("aube", "reverie_marche_noir_aube"),
    ("crepuscule", "reverie_marche_noir_crepuscule"),
    ("nuit", "reverie_marche_noir_nuit"),
]

sys.path.insert(0, str(ROOT / "tools"))
import render_ground_moteur as moteur  # noqa: E402


def load_frame0(path: Path) -> Image.Image:
    im = Image.open(path)
    if getattr(im, "n_frames", 1) > 1:
        im.seek(0)
    return im.convert("RGBA").copy()


def amb_path(item: dict, amb_sprites: str) -> Path:
    rel = item["fichier_complet"]
    return ED / "assets/amb" / amb_sprites / rel[len("assets/"):]


def draw_key(item: dict):
    return (LAYERS_IDX[item["layer"]], item["y"] + item["hauteur"], item["z"])


def composite_editeur(dispo: dict, amb: str) -> tuple[Image.Image, np.ndarray]:
    """Export PNG éditeur reconstruit + masque des halos lumiere_*."""
    amb_sprites = "jour" if amb == "nuit" else amb
    img = Image.open(ED / f"assets/maps/reverie_marche_noir_{amb}_sans-eau.png").convert("RGBA")
    eau = load_frame0(ED / f"assets/maps/calque_eau_{amb}.gif")
    items = sorted(dispo["items"], key=draw_key)
    masque_lumiere = np.zeros((H, W), bool)
    eau_done = False
    for it in items:
        if not eau_done and LAYERS_IDX[it["layer"]] > 0:
            img.alpha_composite(eau, (0, 0))
            eau_done = True
        if it["type"] != "meuble":
            continue  # pokemon = MapChars, pas des tuiles
        spr = load_frame0(amb_path(it, amb_sprites))
        if it.get("retourne"):
            spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
        if it["id"].startswith("lumiere_"):
            a = np.asarray(spr)[:, :, 3] > 10
            masque_lumiere[it["y"]:it["y"] + a.shape[0], it["x"]:it["x"] + a.shape[1]] |= a
            # halo dessiné normalement : l'export PNG éditeur ne connaît
            # pas le fondu écran CSS de l'aperçu libre, et le cuiseur
            # cuit les halos au Premier plan -> comparaison complète.
        img.alpha_composite(spr, (it["x"], it["y"]))
    if not eau_done:
        img.alpha_composite(eau, (0, 0))
    return img, masque_lumiere


def metrics(ref: Image.Image, rendu: Image.Image, masque_lumiere: np.ndarray) -> dict:
    r = np.asarray(ref).astype(int)
    m = np.asarray(rendu.convert("RGBA")).astype(int)
    alpha_ref = r[:, :, 3] > 0
    diff = np.abs(r[:, :, :3] - m[:, :, :3]).max(axis=2)
    alpha_diff = np.abs(r[:, :, 3] - m[:, :, 3]) > 0
    diff = np.where(alpha_diff, 255, diff)

    def stats(mask):
        n = int(mask.sum())
        d = diff[mask]
        return {"px": n, "identiques_%": round(100.0 * float((d == 0).mean()), 3),
                "differents_px": int((d > 0).sum()),
                "ecart_max": int(d.max()) if n else 0,
                "ecart_moyen": round(float(d.mean()), 3)}
    return {"brut": stats(alpha_ref),
            "hors_lumiere": stats(alpha_ref & ~masque_lumiere)}


def visibilite_min(dispo: dict, amb: str, rendu: Image.Image) -> tuple[float, str]:
    """Plus faible fraction de pixels alpha d'un meuble différant du fond."""
    amb_sprites = "jour" if amb == "nuit" else amb
    fond = np.asarray(Image.open(
        ED / f"assets/maps/reverie_marche_noir_{amb}_sans-eau.png").convert("RGBA")).astype(int)
    diff = (np.abs(np.asarray(rendu.convert("RGBA")).astype(int) - fond).max(axis=2) > 0)
    worst = (1.0, "")
    for it in dispo["items"]:
        if it["type"] != "meuble" or it["id"].startswith("lumiere_"):
            continue
        spr = load_frame0(amb_path(it, amb_sprites))
        a = np.asarray(spr)[:, :, 3] > 20
        if not a.any():
            continue
        region = diff[it["y"]:it["y"] + a.shape[0], it["x"]:it["x"] + a.shape[1]]
        frac = float(region[a].mean())
        if frac < worst[0]:
            worst = (frac, it["id"])
    return worst


def damier(w: int, h: int, s: int = 16) -> Image.Image:
    base = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    px = np.asarray(base).copy()
    yy, xx = np.mgrid[0:h, 0:w]
    px[((xx // s) + (yy // s)) % 2 == 1] = (205, 205, 205, 255)
    return Image.fromarray(px, "RGBA")


def main() -> None:
    dispo = json.loads(DISPO.read_text(encoding="utf-8-sig"))
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 19)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    except Exception:
        font = ImageFont.load_default()
        font_small = font

    lignes = []
    panneaux = []
    for amb, stem in AMBIANCES:
        obj = json.loads((GROUND_DIR / f"{stem}.rsground")
                         .read_text(encoding="utf-8-sig"))["Object"]
        ref, masque_lumiere = composite_editeur(dispo, amb)
        prep = moteur.prepare(obj)
        rendu0, orphelins0 = moteur.rendu(prep, 0)
        rendu_anim, orphelins_anim = moteur.rendu(prep, 1320)
        st = metrics(ref, rendu0, masque_lumiere)
        anim_px = int((np.abs(np.asarray(rendu_anim.convert("RGBA")).astype(int)
                              - np.asarray(rendu0.convert("RGBA")).astype(int))
                       .max(axis=2) > 0).sum())
        frac_min, pire = visibilite_min(dispo, amb, rendu0)
        b, h = st["brut"], st["hors_lumiere"]
        lignes.append(
            f"[{amb}] ground {stem} — moteur tick 0 vs composite éditeur\n"
            f"  orphelins (cases hors banque) : {orphelins0} (tick 0), {orphelins_anim} (tick animé)\n"
            f"  pixels du masque référence : {b['px']}\n"
            f"  identiques : {h['identiques_%']:.3f} % hors halos lumiere_* "
            f"({b['identiques_%']:.3f} % brut avec halos)\n"
            f"  pixels différents : {h['differents_px']} hors halos ({b['differents_px']} brut), "
            f"écart max {h['ecart_max']} (hors halos) / {b['ecart_max']} (brut)\n"
            f"  animation moteur (tick 1320 vs tick 0) : {anim_px} px changent (eau + flammes)\n"
            f"  mobilier visible : plus faible item = {pire} à {frac_min:.0%} de pixels "
            f"différents du fond (seuil du test : 50 %)")
        print("\n".join(lignes[-1:]))
        # Diff amplifié x8, fond noir ; zones lumiere_* en violet.
        d = np.abs(np.asarray(ref).astype(int)
                   - np.asarray(rendu0.convert("RGBA")).astype(int)).max(axis=2)
        amp = np.clip(d * 8, 0, 255).astype(np.uint8)
        diff_img = np.dstack([amp, amp, amp, np.full_like(amp, 255)])
        diff_img[masque_lumiere] = (160, 0, 200, 255)
        diff_im = Image.fromarray(diff_img, "RGBA")
        panneaux.append((amb, stem, ref, rendu0, diff_im, st))

    # Montage : 1 ligne par ambiance [Éditeur | Moteur tick 0 | Écart ×8]
    row_h, label_h, col_w = H + 34, 30, W + 12
    titre_h = 36
    sheet = Image.new("RGBA", (col_w * 3, titre_h + (row_h + label_h) * len(panneaux)),
                      (22, 22, 26, 255))
    dr = ImageDraw.Draw(sheet)
    dr.text((14, 8), "Marché noir 8124 — Éditeur (export PNG reconstruit) | "
                     "MOTEUR PMDO (render_ground_moteur, tick 0) | Écart ×8 "
                     "(violet = halos lumiere_* non cuits)",
            fill=(255, 255, 160, 255), font=font)
    y = titre_h
    for amb, stem, ref, rendu0, diff_im, st in panneaux:
        h = st["hors_lumiere"]
        dr.text((14, y + 6),
                f"{amb} ({stem}) : {h['identiques_%']:.2f} % de pixels identiques "
                f"hors halos lumiere_* — écart max {h['ecart_max']}",
                fill=(220, 230, 255, 255), font=font_small)
        y += label_h
        cell = damier(W, H)
        cell.alpha_composite(ref)
        sheet.alpha_composite(cell, (0, y))
        sheet.alpha_composite(rendu0.convert("RGBA"), (col_w, y))
        sheet.alpha_composite(diff_im, (col_w * 2, y))
        y += row_h + label_h
    sheet.save(OUT_PNG)
    print(f"montage -> {OUT_PNG} ({sheet.size})")

    rapport = (
        "PREUVE MOTEUR — Marché noir 8124 : maps installées vs éditeur\n"
        "Méthode : référence = export PNG de l'éditeur reconstruit (btnPNG : fond "
        "sans-eau <amb>, eau frame 0 avant les objets, sprites assets/amb/<amb>/, "
        "nuit = sprites jour comme l'export) ; rendu = ground installé via "
        "tools/render_ground_moteur.py (pipeline RogueEssence, tick 0). "
        "Comparaison sur alpha(éditeur) > 0. Exclus des deux côtés : pokemon "
        "(MapChars) ; halos lumiere_* exclus de la référence mais comptés à part "
        "(version « brut ») et montrés en violet dans le montage. Le ground _jour "
        "est la copie jour du ground de base (même cuisson, feuille _jour).\n\n"
        + "\n\n".join(lignes) + "\n")
    OUT_TXT.write_text(rapport, encoding="utf-8")
    print(f"rapport -> {OUT_TXT}")


if __name__ == "__main__":
    main()
