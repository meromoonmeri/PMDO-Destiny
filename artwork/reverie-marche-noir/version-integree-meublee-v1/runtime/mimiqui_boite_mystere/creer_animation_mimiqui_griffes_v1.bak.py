#!/usr/bin/env python3
"""Animation fanfare Mimiqui (sans boîte) — étoiles aux yeux, retournement,
griffes d'ombre façon Shadow Claw en mouvements furieux.

Demande v2 : « pas de boîte visible dans l'animation, juste il se retourne,
génère les griffes d'ombre avec la texture de la capacité Shadow Claw et
fait des mouvements en furie ; avant que Mimiqui se retourne, t'as deux
étoiles qui scintillent devant ses yeux ».

Chorégraphie (21 frames) :
  0-5  de face : deux étoiles jaunes 4 branches scintillent devant ses
       yeux (logique validée de ../mimiqui_etoiles/creer_apercu_mimiqui_etoiles.py) ;
  6-9  il se retourne (dir 1→2→3→4), les étoiles accompagnent le regard
       visible puis disparaissent : dos au client ;
  10-17 furie de dos : les deux griffes d'ombre sortent de dessous lui et
       enchaînent balayages alternés, double frappe au sol, griffes qui
       se lèvent et retombent de chaque côté, labourage de la fumée —
       Mimiqui trépigne (jitter + cycle idle rapide) ;
  18-20 les griffes rentrent dans son ombre, la fumée retombe, calme de dos.

Texture Shadow Claw : palette et rythme de
``../mimiqui_etoiles/creer_griffes_ombre_fluide_8124.py``, d'après
``base/Content/Particle/Shadow_Claw.dir`` (violet (32,0,96)/(64,32,160),
descente étirée, essor→déclin) et ``Shadow_Claw_Hit.dir`` (dispersion).
Fumée granulaire gris-violet dans le même esprit Câlinerie/Shadow Claw Hit.

Corps : GIF Idle SpriteCollab ``mimikyu_idle_0..7.gif`` (32×48).
Décor : sol aube de la map validée, cadrage zoomé sans stand ni boîte.

Livraison : aperçu seul (GIF + planche + manifeste). Rien n'est installé ;
l'intégration PMDO réutilisera le .dir « Griffes_Tenebreuses » /
« Griffes_Ombre_Fumee » déjà produits dans ../mimiqui_etoiles/.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
EC = HERE.parents[1] / "editeur-complet"
SRC_POKEMON = EC / "assets" / "pokemon"
SOL_AUBE = (HERE.parents[2] / "version-validee-ambiances-vides"
            / "ambiances" / "reverie_marche_noir_aube.png")

CROP = (486, 122, 598, 232)
SCALE = 6
PIEDS = (541, 178)

# palette Shadow Claw (script griffes_ombre_fluide)
OUT = (10, 8, 20)
CLAW_D = (26, 14, 48)
CLAW_PRESS = (46, 26, 84)      # reflet violet (64,32,160) adouci au trait
CLAW_T = (14, 8, 28)
SLEEVE = (18, 12, 34)
GHOST_D = (84, 70, 118)
GHOST_M = (122, 106, 156)
POU_D = (64, 54, 74)
POU_M = (104, 92, 114)
POU_L = (150, 138, 158)
POU_DOT = (182, 170, 190)
STAR_PINK = (255, 120, 180)
STAR_YELLOW = (255, 224, 60)
# étoiles des yeux (script étoiles validé)
EYE_OUTLINE = (68, 56, 48)
EYE_YELLOW = (255, 232, 60)
EYE_LIGHT = (255, 246, 150)
EYE_WHITE = (255, 255, 225)
YEUX = {0: [(13, 15), (19, 15)], 1: [(13, 15), (18, 15)], 2: [(18, 16)], 7: [(13, 15), (19, 15)]}

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
except OSError:
    FONT = ImageFont.load_default()


def idle(direction: int, frame: int) -> Image.Image:
    im = Image.open(SRC_POKEMON / f"mimikyu_idle_{direction}.gif")
    im.seek(frame % im.n_frames)
    return im.convert("RGBA")


def eye_star(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    """Étoile 4 branches concave des yeux (masque validé, sans scipy)."""
    if r <= 0:
        return
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    ax, ay = np.abs(xx) / max(r, 1), np.abs(yy) / max(r, 1)
    m = ax ** .62 + ay ** .62 <= 1.0
    eroded = m.copy()
    eroded[1:-1, 1:-1] = (m[1:-1, 1:-1] & m[:-2, 1:-1] & m[2:, 1:-1]
                          & m[1:-1, :-2] & m[1:-1, 2:])
    bord = m & ~eroded
    for dy, dx in zip(*np.where(m)):
        d.point((cx + int(dx) - r, cy + int(dy) - r),
                fill=EYE_OUTLINE if bord[dy, dx] else EYE_YELLOW)
    if r >= 3:
        d.point((cx - 1, cy - 1), fill=EYE_WHITE)
        d.point((cx, cy - 1), fill=EYE_LIGHT)
        d.point((cx + r - 1, cy), fill=EYE_LIGHT)


def impact_star(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int, pink: bool) -> None:
    base = STAR_PINK if pink else STAR_YELLOW
    d.polygon([(cx, cy - r), (cx + 1, cy - 1), (cx + r, cy), (cx + 1, cy + 1),
               (cx, cy + r), (cx - 1, cy + 1), (cx - r, cy), (cx - 1, cy - 1)],
              fill=base, outline=OUT)
    d.point((cx, cy), fill=(255, 255, 240))


def draw_shadow_claw(d: ImageDraw.ImageDraw, ox: float, oy: float,
                     tx: float, ty: float, ghost: bool = False) -> None:
    """Une griffe d'ombre Shadow Claw épaisse : manche + 3 doigts étirés
    de l'origine (sous Mimiqui) vers la pointe (tx,ty)."""
    dx, dy = tx - ox, ty - oy
    L = math.hypot(dx, dy)
    if L < 4:
        return
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    dark = GHOST_D if ghost else CLAW_D
    mid = GHOST_M if ghost else CLAW_PRESS
    tipc = GHOST_D if ghost else CLAW_T
    outline = GHOST_D if ghost else OUT
    bw = 6
    d.polygon([(ox + px * bw, oy + py * bw), (ox - px * bw, oy - py * bw),
               (ox - px * bw + ux * 7, oy - py * bw + uy * 7),
               (ox + px * bw + ux * 7, oy + py * bw + uy * 7)],
              fill=SLEEVE if not ghost else GHOST_D)
    for off, fact in ((-6, 0.85), (0, 1.0), (6, 0.85)):
        sx, sy = ox + px * off + ux * 5, oy + py * off + uy * 5
        ex = sx + ux * L * fact + px * off * 0.45
        ey = sy + uy * L * fact + py * off * 0.45
        w = 2.4
        pts = [(sx - px * w, sy - py * w), (sx + px * w, sy + py * w),
               (ex + ux * 2, ey + uy * 2), (ex, ey)]
        d.polygon(pts, fill=dark)
        d.line(pts + [pts[0]], fill=outline, width=1)
        # reflet violet le long du doigt (texture Shadow Claw)
        hx, hy = sx + ux * L * fact * 0.3, sy + uy * L * fact * 0.3
        hx2, hy2 = sx + ux * L * fact * 0.68, sy + uy * L * fact * 0.68
        d.line([(hx - px, hy - py), (hx2 - px, hy2 - py)], fill=mid, width=1)
        d.point((int(ex), int(ey)), fill=tipc)


def draw_smoke(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int, seed: int) -> None:
    """Amas granulaire gris-violet (Câlinerie / Shadow Claw Hit)."""
    if r <= 0:
        return
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    m = ((xx / (r * 1.3)) ** 2 + (yy / (r * 0.8)) ** 2) <= 1.0
    m &= rng.integers(0, 4, m.shape) >= 1
    edge = m & ~np.roll(m, 1, 0) & ~np.roll(m, -1, 0) & ~np.roll(m, 1, 1) & ~np.roll(m, -1, 1)
    for dy, dx in zip(*np.where(m)):
        dist = math.hypot(dx / r, dy / r)
        col = OUT if edge[dy, dx] else (POU_D if dist > 0.62 else (POU_M if dist > 0.3 else POU_L))
        d.point((cx + int(dx) - r, cy + int(dy) - r), fill=col)
    for _ in range(max(4, int(r * 0.6))):
        gx = cx + int(rng.integers(-r, r + 1))
        gy = cy + int(rng.integers(-int(r * 0.5), int(r * 0.4) + 1))
        d.point((gx, gy), fill=POU_DOT)


# Champs : label, dir, idle, ms, rayons étoiles yeux, jitter(dx,dy),
# griffes [(côté 'G'/'D', tip_dx, tip_dy, ghost_tip|None)], fumées [(dx, r)], étoiles impact oui/non
CHOREO = [
    ("face, regard neutre", 0, 0, 180, [0, 0], (0, 0), [], [], False),
    ("étoiles aux yeux !", 0, 1, 150, [2, 2], (0, 0), [], [], False),
    ("étoiles : éclat !", 0, 2, 150, [4, 4], (0, 1), [], [], False),
    ("scintillement décalé", 0, 3, 150, [3, 4], (0, 0), [], [], False),
    ("étoiles : re-éclat", 0, 0, 170, [4, 3], (0, 1), [], [], False),
    ("les étoiles faiblissent", 0, 1, 150, [2, 2], (0, 0), [], [], False),
    ("il se retourne", 1, 0, 130, [2, 2], (0, 0), [], [], False),
    ("profil, une étoile", 2, 1, 130, [3], (0, 0), [], [], False),
    ("dos 3/4", 3, 2, 130, [], (0, 0), [], [], False),
    ("dos au client", 4, 3, 170, [], (0, 0), [], [], False),
    ("furie : griffe gauche !", 4, 0, 95, [], (-2, 1),
     [("G", -30, -6, (-18, -16)), ("D", 22, -14, None)], [(-30, 5)], True),
    ("furie : balayage droite !", 4, 2, 95, [], (2, 2),
     [("D", 33, 2, (20, -12)), ("G", -20, -18, (-30, -6))], [(33, 7)], True),
    ("double frappe au sol !", 4, 1, 120, [], (0, 3),
     [("G", -34, 2, None), ("D", 34, 2, None)], [(-33, 10), (33, 10)], True),
    ("griffes croisées au sol", 4, 3, 95, [], (-2, 2),
     [("G", -6, 4, (-32, 1)), ("D", 8, 4, (32, 1))], [(0, 9)], True),
    ("griffe gauche levée, droite frappe", 4, 0, 95, [], (1, 0),
     [("G", -32, -26, None), ("D", 30, 3, (24, -10))], [(30, 8), (-30, 5)], True),
    ("griffe droite levée, gauche frappe", 4, 2, 95, [], (-1, 1),
     [("D", 32, -26, None), ("G", -30, 3, (-24, -10))], [(-30, 8), (30, 5)], True),
    ("DOUBLE FRAPPE FURIEUSE", 4, 3, 140, [], (0, 3),
     [("G", -36, 2, None), ("D", 36, 2, None)], [(-32, 13), (32, 13), (0, 10)], True),
    ("labourage dans la fumée", 4, 1, 120, [], (2, 2),
     [("G", -10, 4, (-34, 1)), ("D", 12, 4, (34, 1))], [(-28, 9), (28, 9), (0, 11)], True),
    ("les griffes rentrent", 4, 2, 170, [], (0, 1),
     [("G", -14, -8, None), ("D", 14, -8, None)], [(0, 9)], False),
    ("la fumée retombe", 4, 3, 200, [], (0, 0), [], [(0, 6)], False),
    ("dos, calme (il a fini)", 4, 0, 230, [], (0, 0), [], [], False),
]
ORIGINS = {"G": (-12, -19), "D": (12, -19)}


def frame(idx: int, spec: tuple) -> Image.Image:
    label, direction, idle_f, _dur, eye_radii, jitter, claws, smokes, stars = spec
    img = Image.open(SOL_AUBE).convert("RGBA").crop(CROP)
    d = ImageDraw.Draw(img)
    fx, fy = PIEDS[0] - CROP[0], PIEDS[1] - CROP[1]
    jx, jy = jitter
    # ombre au sol calée sous les pieds RÉELS du sprite (la cellule 32×48
    # a du padding sous le personnage : sans ça, l'ombre flotte détachée)
    sprite0 = idle(direction, idle_f)
    bb = sprite0.getbbox()
    paste_x, paste_y = fx - 16 + jx, fy - 48 + jy
    if bb:
        scx = paste_x + (bb[0] + bb[2]) // 2
        scy = paste_y + bb[3]
        hw = max(7, (bb[2] - bb[0]) // 2 - 2) + (4 if claws else 0)
        d.ellipse([scx - hw, scy - 1, scx + hw, scy + 2], fill=(48, 36, 30))
    # griffes fantômes d'abord, puis les vraies (derrière Mimiqui)
    for side, tdx, tdy, ghost_tip in claws:
        if ghost_tip is not None:
            ox, oy = ORIGINS[side]
            draw_shadow_claw(d, fx + ox, fy + oy, fx + ghost_tip[0], fy + ghost_tip[1], ghost=True)
    for side, tdx, tdy, _g in claws:
        ox, oy = ORIGINS[side]
        draw_shadow_claw(d, fx + ox, fy + oy, fx + tdx, fy + tdy)
    # Mimiqui (trépigne en phase furie via le jitter)
    img.alpha_composite(sprite0, (paste_x, paste_y))
    d = ImageDraw.Draw(img)
    # étoiles devant les yeux (avant le retournement)
    for (ex, ey), r in zip(YEUX.get(direction, []), eye_radii):
        eye_star(d, fx - 16 + jx + ex, fy - 48 + jy + ey, r)
    # fumée des impacts
    for k, (sdx, sr) in enumerate(smokes):
        draw_smoke(d, fx + sdx, fy - 2, sr, seed=idx * 7 + k * 13 + 5)
    # étoiles d'impact (jaunes/roses façon Shadow Claw Hit)
    if stars and smokes:
        for k, (sdx, sr) in enumerate(smokes):
            impact_star(d, fx + sdx - 6, fy - 12, 4, pink=(idx + k) % 2 == 0)
            impact_star(d, fx + sdx + 7, fy - 17, 3, pink=(idx + k) % 2 == 1)
    return img.resize((img.width * SCALE, img.height * SCALE), Image.NEAREST)


def main() -> None:
    frames = [frame(i, s) for i, s in enumerate(CHOREO)]
    out = HERE / "apercu_mimiqui_griffes_ombre.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:],
                   duration=[s[3] for s in CHOREO], loop=0, disposal=2, optimize=False)
    print(f"GIF : {out.name} ({len(frames)} frames)")

    cols = 4
    fw, fh = frames[0].width // 2, frames[0].height // 2
    rows = math.ceil(len(frames) / cols)
    sheet = Image.new("RGBA", (cols * fw, rows * (fh + 22)), (38, 34, 38, 255))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(frames):
        x, y = (i % cols) * fw, (i // cols) * (fh + 22)
        sheet.alpha_composite(f.resize((fw, fh), Image.NEAREST), (x, y))
        d.text((x + 6, y + fh + 4), f"f{i} — {CHOREO[i][0]}", fill=(232, 223, 200), font=FONT)
    sheet.save(HERE / "planche_mimiqui_griffes.png")
    print("planche : planche_mimiqui_griffes.png")

    manifeste = {
        "sujet": "Mimiqui de dos (sans boîte) : étoiles aux yeux, retournement, griffes d'ombre Shadow Claw en furie",
        "livraison": "aperçu seul : GIF + planche + manifeste ; rien n'est installé (ni jeu, ni éditeur, ni catalogue)",
        "methode": "griffes : palette/rythme de ../mimiqui_etoiles/creer_griffes_ombre_fluide_8124.py d'après base/Content/Particle/Shadow_Claw.dir + Shadow_Claw_Hit.dir ; étoiles des yeux : logique de creer_apercu_mimiqui_etoiles.py ; corps : mimikyu_idle_0..7.gif SpriteCollab",
        "choregraphie": [s[0] for s in CHOREO],
        "frames": len(CHOREO),
        "durees_ms": [s[3] for s in CHOREO],
        "integration_possible": "rejouer Griffes_Tenebreuses.dir / Griffes_Ombre_Fumee.dir (../mimiqui_etoiles/) en émetteur sur l'achat mystère + étoiles aux yeux en émote ; à brancher quand les boîtes mystères seront implémentées",
    }
    (HERE / "manifeste.json").write_text(json.dumps(manifeste, ensure_ascii=False, indent=2), encoding="utf-8")
    print("manifeste.json écrit")


if __name__ == "__main__":
    main()
