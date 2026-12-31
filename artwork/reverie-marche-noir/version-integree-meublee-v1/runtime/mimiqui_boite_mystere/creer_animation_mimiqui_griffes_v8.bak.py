#!/usr/bin/env python3
"""Animation Mimiqui v8 — refaite de zéro.

Design validé par l'utilisateur (croquis + corrections) :
  - Mimikyu de face : étoiles scintillantes dans les yeux ;
  - il se retourne, dos au client ;
  - ses DEUX bras d'ombre partent EN DESSOUS de lui, dans l'aura violette au sol
    (racines dans la flaque d'ombre sous ses pieds, soudées à la flaque sous le sprite : aucun interstice)
    et s'allongent devant lui ;
  - au bout des bras, les griffes convergent vers UN point devant lui
    et le frappent en rafale (gauche, droite, gauche, droite, puis les
    deux ensemble) ;
  - chaque frappe fait grossir l'AMAS DE FUMÉE PRODUIT par le
    outil de production du projet (style Câlinerie / Play Rough des jeux :
    bouffées lavande grainées bordées de noir + étoiles), avec
    étoiles d'impact au point de convergence ;
  - les bras se rétractent dans le corps, retour au calme.

Texture de la griffe : pixel-art procédural (3 lames fuselées noires,
liseré magenta), dimensionnée sur le sprite.
Texture de la fumée : ``amas_fumee_calinerie_blanc_genere.png``
(outil de production du projet d'après la capture Câlinerie de l'utilisateur —
fumée blanche/crème en grosses bouffées rondes lumineuses + étoiles
jaunes façon Play Rough de Sword/Shield), détourée du fond magenta,
postérisée et réduite à la résolution du jeu.

Corps : GIF Idle SpriteCollab ``mimikyu_idle_0..7.gif``.
Décor : sol aube de la map validée, cadrage zoomé.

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
GEN_FUMEE = HERE / "amas_fumee_calinerie_blanc_genere.png"

CROP = (486, 110, 598, 232)           # 112×110
SCALE = 6
PIEDS = (541, 178)
FX, FY = PIEDS[0] - CROP[0], PIEDS[1] - CROP[1]   # (55, 56)
P_CONV = (0, -44)                     # point de convergence, devant Mimikyu

SLEEVE = (26, 17, 44)
ARM_EDGE = (185, 85, 235)
ARM_IN = (96, 48, 168)
CLAW_FILL = (24, 15, 40)
CLAW_EDGE = (205, 95, 255)
OUT = (10, 8, 20)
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

rng_motes = np.random.default_rng(7)
MOTES = [(float(rng_motes.uniform(0, 112)), float(rng_motes.uniform(6, 100)),
          float(rng_motes.uniform(0, 6.28))) for _ in range(14)]


# ---------------------------------------------------------------- amas produit
def charger_amas() -> Image.Image:
    """Détoure l'amas produit du fond magenta (distance à la couleur du
    fond prise dans les coins, désenchevêtrement alpha), le réduit à
    la résolution du jeu et le postérise pour le grain pixel-art."""
    im = Image.open(GEN_FUMEE).convert("RGB")
    arr = np.asarray(im).astype(np.float32)
    coins = np.concatenate([arr[:14, :14].reshape(-1, 3), arr[:14, -14:].reshape(-1, 3),
                            arr[-14:, :14].reshape(-1, 3), arr[-14:, -14:].reshape(-1, 3)])
    bg = np.median(coins, axis=0)
    dist = np.sqrt(((arr - bg) ** 2).sum(axis=2))
    alpha = np.clip((dist - 25) * 1.9, 0, 255)
    a01 = np.clip(alpha / 255.0, 0.02, 1.0)
    fg = np.clip((arr - bg * (1 - a01[..., None])) / a01[..., None], 0, 255)
    rgba = np.dstack([fg.astype(np.uint8), alpha.astype(np.uint8)])
    rgba[alpha < 45, 3] = 0
    out = Image.fromarray(rgba, "RGBA")
    out = out.crop(out.getbbox())
    w = 44
    out = out.resize((w, max(8, round(out.height * w / out.width))), Image.LANCZOS)
    a = np.asarray(out).astype(np.int16)
    a[:, :, :3] = np.clip(np.round(a[:, :, :3] / 26) * 26, 0, 255)   # postérisation pixel
    a[a[:, :, 3] < 70, 3] = 0
    return Image.fromarray(a.astype(np.uint8), "RGBA")


AMAS = charger_amas()


def coller(img: Image.Image, layer: Image.Image, anc, cx: int, cy: int) -> None:
    x, y = cx - anc[0], cy - anc[1]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(img.width, x + layer.width), min(img.height, y + layer.height)
    if x1 <= x0 or y1 <= y0:
        return
    sub = layer.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    img.paste(sub, (x0, y0), sub)


def placer_amas(img: Image.Image, cx: int, cy: int, scale: float, rot: float, af: float) -> None:
    layer = AMAS.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else AMAS.copy()
    nw, nh = max(8, round(layer.width * scale)), max(8, round(layer.height * scale))
    layer = layer.resize((nw, nh), Image.BICUBIC)
    if af < 1.0:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * af)))
    coller(img, layer, (layer.width // 2, layer.height // 2), cx, cy)


# ---------------------------------------------------------------- divers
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


def draw_arm(d: ImageDraw.ImageDraw, base, ctrl, hand, wf: float) -> None:
    """Bras d'ombre de Mimikyu : ruban fuselé de l'épaule (base, DANS le
    sprite) à la main, bord magenta côté convexe, reflet central."""
    refx, refy = ctrl[0] - (base[0] + hand[0]) / 2, ctrl[1] - (base[1] + hand[1]) / 2
    pts = []
    for j in range(13):
        t = j / 12
        x = (1 - t) ** 2 * base[0] + 2 * (1 - t) * t * ctrl[0] + t * t * hand[0]
        y = (1 - t) ** 2 * base[1] + 2 * (1 - t) * t * ctrl[1] + t * t * hand[1]
        pts.append((x, y))
    left, right, outer, crest = [], [], [], []
    for j, (x, y) in enumerate(pts):
        t = j / 12
        jprev = pts[max(0, j - 1)]
        jnext = pts[min(12, j + 1)]
        txv, tyv = jnext[0] - jprev[0], jnext[1] - jprev[1]
        ln = math.hypot(txv, tyv) or 1.0
        nx, ny = -tyv / ln, txv / ln
        if nx * refx + ny * refy < 0:
            nx, ny = -nx, -ny
        w = (3.8 * (1 - t) + 1.3) * wf * (0.55 if j == 12 else 1.0)
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
        outer.append((x + nx * w * 0.92, y + ny * w * 0.92))
        crest.append((x - nx * w * 0.3, y - ny * w * 0.3))
    br = max(2.0, 3.6 * wf)
    d.ellipse([base[0] - br, base[1] - br * 0.8, base[0] + br, base[1] + br * 0.8], fill=SLEEVE)
    d.polygon(left + right[::-1], fill=SLEEVE)
    d.line(outer, fill=ARM_EDGE, width=1)
    d.line(crest, fill=ARM_IN, width=1)


def draw_mini_claw(d: ImageDraw.ImageDraw, hand, ang_deg: float, length: float) -> None:
    """Main griffue au bout du bras : 3 pointes fuselées dans la direction ang."""
    a0 = math.radians(ang_deg)
    for off in (-30, 0, 30):
        a = a0 + math.radians(off)
        ux, uy = math.cos(a), math.sin(a)
        px, py = -uy, ux
        L = length * (1 - abs(off) / 85)
        bw = 2.0 * (1 - abs(off) / 130) + 0.7
        tip = (hand[0] + ux * L, hand[1] + uy * L)
        d.polygon([(hand[0] + px * bw, hand[1] + py * bw),
                   (hand[0] - px * bw, hand[1] - py * bw), tip], fill=CLAW_FILL)
        d.line([(hand[0] + px * bw, hand[1] + py * bw), tip], fill=CLAW_EDGE, width=1)
    mx, my = hand[0] + math.cos(a0) * length, hand[1] + math.sin(a0) * length
    d.point((int(mx), int(my)), fill=CLAW_EDGE)


# ---------------------------------------------------------------- chorégraphie
FRAMES: list[dict] = []


def sgn_of(side: str) -> int:
    return -1 if side == "G" else 1


def F(label, direction, idle_f, dur, eye=(), sparkle=False, lunge=(0, 0), squash=(1.0, 1.0),
      arms=(), hands=(), cloud=None, bursts=(), shadow_r=12):
    FRAMES.append(dict(label=label, dir=direction, idle=idle_f, dur=dur, eye=list(eye),
                       sparkle=sparkle, lunge=lunge, squash=squash, shadow_r=shadow_r,
                       arms=list(arms), hands=list(hands), cloud=cloud, bursts=list(bursts)))


ARM_BASE_OFF = {"G": -8, "D": 8}     # racines des bras, dans la flaque sous le sprite


def ARM(side, hand, wf=1.0, sway=0):
    sg = sgn_of(side)
    bx = ARM_BASE_OFF[side]
    cx = (bx + hand[0]) // 2 + sg * 6
    cy = (-2 + hand[1]) // 2 - 3 + sway
    return (side, hand[0], hand[1], cx, cy, wf)


def arms_both(hl, hr, wf=1.0, sway=0):
    return [ARM("G", hl, wf, -sway), ARM("D", hr, wf, sway)]


# de face : étoiles dans les yeux
F("regard neutre", 0, 0, 170, eye=(1, 1))
F("les étoiles se dessinent", 0, 1, 120, eye=(3, 3))
F("ÉTOILES AUX YEUX !", 0, 2, 150, eye=(6, 6), sparkle=True, lunge=(0, 1), squash=(1.02, 0.98), shadow_r=13)
F("scintillement gauche", 0, 3, 120, eye=(6, 4), sparkle=True)
F("scintillement droite", 0, 0, 120, eye=(4, 6), sparkle=True)
F("éclat final des yeux", 0, 1, 170, eye=(6, 6), sparkle=True, lunge=(0, 1), shadow_r=13)
# retournement, dos au client
F("il se retourne", 1, 2, 110, eye=(4, 4))
F("profil, une étoile", 2, 3, 110, eye=(5,), sparkle=True)
F("dos 3/4", 3, 0, 110, lunge=(-1, 0))
F("dos au client", 4, 1, 130)
F("prêt à frapper", 4, 2, 140, lunge=(0, 1), squash=(1.04, 0.94))

# les deux bras d'ombre sortent de ses épaules (mains qui s'écartent)
for k in range(3):
    F(f"ses bras d'ombre sortent de lui ({k + 1}/3)", 4, k % 4, 115, lunge=(0, 1),
      squash=(1.06 + 0.02 * k, 0.95 - 0.03 * k), shadow_r=13 + k,
      arms=arms_both((-11 - 3 * k, -8 - 9 * k), (11 + 3 * k, -8 - 9 * k),
                     wf=0.8 + 0.1 * k, sway=k),
      hands=[("G", -160, 6 + k), ("D", -20, 6 + k)])
# les bras s'allongent devant lui, vers le point de convergence
for k, (hx, hy) in enumerate(((-16, -33), (-15, -37), (-13, -40))):
    F(f"les bras d'ombre s'allongent devant lui ({k + 1}/3)", 4, (k + 1) % 4, 110,
      lunge=(0, 1), squash=(1.09 - 0.02 * k, 0.90 + 0.02 * k), shadow_r=15,
      arms=arms_both((hx, hy), (-hx, hy), wf=1.0, sway=1 - k),
      hands=[("G", -155, 7), ("D", -25, 7)])


def strike(side, c_from, c_to, label):
    sg = sgn_of(side)
    other = "D" if side == "G" else "G"
    og = sgn_of(other)
    ang_hit = 15 if side == "G" else 165     # la griffe pointe vers le point
    ang_idle = -155 if side == "G" else -25
    hit_hand = (sg * 9, -43)
    hold_hand = (og * 14, -38)
    F(f"{label} : FRAPPE le point !", 4, len(FRAMES) % 4, 150, lunge=(sg * 2, 2),
      squash=(0.95, 1.06), shadow_r=16,
      arms=[ARM(side, hit_hand, 1.05, -2), ARM(other, hold_hand, 0.95, 2)],
      hands=[(side, ang_hit, 10), (other, ang_idle, 7)],
      cloud=(c_to, -sg * 5, 0.98), bursts=[(0, -45, 5)])
    F(f"{label} : la fumée gonfle…", 4, len(FRAMES) % 4, 115, lunge=(sg, 1),
      squash=(1.0, 1.0), shadow_r=15,
      arms=[ARM(side, (sg * 14, -38), 1.0, 1), ARM(other, hold_hand, 0.95, -1)],
      hands=[(side, ang_idle, 8), (other, ang_idle, 7)],
      cloud=(c_to, sg * 3, 0.92), bursts=[(3, -46, 3)])


strike("G", 0.45, 0.62, "son bras gauche")
strike("D", 0.62, 0.78, "son bras droit")
strike("G", 0.78, 0.95, "son bras gauche, 2e rafale")
strike("D", 0.95, 1.12, "son bras droit, 2e rafale")

# finale : les deux bras frappent le point ensemble, deux fois
def double_frame(label, dur, hands_pos, cloud, bursts, squash, lunge):
    F(label, 4, len(FRAMES) % 4, dur, lunge=lunge, squash=squash, shadow_r=16,
      arms=arms_both(hands_pos[0], hands_pos[1], wf=1.05, sway=1),
      hands=[("G", 15, 10), ("D", 165, 10)], cloud=cloud, bursts=bursts)


double_frame("LES DEUX BRAS frappent le point ensemble !", 165,
             ((-6, -42), (6, -42)), (1.22, -6, 1.0),
             [(0, -45, 6), (-8, -42, 4), (8, -42, 4)], (0.93, 1.09), (0, 2))
F("la fumée déborde du point…", 4, len(FRAMES) % 4, 115, lunge=(0, 1), squash=(1.0, 1.0),
  shadow_r=15, arms=arms_both((-14, -38), (14, -38), wf=1.0, sway=-1),
  hands=[("G", -155, 8), ("D", -25, 8)], cloud=(1.18, 3, 0.92), bursts=[(-3, -46, 3)])
double_frame("LES DEUX BRAS frappent encore !", 170,
             ((-6, -42), (6, -42)), (1.30, -10, 1.0),
             [(0, -45, 6), (-8, -43, 4), (8, -43, 4)], (0.93, 1.09), (0, 2))
F("les bras tiennent, tremblants", 4, len(FRAMES) % 4, 130, lunge=(0, 1), squash=(1.02, 0.97),
  shadow_r=15, arms=arms_both((-13, -39), (13, -39), wf=1.0, sway=2),
  hands=[("G", -150, 8), ("D", -30, 8)], cloud=(1.15, 0, 0.85))
F("les bras commencent à rentrer", 4, len(FRAMES) % 4, 120, lunge=(0, 1), squash=(1.04, 0.94),
  shadow_r=14, arms=arms_both((-11, -27), (11, -27), wf=0.9, sway=0),
  hands=[("G", -160, 7), ("D", -20, 7)], cloud=(0.95, 2, 0.7))

# rétraction des bras dans le corps, la fumée se dissipe
for k, (hx, hy, wf, csc, caf) in enumerate(((-13, -18, 0.85, 0.70, 0.45), (-10, -8, 0.75, 0.45, 0.25), (-8, -3, 0.7, 0.0, 0.0))):
    F("les bras d'ombre rentrent dans son corps" if k < 2 else "les bras ont disparu dans le sprite",
      4, (k + 2) % 4, 125, lunge=(0, 1), squash=(1.04 - 0.01 * k, 0.95 + 0.01 * k),
      shadow_r=13,
      arms=arms_both((hx, hy), (-hx, hy), wf=wf, sway=0),
      hands=[("G", -160, 6), ("D", -20, 6)] if k < 2 else [],
      cloud=(csc, 0, caf) if csc > 0 else None)
F("dos, l'ombre refermée sous lui", 4, 1, 150, squash=(1.02, 0.97), shadow_r=12)
F("dos, calme (il a fini)", 4, 2, 260, shadow_r=12)


# ---------------------------------------------------------------- rendu
def frame(idx: int, sp: dict) -> Image.Image:
    img = Image.open(SOL_AUBE).convert("RGBA").crop(CROP)
    jx, jy = sp["lunge"]
    sx, sy = sp["squash"]
    direction = sp["dir"]

    # aura violette sous Mimikyu : flaque d'ombre + halo + vrilles —
    # c'est DE LÀ que partent les bras (racines dans la flaque, sous le sprite)
    aura = 1.0 if (sp["arms"] or sp["cloud"] is not None) else (0.55 if sp["sparkle"] else 0.3)
    sr = sp["shadow_r"]
    glayer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glayer, "RGBA")
    for k in range(2):
        hr = sr * (1.55 - 0.25 * k)
        gd.ellipse([FX + jx - hr, FY + jy + 2 - hr * 0.38, FX + jx + hr, FY + jy + 2 + hr * 0.38],
                   fill=(150, 60, 220, int(17 * aura)))
    if aura > 0.4:
        for i, frac in enumerate((-1.0, -0.6, -0.25, 0.0, 0.25, 0.6, 1.0)):
            L = 11 * aura * (0.75 + 0.25 * math.sin(i * 2.3 + idx * 0.05))
            x0 = FX + jx + frac * sr * 0.72
            y0 = FY + jy + 2 + abs(frac) * sr * 0.16
            x1 = x0 + frac * L
            y1 = FY + jy + 3 + abs(frac) * sr * 0.2 + (2 if i % 2 else 4)
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + (2 if i % 2 else -1)
            gd.line([(x0, y0), (mx, my), (x1, y1)], fill=(18, 12, 30, int(150 * aura)), width=2)
            gd.point((int(x1), int(y1)), fill=(200, 120, 255, int(170 * aura)))
    gd.ellipse([FX + jx - sr, FY + jy + 2 - sr * 0.3, FX + jx + sr, FY + jy + 2 + sr * 0.3],
               fill=(14, 9, 22, int(180 + 60 * aura)))
    img.alpha_composite(glayer)
    d = ImageDraw.Draw(img)

    def arm_base(side):
        return (FX + jx + round(ARM_BASE_OFF[side] * sx), FY + jy + round(-2 * sy))

    # bras d'ombre : dessinés AVANT le sprite, bases dans le corps → soudés
    for (side, hx, hy, cx, cy, wf) in sp["arms"]:
        draw_arm(d, arm_base(side), (FX + cx, FY + cy), (FX + hx, FY + hy), wf)
    # amas de fumée produit au point de convergence (derrière les griffes)
    if sp["cloud"] is not None:
        csc, crot, caf = sp["cloud"]
        if caf > 0.02 and csc > 0.02:
            placer_amas(img, FX + P_CONV[0], FY + P_CONV[1], csc, crot, caf)
    d = ImageDraw.Draw(img)
    # mains griffues au bout des bras (par-dessus la fumée : elles la frappent)
    for (side, ang, length) in sp["hands"]:
        match = [a for a in sp["arms"] if a[0] == side]
        if match:
            _, hx, hy, _cx, _cy, _wf = match[0]
            draw_mini_claw(d, (FX + hx, FY + hy), ang, length)

    # Mimikyu (squash & stretch, ancré bbox bas)
    sprite0 = idle(direction, sp["idle"]).resize(
        (max(4, round(32 * sx)), max(4, round(48 * sy))), Image.NEAREST)
    bb = sprite0.getbbox()
    if bb:
        paste_x = FX + jx - (bb[0] + bb[2]) // 2
        paste_y = FY + jy - bb[3]
    else:
        paste_x, paste_y = FX - 16 + jx, FY - 48 + jy
    coller(img, sprite0, (0, 0), paste_x, paste_y)

    # soudure visible des épaules (par-dessus le sprite : les bras naissent de lui)
    d = ImageDraw.Draw(img)
    if sp["arms"]:
        for (side, *_rest) in sp["arms"]:
            shx, shy = arm_base(side)
            d.ellipse([shx - 3, shy - 2, shx + 3, shy + 2], fill=SLEEVE)
            d.point((shx, shy - 2), fill=ARM_EDGE)

    # lueur de l'aura sur le bas du corps
    if aura > 0.05:
        arr = np.asarray(sprite0).copy()
        hh = arr.shape[0]
        yy = np.arange(hh)[:, None]
        mask = (arr[:, :, 3] > 0) & (yy > hh * 0.55)
        bb2 = 0.38 * aura
        purple = np.array([150, 80, 230], dtype=np.float32)
        arr[mask, :3] = (arr[mask, :3].astype(np.float32) * (1 - bb2) + purple * bb2).astype(np.uint8)
        coller(img, Image.fromarray(arr, "RGBA"), (0, 0), paste_x, paste_y)
        d = ImageDraw.Draw(img)
    # étoiles dans les yeux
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
    # bursts d'étoiles au point de convergence (la fumée est produite, les étoiles claquent)
    for k, (bdx, bdy, br) in enumerate(sp["bursts"]):
        impact_star(d, FX + bdx - 6, FY + bdy - 8, br, pink=(idx + k) % 2 == 0)
        impact_star(d, FX + bdx + 7, FY + bdy - 13, max(2, br - 2), pink=(idx + k) % 2 == 1)
        d.line([(FX + bdx - 3, FY + bdy), (FX + bdx + 3, FY + bdy)], fill=(255, 255, 240), width=1)
        d.line([(FX + bdx, FY + bdy - 3), (FX + bdx, FY + bdy + 3)], fill=(255, 255, 240), width=1)
        rng = np.random.default_rng(idx * 17 + k * 5 + 3)
        for _ in range(6):
            gx = FX + bdx + int(rng.integers(-14, 15))
            gy = FY + bdy + int(rng.integers(-10, 9))
            d.point((gx, gy), fill=WISP)

    # poussières ambiantes
    motes = Image.new("RGBA", img.size, (0, 0, 0, 0))
    md = ImageDraw.Draw(motes)
    for (x0, y0, ph) in MOTES:
        mx = int((x0 + idx * 1.6) % 112)
        my = int(y0 + math.sin(idx * 0.25 + ph) * 2.0)
        md.point((mx, my), fill=(255, 236, 200, 55))
    img.alpha_composite(motes)

    return img.resize((img.width * SCALE, img.height * SCALE), Image.NEAREST)


def main() -> None:
    frames = [frame(i, s) for i, s in enumerate(FRAMES)]
    out = HERE / "apercu_mimiqui_griffes_ombre.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:],
                   duration=[s["dur"] for s in FRAMES], loop=0, disposal=2, optimize=False)
    print(f"GIF : {out.name} ({len(frames)} frames, {sum(s['dur'] for s in FRAMES)} ms)")

    fdir = HERE / "frames_v8"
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
        "sujet": "Mimikyu refait de zéro : étoiles dans les yeux, retournement, ses deux bras d'ombre partent de l'aura violette sous lui, s'allongent devant lui et martèlent un point où éclate l'amas de fumée blanche produit style Câlinerie",
        "livraison": "aperçu seul : GIF + planche + frames_v8/ + manifeste ; rien n'est installé (ni jeu, ni éditeur, ni catalogue)",
        "bras_origine": "les deux bras d'ombre partent EN DESSOUS de Mimikyu, dans l'aura violette au sol (flaque d'ombre + halo violet + vrilles rampantes restaurés de la v3) : racines à (±8,-2 rel. pieds) dans la flaque, soudées sous le sprite — aucun interstice ; teinte violette du bas du corps par la lueur",
        "amas_genere": "amas_fumee_calinerie_blanc_genere.png produit par le outil de production du projet d'après la capture Câlinerie de l'utilisateur (uploads/image-40.png, Play Rough Sword/Shield) : grosses bouffées rondes blanches/crème lumineuses + étoiles jaunes ; détouré du fond magenta, postérisé, réduit à 44px ; animé au point de convergence (grossit à chaque frappe 0.45→1.3, rotation ±10°, dissipation)",
        "design_calinerie": "Câlinerie/Play Rough des jeux (capture utilisateur) : nuage de fumée BLANche/crème en bouffées rondes éclatant avec des étoiles jaunes — repris tel quel pour l'amas, retombées étoilées roses/jaunes produites par code au point de convergence",
        "choregraphie": [s["label"] for s in FRAMES],
        "frames": len(FRAMES),
        "durees_ms": [s["dur"] for s in FRAMES],
        "integration_possible": "rejouer frames_v8/ en banque .dir avec ancrage aux épaules du lanceur ; amas produit réutilisable tel quel comme sprite d'impact",
    }
    (HERE / "manifeste.json").write_text(json.dumps(manifeste, ensure_ascii=False, indent=2), encoding="utf-8")
    print("manifeste.json écrit")


if __name__ == "__main__":
    main()
