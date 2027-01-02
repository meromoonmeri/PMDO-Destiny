#!/usr/bin/env python3
"""Preuve moteur : les maps du Marché noir installées == l'éditeur 8124.

Pour chaque ambiance (jour, aube, crépuscule, nuit) :
- référence ÉDITEUR : aperçu LIVE de l'éditeur reconstruit en pile
  prémultipliée float (background sans-eau, sol, eau frame 0, objets,
  premier plan ; nuit : + filtre NUIT + vitres + teinte ; aube/crépuscule/
  nuit : + miroir jour restauré près des flammes ; halos `lumiere_*` en
  fondu écran) — PAS l'export PNG plat, qui ignore ces effets ;
- rendu MOTEUR : ground installé rendu par tools/render_ground_moteur.py
  (rejoue le pipeline de RogueEssence : Background, calques aux phases
  d'animation réelles, damier d'erreur compté) au tick 0 ;
- écart mesuré sur le masque de la référence (alpha > 0), plus une
  variante masquant les zones des halos `lumiere_*` (suivi séparé).

Exclusion de la référence (avec le moteur, qui ne dessine que des
tuiles) : les items `pokemon` sont des MapChars (entités, pas la map).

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


# ------------------------------------------------------------------ modèle live
# Référence = aperçu LIVE de l'éditeur (index.html), pas l'export PNG plat :
# pile de l'ambiance (assets pré-teintés ; nuit = pile jour) -> filtre
# NUIT_FILTER + vitres + teinte #182242 (nuit) -> miroir jour restauré près
# des flammes (aube/crépuscule/nuit) -> halos lumiere_* en fondu écran.
# Mêmes formules que le cuiseur (tools/cuire_marche_noir_8124.py,
# _finaliser_ambiance / _reference_live) : garder synchronisées.
RESTORE_BY_AMB = {"jour": 0.0, "aube": 0.35, "crepuscule": 0.55, "nuit": 0.92}
RAYON_BY_AMB = {"jour": 105, "aube": 95, "crepuscule": 100, "nuit": 110}
RESTORE_FLICKER = 0.95
NUIT_TINT = np.array([0x18, 0x22, 0x42], dtype=np.float64) / 255.0
MAPS_DIR = ED / "assets/maps"


def _pm(img: Image.Image) -> np.ndarray:
    """PIL RGBA -> float64 prémultiplié (H, W, 4), composantes 0..1."""
    a = np.asarray(img).astype(np.float64)
    al = a[:, :, 3:4] / 255.0
    return np.dstack([a[:, :, :3] / 255.0 * al, al])


def _straight_u8(pm: np.ndarray) -> Image.Image:
    al = pm[:, :, 3:4]
    rgb = np.where(al > 1e-9, pm[:, :, :3] / np.maximum(al, 1e-9), 0.0)
    out = np.dstack([np.clip(rgb, 0, 1), np.clip(al, 0, 1)]) * 255.0
    return Image.fromarray(np.rint(out).astype(np.uint8))


def _sur_plein(dst_pm: np.ndarray, src_pm: np.ndarray) -> np.ndarray:
    sa = src_pm[:, :, 3:4]
    dst_pm[:, :, :3] = src_pm[:, :, :3] + dst_pm[:, :, :3] * (1.0 - sa)
    dst_pm[:, :, 3:4] = src_pm[:, :, 3:4] + dst_pm[:, :, 3:4] * (1.0 - sa)
    return dst_pm


def _tamponner(canvas_pm: np.ndarray, sprite: Image.Image, x: int, y: int) -> None:
    sp = _pm(sprite)
    h, w = sp.shape[:2]
    reg = canvas_pm[y:y + h, x:x + w]
    sa = sp[:, :, 3:4]
    reg[:, :, :3] = sp[:, :, :3] + reg[:, :, :3] * (1.0 - sa)
    reg[:, :, 3:4] = sp[:, :, 3:4] + reg[:, :, 3:4] * (1.0 - sa)


def _ecran_sur(canvas_pm: np.ndarray, halo: Image.Image, x: int, y: int):
    """Fondu écran du halo sur la pile ; retourne (teinte écran, alpha halo)."""
    w, h = halo.size
    reg = canvas_pm[y:y + h, x:x + w]
    arr = np.asarray(halo).astype(np.float64)
    ha = arr[:, :, 3:4] / 255.0
    hrgb = arr[:, :, :3] / 255.0
    ba = reg[:, :, 3:4]
    brgb = np.where(ba > 1e-9, reg[:, :, :3] / np.maximum(ba, 1e-9), 0.0)
    scr = 1.0 - (1.0 - brgb) * (1.0 - hrgb)
    out_rgb = (1.0 - ha) * brgb + ha * scr
    out_a = ha + ba * (1.0 - ha)
    reg[:, :, :3] = out_rgb * out_a
    reg[:, :, 3:4] = out_a
    return scr, ha


def _filtre_nuit_pm(pm: np.ndarray) -> np.ndarray:
    """NUIT_FILTER CSS : brightness(.62) saturate(.82) hue-rotate(6deg) contrast(1.05)."""
    a = pm[:, :, 3:4]
    rgb = np.where(a > 1e-9, pm[:, :, :3] / np.maximum(a, 1e-9), 0.0)
    rgb = rgb * 0.62
    s = 0.82
    sat = np.array([[0.213 + 0.787 * s, 0.715 - 0.715 * s, 0.072 - 0.072 * s],
                    [0.213 - 0.213 * s, 0.715 + 0.285 * s, 0.072 - 0.072 * s],
                    [0.213 - 0.213 * s, 0.715 - 0.715 * s, 0.072 + 0.928 * s]])
    rgb = rgb @ sat.T
    t = np.radians(6.0)
    c, sn = np.cos(t), np.sin(t)
    hue = np.array([[0.213 + 0.787 * c - 0.213 * sn, 0.715 - 0.715 * c - 0.715 * sn,
                     0.072 - 0.072 * c + 0.928 * sn],
                    [0.213 - 0.213 * c + 0.143 * sn, 0.715 + 0.285 * c + 0.140 * sn,
                     0.072 - 0.072 * c - 0.283 * sn],
                    [0.213 - 0.213 * c - 0.787 * sn, 0.715 - 0.715 * c + 0.715 * sn,
                     0.072 + 0.928 * c + 0.072 * sn]])
    rgb = rgb @ hue.T
    rgb = np.clip((rgb - 0.5) * 1.05 + 0.5, 0.0, 1.0)
    out = pm.copy()
    out[:, :, :3] = rgb * a
    return out


def _teinte_nuit_pm(pm: np.ndarray) -> np.ndarray:
    """nightTint : #182242 en multiply à 30 % (prémultiplié : facteur direct)."""
    out = pm.copy()
    out[:, :, :3] = out[:, :, :3] * (0.70 + 0.30 * NUIT_TINT)
    return out


_VITRES = {}


def _vitres_pm(pm: np.ndarray) -> np.ndarray:
    """Vitres des fenêtres : fond nuit à travers le masque (windowMirror)."""
    if "fond" not in _VITRES:
        _VITRES["fond"] = _pm(Image.open(
            MAPS_DIR / "reverie_marche_noir_nuit_sans-eau.png").convert("RGBA"))
        masq = Image.open(MAPS_DIR / "fenetre_vitres_masque.png").convert("RGBA")
        _VITRES["m"] = (np.asarray(masq)[:, :, 3:4].astype(np.float64) / 255.0)
    m = _VITRES["m"]
    fond = _VITRES["fond"]
    out = pm.copy()
    out[:, :, :3] = fond[:, :, :3] * m + pm[:, :, :3] * (1.0 - m)
    out[:, :, 3:4] = m + pm[:, :, 3:4] * (1.0 - m)
    return out


def _poids_restauration(dispo: dict, amb: str, tailles: dict) -> np.ndarray:
    """Poids du miroir jour (H, W) : RESTORE × masque radial des flammes."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    w = np.zeros((H, W))
    for it in dispo["items"]:
        if it.get("type") != "meuble":
            continue
        if not (str(it["id"]).startswith("brasero_")
                or str(it["id"]).startswith("town_home_fire_06")):
            continue
        iw, ih = tailles[id(it)]
        cx, cy = it["x"] + iw / 2, it["y"] + ih * 0.40
        rayon = RAYON_BY_AMB[amb] * (0.55 if str(it["id"]).startswith(
            "town_home_fire_06") else 1.0)
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        w = np.maximum(w, np.clip((rayon - d) / (0.55 * rayon), 0.0, 1.0))
    return w * RESTORE_BY_AMB[amb] * RESTORE_FLICKER


def reference_live(dispo: dict, amb: str) -> tuple[Image.Image, np.ndarray]:
    """Aperçu LIVE éditeur reconstruit (frame 0) + masque des halos.

    Empilement DOM/z de l'éditeur (index.html) :
    - jour/aube/crépuscule : fond -> sol -> eau -> objets -> premier plan,
      halos en fondu écran sur la pile ; aube/crépuscule : restauration
      jour (dayMirror : pile jour complète, halos écran inclus) près des
      flammes ;
    - nuit : fond JOUR filtré (NUIT_FILTER) -> vitres de fenêtres (fond
      nuit, NON filtré, SOUS les items) -> groupe items filtré (sol,
      objets, premier plan, halos en fondu NORMAL — le filtre sur
      itemsLayer isole le groupe) -> eau filtrée par-dessus (z-index) ->
      teinte #182242 multiply 30 % -> restauration jour.
    Les items pokemon (MapChars) sont exclus.
    """
    amb_eff = "jour" if amb == "nuit" else amb
    meubles = [i for i in dispo["items"] if i.get("type") == "meuble"]
    sprites: dict[int, Image.Image] = {}
    tailles: dict[int, tuple[int, int]] = {}
    for it in meubles:
        spr = load_frame0(amb_path(it, amb_eff))
        if it.get("retourne"):
            spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
        sprites[id(it)] = spr
        tailles[id(it)] = spr.size

    def sprs_pour(amb_assets: str) -> dict:
        if amb_assets == amb_eff:
            return sprites
        sprs = {}
        for it in meubles:
            s = load_frame0(amb_path(it, "jour"))
            if it.get("retourne"):
                s = s.transpose(Image.FLIP_LEFT_RIGHT)
            sprs[id(it)] = s
        return sprs

    def fond(amb_assets: str) -> np.ndarray:
        return _pm(Image.open(MAPS_DIR / f"reverie_marche_noir_{amb_assets}_sans-eau.png").convert("RGBA"))

    def eau_pm(amb_assets: str) -> np.ndarray:
        return _pm(load_frame0(MAPS_DIR / f"calque_eau_{amb_assets}.gif"))

    def empile(amb_assets: str, layers, inclure_lumiere: bool) -> np.ndarray:
        sprs = sprs_pour(amb_assets)
        c = np.zeros((H, W, 4))
        for layer in layers:
            for it in sorted((i for i in meubles if i["layer"] == layer
                              and (inclure_lumiere or not i["id"].startswith("lumiere_"))),
                             key=draw_key):
                _tamponner(c, sprs[id(it)], it["x"], it["y"])
        return c

    def pile(amb_assets: str) -> np.ndarray:
        c = fond(amb_assets)
        sprs = sprs_pour(amb_assets)
        for layer in ("sol", "objets", "premier_plan"):
            for it in sorted((i for i in meubles if i["layer"] == layer
                              and not i["id"].startswith("lumiere_")), key=draw_key):
                _tamponner(c, sprs[id(it)], it["x"], it["y"])
            if layer == "sol":
                _sur_plein(c, eau_pm(amb_assets))
        return c

    def halos_ecran(u: np.ndarray, sprs: dict) -> None:
        for it in sorted((i for i in meubles if i["id"].startswith("lumiere_")), key=draw_key):
            _ecran_sur(u, sprs[id(it)], it["x"], it["y"])

    masque_lumiere = np.zeros((H, W), bool)
    for it in meubles:
        if not it["id"].startswith("lumiere_"):
            continue
        a = np.asarray(sprites[id(it)])[:, :, 3] > 10
        masque_lumiere[it["y"]:it["y"] + a.shape[0], it["x"]:it["x"] + a.shape[1]] |= a

    if amb == "nuit":
        j = pile("jour")
        halos_ecran(j, sprs_pour("jour"))
        base = _vitres_pm(_filtre_nuit_pm(fond("jour")))
        base = _sur_plein(base, _filtre_nuit_pm(empile("jour", ["sol"], False)))
        base = _sur_plein(base, _filtre_nuit_pm(
            empile("jour", ["objets", "premier_plan"], True)))
        base = _sur_plein(base, _filtre_nuit_pm(eau_pm("jour")))
        u = _teinte_nuit_pm(base)
        w = _poids_restauration(dispo, amb, tailles)[:, :, None]
        u = u * (1.0 - w) + j * w
        return _straight_u8(u), masque_lumiere

    u = pile(amb_eff)
    if amb != "jour":
        j = pile("jour")
        halos_ecran(j, sprs_pour("jour"))
        w = _poids_restauration(dispo, amb, tailles)[:, :, None]
        u = u * (1.0 - w) + j * w
    halos_ecran(u, sprites)
    return _straight_u8(u), masque_lumiere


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
        ref, masque_lumiere = reference_live(dispo, amb)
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
            f"[{amb}] ground {stem} — moteur tick 0 vs aperçu live éditeur\n"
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
    dr.text((14, 8), "Marché noir 8124 — Éditeur (aperçu live reconstruit) | "
                     "MOTEUR PMDO (render_ground_moteur, tick 0) | Écart ×8 "
                     "(violet = zones halos lumiere_*)",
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
        "PREUVE MOTEUR — Marché noir 8124 : maps installées vs éditeur (aperçu live)\n"
        "Méthode : référence = aperçu LIVE de l'éditeur reconstruit en pile "
        "prémultipliée float (fond sans-eau, sol, eau frame 0, objets, premier plan ; "
        "nuit : filtre NUIT + vitres + teinte ; aube/crépuscule/nuit : miroir jour "
        "restauré près des flammes ; halos lumiere_* en fondu écran) ; rendu = ground "
        "installé via tools/render_ground_moteur.py (pipeline RogueEssence, tick 0). "
        "Comparaison sur alpha(éditeur) > 0. Exclus des deux côtés : pokemon "
        "(MapChars) ; halos inclus au brut et masqués en violet dans le montage. "
        "Le ground _jour est la copie jour du ground de base (même cuisson, feuille _jour).\n\n"
        + "\n\n".join(lignes) + "\n")
    OUT_TXT.write_text(rapport, encoding="utf-8")
    print(f"rapport -> {OUT_TXT}")


if __name__ == "__main__":
    main()
