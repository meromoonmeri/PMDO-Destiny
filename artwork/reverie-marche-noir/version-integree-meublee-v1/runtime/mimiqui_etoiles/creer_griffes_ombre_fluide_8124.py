#!/usr/bin/env python3
"""36-b V2 — GRIFFE OMBRÉE + AMA DE FUMÉE (étoiles roses & jaunes).
Méthode PMDO native .dir, style Shadow_Claw / Shadow_Claw_Hit (Marshadow).

Références étudiées (base/Content/Particle) :
  - Shadow_Claw.dir      : 1 ligne x 14 frames, cellule 64x64, palette violette/ombre
                           (32,0,96),(64,32,160). Mouvement : descente + étirement,
                           opacité qui monte puis redescend (essor -> declin).
  - Shadow_Claw_Hit.dir  : impact qui s'élargit brutalement (dispersion).

Rythme copié : effets PMD = 1 ligne (pas 8 directions), alpha binaire 0/255,
mouvement interpolé (vrai mouvement fluide, pas une suite d'images statiques).

Design :
  - deux griffes d'ombre obscure ténébreuse (palette violette PMD) partant de
    Mimiqui, qui convergent vers le sol a toute vitesse (accélération).
  - impact : amas de fumée granulaire qui s'élargit (dispersion).
  - étoiles roses ET jaunes qui scintillent (variation d'alpha = fluidité).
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

# Palette PMD Shadow_Claw (violette / ombre) + fumée + étoiles roses & jaunes
OUT = (10, 8, 20)             # contour noir net
CLAW_D = (26, 14, 48)         # ombre obscure ténébreuse (violet foncé)
CLAW_M = (46, 26, 84)         # ombre moyenne
CLAW_T = (14, 8, 28)          # extrémité (plus sombre)
SLEEVE = (18, 12, 34)         # base sous Mimiqui
# fumée : gris-violet (style PMD, pas trop sombre pour rester visible)
POU_D = (64, 54, 74)
POU_M = (104, 92, 114)
POU_L = (150, 138, 158)
POU_DOT = (182, 170, 190)
# étoiles roses et jaunes (4 branches, validees)
STAR_PINK = (255, 120, 180)
STAR_PINK_L = (255, 190, 225)
STAR_YELLOW = (255, 224, 60)
STAR_YELLOW_L = (255, 246, 150)
STAR_O = (30, 18, 40)
BG = (24, 22, 30)

N = 64                       # cellule 64x64 (comme Shadow_Claw)
NF = 18                      # 18 frames pour un mouvement fluide

# point de convergence au sol (bas du centre)
CONV = (32, 52)
# origines des deux griffes (sous Mimiqui, de chaque cote)
ORIG_L = (16, 10)
ORIG_R = (48, 10)


def ease_in(t):
    """Accélération (strike a toute vitesse)."""
    return t * t


def ease_out(t):
    """Décélération (dispersion)."""
    return 1 - (1 - t) ** 2


def star_mask(r: int):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    ax, ay = np.abs(xx) / max(r, 1), np.abs(yy) / max(r, 1)
    m = ax + ay <= 1.0
    bord = m & ~np.roll(m, 1, 0) & ~np.roll(m, -1, 0) & ~np.roll(m, 1, 1) & ~np.roll(m, -1, 1)
    m[0, :] = m[-1, :] = False
    m[:, 0] = m[:, -1] = False
    bord[0, :] = bord[-1, :] = False
    bord[:, 0] = bord[:, -1] = False
    return m, bord


def draw_star(d, cx, cy, r, base, light, alpha=255):
    if r <= 0 or alpha <= 0:
        return
    m, bord = star_mask(r)
    ys, xs = np.where(m)
    for dy, dx in zip(ys - r, xs - r):
        a = alpha if not bord[dy + r, dx + r] else min(alpha, 200)
        col = base if not bord[dy + r, dx + r] else STAR_O
        d.point((cx + int(dx), cy + int(dy)), fill=col)
    if r >= 3 and alpha > 60:
        d.point((cx - 1, cy - 1), fill=light)
        d.point((cx, cy - 1), fill=light)
        d.point((cx - r + 1, cy), fill=light)
        d.point((cx + r - 1, cy), fill=light)


def draw_claw(d, ox, oy, tx, ty, alpha=255):
    """Une griffe d'ombre : manche + 3 doigts qui convergent vers (tx,ty)."""
    if alpha <= 0:
        return
    # direction
    dx, dy = tx - ox, ty - oy
    L = math.hypot(dx, dy)
    if L == 0:
        return
    ux, uy = dx / L, dy / L          # unitaire
    # manche (base)
    px, py = -uy, ux                   # perpendiculaire
    bw = 5
    d.polygon([(ox + px * bw, oy + py * bw), (ox - px * bw, oy - py * bw),
               (ox - px * bw + ux * 6, oy - py * bw + uy * 6),
               (ox + px * bw + ux * 6, oy + py * bw + uy * 6)], fill=SLEEVE)
    # 3 doigts (griffes) : central + 2 decales perpendiculairement
    offs = [(-5, 0.85), (0, 1.0), (5, 0.85)]
    for off, fact in offs:
        sx = ox + px * off + ux * 4
        sy = oy + py * off + uy * 4
        ex = sx + ux * L * fact + px * off * 0.3
        ey = sy + uy * L * fact + py * off * 0.3
        # patte largeur 3, pointue
        d.polygon([(sx - 1, sy), (sx + 1, sy), (ex + 1, ey), (ex, ey + 2),
                   (ex - 1, ey), (sx - 1, sy)], fill=CLAW_D)
        d.line([(sx - 1, sy), (sx + 1, sy), (ex + 1, ey), (ex, ey + 2),
                (ex - 1, ey), (sx - 1, sy)], fill=OUT, width=1)
        d.point((int(sx + ux * L * fact * 0.6), int(sy + uy * L * fact * 0.6)), fill=CLAW_M)
    d.point((tx, ty), fill=CLAW_T)


def draw_smoke(d, cx, cy, r, alpha, stars, rng):
    """Amas de fumée granulaire + grains + étoiles roses & jaunes."""
    if alpha <= 0 or r <= 0:
        return
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    m = ((xx / (r * 1.25)) ** 2 + (yy / (r * 0.85)) ** 2) <= 1.0
    noise = rng.integers(-1, 3, m.shape)
    m = m & (noise >= 0)
    # ouverture légère
    out = m.copy()
    for yy2 in range(1, m.shape[0] - 1):
        for xx2 in range(1, m.shape[1] - 1):
            if m[yy2, xx2] and not (m[yy2-1, xx2] and m[yy2+1, xx2] and m[yy2, xx2-1] and m[yy2, xx2+1]):
                out[yy2, xx2] = False
    m = out
    ys, xs = np.where(m)
    for dy, dx in zip(ys - r, xs - r):
        dist = math.sqrt((dx / r) ** 2 + (dy / r) ** 2)
        col = POU_D if dist > 0.6 else (POU_M if dist > 0.3 else POU_L)
        a = alpha if not (dist > 0.85) else max(alpha - 40, 0)
        if a > 0:
            d.point((cx + int(dx), cy + int(dy)), fill=col)
    # contour
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if m[dy + r, dx + r]:
                for dd in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ny, nx = dy + dd[0] + r, dx + dd[1] + r
                    if 0 <= ny < m.shape[0] and 0 <= nx < m.shape[1] and not m[ny, nx]:
                        d.point((cx + dx + dd[1], cy + dy + dd[0]), fill=OUT)
    # grains
    for _ in range(max(4, int(r * 0.4))):
        gx = cx + int(rng.integers(-r, r))
        gy = cy + int(rng.integers(-r * 0.6, r * 0.1))
        d.point((gx, gy), fill=POU_DOT)
    # étoiles roses et jaunes (scintillement = fluidité)
    if stars:
        layout = [(-r*0.5, -r*0.2, 3, 'pink'), (r*0.45, -r*0.3, 3, 'yellow'),
                  (-r*0.05, -r*0.5, 4, 'pink'), (r*0.55, r*0.0, 3, 'yellow'),
                  (0, -r*0.55, 4, 'yellow'), (-r*0.35, r*0.12, 3, 'pink'),
                  (r*0.2, r*0.2, 2, 'yellow')]
        for (sx, sy, sr, kind) in layout:
            tw = 0.5 + 0.5 * math.sin(sx * 0.3 + sy * 0.4)  # scintillement
            ta = int(alpha * (0.55 + 0.45 * tw))
            if ta > 8:
                gx = cx + int(sx)
                gy = cy + int(sy)
                if 0 <= gx < N and 0 <= gy < N:
                    if kind == 'pink':
                        draw_star(d, gx, gy, sr, STAR_PINK, STAR_PINK_L, ta)
                    else:
                        draw_star(d, gx, gy, sr, STAR_YELLOW, STAR_YELLOW_L, ta)


def frame_cell(i: int):
    """Frame i (0..NF-1) : griffes qui convergent + fumée + étoiles.
    Mouvement interpolé : accélération de la descente, impact, dispersion."""
    cell = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(cell)
    rng = np.random.default_rng(100 + i)

    t = i / (NF - 1)
    # phase : 0..0.35 descente (accélération), 0.35..0.45 impact, 0.45..1 dispersion
    if t < 0.38:
        # descente des griffes : longueur croissante (accélération), convergent
        lt = t / 0.38
        fact = ease_in(lt)                      # accélération
        # point d'extrémité : vers le point de convergence
        ext_l = (ORIG_L[0] + (CONV[0] - ORIG_L[0]) * fact,
                 ORIG_L[1] + (CONV[1] - ORIG_L[1]) * fact)
        ext_r = (ORIG_R[0] + (CONV[0] - ORIG_R[0]) * fact,
                 ORIG_R[1] + (CONV[1] - ORIG_R[1]) * fact)
        calpha = int(120 + 135 * fact)
        draw_claw(d, ORIG_L[0], ORIG_L[1], ext_l[0], ext_l[1], calpha)
        draw_claw(d, ORIG_R[0], ORIG_R[1], ext_r[0], ext_r[1], calpha)
        # fumée naissante au sol
        if t > 0.30:
            fr = (t - 0.30) / 0.08
            draw_smoke(d, CONV[0], CONV[1], int(8 + 6 * fr), int(60 + 120 * fr),
                       stars=False, rng=rng)
    else:
        # impact + dispersion : fumée qui s'élargit, opacité qui baisse
        dt = (t - 0.38) / (1 - 0.38)
        # griffes : restent un court instant puis disparaissent
        if dt < 0.12:
            fade = 1 - dt / 0.12
            draw_claw(d, ORIG_L[0], ORIG_L[1], CONV[0], CONV[1], int(255 * fade))
            draw_claw(d, ORIG_R[0], ORIG_R[1], CONV[0], CONV[1], int(255 * fade))
        # fumée : s'élargit (dispersion) avec opacité qui décroît
        grow = ease_out(dt)
        r = int(8 + 22 * grow)
        a = int(180 * (1 - 0.55 * dt))
        draw_smoke(d, CONV[0], CONV[1], r, max(a, 0), stars=True, rng=rng)
    return cell


def ecrire_dir(nom: str, frames, out: Path):
    """.dir PMDO natif : <int64 len> + PNG + <int32 x,y,canaux,frames>. 1 ligne."""
    T = len(frames)
    sheet = Image.new("RGBA", (N * T, N), (0, 0, 0, 0))
    for k, f in enumerate(frames):
        sheet.alpha_composite(f, (k * N, 0))
    b = io.BytesIO()
    sheet.save(b, format="PNG")
    png = b.getvalue()
    out.write_bytes(struct.pack("<q", len(png)) + png + struct.pack("<iiii", N, N, 4, T))
    return out, T


def apercu_gif(frames, out: Path, durs):
    z = 4
    imgs = []
    for f in frames:
        bg = Image.new("RGB", (N * z, N * z + 30), BG)
        bg.paste(f.convert("RGB").resize((N * z, N * z), Image.NEAREST), (0, 20))
        dd = ImageDraw.Draw(bg)
        dd.text((4, 0), f"frame {len(imgs)}", fill=(255, 224, 150))
        imgs.append(bg)
    dur = [max(10, round(t * 1000 / 60 / 10) * 10) for t in durs]
    imgs[0].save(out, save_all=True, append_images=imgs[1:], duration=dur,
                 loop=0, disposal=2, optimize=False)
    return out


def apercu_planche(frames, out: Path):
    cols = 7
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (N * cols, N * rows + 20), BG)
    dd = ImageDraw.Draw(sheet)
    for k, f in enumerate(frames):
        bg = Image.new("RGBA", (N, N), BG + (255,))
        bg.alpha_composite(f)
        x = (k % cols) * N
        y = 20 + (k // cols) * N
        sheet.paste(bg.convert("RGB"), (x, y))
        dd.text((x + 4, y + N + 2), f"f{k}", fill=(255, 224, 150))
    sheet.save(out)
    return out


def ecrire_fiche(nom_dir: str, out: Path):
    """Fiche Skill test-only : modèle Dark-Body-Press v3, AnimIndex = notre .dir."""
    d = json.loads(Path("/tmp/z_darkbody_v3.json").read_text(encoding="utf-8"))
    o = d["Object"]
    hf = o["Data"]["HitFX"]
    hf["Emitter"] = {
        "$type": "RogueEssence.Content.SingleEmitter, RogueEssence",
        "LocHeight": 0, "finished": False, "Offset": 0,
        "Anim": {
            "$type": "RogueEssence.Content.StaticAnim, RogueEssence",
            "Anim": {
                "AnimIndex": nom_dir, "FrameTime": 1,
                "StartFrame": -1, "EndFrame": -1, "AnimDir": -1,
                "Alpha": 255, "AnimFlip": 0
            },
            "TotalTime": 0, "Cycles": 1, "FrameOffset": 0
        },
        "Layer": 2, "UseDest": False
    }
    hf["Delay"] = 36
    hf["AbsoluteDelay"] = True
    hf["Sound"] = "DUN_Shadow_Claw"
    hf["ScreenMovement"] = {"MinShake": 0, "MaxShake": 3, "MaxShakeTime": 16}
    o["Name"] = {"DefaultText": "Let's Snuggle Forever",
                 "LocalTexts": {"fr": "Griffes Ténébreuses", "ja": "ぽかぼかフレンドタイム"}}
    out.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


if __name__ == "__main__":
    pack = HERE / "griffes_ombre_fluide"
    pack.mkdir(parents=True, exist_ok=True)
    nom_dir = "Griffes_Ombre_Fumee"

    # 18 frames, durées ticks @60fps (accélération + dispersion)
    DURS = [2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 4, 4, 4, 3, 2, 2]
    frames = [frame_cell(i) for i in range(NF)]

    dir_out, T = ecrire_dir(nom_dir, frames, pack / f"{nom_dir}.dir")
    print(f"[.dir] {dir_out} : cellule {N}x{N}, {T} frames, 1 ligne, alpha binaire")

    apercu_planche(frames, pack / "planche_griffes_ombre.png")
    gif = apercu_gif(frames, pack / "apercu_griffes_ombre.gif", DURS)
    print(f"[apercu] planche + {gif}")

    fiche = ecrire_fiche(nom_dir, pack / "lets_snuggle_forever-griffes-ombre-test-only.json")
    print(f"[fiche] {fiche} (AnimIndex={nom_dir})")

    (pack / "manifeste.json").write_text(json.dumps({
        "nom_dot_dir": nom_dir,
        "methode": "PMDO native .dir, style Shadow_Claw / Shadow_Claw_Hit (Marshadow)",
        "refs": "base/Content/Particle/Shadow_Claw.dir (violet/ombre, descente) + Shadow_Claw_Hit.dir (dispersion)",
        "format_dir": "<int64 len(PNG)> + <PNG RGBA> + <int32 x,y,canaux,frames> ; 1 ligne",
        "cellule": [N, N], "frames": T, "durations_ticks_60fps": DURS,
        "mouvement": "descente accélérée des griffes (convergence vers le sol) + impact + fumée dispersion + étoiles qui scintillent (interpolation = fluide)",
        "palette": "griffes violette/ombre PMD ; fumée gris-violet ; étoiles roses ET jaunes",
        "branchement": "HitFX.Emitter.Anim.Anim.AnimIndex = 'Griffes_Ombre_Fumee'",
        "livraison": "apercu seul ; aucun push, aucune installation",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Terminé : griffes ombré fluide + ama de fumée (étoiles roses/jaunes), méthode PMDO .dir.")
