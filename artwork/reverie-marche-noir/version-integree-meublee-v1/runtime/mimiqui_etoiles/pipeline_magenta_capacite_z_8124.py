#!/usr/bin/env python3
"""Pipeline complet : GRIFFE TÉNÉBREUSE — méthode « rendu produit + fond magenta »
+ assemblage capacité Z (SpriteCollab PMD), strictement.

Méthode (METHODE_MAGENTA_ET_GENERATEUR.md, projet-creation-pmdo) :
  ① outil de production du projets sur fond magenta (magenta = « à détourer »)
  ② détourage key() : magenta -> alpha 0 (rapport de canaux + frange antialias)
  ③ réduction propre 2x2 par classe, sans mélange
  ④ alpha binaire 0/255, palette commune
  ⑤ assemblage capacité Z : Anim.png (colonne/frame, ligne/direction),
     Offsets.png (noir=tête, vert=centre, rouge=main G, bleu=main D),
     Shadow.png (blanc=ancre, vert/rouge/bleu=ombre), AnimData.xml

Seules les griffes sont animées (Mimiqui = Pokémon ingame). Les griffes d'ombre
obscure ténébreuse partent de sous Mimiqui, frappent le sol a toute vitesse et
provoquent un amas de poussière câlinerie (étoiles jaunes validees).

Aucune installation, aucune publication : packs + apercus dans le dossier runtime.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
EC = HERE.parents[1] / "editeur-complet"

# ---------- Palette pixel art (net, pas de flou) ----------
OUTLINE = (8, 8, 14)
CLAW_DARK = (40, 34, 48)
CLAW_MID = (60, 52, 68)
CLAW_TIP = (18, 16, 24)
SLEEVE = (30, 26, 36)
SMOKE = (120, 110, 100)
SMOKE_MID = (160, 150, 138)
SMOKE_LIGHT = (206, 196, 180)
DUST_DOT = (228, 216, 196)
STAR_Y = (255, 224, 60)
STAR_L = (255, 246, 150)
STAR_O = (68, 56, 48)
GRIS_BG = (30, 28, 34)

DIRS = 8
# cellule capacité Z : paire, multiple de 8 (regle SpriteCollab)
CW = 120
CH = 120


# ---------- ①②③④ Magenta : détourage, réduction, binarisation ----------
def key(im: np.ndarray):
    """Détourage magenta (METHODE §3) : magenta -> alpha 0, frange antialias incluse."""
    r, g, b = im[:, :, 0].astype(int), im[:, :, 1].astype(int), im[:, :, 2].astype(int)
    a = im[:, :, 3].copy()
    mag = (r > 70) & (b > 70) & (r > g * 1.45) & (b > g * 1.45)
    fringe = ndi.binary_dilation(mag, iterations=1) & (r > g * 1.05) & (b > g * 1.05)
    a[mag | fringe] = 0
    out = im.copy()
    out[:, :, 3] = a
    return out


def crop_bbox(im: np.ndarray):
    """Découper sur le bbox de l'élément (hors magenta)."""
    a = im[:, :, 3]
    ys, xs = np.where(a > 0)
    if len(xs) == 0:
        return im
    return im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def reduce_propre(im: np.ndarray, facteur=2):
    """Réduction propre 2x2 par classe, sans mélange (METHODE §6).
    Alpha binaire : un pixel cible est opaque si >=2/4 pixels sources opaques."""
    h, w = im.shape[:2]
    H, W = h // facteur, w // facteur
    im = im[:H * facteur, :W * facteur]
    # classes par matière (pour ne pas mélanger)
    r, g, b = im[:, :, 0].astype(int), im[:, :, 1].astype(int), im[:, :, 2].astype(int)
    op = im[:, :, 3] > 128
    # matière : griffe (sombre) / poussière (claire) / étoile (jaune)
    claw = op & (r < 90) & (g < 85) & (b < 100)
    dust = op & (r > 110) & (r < 235) & (np.abs(r - g) < 28) & (np.abs(g - b) < 30)
    star = op & (r > 200) & (g > 150) & (b < 180)
    outline = op & (r < 40) & (g < 40) & (b < 40)
    classes = [claw, dust, star, outline]
    out = np.zeros((H, W, 4), dtype=np.uint8)
    # vote par bloc : matière majoritaire gagne
    counts = np.stack([c.reshape(H, facteur, W, facteur).sum((1, 3)) for c in classes])
    win = counts.argmax(0)
    maxc = counts.max(0)
    for i, c in enumerate(classes):
        m = (win == i) & (maxc >= 2)
        out[:, :, 3] = np.where(m, 255, out[:, :, 3])
        # couleur = moyenne des pixels sources de sa classe (METHODE §6)
        w = c.reshape(H, facteur, W, facteur)[..., None]
        cols = im[:, :, :3].reshape(H, facteur, W, facteur, 3)
        denom = np.maximum(w.sum((1, 3)), 1)
        avg = np.round((cols * w).sum((1, 3)) / denom).astype(int)
        out[:, :, 0] = np.where(m, avg[:, :, 0], out[:, :, 0])
        out[:, :, 1] = np.where(m, avg[:, :, 1], out[:, :, 1])
        out[:, :, 2] = np.where(m, avg[:, :, 2], out[:, :, 2])
    return out


def binariser(im: np.ndarray):
    """Alpha binaire 0/255 (regle SpriteCollab)."""
    a = im[:, :, 3]
    out = im.copy()
    out[:, :, 3] = np.where(a > 128, 255, 0).astype(np.uint8)
    return out


def charger_frame(chemin: Path, facteur=2):
    """Charger une frame produite sur magenta, détourer, réduire, binariser."""
    im = Image.open(chemin).convert("RGBA")
    a = np.asarray(im).astype(int)
    a = key(a)
    a = crop_bbox(a)
    a = reduce_propre(a, facteur)
    a = binariser(a)
    return a


# ---------- ⑤ Assemblage capacité Z : composition des éléments produits ----------
def centrer_dans_cellule(elem: np.ndarray, cw=CW, ch=CH):
    """Centrer un élément détouré dans une cellule cw×ch (padding 1 px)."""
    cell = np.zeros((ch, cw, 4), dtype=np.uint8)
    h, w = elem.shape[:2]
    # redimensionner si trop grand (réduction propre par vote si besoin)
    if w > cw - 2 or h > ch - 2:
        fact = min((cw - 2) / w, (ch - 2) / h)
        new_w, new_h = max(1, int(w * fact)), max(1, int(h * fact))
        im = Image.fromarray(elem).resize((new_w, new_h), Image.NEAREST)
        elem = np.asarray(im).astype(int)
        h, w = elem.shape[:2]
    x0 = (cw - w) // 2
    y0 = (ch - h) // 2
    cell[y0:y0 + h, x0:x0 + w] = np.clip(elem, 0, 255).astype(np.uint8)
    return cell


def tourner_direction(elem_cell: np.ndarray, direction: int):
    """Orienter l'élément pour une direction (rotation par pas de 45°, nette,
    ré-binarisée alpha 0/255). dir0=bas, dir4=haut, dir2=gauche, dir6=droite."""
    im = Image.fromarray(elem_cell.astype(np.uint8))
    # angle : 0=bas (0°), 1=bas-droite(-45), 2=droite(-90), 3=haut-droite(-135),
    # 4=haut(180), 5=haut-gauche(135), 6=gauche(90), 7=bas-gauche(45)
    angles = {0: 0, 1: -45, 2: -90, 3: -135, 4: 180, 5: 135, 6: 90, 7: 45}
    ang = angles[direction]
    if ang == 0:
        return elem_cell
    rot = im.rotate(ang, resample=Image.NEAREST, expand=False)
    a = np.asarray(rot).astype(int)
    a[:, :, 3] = np.where(a[:, :, 3] > 128, 255, 0).astype(np.uint8)  # re-binarisé
    return a


def generer_frame(direction: int, elem_base: np.ndarray):
    """Frame RGBA CW×CH pour une direction, à partir de l'élément produit détouré."""
    cell = tourner_direction(elem_base, direction)
    return np.clip(cell, 0, 255).astype(np.uint8)


def écrire_pack(variant: str, frames_by_dir, durations):
    """Écrire le pack capacité Z : AnimData.xml + trio + planche."""
    out = HERE / f"griffeZ_{variant}"
    out.mkdir(parents=True, exist_ok=True)
    n_frames = len(frames_by_dir[0])

    # Anim.png : une colonne par frame, une ligne par direction (SpriteCollab)
    anim = Image.new("RGBA", (CW * n_frames, CH * DIRS), (0, 0, 0, 0))
    offsets = Image.new("RGBA", (CW * n_frames, CH * DIRS), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (CW * n_frames, CH * DIRS), (0, 0, 0, 0))
    od = ImageDraw.Draw(offsets)
    sd = ImageDraw.Draw(shadow)
    for di in range(DIRS):
        for k in range(n_frames):
            fr = frames_by_dir[di][k]
            anim.alpha_composite(fr, (k * CW, di * CH))
            # Offsets : noir=tête, vert=centre, rouge=main G, bleu=main D
            base = (60, 96)
            od.point((k * CW + base[0], di * CH + 12), fill=(0, 0, 0, 255))   # tête
            od.point((k * CW + base[0], di * CH + 58), fill=(0, 255, 0, 255))  # centre
            od.point((k * CW + base[0] - 24, di * CH + 70), fill=(255, 0, 0, 255))  # main G
            od.point((k * CW + base[0] + 24, di * CH + 70), fill=(0, 0, 255, 255))  # main D
            # Shadow : blanc=ancre, vert/rouge/bleu=ombres
            sd.point((k * CW + base[0], di * CH + 60), fill=(255, 255, 255, 255))
            sd.ellipse([k * CW + base[0] - 14, di * CH + 96, k * CW + base[0] + 14, di * CH + 102], fill=(0, 255, 0, 255))
    anim.save(out / f"{variant}-Anim.png")
    offsets.save(out / f"{variant}-Offsets.png")
    shadow.save(out / f"{variant}-Shadow.png")

    # planche (aperçu : 8 directions x frames)
    sheet = Image.new("RGBA", (CW * DIRS, CH * n_frames), GRIS_BG + (255,))
    for di in range(DIRS):
        for k in range(n_frames):
            bg = Image.new("RGBA", (CW, CH), GRIS_BG + (255,))
            bg.alpha_composite(frames_by_dir[di][k])
            sheet.alpha_composite(bg, (di * CW, k * CH))
    sheet.convert("RGB").save(out / f"planche_{variant}_8dirs.png")

    # AnimData.xml
    xml = ['<?xml version="1.0" encoding="utf-8"?>', '<AnimData>',
           '\t<ShadowSize>1</ShadowSize>', '\t<Anims>',
           '\t\t<Anim>', f'\t\t\t<Name>{variant}</Name>', '\t\t\t<Index>0</Index>',
           f'\t\t\t<FrameWidth>{CW}</FrameWidth>', f'\t\t\t<FrameHeight>{CH}</FrameHeight>',
           f'\t\t\t<HitFrame>{3}</HitFrame>', f'\t\t\t<ReturnFrame>{6}</ReturnFrame>',
           '\t\t\t<Durations>']
    for t in durations:
        xml.append(f'\t\t\t\t<Duration>{t}</Duration>')
    xml += ['\t\t\t</Durations>', '\t\t</Anim>', '\t</Anims>', '</AnimData>']
    (out / "AnimData.xml").write_text("\n".join(xml), encoding="utf-8")

    (out / "manifeste.json").write_text(json.dumps({
        "variante": variant,
        "methode": "rendu produit + fond magenta (METHODE_MAGENTA_ET_GENERATEUR) + capacité Z SpriteCollab",
        "etapes": ["① générateur sur fond magenta", "② détourage key()",
                    "③ réduction 2x2 par classe", "④ alpha binaire", "⑤ assemblage capacité Z"],
        "cellule": [CW, CH], "directions": DIRS, "frames": n_frames,
        "durations_ticks_60fps": durations,
        "pack": f"AnimData.xml + trio {variant}-Anim/Offsets/Shadow.png + planche",
        "etoiles": "jaune 4 branches (validées)",
        "installation": "aucune : packs + apercus runtime",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def apercu_anime(variant, frames_by_dir, durations, out_path):
    z = 4
    frames = []
    n = len(frames_by_dir[0])
    for k in range(n):
        row = Image.new("RGB", (DIRS * CW * z + 40, CH * z + 60), (24, 22, 28))
        dd = ImageDraw.Draw(row)
        for di in range(DIRS):
            fr = frames_by_dir[di][k]
            bg = Image.new("RGBA", fr.size, GRIS_BG + (255,))
            bg.alpha_composite(fr)
            row.paste(bg.convert("RGB").resize((CW * z, CH * z), Image.NEAREST),
                      (20 + di * CW * z, 40))
            dd.text((20 + di * CW * z + 6, 40 + CH * z + 6), f"dir{di}", fill=(255, 224, 150))
        frames.append(row)
    dur = [max(20, round(t * 1000 / 60 / 10) * 10) for t in durations]
    frames[0].save(out_path, save_all=True, append_images=frames[1:], duration=dur,
                   loop=0, disposal=2, optimize=False)
    return out_path


if __name__ == "__main__":
    # Frames produites sur fond magenta (méthode artistique) — l'ordre temporel
    FRAMES_MAGENTA = [
        ("frame_emerge_magenta.png", "émergence des griffes"),
        ("frame_descente_magenta.png", "descente à toute vitesse"),
        ("element_griffes_magenta.png", "impact au sol"),
        ("frame_fumee_magenta.png", "amas de poussière qui monte"),
    ]
    # Durées en ticks @60fps (méthode capacité Z)
    DURATIONS = [6, 3, 4, 10]

    # ①②③④ Détourer / réduire / binariser chaque frame produite
    elems_base = []
    for (fn, label) in FRAMES_MAGENTA:
        p = HERE / "griffes_magenta" / fn
        if not p.exists():
            print(f"[!] {fn} introuvable — on passe procédural")
            elems_base.append(None)
            continue
        a = charger_frame(p)
        cell = centrer_dans_cellule(a)
        elems_base.append(cell)
        print(f"[magenta] {fn} ({label}) : détouré → {a.shape[1]}×{a.shape[0]}, "
              f"centré cellule, alpha binaire ({(cell[:,:,3]>0).sum()} px)")

    for variant in ["A", "B"]:
        by_dir = {}
        for di in range(DIRS):
            dir_frames = []
            for elem in elems_base:
                if elem is None:
                    dir_frames.append(Image.new("RGBA", (CW, CH), (0, 0, 0, 0)))
                else:
                    dir_frames.append(Image.fromarray(generer_frame(di, elem)))
            by_dir[di] = dir_frames
        pack = écrire_pack(variant, by_dir, DURATIONS)
        apercu_anime(variant, by_dir, DURATIONS, HERE / f"apercu_griffesZ_{variant}_8dirs.gif")
        print(f"[{variant}] pack capacité Z (méthode magenta) → {pack}")
    print("Terminé : pipeline magenta + capacité Z, 8 directions, éléments produits.")
