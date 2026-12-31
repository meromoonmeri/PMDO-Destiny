#!/usr/bin/env python3
"""Nouvelle animation 36-b — GRIFFE TÉNÉBREUSE, méthode PMDO native (.dir).

Méthode exacte des agents précédents (Patati-Patattrape, Dark-Body-Press) :
  - .dir = <int64 len(PNG)> + <PNG RGBA> + <int32 x, int32 y, int32 canaux, int32 nbFrames>
  - planche : cases 128x128, 8 colonnes (frames), 8 lignes (directions)
  - lecture : gauche→droite puis haut→bas, 60 i/s
  - alpha binaire 0/255, pixels nets (pas de flou)
  - branchement : fiche Skill HitFX.Emitter.Anim.Anim.AnimIndex = nom du .dir
  - validation : banc lua test 8 directions, apercu seul, aucun push

Design repensé (pas moche) :
  - deux mains griffues d'ombre obscure ténébreuse, contour noir 1 px net,
    trois doigts chacune, sortant de sous Mimiqui de chaque cote, frappant
    le sol vers le bas a toute vitesse.
  - amas de poussiere granulaire (style Câlinerie) au point d'impact + grains.
  - étoiles jaunes 4 branches (validees).
  - phases : émergence -> descente rapide -> impact -> amas qui monte -> declin.
"""
from __future__ import annotations

import json
import math
import struct
import io
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EC = HERE.parents[1] / "editeur-complet"

# Palette nette (pixel art, pas de flou / pas de dégradé)
OUT = (8, 8, 14)          # contour noir 1 px
CLAW_D = (34, 28, 42)     # ombre obscure ténébreuse (foncé)
CLAW_M = (52, 44, 60)     # ombre moyenne
CLAW_T = (20, 16, 26)     # extrémité griffe (plus sombre)
SLEEVE = (24, 20, 30)     # manche/base sous Mimiqui
POU_D = (118, 108, 98)    # poussière foncée
POU_M = (158, 148, 136)   # poussière moyenne
POU_L = (202, 192, 176)   # poussière claire
POU_DOT = (228, 216, 196) # grains clairs
STAR_Y = (255, 224, 60)   # étoile jaune
STAR_L = (255, 246, 150)  # éclat
STAR_O = (58, 48, 40)     # contour étoile
BG = (26, 24, 30)         # fond aperçu

N = 128                   # taille cellule
DIRS = 8                  # directions


def star_mask(r: int):
    """Étoile 4 branches (validée), masque + bord."""
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    ax, ay = np.abs(xx) / max(r, 1), np.abs(yy) / max(r, 1)
    m = ax + ay <= 1.0                       # losange 4 branches
    bord = m & ~np.roll(m, 1, 0) & ~np.roll(m, -1, 0) & ~np.roll(m, 1, 1) & ~np.roll(m, -1, 1)
    m[0, :] = m[-1, :] = False
    m[:, 0] = m[:, -1] = False
    bord[0, :] = bord[-1, :] = False
    bord[:, 0] = bord[:, -1] = False
    return m, bord


def draw_star(d, cx, cy, r):
    if r <= 0:
        return
    m, bord = star_mask(r)
    ys, xs = np.where(m)
    for dy, dx in zip(ys - r, xs - r):
        col = STAR_O if bord[dy + r, dx + r] else STAR_Y
        d.point((cx + int(dx), cy + int(dy)), fill=col)
    if r >= 3:
        d.point((cx - 1, cy - 1), fill=STAR_L)
        d.point((cx, cy - 1), fill=STAR_L)
        d.point((cx - r + 1, cy), fill=STAR_L)
        d.point((cx + r - 1, cy), fill=STAR_L)


def draw_claw(d, cx, cy, ang_deg, length, alpha=255):
    """Une main griffue d'ombre, 3 doigts, frappant selon ang (0=bas)."""
    a = math.radians(ang_deg)
    dx, dy = math.sin(a), math.cos(a)
    # manche/base
    bw = 10
    d.polygon([(cx - bw, cy - 5), (cx + bw, cy - 5), (cx + bw, cy + 5), (cx - bw, cy + 5)],
              fill=SLEEVE)
    d.line([(cx - bw, cy - 5), (cx + bw, cy - 5), (cx + bw, cy + 5), (cx - bw, cy + 5), (cx - bw, cy - 5)],
           fill=OUT, width=1)
    # 3 doigts (griffes) : centre + 2 décalés
    offs = [(-7, 0.9), (0, 1.0), (7, 0.9)]
    for ox, fact in offs:
        px, py = cx + ox, cy + 2
        L = length * fact
        ex = px + dx * L
        ey = py + dy * L
        # griffe : patte largeur 5, extrémité pointue
        d.polygon([(px - 2, py), (px + 2, py), (ex + 2, ey), (ex, ey + 3), (ex - 2, ey), (px - 2, py)],
                  fill=CLAW_D)
        d.line([(px - 2, py), (px + 2, py), (ex + 2, ey), (ex, ey + 3), (ex - 2, ey), (px - 2, py)],
               fill=OUT, width=1)
        # nervure moyenne (ombre ténébreuse)
        d.point((px, py + 3), fill=CLAW_M)
        d.point((int(px + dx * L * 0.6), int(py + dy * L * 0.6)), fill=CLAW_M)
    # pointe sombre
    d.point((int(cx + dx * length), int(cy + 2 + dy * length)), fill=CLAW_T)


def draw_dust(d, cx, cy, r, alpha=255, stars=True, grow=0.0):
    """Amas de poussière granulaire style Câlinerie + grains + étoiles."""
    rng = np.random.default_rng(7)
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    m = ((xx / (r * 1.3)) ** 2 + (yy / (r * 0.85)) ** 2) <= 1.0
    noise = rng.integers(-1, 3, m.shape)
    m = m & (noise >= 0)
    m = ndi_open(m)
    ys, xs = np.where(m)
    for dy, dx in zip(ys - r, xs - r):
        dist = math.sqrt((dx / r) ** 2 + (dy / r) ** 2)
        if dist <= 1.0:
            col = POU_D if dist > 0.62 else (POU_M if dist > 0.3 else POU_L)
            d.point((cx + int(dx), cy + int(dy)), fill=col)
    # contour net
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if m[dy + r, dx + r]:
                for dd in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ny, nx = dy + dd[0] + r, dx + dd[1] + r
                    if 0 <= ny < m.shape[0] and 0 <= nx < m.shape[1] and not m[ny, nx]:
                        d.point((cx + dx + dd[1], cy + dy + dd[0]), fill=OUT)
    # grains clairs
    for _ in range(max(6, int(r * 0.5))):
        gx = cx + int(rng.integers(-r * 1.0, r * 1.0))
        gy = cy + int(rng.integers(-r * 0.7, r * 0.1))
        d.point((gx, gy), fill=POU_DOT)
    if stars:
        for (sx, sy, sr) in [(-r * 0.5, -r * 0.22, 3), (r * 0.42, -r * 0.30, 4),
                              (-r * 0.05, -r * 0.5, 3), (r * 0.55, r * 0.02, 3),
                              (0, -r * 0.55, 4), (-r * 0.35, r * 0.12, 3)]:
            gx = cx + int(sx * (1 + grow))
            gy = cy + int(sy * (1 + grow))
            if 0 <= gx < N and 0 <= gy < N:
                draw_star(d, gx, gy, sr)


def ndi_open(m):
    # ouverture 3x3 sans import scipy (léger)
    out = m.copy()
    for yy in range(1, m.shape[0] - 1):
        for xx in range(1, m.shape[1] - 1):
            if m[yy, xx] and not (m[yy - 1, xx] and m[yy + 1, xx] and m[yy, xx - 1] and m[yy, xx + 1]):
                out[yy, xx] = False
    return out


# ---- phases : (progression griffes 0..1, rayon poussière, étoiles) ----
# 8 frames nettes, rythme : émergence -> descente -> impact -> amas -> déclin
PHASES = [
    (0.10, 0.0, 0.0),   # émergence (griffes à peine visibles)
    (0.45, 0.0, 0.0),   # descente rapide
    (0.85, 0.0, 0.0),   # frappe à toute vitesse
    (1.00, 0.0, 0.0),   # impact (griffes à fond)
    (1.00, 14, 0.15),   # poussière qui commence + étoiles naissantes
    (1.00, 24, 0.55),   # amas qui monte, étoiles nettes
    (0.90, 26, 0.75),   # amas plein, étoiles brillantes
    (0.55, 20, 0.35),   # déclin (griffes remontent, poussière diminue)
]
DURATIONS = [3, 3, 2, 4, 6, 8, 6, 5]   # ticks @60fps

# base griffes : sous Mimiqui, deux mains de chaque côté, frappent vers le bas
CLAW_CENTER = (64, 40)
CLAW_GAUCHE = (48, 44)
CLAW_DROITE = (80, 44)
# point d'impact au sol (bas)
IMPACT = (64, 108)


def frame_cell(phase_idx: int):
    """Cellule RGBA 128x128 pour une phase donnée (direction bas = orientation native)."""
    cell = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(cell)
    prog, dust_r, star_g = PHASES[phase_idx]
    # deux mains griffues (gauche + droite), frappent vers le bas
    length = 58 * prog
    draw_claw(d, CLAW_GAUCHE[0], CLAW_GAUCHE[1], 0, length)
    draw_claw(d, CLAW_DROITE[0], CLAW_DROITE[1], 0, length)
    # poussière + étoiles au sol si phase >= impact
    if dust_r > 0:
        draw_dust(d, IMPACT[0], IMPACT[1], dust_r, grow=star_g)
    # ombre de base sous Mimiqui (subtile, plate)
    d.ellipse([50, 36, 78, 42], fill=(0, 0, 0, 90))
    return cell


def orienter(cell: Image.Image, direction: int) -> Image.Image:
    """Orienter la cellule pour une direction (rotation nette 45°, re-binarisée)."""
    # dir0=bas (0°), dir1=bas-droite(-45), dir2=droite(-90), dir3=haut-droite(-135),
    # dir4=haut(180), dir5=haut-gauche(135), dir6=gauche(90), dir7=bas-gauche(45)
    angles = {0: 0, 1: -45, 2: -90, 3: -135, 4: 180, 5: 135, 6: 90, 7: 45}
    ang = angles[direction]
    if ang == 0:
        return cell
    rot = cell.rotate(ang, resample=Image.NEAREST, expand=False)
    a = np.asarray(rot).astype(int)
    a[:, :, 3] = np.where(a[:, :, 3] > 128, 255, 0).astype(np.uint8)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def ecrire_dir(nom: str, frames_by_dir, out: Path):
    """Écrire le .dir PMDO natif : <int64 len> + PNG + <int32 x,y,canaux,frames>."""
    T = len(frames_by_dir[0])
    sheet = Image.new("RGBA", (N * T, N * DIRS), (0, 0, 0, 0))
    for di in range(DIRS):
        for k in range(T):
            sheet.alpha_composite(frames_by_dir[di][k], (k * N, di * N))
    b = io.BytesIO()
    sheet.save(b, format="PNG")
    png = b.getvalue()
    out.write_bytes(struct.pack("<q", len(png)) + png + struct.pack("<iiii", N, N, 4, T))
    return out, T


def apercu_gif(frames_by_dir, out: Path):
    T = len(frames_by_dir[0])
    z = 3
    frames = []
    for k in range(T):
        row = Image.new("RGB", (DIRS * N * z + 40, N * z + 50), BG)
        dd = ImageDraw.Draw(row)
        for di in range(DIRS):
            fr = frames_by_dir[di][k]
            bg = Image.new("RGBA", fr.size, BG + (255,))
            bg.alpha_composite(fr)
            row.paste(bg.convert("RGB").resize((N * z, N * z), Image.NEAREST),
                      (20 + di * N * z, 30))
            dd.text((20 + di * N * z + 6, 30 + N * z + 6), f"dir{di}", fill=(255, 224, 150))
        frames.append(row)
    dur = [max(15, round(t * 1000 / 60 / 10) * 10) for t in DURATIONS]
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=dur,
                   loop=0, disposal=2, optimize=False)
    return out


def ecrire_fiche(nom_dir: str, out: Path):
    """Fiche Skill test-only : copie du modèle Dark-Body-Press v3, AnimIndex branché.
    Seule la HitFX.Emitter.Anim.Anim.AnimIndex change (vers notre .dir)."""
    src = Path("/tmp/z_darkbody_v3.json")
    d = json.loads(src.read_text(encoding="utf-8"))
    o = d["Object"]
    # brancher le .dir dans HitFX
    hf = o["Data"]["HitFX"]
    hf["Emitter"] = {
        "$type": "RogueEssence.Content.SingleEmitter, RogueEssence",
        "LocHeight": 0,
        "finished": False,
        "Offset": 0,
        "Anim": {
            "$type": "RogueEssence.Content.StaticAnim, RogueEssence",
            "Anim": {
                "AnimIndex": nom_dir,
                "FrameTime": 1,
                "StartFrame": -1,
                "EndFrame": -1,
                "AnimDir": -1,
                "Alpha": 255,
                "AnimFlip": 0
            },
            "TotalTime": 0,
            "Cycles": 1,
            "FrameOffset": 0
        },
        "Layer": 2,
        "UseDest": False
    }
    hf["Delay"] = 40
    hf["AbsoluteDelay"] = True
    hf["Sound"] = "DUN_Wake_Up_Slap"
    hf["ScreenMovement"] = {"MinShake": 0, "MaxShake": 3, "MaxShakeTime": 18}
    # renommer la skill pour le prototype
    o["Name"] = {"DefaultText": "Let's Snuggle Forever",
                 "LocalTexts": {"fr": "Griffes Ténébreuses", "ja": "ぽかぼかフレンドタイム"}}
    out.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


if __name__ == "__main__":
    pack = HERE / "nouvelle_animation_griffes"
    pack.mkdir(parents=True, exist_ok=True)
    nom_dir = "Griffes_Tenebreuses"

    # 1) .dir : 8 directions x 8 frames
    by_dir = {}
    for di in range(DIRS):
        by_dir[di] = [orienter(frame_cell(k), di) for k in range(len(PHASES))]
    dir_out, T = ecrire_dir(nom_dir, by_dir, pack / f"{nom_dir}.dir")
    print(f"[.dir] {dir_out} : {N}x{N}, {T} frames, {DIRS} directions, alpha binaire")

    # 2) aperçu planche + gif
    sheet = Image.new("RGBA", (N * len(PHASES), N * DIRS), BG + (255,))
    for di in range(DIRS):
        for k in range(T):
            bg = Image.new("RGBA", (N, N), BG + (255,))
            bg.alpha_composite(by_dir[di][k])
            sheet.alpha_composite(bg, (k * N, di * N))
    sheet.convert("RGB").save(pack / "planche_griffes_8dirs.png")
    gif = apercu_gif(by_dir, pack / "apercu_griffes_8dirs.gif")
    print(f"[apercu] planche + {gif}")

    # 3) fiche Skill test-only branchée
    fiche = ecrire_fiche(nom_dir, pack / "lets_snuggle_forever-griffes-test-only.json")
    print(f"[fiche] {fiche} (AnimIndex={nom_dir})")

    # 4) manifeste
    (pack / "manifeste.json").write_text(json.dumps({
        "nom_dot_dir": nom_dir,
        "methode": "PMDO native .dir (méthode exacte des agents : Patati-Patattrape, Dark-Body-Press)",
        "format_dir": "<int64 len(PNG)> + <PNG RGBA> + <int32 x,y,canaux,frames>",
        "cellule": [N, N], "directions": DIRS, "frames": T,
        "durations_ticks_60fps": DURATIONS,
        "branchement": "HitFX.Emitter.Anim.Anim.AnimIndex = 'Griffes_Tenebreuses'",
        "design": "griffes d'ombre obscure ténébreuse (contour noir 1px) + amas de poussière granulaire (Câlinerie) + étoiles jaunes 4 branches",
        "livraison": "apercu seul : .dir + planche + gif + fiche test-only ; aucun push, aucune installation",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Terminé : nouvelle animation 36-b, méthode PMDO .dir native, aperçu seul.")
