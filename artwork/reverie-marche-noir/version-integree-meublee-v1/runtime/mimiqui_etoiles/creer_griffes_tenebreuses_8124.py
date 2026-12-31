#!/usr/bin/env python3
"""Générateur : GRIFFE TÉNÉBREUSES de Mimiqui — animation 8 directions.

Méthode de création de capacité Z (Patati-Patattrape / SpriteCollab PMD) :
- planches de frames, cases 128×128, 8 directions (0=face, 4=dos, 1-3=gauche, 5-7=droite)
- pour chaque direction : trio `<Anim>-Anim.png` / `-Shadow.png` / `-Offsets.png`
- `AnimData.xml` avec FrameWidth/FrameHeight et Durations par frame (ticks à 60 fps)
- lecture gauche→droite puis haut→bas

Seules les griffes sont animées (le sprite Mimiqui reste le Pokémon ingame).
Les griffes d'ombre obscure ténébreuse partent de sous Mimiqui, frappent le sol à
toute vitesse, et provoquent un amas de poussière comme l'animation de la capacité
Câlinerie (amas de poussière granuleux + étoiles jaunes 4 branches validées).

Deux versions : A (griffes anguleuses/agressives) et B (griffes plus élancées).
Aucune installation, aucune publication : aperçus + packs SpriteCollab dans le dossier runtime.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EC = HERE.parents[1] / "editeur-complet"

# ---------- Palette (pixel art net, pas de flou) ----------
OUTLINE = (8, 8, 14)          # contour noir 1 px
CLAW_DARK = (38, 33, 46)      # griffe sombre
CLAW_MID = (58, 50, 66)       # griffe milieu
CLAW_TIP = (18, 16, 24)       # extrémité griffe (presque noir)
SLEEVE = (28, 24, 34)         # manche/base sous Mimiqui
SMOKE = (120, 110, 100)       # poussière sombre (base de l'amas)
SMOKE_MID = (160, 150, 138)    # poussière milieu
SMOKE_LIGHT = (206, 196, 180) # poussière lumière (éclaircie, éclaboussures)
DUST_DOT = (228, 216, 196)    # grains de poussière flottants
STAR_Y = (255, 224, 60)       # étoile jaune (validée)
STAR_L = (255, 246, 150)      # étoile éclat
STAR_O = (68, 56, 48)         # étoile contour
GRIS_BG = (30, 28, 34)

DIRS = 8
CW = CH = 128                  # cellule de la planche (méthode Patati)


def etoile_mask(r: int):
    """Étoile jaune 4 branches (avalée) : silhouette + contour."""
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    ax, ay = np.abs(xx) / max(r, 1), np.abs(yy) / max(r, 1)
    m = ax ** 0.62 + ay ** 0.62 <= 1.0
    from scipy import ndimage as ndi
    bord = m & ~ndi.binary_erosion(m, np.ones((3, 3)))
    return m, bord


def dessiner_etoile(d: ImageDraw.ImageDraw, cx, cy, r, glint=True):
    if r <= 0:
        return
    m, bord = etoile_mask(r)
    ys, xs = np.where(m)
    for dy, dx in zip(ys - r, xs - r):
        col = STAR_O if bord[dy + r, dx + r] else STAR_Y
        d.point((cx + int(dx), cy + int(dy)), fill=col)
    if glint and r >= 3:
        d.point((cx - 1, cy - 1), fill=STAR_L)
        d.point((cx, cy - 1), fill=STAR_L)
        d.point((cx - r + 1, cy), fill=STAR_L)
        d.point((cx + r - 1, cy), fill=STAR_L)


def prong(d, x0, y0, x1, y1, w, tip_col, body_col):
    """Un doigt de griffe : parallélogramme sombre + extrémité noire."""
    d.polygon([(x0, y0), (x0 + w, y0), (x1 + w, y1), (x1, y1)], fill=body_col)
    # extrémité
    d.polygon([(x1, y1), (x1 + w, y1), (x1 + w - 2, y1 + 4), (x1 - 2, y1 + 4)], fill=tip_col)
    # contour noir
    d.line([(x0, y0), (x0 + w, y0), (x1 + w, y1), (x1, y1), (x0, y0)], fill=OUTLINE, width=1)


def draw_claw(d, cx, cy, ang_deg, phase, variant):
    """Dessine une griffe ténébreuse pointant vers le sol (phase = avancée du coup).
    ang_deg : direction du coup vers le sol (0=bas, 45=bas-droite, etc)."""
    import math
    a = math.radians(ang_deg)
    # avancée du coup : 0 = emerge, 1 = sol
    prog = phase  # 0..1
    L = 46 if variant == 'A' else 52      # longueur griffe
    base = 26
    # direction du sol (vers le bas dans le repère local, inclinaison par ang)
    dx = math.sin(a)
    dy = math.cos(a)
    # point de base (sous Mimiqui)
    bx, by = cx, cy
    # extrémité griffe
    tx = bx + dx * (base + prog * L)
    ty = by + dy * (base + prog * L)
    # 3 doigts : central + 2 latéraux
    if variant == 'A':
        # griffe anguleuse : doigts plus ouverts
        offsets = [(-7, 0.92, 12), (0, 1.0, 16), (7, 0.92, 12)]
    else:
        # griffe élancée : doigts plus serrés, plus longs
        offsets = [(-6, 0.95, 14), (0, 1.0, 18), (6, 0.95, 14)]
    for ox, fact, long in offsets:
        # patte latérale
        px = bx + ox * 0.4
        py = by
        ex = px + dx * (base + prog * L * fact) + ox
        ey = py + dy * (base + prog * L * fact)
        prong(d, px, py, ex, ey, 6, CLAW_TIP, CLAW_DARK)
    # manche/base sombre
    d.rectangle([cx - 12, cy - 8, cx + 12, cy + 6], fill=SLEEVE)
    d.rectangle([cx - 12, cy - 8, cx + 12, cy + 6], outline=OUTLINE)


def draw_dust(d, cx, cy, r, stars=True, grow=0.0):
    """Amas de poussière câlinerie : amas granuleux + grains flottants + étoiles jaunes.
    Reprend le look de l'animation de la capacité Câlinerie : un amas de poussière
    qui monte en grains, texturé, avec des éclats de poussière et des étoiles."""
    from scipy import ndimage as ndi
    rng = np.random.default_rng(11)
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    # amas de poussière : forme de nuage étalé (plus large que haut), bords granuleux
    m = ((xx / (r * 1.25)) ** 2 + (yy / (r * 0.82)) ** 2) <= 1.0
    # texture granuleuse : trous et bosses pour l'amas de poussière
    noise = rng.integers(-1, 3, m.shape)
    m = m & (noise >= 0)
    m = ndi.binary_opening(m, np.ones((3, 3)))
    # grains flottants : petites taches détachés autour
    ys, xs = np.where(m)
    for dy, dx in zip(ys - r, xs - r):
        dist = np.sqrt((dx / r) ** 2 + (dy / r) ** 2)
        if dist <= 1.0:
            # dégradé : bords plus sombres, centre plus clair (poussière éclairée)
            col = SMOKE if dist > 0.62 else (SMOKE_MID if dist > 0.3 else SMOKE_LIGHT)
            # quelques grains plus clairs dispersés
            if rng.random() < 0.06:
                col = DUST_DOT
            d.point((cx + int(dx), cy + int(dy)), fill=col)
    # contour noir net 1 px
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if m[dy + r, dx + r]:
                for dd in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ny, nx = dy + dd[0] + r, dx + dd[1] + r
                    if 0 <= ny < m.shape[0] and 0 <= nx < m.shape[1] and not m[ny, nx]:
                        d.point((cx + dx + dd[1], cy + dy + dd[0]), fill=OUTLINE)
    # grains de poussière flottants (éclats) autour de l'amas
    n_grains = max(6, int(r * 0.6))
    for _ in range(n_grains):
        gx = cx + int(rng.integers(-r * 1.1, r * 1.1))
        gy = cy + int(rng.integers(-r * 0.8, r * 0.2))
        d.point((gx, gy), fill=DUST_DOT)
        if rng.random() < 0.4:
            d.point((gx + 1, gy), fill=SMOKE_LIGHT)
    if stars:
        # étoiles jaunes sur l'amas (comme Câlinerie)
        for (sx, sy, sr) in [(-r * 0.5, -r * 0.25, 3), (r * 0.42, -r * 0.32, 4),
                              (-r * 0.1, -r * 0.5, 3), (r * 0.55, r * 0.05, 3),
                              (0, -r * 0.55, 4), (-r * 0.35, r * 0.15, 3)]:
            dessiner_etoile(d, cx + int(sx * (1 + grow)), cy + int(sy * (1 + grow)), sr)


# ---------- Générateur d'une direction ----------
def generer_direction(direction: int, variant: str, frames_phases):
    """Renvoie liste de frames (RGBA 128×128) pour une direction."""
    frames = []
    # direction du coup vers le sol :
    # 0=face (bas), 1=bas-gauche, 2=gauche, 3=haut-gauche, 4=dos (haut/bas derriere),
    # 5=haut-droite, 6=droite, 7=bas-droite.
    # Les griffes frappent VERS LE SOL : l'angle dépend de la direction.
    ang_map = {0: 0, 1: -40, 2: -90, 3: -140, 4: 0, 5: 140, 6: 90, 7: 40}
    # position de l'amas / impact (base) selon direction
    pos_map = {
        0: (64, 108), 1: (34, 104), 2: (14, 84), 3: (24, 50),
        4: (64, 108), 5: (94, 50), 6: (114, 84), 7: (94, 104),
    }
    impact = pos_map[direction]
    ang = ang_map[direction]
    # griffes : base sous Mimiqui (centre bas de la cellule ~ (64,104)), frappent vers le sol
    # l'amas se forme au point d'impact (impact)
    base_cx, base_cy = 64, 104
    # côté gauche / droite de l'impact selon direction
    if direction in (0, 4):
        claws = [(52, 100, ang), (76, 100, ang)]
    elif direction in (1, 3, 5, 7):
        claws = [(46, 98, ang), (82, 100, ang)]
    else:  # 2, 6 profils
        claws = [(48, 100, ang), (80, 100, ang)]
    for phase, smoke_r, star_grow in frames_phases:
        cell = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        d = ImageDraw.Draw(cell)
        # ombre de base sous Mimiqui (marque l'origine des griffes)
        d.ellipse([base_cx - 14, base_cy - 4, base_cx + 14, base_cy + 6], fill=(0, 0, 0, 110))
        for (cx, cy, ang2) in claws:
            draw_claw(d, cx, cy, ang2, phase, variant)
        # amas de poussière + étoiles : apparaît quand le coup touche (phase avancée)
        if phase >= 0.55:
            draw_dust(d, impact[0], impact[1], smoke_r, grow=star_grow)
        frames.append(cell)
    return frames


def écrire_pack(version: str, variant: str, frames_by_dir, durations):
    """Écrire le pack SpriteCollab : AnimData.xml + trio Anim/Shadow/Offsets + planche."""
    out = HERE / f"griffe_{version}"
    out.mkdir(parents=True, exist_ok=True)
    n_frames = len(frames_by_dir[0])

    # planche 8 directions x frames (méthode Patati : 8 colonnes, lecture L→R puis H→B)
    sheet = Image.new("RGBA", (CW * 8, CH * n_frames), GRIS_BG + (255,))
    for di in range(DIRS):
        for k, fr in enumerate(frames_by_dir[di]):
            bg = Image.new("RGBA", fr.size, GRIS_BG + (255,))
            bg.alpha_composite(fr)
            sheet.alpha_composite(bg, (di * CW, k * CH))
    sheet.convert("RGB").save(out / f"planche_{variant}_8dirs.png")

    # AnimData.xml + trio par direction
    xml = ['<?xml version="1.0" encoding="utf-8"?>', '<AnimData>', '\t<ShadowSize>1</ShadowSize>', '\t<Anims>']
    for di in range(DIRS):
        name = f"{variant}_dir{di}"
        # Anim
        anim = Image.new("RGBA", (CW, CH * n_frames), (0, 0, 0, 0))
        shadow = Image.new("RGBA", (CW, CH * n_frames), (0, 0, 0, 0))
        offsets = Image.new("RGBA", (CW, CH * n_frames), (0, 0, 0, 0))
        for k, fr in enumerate(frames_by_dir[di]):
            anim.alpha_composite(fr, (0, k * CH))
            # ombre : ellipse sous la griffe/impact
            sh = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
            sd = ImageDraw.Draw(sh)
            impact = {0: (64, 108), 1: (34, 104), 2: (14, 84), 3: (24, 50),
                      4: (64, 108), 5: (94, 50), 6: (114, 84), 7: (94, 104)}[di]
            sd.ellipse([impact[0] - 16, impact[1] - 5, impact[0] + 16, impact[1] + 7], fill=(0, 0, 0, 120))
            shadow.alpha_composite(sh, (0, k * CH))
            # offsets : point vert (repère) au centre
            od = ImageDraw.Draw(offsets)
            od.point((CW // 2, CH // 2), fill=(0, 255, 0, 255))
        anim.save(out / f"{name}-Anim.png")
        shadow.save(out / f"{name}-Shadow.png")
        offsets.save(out / f"{name}-Offsets.png")
        durs = "\n".join(f"\t\t\t\t<Duration>{t}</Duration>" for t in durations)
        xml.append(f'\t\t<Anim><Name>{name}</Name><Index>{di}</Index>'
                   f'<FrameWidth>{CW}</FrameWidth><FrameHeight>{CH}</FrameHeight>'
                   f'<Durations>{durs}</Durations></Anim>')
    xml += ['\t</Anims>', '</AnimData>']
    (out / "AnimData.xml").write_text("\n".join(xml), encoding="utf-8")

    # manifeste
    (out / "manifeste.json").write_text(json.dumps({
        "version": version, "variante": variant,
        "sujet": "Griffes d'ombre obscure ténébreuse de Mimiqui — frappe vers le sol + amas de poussière câlinerie",
        "methode": "création de capacité Z (Patati-Patattrape/SpriteCollab PMD)",
        "cellule": [CW, CH], "directions": DIRS, "frames": n_frames,
        "durations_ticks_60fps": durations,
        "pack": "AnimData.xml + trio <Anim>-Anim/Shadow/Offsets.png + planche 8 directions",
        "etoiles": "jaune 4 branches (validées)",
        "installation": "aucune : aperçus + packs runtime, ni catalogue ni moteur ni publication",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def apercu_anime(variant: str, frames_by_dir, durations, out_path: Path):
    """GIF animé : 8 directions en écran de veille, griffes + fumée + étoiles."""
    z = 4
    frames = []
    n = len(frames_by_dir[0])
    for k in range(n):
        row = Image.new("RGB", (8 * CW * z + 40, CH * z + 60), (24, 22, 28))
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


def apercu_combine(variant: str, frames_by_dir, durations, out_path: Path):
    """GIF : Mimiqui (sprite ingame, dir 4 dos) + griffes + fumée, pour valider le rendu."""
    z = 5
    mimi = EC / "assets/pokemon"
    frames = []
    n = len(frames_by_dir[0])
    for k in range(n):
        cell = Image.new("RGB", (320, 260), (24, 22, 28))
        dd = ImageDraw.Draw(cell)
        # Mimiqui dos (dir 4) superposé au milieu
        im = Image.open(mimi / "mimikyu_idle_4.gif")
        im.seek(k % im.n_frames)
        spr = im.convert("RGBA").resize((32 * z, 48 * z), Image.NEAREST)
        bg = Image.new("RGBA", spr.size, (0, 0, 0, 0))
        bg.alpha_composite(spr)
        cell.paste(bg.convert("RGB"), (144 - 16 * z, 90))
        # griffes + fumée (dir 4) à droite de Mimiqui
        fr = frames_by_dir[4][k]
        fbg = Image.new("RGBA", fr.size, (0, 0, 0, 0))
        fbg.alpha_composite(fr)
        cell.paste(fbg.convert("RGB").resize((CW * z, CH * z), Image.NEAREST),
                   (160, 30))
        dd.text((10, 10), f"Mimiqui dos + griffes ténébreuses {variant} · f{k+1}", fill=(255, 224, 150))
        frames.append(cell)
    dur = [max(20, round(t * 1000 / 60 / 10) * 10) for t in durations]
    frames[0].save(out_path, save_all=True, append_images=frames[1:], duration=dur,
                   loop=0, disposal=2, optimize=False)
    return out_path


if __name__ == "__main__":
    # Phases : (avancement coup 0..1, rayon fumée, éclat étoiles)
    # frappe à toute vitesse : emergence rapide, impact, fumée qui gonfle puis se pose
    PHASES = [
        (0.00, 0,   0.0),   # f0 : griffes émergent
        (0.35, 0,   0.0),   # f1 : descente rapide
        (0.70, 6,  0.0),   # f2 : coup près du sol
        (1.00, 14, 0.2),   # f3 : impact, fumée qui naît
        (1.00, 22, 0.5),   # f4 : fumée qui gonfle + étoiles
        (1.00, 24, 0.7),   # f5 : amas plein, étoiles éclat
        (0.85, 20, 0.5),   # f6 : fumée qui se pose
        (0.55, 12, 0.2),   # f7 : fumée qui dissipe
    ]
    DURATIONS = [3, 3, 2, 4, 6, 8, 6, 5]   # ticks @60fps

    for variant, tag in [("A", "A"), ("B", "B")]:
        by_dir = {}
        for di in range(DIRS):
            by_dir[di] = generer_direction(di, variant, PHASES)
        pack = écrire_pack(tag, variant, by_dir, DURATIONS)
        apercu_anime(variant, by_dir, DURATIONS, HERE / f"apercu_griffes_{variant}_8dirs.gif")
        apercu_combine(variant, by_dir, DURATIONS, HERE / f"apercu_griffes_{variant}_mimiqui.gif")
        print(f"[{variant}] pack → {pack}")
        print(f"[{variant}] aperçus animés produits")
    print("Terminé : 2 versions, 8 directions, méthode capacité Z.")
