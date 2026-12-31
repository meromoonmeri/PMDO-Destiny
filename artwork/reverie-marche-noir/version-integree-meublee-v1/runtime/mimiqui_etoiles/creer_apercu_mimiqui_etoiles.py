#!/usr/bin/env python3
"""Aperçu animé : MIMIQUI « deux étoiles dans les yeux » (standards SpriteCollab PMD).

Réponse à : « tu peux générer une animation pour mimiqui tu sais quand il a
deux étoile dans les yeux ? Comme ça en faisant son sprite ? En animation selon
les standard sprite collab pmd ». Choix `ask_user` : **les deux** (animation de
corps + émote assortie) et **juste l'aperçu animé** (rien n'est installé).

Base officielle : les 8 GIF `assets/pokemon/mimikyu_idle_0..7.gif` (SpriteCollab
0778 Idle-Anim, cellules 32×48, 8 directions, 4 frames, durées AnimData
40/6/6/6 ticks à 60 fps, `disposal=2`). Le corps n'est PAS redessiné : on
superpose, image par image, deux étoiles à 4 branches plates (contour 1 px,
jaune vif, éclat blanc), scintillantes, sur les yeux visibles ; une émote
SpriteCollab de 2 étoiles joue au-dessus de la tête pour toutes les directions.

Aucune publication, aucun placement, aucune écriture dans l'éditeur /
catalogue / moteur ; uniquement ce dossier runtime.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
EC = HERE.parents[1] / "editeur-complet"
SRC = EC / "assets/pokemon"

DIRS = 8
CW, CH = 32, 48                   # cellule SpriteCollab de l'Idle officiel
TICKS = [10, 6, 4, 8, 8, 4, 6, 10]   # 56 ticks ≈ 0,93 s à 60 fps
RAYONS = [0, 2, 3, 4, 4, 3, 2, 0]    # apparition → éclat → disparition
CORPS = [0, 1, 2, 3, 0, 1, 2, 3]     # cycle Idle officiel

# centres des yeux visibles par direction (SpriteCollab 0=bas/face, 4=dos)
YEUX = {
    0: [(13, 15), (19, 15)],
    1: [(13, 15), (18, 15)],
    2: [(18, 16)],
    7: [(13, 15), (19, 15)],
}
FOND = (38, 34, 38)
GRIS = (206, 200, 190)
OUTLINE = (68, 56, 48)            # contour du sprite Mimikyu
JAUNE = (255, 232, 60)
JAUNE_CLAIR = (255, 246, 150)
BLANC = (255, 255, 225)
ORANGE = (255, 168, 60)

F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
G = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
H = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)


def idle(d, k):
    im = Image.open(SRC / f"mimikyu_idle_{d}.gif")
    im.seek(k % im.n_frames)
    return im.convert("RGBA")


def masque_etoile(r):
    """Astéroïde 4 branches : contours concaves, points nets, aucun flou."""
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    ax, ay = np.abs(xx) / max(r, 1), np.abs(yy) / max(r, 1)
    m = ax ** .62 + ay ** .62 <= 1.0
    from scipy import ndimage as ndi
    bord = m & ~ndi.binary_erosion(m, np.ones((3, 3)))
    return m, bord


def dessiner_etoile(canvas, cx, cy, r, glint=True):
    if r <= 0:
        return
    m, bord = masque_etoile(r)
    d = ImageDraw.Draw(canvas)
    ys, xs = np.where(m)
    for dy, dx in zip(ys - r, xs - r):
        col = OUTLINE if bord[dy + r, dx + r] else JAUNE
        d.point((cx + int(dx), cy + int(dy)), fill=col)
    if glint and r >= 3:
        d.point((cx - 1, cy - 1), fill=BLANC)
        d.point((cx, cy - 1), fill=JAUNE_CLAIR)
        d.point((cx - r + 1, cy), fill=JAUNE_CLAIR)
        d.point((cx + r - 1, cy), fill=JAUNE_CLAIR)


def etoiles_yeux(im, d, r):
    q = im.copy()
    for (x, y) in YEUX.get(d, []):
        dessiner_etoile(q, x, y, r)
    return q


def emote(k, taille=16):
    """Émote SpriteCollab : 2 étoiles jumelles au-dessus de la tête, 8 frames."""
    im = Image.new("RGBA", (taille, taille), (0, 0, 0, 0))
    cycle = [1, 2, 3, 4, 4, 3, 2, 1]
    r = cycle[k]
    # 2 étoiles décalées d'une frame pour le scintillement (jamais de flou)
    dessiner_etoile(im, 5, 8, min(3, r), glint=(r >= 3))
    dessiner_etoile(im, 11, 8, min(3, max(1, r - 1)), glint=(r >= 4))
    if r >= 4:
        d = ImageDraw.Draw(im)
        d.point((5, 2), fill=ORANGE)
        d.point((11, 13), fill=JAUNE_CLAIR)
    return im


def corps_avec_emote(d, k, echelle=1):
    """Cellule 32×64 : émote au-dessus, corps 32×48 en dessous."""
    cell = Image.new("RGBA", (CW, CH + 16), (0, 0, 0, 0))
    cell.alpha_composite(emote(k), (8, 0))
    cell.alpha_composite(etoiles_yeux(idle(d, CORPS[k]), d, RAYONS[k]), (0, 16))
    if echelle != 1:
        cell = cell.resize((cell.width * echelle, cell.height * echelle), Image.NEAREST)
    return cell


def planche_statique():
    z = 3
    W, Hh = 8 * CW * z + 40, 8 * (CH + 16) * z + 110
    out = Image.new("RGB", (W, Hh), FOND)
    d = ImageDraw.Draw(out)
    d.text((20, 12), "MIMIQUI — « deux étoiles dans les yeux » · corps 8 directions + émote · standards SpriteCollab PMD", font=F, fill=(255, 224, 170))
    d.text((20, 42), "Base = Idle-Anim officiel 0778 (32×48, 8 dirs, 4 frames) · 8 frames, 56 ticks @60 fps · étoiles plates 3 tons, contour 1 px, disposal=2", font=G, fill=(220, 214, 200))
    for k in range(8):
        for di in range(DIRS):
            c = corps_avec_emote(di, k, z)
            bg = Image.new("RGBA", c.size, (*GRIS, 255))
            bg.alpha_composite(c)
            out.paste(bg.convert("RGB"), (20 + k * CW * z, 75 + di * (CH + 16) * z))
        d.text((20 + k * CW * z + 4, 75 + 8 * (CH + 16) * z + 6), f"f{k} · {TICKS[k]}t", font=H, fill=(255, 225, 170))
    p = HERE / "planche_mimiqui_etoiles.png"
    out.save(p)
    print(p, out.size)


def apercu_face():
    """GIF de la vue de face, ×6, disposal=2 (aperçu du sprite seul)."""
    z = 6
    frames = []
    for k in range(8):
        c = corps_avec_emote(0, k, z)
        bg = Image.new("RGBA", c.size, (*GRIS, 255))
        bg.alpha_composite(c)
        frames.append(bg.convert("RGB"))
    dur = [max(20, round(t * 1000 / 60 / 10) * 10) for t in TICKS]
    p = HERE / "apercu_face_mimiqui_etoiles.gif"
    frames[0].save(p, save_all=True, append_images=frames[1:], duration=dur,
                   loop=0, disposal=2, optimize=False)
    print(p, frames[0].size, dur)


def apercu_anime():
    """Grande planche animée : face ×5, 8 directions, bande d'émote."""
    W, Hh = 1240, 760
    zf, zd, ze = 5, 2, 4
    frames = []
    for k in range(8):
        out = Image.new("RGB", (W, Hh), FOND)
        d = ImageDraw.Draw(out)
        d.text((24, 12), "MIMIQUI — DEUX ÉTOILES DANS LES YEUX", font=F, fill=(255, 224, 170))
        d.text((24, 42), "Corps SpriteCollab (8 directions) + émote 2 étoiles · pixels nets, aucun flou · rien n'est installé", font=G, fill=(220, 214, 200))
        # face ×5
        face = corps_avec_emote(0, k, zf)
        bx, by = 40, 90
        bg = Image.new("RGBA", face.size, (*GRIS, 255))
        bg.alpha_composite(face)
        out.paste(bg.convert("RGB"), (bx, by))
        d.text((bx, by + face.height + 8), "Vue de face (dir 0) ×5", font=G, fill=(255, 225, 170))
        # 8 directions
        d.text((40 + face.width + 60, 90), "8 directions SpriteCollab (0=face … 4=dos … 7)", font=G, fill=(255, 225, 170))
        for di in range(DIRS):
            c = corps_avec_emote(di, k, zd)
            b = Image.new("RGBA", c.size, (*GRIS, 255))
            b.alpha_composite(c)
            x = 40 + face.width + 60 + di * (CW * zd + 6)
            out.paste(b.convert("RGB"), (x, 125))
            d.text((x + 20, 125 + c.height + 6), str(di), font=H, fill=(210, 205, 195))
        # bande émote
        d.text((40 + face.width + 60, 320), "Émote 2 étoiles (16×16, jouée au-dessus de la tête)", font=G, fill=(255, 225, 170))
        for j in range(8):
            e = emote((k + j) % 8).resize((16 * ze, 16 * ze), Image.NEAREST)
            b = Image.new("RGBA", e.size, (*GRIS, 255))
            b.alpha_composite(e)
            x = 40 + face.width + 60 + j * (16 * ze + 8)
            out.paste(b.convert("RGB"), (x, 350))
            d.text((x + 20, 350 + e.height + 4), f"f{(k + j) % 8}", font=H, fill=(210, 205, 195))
        # légende standards
        for i, t in enumerate([
            f"Frame {k+1}/8 · {TICKS[k]} ticks ({round(TICKS[k]*1000/60)} ms) · rayon étoile {RAYONS[k]}",
            "Cellule 32×48 · 8 directions · 4 frames Idle officielles (40/6/6/6 ticks)",
            "Durées AnimData.xml · GIF disposal=2 · loop=0 · palette plate SpriteCollab",
            "Corps = Idle officiel non redessiné ; seules les étoiles sont produites image par image",
        ]):
            d.text((40, 500 + i * 24), t, font=G, fill=(230, 224, 210))
        frames.append(out)
    dur = [max(20, round(t * 1000 / 60 / 10) * 10) for t in TICKS]
    p = HERE / "apercu_mimiqui_etoiles.gif"
    frames[0].save(p, save_all=True, append_images=frames[1:], duration=dur,
                   loop=0, disposal=2, optimize=False)
    print(p, frames[0].size, dur)
    return dur


if __name__ == "__main__":
    planche_statique()
    apercu_face()
    dur = apercu_anime()
    (HERE / "manifeste.json").write_text(json.dumps({
        "sujet": "Mimiqui — deux étoiles dans les yeux (corps + émote)",
        "choix": {"type_anim": "les_deux", "livraison": "apercu"},
        "standard": "PMD SpriteCollab",
        "source_corps": "assets/pokemon/mimikyu_idle_0..7.gif (0778 Idle-Anim)",
        "cellule": [CW, CH], "directions": DIRS, "frames": len(TICKS),
        "ticks_60fps": TICKS, "duree_totale_ticks": sum(TICKS),
        "durees_gif_ms": dur, "disposal": 2, "loop": 0,
        "corps_frames_idle": CORPS, "rayons_etoiles": RAYONS,
        "yeux_par_direction": YEUX,
        "palette_etoiles": {"contour": OUTLINE, "jaune": JAUNE,
                            "clair": JAUNE_CLAIR, "blanc": BLANC, "accent": ORANGE},
        "emote": "2 étoiles 16×16, 8 frames, au-dessus de la tête",
        "installation": "aucune (aperçu seul) : ni catalogue, ni éditeur, ni moteur, ni publication",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
