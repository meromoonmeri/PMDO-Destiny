#!/usr/bin/env python3
"""Animation fanfare Mimiqui v6 (sans boîte) — vraie séquence type
capacité signature, intégrée à la scène : la griffe NE vole plus
« collée » sur un fond fixe, d'après le croquis de l'utilisateur : Mimikyu de dos au centre, les
griffes d'ombre convergent en éventail vers UN point devant lui,
et chaque rafale de griffes qui atteint ce point y provoque un
amas de fumée et d'étoiles.

Correction v4 (dimension/texture) : la griffe produite par image
(v2/v3) jurait avec le pixel-art du jeu — abandonnée. La griffe est
maintenant dessinée en pur pixel-art procédural à résolution native
(3 lames courbes fuselées, liseré magenta), dimensionnée sur le
sprite, dans le style de la référence de l'utilisateur.
Matérialisation depuis l'ombre conservée de la v3. Corps : ``mimikyu_idle_0..7.gif``. Décor : sol aube.

Chorégraphie convergence (40 frames) : étoiles dans les yeux (0-5) →
retournement (6-10) → son ombre s'allonge devant lui jusqu'au point
de convergence, les prémices des lames se dessinent (11-14) →
rafale 1 : les lames convergent au point, fumée + étoiles (15-19) →
rafale 2, côté droit, plus rapide (20-24) → rafale 3 : les 5 lames
convergent ensemble (25-29) → rafale 4 : double convergence furieuse
(30-35) → dissolution, l'ombre se referme, calme (36-39).

Livraison : aperçu seul (GIF + planche + frames + manifeste).
Rien n'est installé.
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
GEN = HERE / "griffe_mimikyu_shadow_du_pack.png"

CROP = (486, 122, 598, 232)
SCALE = 6
PIEDS = (541, 178)
FX, FY = PIEDS[0] - CROP[0], PIEDS[1] - CROP[1]   # (55, 56)

OUT = (10, 8, 20)
POU_D, POU_M, POU_L, POU_DOT = (64, 54, 74), (104, 92, 114), (150, 138, 158), (182, 170, 190)
STAR_PINK = (255, 120, 180)
STAR_YELLOW = (255, 224, 60)
WISP = (214, 110, 255)
EYE_OUTLINE = (68, 56, 48)
EYE_YELLOW = (255, 232, 60)
EYE_LIGHT = (255, 246, 150)
EYE_WHITE = (255, 255, 225)
YEUX = {0: [(13, 15), (19, 15)], 1: [(13, 15), (18, 15)], 2: [(18, 16)], 7: [(13, 15), (19, 15)]}

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
except OSError:
    FONT = ImageFont.load_default()

# poussières ambiantes (la scène vit, même hors coup)
rng_motes = np.random.default_rng(42)
MOTES = [(float(rng_motes.uniform(0, 112)), float(rng_motes.uniform(6, 100)),
          float(rng_motes.uniform(0, 6.28))) for _ in range(16)]


# ---------------------------------------------------------------- texture
def charger_griffe() -> tuple[Image.Image, tuple[int, int]]:
    rgb = np.asarray(Image.open(GEN).convert("RGB")).astype(np.int16)
    blanc = rgb.min(axis=2)
    alpha = np.clip((240 - blanc) * 2.2, 0, 255).astype(np.uint8)
    out = rgb.copy()
    m = (alpha > 0) & (alpha < 255)
    out[m] = np.clip(rgb[m] * (255.0 / np.maximum(alpha[m][:, None], 60)), 0, 255)
    out[alpha == 0] = (16, 8, 28)
    rgba = np.dstack([out.astype(np.uint8), alpha])
    im = Image.fromarray(rgba, "RGBA").crop(Image.fromarray(rgba, "RGBA").getbbox())
    w = 54
    im = im.resize((w, max(8, round(im.height * w / im.width))), Image.LANCZOS)
    return im, (int(w * 0.90), im.height // 2)


BASE, ANCHOR = charger_griffe()


def transformer_griffe(side: str, scale: float, rot: float, alpha_f: float = 1.0):
    tex = BASE if side == "G" else BASE.transpose(Image.FLIP_LEFT_RIGHT)
    ax, ay = ANCHOR if side == "G" else (BASE.width - 1 - ANCHOR[0], ANCHOR[1])
    marque = Image.new("L", BASE.size, 0)
    ImageDraw.Draw(marque).ellipse([ax - 1, ay - 1, ax + 1, ay + 1], fill=255)
    tex = tex.rotate(rot, resample=Image.BICUBIC, expand=True)
    marque = marque.rotate(rot, resample=Image.NEAREST, expand=True)
    nw, nh = max(6, round(tex.width * scale)), max(6, round(tex.height * scale))
    tex = tex.resize((nw, nh), Image.BICUBIC)
    marque = marque.resize((nw, nh), Image.NEAREST)
    ys, xs = np.where(np.asarray(marque) >= 128)
    anc = (int(xs.mean()), int(ys.mean())) if len(xs) else (nw // 2, nh // 2)
    if alpha_f < 1.0:
        tex.putalpha(tex.getchannel("A").point(lambda v: int(v * alpha_f)))
    return tex, anc


def coller(img: Image.Image, layer: Image.Image, anc, cx: int, cy: int) -> None:
    x, y = cx - anc[0], cy - anc[1]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(img.width, x + layer.width), min(img.height, y + layer.height)
    if x1 <= x0 or y1 <= y0:
        return
    sub = layer.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    img.paste(sub, (x0, y0), sub)


# ---------------------------------------------------------------- utilitaires
def idle(direction: int, frame: int) -> Image.Image:
    im = Image.open(SRC_POKEMON / f"mimikyu_idle_{direction}.gif")
    im.seek(frame % im.n_frames)
    return im.convert("RGBA")


def eye_star(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    if r <= 0:
        return
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    ax, ay = np.abs(xx) / r, np.abs(yy) / r
    m = ax ** .62 + ay ** .62 <= 1.0
    eroded = m.copy()
    eroded[1:-1, 1:-1] = (m[1:-1, 1:-1] & m[:-2, 1:-1] & m[2:, 1:-1]
                          & m[1:-1, :-2] & m[1:-1, 2:])
    bord = m & ~eroded
    for dy, dx in zip(*np.where(m)):
        d.point((cx + int(dx) - r, cy + int(dy) - r),
                fill=EYE_OUTLINE if bord[dy, dx] else EYE_YELLOW)
    d.point((cx - 1, cy - 1), fill=EYE_WHITE)
    d.point((cx, cy - 1), fill=EYE_LIGHT)
    d.point((cx + 1, cy - 1), fill=EYE_LIGHT)
    d.point((cx, cy), fill=EYE_WHITE)
    if r >= 4:
        for ex, ey in ((r + 2, 0), (-r - 2, 0), (0, r + 2), (0, -r - 2)):
            d.point((cx + ex, cy + ey), fill=EYE_LIGHT)
            d.point((cx + ex, cy + ey - 1), fill=EYE_YELLOW)


def impact_star(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int, pink: bool) -> None:
    base = STAR_PINK if pink else STAR_YELLOW
    d.polygon([(cx, cy - r), (cx + 1, cy - 1), (cx + r, cy), (cx + 1, cy + 1),
               (cx, cy + r), (cx - 1, cy + 1), (cx - r, cy), (cx - 1, cy - 1)],
              fill=base, outline=OUT)
    d.point((cx, cy), fill=(255, 255, 240))


def draw_smoke(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int, seed: int, alpha: int = 255) -> None:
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
        if alpha < 255:
            col = col + (alpha,)
        d.point((cx + int(dx) - r, cy + int(dy) - r), fill=col)
    for _ in range(max(4, int(r * 0.6))):
        gx = cx + int(rng.integers(-r, r + 1))
        gy = cy + int(rng.integers(-int(r * 0.5), int(r * 0.4) + 1))
        d.point((gx, gy), fill=POU_DOT if alpha == 255 else POU_DOT + (alpha,))


def wisps(d: ImageDraw.ImageDraw, cx: int, cy: int, side: int, seed: int, n: int = 6) -> None:
    rng = np.random.default_rng(seed)
    for _ in range(n):
        ang = math.radians(rng.uniform(-70, 25))
        dist = rng.uniform(14, 34)
        gx = cx + side * dist * math.cos(ang) * 0.9
        gy = cy + dist * math.sin(ang) * 0.55 + rng.uniform(-3, 6)
        d.point((int(gx), int(gy)), fill=WISP)
        d.point((int(gx), int(gy) - 1), fill=(255, 190, 255))


# ---------------------------------------------------------------- chorégraphie
FRAMES: list[dict] = []
SCORCHES: list[tuple[int, tuple[int, int]]] = []   # (frame de naissance, (dx, dy))
SMOKE_PUFFS: list[tuple[int, tuple[int, int, int]]] = []  # amas de fumée persistants


def F(label, direction, idle_f, dur, eye=(), sparkle=False, lunge=(0, 0), squash=(1.0, 1.0),
      pool=(13, 0, 0.0), claws=(), ghosts=(), impacts=(), back_smoke=(), conv=(),
      tether=False, wisp_side=0, scorch=None, arm=(), tpool=(), blades=(), gblades=(), psmoke=None):
    if scorch is not None:
        SCORCHES.append((len(FRAMES), scorch))
    if psmoke is not None:
        SMOKE_PUFFS.append((len(FRAMES), psmoke))
    FRAMES.append(dict(label=label, dir=direction, idle=idle_f, dur=dur, eye=list(eye),
                       sparkle=sparkle, lunge=lunge, squash=squash, pool=pool,
                       claws=list(claws), ghosts=list(ghosts), impacts=list(impacts),
                       back_smoke=list(back_smoke), conv=list(conv), tether=tether,
                       wisp_side=wisp_side, arm=list(arm), tpool=list(tpool),
                       blades=list(blades), gblades=list(gblades)))


def sgn_of(side: str) -> int:
    return -1 if side == "G" else 1


POOL = (22, 11, 1.0)   # flaque d'ombre déployée pendant la furie

# --- yeux (de face), l'ombre palpite déjà légèrement en anticipation
F("regard neutre", 0, 0, 170, eye=(1, 1), pool=(13, 0, 0.15))
F("les étoiles se dessinent", 0, 1, 120, eye=(3, 3), pool=(14, 0, 0.3))
F("ÉTOILES AUX YEUX !", 0, 2, 150, eye=(6, 6), sparkle=True, lunge=(0, 1), squash=(1.02, 0.98), pool=(17, 0, 0.55))
F("scintillement gauche", 0, 3, 120, eye=(6, 4), sparkle=True, pool=(16, 0, 0.45))
F("scintillement droite", 0, 0, 120, eye=(4, 6), sparkle=True, pool=(16, 0, 0.45))
F("éclat final des yeux", 0, 1, 170, eye=(6, 6), sparkle=True, lunge=(0, 1), pool=(18, 0, 0.6))
# --- retournement
F("il se retourne", 1, 2, 110, eye=(4, 4), pool=(16, 0, 0.4))
F("profil, une étoile", 2, 3, 110, eye=(5,), sparkle=True, pool=(15, 0, 0.35))
F("dos 3/4", 3, 0, 110, lunge=(-1, 0), pool=(14, 0, 0.25))
F("dos au client", 4, 1, 130, pool=(13, 0, 0.2))
F("prêt à frapper", 4, 2, 140, lunge=(0, 1), squash=(1.04, 0.94), pool=(14, 0, 0.3))


def materialiser(n: int, sides: list[str], pool_from, pool_to, label0: str):
    """Matérialisation : la flaque grandit, vrilles au sol, particules
    qui convergent, la/les griffes se solidifient depuis l'ombre."""
    for k in range(n):
        p = k / max(1, n - 1)
        r = pool_from[0] + (pool_to[0] - pool_from[0]) * p
        tend = pool_from[1] + (pool_to[1] - pool_from[1]) * p
        glow = pool_from[2] + (pool_to[2] - pool_from[2]) * p
        claws, conv, bsmoke = [], [], []
        for sd in sides:
            sg = sgn_of(sd)
            rot0 = -32 if sd == "G" else 32
            claws.append((sd, sg * 7, -10, rot0 * (1 - p),
                          0.25 + 0.35 * p, 0.55 + 0.45 * p))
            conv.append((sg * 6, -9, 18 * (1 - p) + 5, 10))
            bsmoke.append((sg * 7, -9, int(4 + 3 * p)))
        F(f"{label0} ({k + 1}/{n})", 4, k % 4, 105, lunge=(0, round(2 * p)),
          squash=(1 + 0.10 * p, 1 - 0.14 * p), pool=(r, tend, glow),
          claws=claws, conv=conv, back_smoke=bsmoke)


def strike(nom: str, side: str, kind: str, big: float = 1.0):
    """Coup jailli de l'ombre : émergence (tether), balayage, IMPACT
    (griffure persistante au sol si strike au sol), suivi, recul,
    dissolution dans la flaque."""
    sg = sgn_of(side)
    base_rot = [-32, -16, 2, 20, 36, 26, 10]
    rots = [r if side == "G" else -r for r in base_rot]
    scales = [v * big for v in (0.36, 0.55, 0.82, 0.98, 0.88, 0.62, 0.34)]
    alphas = [1.0, 1.0, 1.0, 1.0, 0.85, 0.65, 0.5]
    if kind == "sol":
        anchors = [(sg * 8, -12), (sg * 12, -16), (sg * 17, -11), (sg * 19, -3),
                   (sg * 18, 0), (sg * 13, -9), (sg * 7, -6)]
        impact = (sg * 40, 7, 7)
        scorch = (sg * 36, 9)
    else:
        anchors = [(sg * 8, -12), (sg * 12, -20), (sg * 17, -24), (sg * 17, -24),
                   (sg * 16, -17), (sg * 13, -13), (sg * 7, -6)]
        impact = (sg * 34, -12, 7)
        scorch = None
        rots = [r * 0.6 for r in rots]
    poses = [(side, anchors[i][0], anchors[i][1], rots[i], scales[i], alphas[i]) for i in range(7)]
    steps = [
        ("jaillit de l'ombre !", 120, (0, 0), (1.08, 0.88), False, ()),
        ("balayage !", 85, (sg, 1), (0.96, 1.04), True, ()),
        ("IMPACT !", 160, (sg * 2, 2), (0.92, 1.10), True, (impact,)),
        ("suivi de l'arc", 110, (sg, 2), (1.0, 1.0), True, ((impact[0], impact[1], 6),)),
        ("recul", 120, (0, 1), (1.05, 0.92), True, ()),
        ("rentre dans l'ombre", 130, (0, 1), (1.08, 0.90), False, ()),
    ]
    # frame 0 = émergence (pose 0) puis les 6 étapes avec poses 1..6
    F(f"{nom} : émerge de l'ombre", 4, 0, 120, lunge=(0, 0), squash=(1.08, 0.88),
      pool=POOL, claws=[poses[0]], tether=True, back_smoke=[(anchors[0][0], anchors[0][1] + 2, 6)])
    for j, (suffix, dur, lunge, squash, tether, imp) in enumerate(steps):
        i = j + 1
        ghosts = []
        if suffix == "balayage !":
            ghosts = [poses[i - 1][:5] + (0.45,)]
        if suffix == "IMPACT !":
            ghosts = [poses[i - 1][:5] + (0.5,)]
        F(f"{nom} : {suffix}", 4, i % 4, dur, lunge=lunge, squash=squash, pool=POOL,
          claws=[poses[i]], ghosts=ghosts, impacts=imp, tether=tether,
          wisp_side=sg if suffix in ("balayage !", "IMPACT !") else 0,
          scorch=scorch if suffix == "IMPACT !" else None)



# --- lames convergentes : bases dans son ombre, pointes au point devant lui
P_CONV = (0, -38)
BLADES = [
    ((-20, -2), (-34, -20), (-3, -38), 1.00),    # grand balayage gauche
    ((20, -2), (34, -20), (3, -38), 1.00),       # grand balayage droite
    ((-15, -8), (-27, -34), (-1, -41), 0.90),    # crochet haut-gauche
    ((15, -8), (27, -34), (1, -41), 0.90),       # crochet haut-droite
    ((0, 1), (-9, -18), (0, -36), 0.85),         # lame centrale, jaillie de dessous lui
]


def blade(i, g, af=1.0, over=0.0):
    (bx, by), (cx, cy), (tx, ty), wf = BLADES[i]
    if over:
        dx, dy = tx - cx, ty - cy
        ln = math.hypot(dx, dy) or 1.0
        tx, ty = tx + dx / ln * over, ty + dy / ln * over
    return (bx, by, cx, cy, tx, ty, g, wf, af)


def burst(nom, idxs, seq):
    """Une rafale : les lames convergent au point, y provoquent
    fumée + étoiles, traversent, reculent. seq = [(g, dur, kind)]."""
    prev = None
    for g, dur, kind in seq:
        over = 6.0 if kind == "over" else 0.0
        af = {"go": 0.9, "hit": 1.0, "over": 0.92, "back": 0.65}[kind]
        bl = [blade(i, g, af, over) for i in idxs]
        gb = [(b[0], b[1], b[2], b[3], b[4], b[5], b[6], b[7], 0.45) for b in prev] if (prev and kind == "hit") else []
        imp = [(0, -40, 8)] if kind == "hit" else ([(0, -39, 6)] if kind == "over" else [])
        psm = (0, -39, 9) if kind == "hit" else None
        sq = {"go": (1.04, 0.95), "hit": (0.94, 1.08), "over": (1.0, 1.0), "back": (1.05, 0.93)}[kind]
        lg = {"go": (0, 1), "hit": (0, 2), "over": (0, 1), "back": (0, 1)}[kind]
        F(nom + " : " + {"go": "les lames convergent", "hit": "convergence !", "over": "elles traversent le point", "back": "les lames reculent"}[kind], 4, len(FRAMES) % 4, dur,
          lunge=lg, squash=sq, pool=(17, 6, 0.9), arm=[(0, -24, 1.0, 0)], tpool=[(0, -24, 0.9)],
          blades=bl, gblades=gb, impacts=imp, psmoke=psm)
        prev = bl


for k, prog in enumerate((0.25, 0.55, 0.85, 1.0)):
    F(f"son ombre s'allonge devant lui ({k + 1}/4)", 4, k % 4, 110, lunge=(0, 1),
      squash=(1.04 + 0.02 * k, 0.97 - 0.03 * k), pool=(15 + prog * 2, 5 * prog, 0.5 + 0.4 * prog),
      arm=[(0, -24, prog, 0)], tpool=[(0, -24, prog * 0.9)] if prog > 0.7 else [],
      conv=[(0, -24, 16 - 3 * k, 8)],
      blades=[blade(i, 0.10 + 0.05 * k, 0.7) for i in (0, 1, 4)],
      back_smoke=[(0, -24, 5)])
burst("rafale 1", [0, 2, 4], [(0.35, 115, "go"), (0.70, 90, "go"), (1.0, 155, "hit"), (1.0, 120, "over"), (0.50, 110, "back")])
burst("rafale 2", [1, 3, 4], [(0.35, 95, "go"), (0.70, 80, "go"), (1.0, 145, "hit"), (1.0, 110, "over"), (0.50, 100, "back")])
burst("rafale 3 — toutes les lames", [0, 1, 2, 3, 4], [(0.35, 110, "go"), (0.75, 85, "go"), (1.0, 165, "hit"), (1.0, 125, "over"), (0.50, 110, "back")])
burst("rafale 4 furieuse", [0, 1, 2, 3, 4], [(0.55, 90, "go"), (1.0, 150, "hit"), (0.45, 90, "back"), (1.0, 160, "hit"), (1.0, 120, "over"), (0.50, 110, "back")])
F("les lames se dissolvent dans la fumée", 4, 1, 140, lunge=(0, 1), squash=(1.05, 0.93),
  pool=(16, 3, 0.6), arm=[(0, -24, 0.5, 0)], tpool=[(0, -24, 0.4)],
  blades=[blade(i, 0.30, 0.5) for i in range(5)], back_smoke=[(0, -26, 6)])
F("l'ombre se rétracte sous lui", 4, 2, 140, lunge=(0, 1), squash=(1.02, 0.97), pool=(14, 0, 0.35))
F("l'ombre se referme sous lui", 4, 3, 150, pool=(13, 0, 0.15), squash=(1.01, 0.99))
F("dos, calme (il a fini)", 4, 0, 260, pool=(13, 0, 0.0))




# ---------------------------------------------------------------- rendu sol
def draw_pool(d: ImageDraw.ImageDraw, pool, idx: int) -> None:
    r, tend, glow = pool
    # halo d'énergie autour de la flaque
    if glow > 0.03:
        for k in range(3):
            hr = r * (1.5 - 0.18 * k)
            d.ellipse([FX - hr, FY + 2 - hr * 0.4, FX + hr, FY + 2 + hr * 0.4],
                      fill=(150, 60, 220, int(13 * glow)))
    # vrilles rampantes sur le sol
    if tend > 0.5:
        for i, frac in enumerate((-1.0, -0.65, -0.32, 0.0, 0.32, 0.65, 1.0)):
            L = tend * (0.75 + 0.25 * math.sin(i * 2.3 + idx * 0.05))
            x0 = FX + frac * r * 0.72
            y0 = FY + 2 + abs(frac) * r * 0.16
            x1 = FX + frac * (r * 0.72 + L)
            y1 = FY + 3 + abs(frac) * r * 0.2 + (2 if i % 2 else 4)
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + (2.5 if i % 2 else -1.5)
            d.line([(x0, y0), (mx, my), (x1, y1)], fill=(18, 12, 30, 165), width=2)
            if glow > 0.3:
                d.point((int(x1), int(y1)), fill=(200, 120, 255, int(180 * glow)))
    # flaque d'ombre
    ry = max(3, round(r * 0.30))
    d.ellipse([FX - r, FY + 2 - ry, FX + r, FY + 2 + ry], fill=(15, 10, 24, int(135 + 85 * glow)))
    r2 = r * 0.62
    d.ellipse([FX - r2, FY + 2 - ry * 0.62, FX + r2, FY + 2 + ry * 0.62],
              fill=(9, 6, 17, int(120 + 105 * glow)))


def draw_scorches(d: ImageDraw.ImageDraw, active, idx: int) -> None:
    """Griffures persistantes laissées par les impacts, estompées en ~36 frames."""
    for birth, (dx, dy) in active:
        f = max(0.0, 1 - (idx - birth) / 36.0)
        if f <= 0:
            continue
        cx, cy = FX + dx, FY + 1 + dy
        sg = 1 if dx > 0 else (-1 if dx < 0 else 0)
        a = int(150 * f)
        d.ellipse([cx - 9, cy - 3, cx + 9, cy + 3], fill=(20, 14, 28, int(110 * f)))
        for k in (-1, 0, 1):
            d.line([(cx - sg * 4, cy + k * 2), (cx + sg * (9 + (1 - abs(k)) * 3), cy - 3 + k * 4)],
                   fill=(24, 16, 34, a), width=2)


def draw_tether(d: ImageDraw.ImageDraw, side: str, adx: int, ady: int, pool_r: float, idx: int) -> None:
    """Cordon de fumée entre la flaque d'ombre et la griffe : la griffe
    reste physiquement reliée à sa matière première au sol."""
    sg = sgn_of(side)
    bx, by = FX + sg * min(pool_r * 0.45, 14), FY - 3
    tx, ty = FX + adx, FY + ady
    dx, dy = tx - bx, ty - by
    L = math.hypot(dx, dy)
    if L < 6:
        return
    px, py = -dy / L, dx / L
    pts = []
    for j in range(5):
        t = j / 4
        wig = math.sin(t * math.pi * 2 + idx * 0.9 + (0 if side == "G" else 2.0)) * 4 * t * (1 - t + 0.3)
        pts.append((bx + dx * t + px * wig, by + dy * t + py * wig))
    for j in range(4):
        wdt = max(1, round(4 - j * 0.8))
        d.line([pts[j], pts[j + 1]], fill=(26, 16, 46, 175), width=wdt)
    d.line([(x + px * 2, y + py * 2) for x, y in pts], fill=(150, 60, 220, 115), width=1)



# ---------------------------------------------------------------- griffe pixel
MAIN_PAL = ((32, 22, 54, 255), (205, 95, 255, 255), (120, 60, 190, 255))
GHOST_PAL = ((80, 68, 105, 72), (160, 105, 205, 72), (120, 100, 155, 60))


def _rot_pt(x: float, y: float, th: float):
    c, sn = math.cos(th), math.sin(th)
    return (x * c + y * sn, -x * sn + y * c)


def draw_pixel_claw(d: ImageDraw.ImageDraw, ox: float, oy: float, side: str,
                    rot_deg: float, scale: float, pal) -> None:
    """Griffe 100% pixel-art procédurale, dessinée à la résolution native
    (même grain que le sprite et le sol après upscale NEAREST) : 3 lames
    courbes fuselées noires bordées de magenta, émanant du point (ox, oy),
    longueur de base 30 px * scale — dimensionnée sur le sprite
    (~26 px), pas géante. Inspirée de la référence utilisateur."""
    fill, edge, inner = pal
    sg = sgn_of(side)
    th = math.radians(rot_deg)
    dirx, diry = sg * 0.98, 0.18
    perpx, perpy = sg * 0.18, -0.98
    L0 = 36.0 * scale

    def place(x: float, y: float):
        rx, ry = _rot_pt(x, y, th)
        return (ox + rx, oy + ry)

    # manche à la base (point d'émanation dans la fumée)
    br = max(2.0, 4.6 * scale)
    d.ellipse([ox - br, oy - br * 0.8, ox + br, oy + br * 0.8], fill=fill)
    for bi, (off, lenf) in enumerate(((-2.8, 0.80), (0.0, 1.0), (2.8, 0.88))):
        offs = off * scale
        fill_b = (fill[0] + 14, fill[1] + 10, fill[2] + 18, fill[3]) if bi == 1 else fill
        p0 = (perpx * offs, perpy * offs)
        p1 = (dirx * L0 * 0.55 + perpx * (8 * scale + offs * 1.6),
              diry * L0 * 0.55 + perpy * (8 * scale + offs * 1.6))
        p2 = (dirx * L0 * lenf + perpx * (5 * scale + offs * 3.4),
              diry * L0 * lenf + perpy * (5 * scale + offs * 3.4))
        pts = []
        for j in range(9):
            t = j / 8
            bx = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            by = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            pts.append(place(bx, by))
        left, right, outer, crest = [], [], [], []
        for j, (x, y) in enumerate(pts):
            t = j / 8
            jprev = pts[max(0, j - 1)]
            jnext = pts[min(8, j + 1)]
            txv, tyv = jnext[0] - jprev[0], jnext[1] - jprev[1]
            ln = math.hypot(txv, tyv) or 1.0
            nx, ny = -tyv / ln, txv / ln
            if nx * perpx + ny * perpy < 0:
                nx, ny = -nx, -ny
            w = (4.3 * (1 - t) ** 1.25 + 0.6) * scale
            left.append((x + nx * w, y + ny * w))
            right.append((x - nx * w, y - ny * w))
            outer.append((x + nx * w * 0.9, y + ny * w * 0.9))
            if 0.12 <= t <= 0.88:
                crest.append((x - nx * w * 0.25, y - ny * w * 0.25))
        d.polygon(left + right[::-1], fill=fill_b)
        d.line(outer, fill=edge, width=1)
        if len(crest) > 1:
            d.line(crest, fill=inner, width=1)



def draw_shadow_arm(d: ImageDraw.ImageDraw, tx: int, ty: int, prog: float, bend: int, idx: int) -> None:
    """Ombre furtive au sol : de la flaque sous Mimiqui jusqu'à (tx,ty),
    longueur = prog (0..1), courbure latérale `bend`. Large au pied,
    fuselée, terminée par 3 pointes de griffe sombres."""
    if prog <= 0.02:
        return
    bx, by = FX, FY + 3
    ex, ey = FX + tx, FY + ty + 3
    mx, my = (bx + ex) / 2, (by + ey) / 2
    dx, dy = ex - bx, ey - by
    L = math.hypot(dx, dy) or 1.0
    px, py = -dy / L, dx / L
    cxp, cyp = mx + px * bend * 9, my + py * bend * 9
    pts = []
    steps = 14
    for j in range(steps + 1):
        t = j / steps
        if t > prog:
            break
        x = (1 - t) ** 2 * bx + 2 * (1 - t) * t * cxp + t * t * ex
        y = (1 - t) ** 2 * by + 2 * (1 - t) * t * cyp + t * t * ey
        pts.append((t, x, y))
    if pts[-1][0] < prog:   # pointe exacte à prog
        t = prog
        x = (1 - t) ** 2 * bx + 2 * (1 - t) * t * cxp + t * t * ex
        y = (1 - t) ** 2 * by + 2 * (1 - t) * t * cyp + t * t * ey
        pts.append((t, x, y))
    left, right = [], []
    for j, (t, x, y) in enumerate(pts):
        jprev = pts[max(0, j - 1)]
        jnext = pts[min(len(pts) - 1, j + 1)]
        txv, tyv = jnext[1] - jprev[1], jnext[2] - jprev[2]
        ln = math.hypot(txv, tyv) or 1.0
        nx, ny = -tyv / ln, txv / ln
        w = (2.6 * (1 - t) + 1.1) * (0.45 if j == len(pts) - 1 else 1.0)
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    d.polygon(left + right[::-1], fill=(14, 9, 22, 205))
    d.line([(x, y) for x, y in left], fill=(170, 80, 230, 100), width=1)
    # 3 pointes de griffe à l'extrémité qui avance
    _, tipx, tipy = pts[-1]
    _, ppx, ppy = pts[-2] if len(pts) > 1 else (0, bx, by)
    ang0 = math.atan2(tipy - ppy, tipx - ppx)
    for da in (-0.5, 0.0, 0.5):
        a = ang0 + da
        sxv, syv = math.cos(a), math.sin(a)
        qx, qy = -syv * 1.3, sxv * 1.3
        d.polygon([(tipx + qx, tipy + qy), (tipx - qx, tipy - qy),
                   (tipx + sxv * 6, tipy + syv * 6)], fill=(14, 9, 22, 205))
    d.point((int(tipx), int(tipy)), fill=(215, 130, 255, 200))


def draw_target_pool(d: ImageDraw.ImageDraw, tx: int, ty: int, sc01: float) -> None:
    """Flaque d'ombre à l'extrémité de l'ombre furtive, là où la griffe va surgir."""
    if sc01 <= 0.02:
        return
    cx, cy = FX + tx, FY + ty + 3
    rx = 4 + 10 * sc01
    ry = rx * 0.36
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(14, 9, 22, int(60 + 140 * sc01)))
    d.ellipse([cx - rx * 0.6, cy - ry * 0.6, cx + rx * 0.6, cy + ry * 0.6],
              fill=(9, 6, 16, int(50 + 120 * sc01)))



def draw_blade(d: ImageDraw.ImageDraw, base, ctrl, tip, g: float, wf: float, pal) -> None:
    """Lame d'ombre convergente : courbe de Bézier base→ctrl→tip dessinée
    jusqu'à la progression g (les pointes convergent au point devant
    Mimikyu, comme sur le croquis). Lame fuselée noire, liseré magenta
    sur le bord convexe, reflet central."""
    if g <= 0.03:
        return
    fill, edge, inner = pal
    refx, refy = ctrl[0] - (base[0] + tip[0]) / 2, ctrl[1] - (base[1] + tip[1]) / 2
    pts = []
    for j in range(11):
        t = g * j / 10
        x = (1 - t) ** 2 * base[0] + 2 * (1 - t) * t * ctrl[0] + t * t * tip[0]
        y = (1 - t) ** 2 * base[1] + 2 * (1 - t) * t * ctrl[1] + t * t * tip[1]
        pts.append((x, y))
    left, right, outer, crest = [], [], [], []
    for j, (x, y) in enumerate(pts):
        t = g * j / 10
        jprev = pts[max(0, j - 1)]
        jnext = pts[min(len(pts) - 1, j + 1)]
        txv, tyv = jnext[0] - jprev[0], jnext[1] - jprev[1]
        ln = math.hypot(txv, tyv) or 1.0
        nx, ny = -tyv / ln, txv / ln
        if nx * refx + ny * refy < 0:
            nx, ny = -nx, -ny
        w = (3.4 * (1 - t) + 0.8) * wf * (0.45 if j == len(pts) - 1 else 1.0)
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
        outer.append((x + nx * w * 0.92, y + ny * w * 0.92))
        crest.append((x - nx * w * 0.3, y - ny * w * 0.3))
    br = max(1.6, 3.2 * wf)
    d.ellipse([base[0] - br, base[1] - br * 0.8, base[0] + br, base[1] + br * 0.8], fill=fill)
    d.polygon(left + right[::-1], fill=fill)
    d.line(outer, fill=edge, width=1)
    d.line(crest, fill=inner, width=1)


# ---------------------------------------------------------------- rendu frame
def frame(idx: int, sp: dict, active_scorches, active_puffs) -> Image.Image:
    img = Image.open(SOL_AUBE).convert("RGBA").crop(CROP)
    jx, jy = sp["lunge"]
    sx, sy = sp["squash"]
    pool_r, pool_tend, glow = sp["pool"]
    direction = sp["dir"]

    # --- couche sol : griffures, flaque, ombres projetées des griffes
    ground = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(ground)
    draw_scorches(gd, active_scorches, idx)
    draw_pool(gd, sp["pool"], idx)
    for (atx, aty, aprov, abend) in sp["arm"]:
        draw_shadow_arm(gd, atx, aty, aprov, abend, idx)
    for (ttx, tty, tsc) in sp["tpool"]:
        draw_target_pool(gd, ttx, tty, tsc)
    for (side, adx, ady, rot, sc, al) in sp["claws"]:
        if al < 0.35:
            continue
        sg = sgn_of(side)
        shx, shy = FX + adx + sg * 10 * sc, FY + ady + int(15 * sc)
        hrx, hry = 11 * sc + 3, 4
        gd.ellipse([shx - hrx, shy - hry, shx + hrx, shy + hry], fill=(14, 10, 22, int(115 * al)))
    img.alpha_composite(ground)

    # --- cordons de fumée flaque ↔ griffe (derrière Mimiqui)
    d = ImageDraw.Draw(img)
    if sp["tether"]:
        for (side, adx, ady, rot, sc, al) in sp["claws"]:
            if al > 0.4:
                draw_tether(d, side, adx, ady, pool_r, idx)

    # fumée de formation (derrière le sprite : la matière émerge de dessous lui)
    for k, (bdx, bdy, br) in enumerate(sp["back_smoke"]):
        draw_smoke(d, FX + bdx, FY + bdy, br, seed=idx * 11 + k * 7 + 3)

    # lames convergentes : fantômes puis vraies, bases cachées sous le sprite
    if sp["gblades"]:
        glayer2 = Image.new("RGBA", img.size, (0, 0, 0, 0))
        gd3 = ImageDraw.Draw(glayer2, "RGBA")
        for (bx, by, cx2, cy2, tx2, ty2, g, wf, af) in sp["gblades"]:
            pal = tuple((r, gg, b, int(a * af)) for (r, gg, b, a) in GHOST_PAL)
            draw_blade(gd3, (FX + bx, FY + by), (FX + cx2, FY + cy2), (FX + tx2, FY + ty2), g, wf, pal)
        img.alpha_composite(glayer2)
    if sp["blades"]:
        d = ImageDraw.Draw(img)
        for (bx, by, cx2, cy2, tx2, ty2, g, wf, af) in sp["blades"]:
            if af >= 0.99:
                draw_blade(d, (FX + bx, FY + by), (FX + cx2, FY + cy2), (FX + tx2, FY + ty2), g, wf, MAIN_PAL)
            else:
                pal = tuple((r, gg, b, int(a * af)) for (r, gg, b, a) in MAIN_PAL)
                layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
                draw_blade(ImageDraw.Draw(layer, "RGBA"), (FX + bx, FY + by), (FX + cx2, FY + cy2), (FX + tx2, FY + ty2), g, wf, pal)
                img.alpha_composite(layer)
                d = ImageDraw.Draw(img)
    if sp["ghosts"]:
        glayer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        gd2 = ImageDraw.Draw(glayer)
        for (side, adx, ady, rot, sc, al) in sp["ghosts"]:
            draw_pixel_claw(gd2, FX + adx, FY + ady, side, rot, sc, GHOST_PAL)
        img.alpha_composite(glayer)
    d = ImageDraw.Draw(img)
    for (side, adx, ady, rot, sc, al) in sp["claws"]:
        if al >= 0.99:
            draw_pixel_claw(d, FX + adx, FY + ady, side, rot, sc, MAIN_PAL)
        else:
            pal = tuple((r, g, b, int(a * al)) for (r, g, b, a) in MAIN_PAL)
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            draw_pixel_claw(ImageDraw.Draw(layer), FX + adx, FY + ady, side, rot, sc, pal)
            img.alpha_composite(layer)
            d = ImageDraw.Draw(img)

    # --- Mimiqui (squash & stretch, ancré sur la bbox bas/pieds)
    sprite0 = idle(direction, sp["idle"]).resize(
        (max(4, round(32 * sx)), max(4, round(48 * sy))), Image.NEAREST)
    bb = sprite0.getbbox()
    if bb:
        paste_x = FX + jx - (bb[0] + bb[2]) // 2
        paste_y = FY + jy - bb[3]
    else:
        paste_x, paste_y = FX - 16 + jx, FY - 48 + jy
    coller(img, sprite0, (0, 0), paste_x, paste_y)

    # lueur d'énergie sur le bas du corps quand la flaque brûle
    if glow > 0.05 and bb:
        arr = np.asarray(sprite0).copy()
        h = arr.shape[0]
        yy = np.arange(h)[:, None]
        mask = (arr[:, :, 3] > 0) & (yy > h * 0.55)
        b = 0.38 * glow
        purple = np.array([150, 80, 230], dtype=np.float32)
        arr[mask, :3] = (arr[mask, :3].astype(np.float32) * (1 - b) + purple * b).astype(np.uint8)
        coller(img, Image.fromarray(arr, "RGBA"), (0, 0), paste_x, paste_y)

    d = ImageDraw.Draw(img)
    # étoiles dans les yeux (coordonnées transformées par le squash)
    for (ex, ey), r in zip(YEUX.get(direction, []), sp["eye"]):
        eye_star(d, paste_x + round(ex * sx), paste_y + round(ey * sy), r)
    if sp["sparkle"]:
        rng = np.random.default_rng(idx * 31 + 7)
        for _ in range(5):
            gx = paste_x + int(rng.integers(4, max(6, int(28 * sx))))
            gy = paste_y + int(rng.integers(4, max(6, int(24 * sy))))
            d.point((gx, gy), fill=EYE_LIGHT)
            d.point((gx, gy - 1), fill=EYE_YELLOW)
            d.point((gx - 1, gy), fill=EYE_YELLOW)
    # particules de convergence (énergie aspirée vers la matérialisation)
    for ci, (cdx, cdy, crad, cn) in enumerate(sp["conv"]):
        rng = np.random.default_rng(idx * 101 + ci * 13 + 5)
        for _ in range(cn):
            ang = rng.uniform(0, 6.283)
            rad = crad * rng.uniform(0.35, 1.0)
            gx = FX + cdx + math.cos(ang) * rad * 1.25
            gy = FY + cdy + math.sin(ang) * rad * 0.5 - rng.uniform(0, 7)
            col = WISP if rng.random() < 0.6 else (255, 220, 255)
            d.point((int(gx), int(gy)), fill=col)
            d.point((int(gx), int(gy) - 1), fill=col)
    # amas de fumée persistants au point de convergence (chaque rafale en dépose)
    if active_puffs:
        player = Image.new("RGBA", img.size, (0, 0, 0, 0))
        pd2 = ImageDraw.Draw(player, "RGBA")
        for birth, (pdx, pdy, pr) in active_puffs:
            age = idx - birth
            alpha = int(235 * max(0.0, 1 - age / 48.0))
            if alpha > 4:
                draw_smoke(pd2, FX + pdx, FY + pdy, int(pr + age * 0.12), birth * 13 + 7, alpha=alpha)
        img.alpha_composite(player)
        d = ImageDraw.Draw(img)
    # fumée des impacts (devant : elle éclabousse les pieds)
    for k, (idx_dx, idy, ir) in enumerate(sp["impacts"]):
        draw_smoke(d, FX + idx_dx, FY + idy, ir, seed=idx * 7 + k * 13 + 5)
        impact_star(d, FX + idx_dx - 6, FY + idy - 9, 4, pink=(idx + k) % 2 == 0)
        impact_star(d, FX + idx_dx + 7, FY + idy - 14, 3, pink=(idx + k) % 2 == 1)
    if sp["wisp_side"]:
        for (side, adx, ady, rot, sc, al) in sp["claws"]:
            wisps(d, FX + adx, FY + ady, sp["wisp_side"], seed=idx * 17 + 3)

    # poussières ambiantes en dérive (premier plan léger)
    motes = Image.new("RGBA", img.size, (0, 0, 0, 0))
    md = ImageDraw.Draw(motes)
    for (x0, y0, ph) in MOTES:
        mx = int((x0 + idx * 1.6) % 112)
        my = int(y0 + math.sin(idx * 0.25 + ph) * 2.0)
        md.point((mx, my), fill=(255, 236, 200, 55))
    img.alpha_composite(motes)

    return img.resize((img.width * SCALE, img.height * SCALE), Image.NEAREST)


def main() -> None:
    births: dict[int, list] = {}
    for b, sc in SCORCHES:
        births.setdefault(b, []).append((b, sc))
    births_s: dict[int, list] = {}
    for b, pf in SMOKE_PUFFS:
        births_s.setdefault(b, []).append((b, pf))
    frames, active, active_s = [], [], []
    for i, s in enumerate(FRAMES):
        active.extend(births.get(i, []))
        active = [a for a in active if i - a[0] < 36]
        active_s.extend(births_s.get(i, []))
        active_s = [a for a in active_s if i - a[0] < 48]
        frames.append(frame(i, s, active, active_s))
    out = HERE / "apercu_mimiqui_griffes_ombre.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:],
                   duration=[s["dur"] for s in FRAMES], loop=0, disposal=2, optimize=False)
    print(f"GIF : {out.name} ({len(frames)} frames, {sum(s['dur'] for s in FRAMES)} ms)")

    fdir = HERE / "frames_v6"
    fdir.mkdir(exist_ok=True)
    for old in fdir.glob("frame_*.png"):
        old.unlink()
    for i, f in enumerate(frames):
        f.save(fdir / f"frame_{i:02d}.png")
    print(f"frames : {fdir}/ ({len(frames)} PNG)")

    cols = 5
    fw, fh = frames[0].width // 2, frames[0].height // 2
    rows = math.ceil(len(frames) / cols)
    sheet = Image.new("RGBA", (cols * fw, rows * (fh + 22)), (38, 34, 38, 255))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(frames):
        x, y = (i % cols) * fw, (i // cols) * (fh + 22)
        sheet.alpha_composite(f.resize((fw, fh), Image.NEAREST), (x, y))
        d.text((x + 6, y + fh + 4), f"f{i} — {FRAMES[i]['label']}", fill=(232, 223, 200), font=FONT)
    sheet.save(HERE / "planche_mimiqui_griffes.png")
    print("planche : planche_mimiqui_griffes.png")

    manifeste = {
        "sujet": "Mimiqui de dos (sans boîte) : étoiles dans les yeux, retournement, puis les griffes d'ombre convergent en éventail vers UN point devant lui — chaque rafale y provoque un amas de fumée et d'étoiles (croquis utilisateur)",
        "livraison": "aperçu seul : GIF + planche + frames_v6/ + manifeste ; rien n'est installé (ni jeu, ni éditeur, ni catalogue)",
        "design_griffe": "v2/v3 ABANDONNÉE : griffe produite trop lisse/géante, incohérente avec le pixel-art (rejet utilisateur). v4 : griffe 100% pixel-art procédurale dessinée à résolution native d'après la référence ~/uploads/image-38.png — 3 lames courbes fuselées noires (20,13,38), liseré magenta (205,95,255), longueur ~32px au pic pour un Mimikyu de ~26px, même grain que le sprite et le sol",
        "methode_animation_v6": "design du croquis utilisateur : 5 lames pixel convergentes (Bézier base dans l'ombre sous Mimiqui → point unique devant lui), rafales séquencées (gauche, droite, toutes, double convergence furieuse) ; à chaque convergence, amas de fumée produite PERSISTANT au point (les rafales s'accumulent, dissipation lente) + étoiles d'impact ; ombre au sol allongée jusqu'au point, flaque cible, squash & stretch, poussières ambiantes",
        "yeux": "étoiles 4 branches dans les yeux, rayon 6 au pic, scintillement décalé, étincelles",
        "choregraphie": [s["label"] for s in FRAMES],
        "frames": len(FRAMES),
        "durees_ms": [s["dur"] for s in FRAMES],
        "integration_possible": "frames_v6/ rejouables en banque .dir (type Griffes_Tenebreuses de ../mimiqui_etoiles/) avec ancrage à l'ombre du lanceur ; étoiles des yeux en émote ; à brancher quand les boîtes mystères seront implémentées",
    }
    (HERE / "manifeste.json").write_text(json.dumps(manifeste, ensure_ascii=False, indent=2), encoding="utf-8")
    print("manifeste.json écrit")


if __name__ == "__main__":
    main()
