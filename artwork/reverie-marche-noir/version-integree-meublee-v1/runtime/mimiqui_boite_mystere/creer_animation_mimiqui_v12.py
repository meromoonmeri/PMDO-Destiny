#!/usr/bin/env python3
"""Animation Mimiqui v12 — méthode « capacités signature » de l'ancien agent
(PIL + numpy + scipy/OpenCV + ffmpeg), refaite pour un rendu propre.

Ce qui change vs v8 :
  - Rendu SURSAMPLÉ ×3 (336×366) : les effets sont dessinés lisses
    (gradients, flous gaussiens scipy/OpenCV), le sol et le sprite
    restent en pixels nets, puis upscale final ×2 plus proche — fini
    l'effet « mixel » de la postérisation.
  - Bras d'ombre texturés Shadow Claw (palette PMD d'après
    Shadow_Claw.dir : (26,14,48) → (64,32,160), reflet (120,60,200),
    liseré magenta) : rubans en couches (halo flouté dessous, corps
    dégradé, reflet central) terminés par des mains à 3 lames courbes
    Shadow Claw. Ils partent de l'aura violette SOUS Mimikyu
    (flaque + halo + vrilles), racines soudées à la flaque.
  - FUMÉE GOOFY VRAIMENT ANIMÉE : système de particules de bouffées
    molles (cercles flous crème/blanc, satellites en orbite lente)
    qui naissent à chaque frappe au point de convergence, gonflent
    avec un rebond élastique (ease-out-back + wobble), dérivent vers
    le haut et se dissipent — autour de l'amas blanc produit
    (amas_fumee_calinerie_blanc_genere.png, lisse, sans postérisation)
    qui pulse (échelle/rotation oscillantes).
  - Étoiles d'impact comme particules scintillantes (naissance,
    éclat, déclin), halo d'aura flouté.

Chorégraphie : étoiles dans les yeux → retournement dos au client →
l'aura violette s'étend, les deux bras d'ombre jaillissent de la
flaque sous lui → s'allongent devant lui → rafales alternées au point
de convergence (la fumée goofy naît et grossit à chaque frappe) →
double frappe des deux bras → les bras rentrent dans l'aura.

Livraison : aperçu seul (GIF + MP4 ffmpeg + planche + frames +
manifeste). Rien n'est installé dans le jeu.
"""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
EC = HERE.parents[1] / "editeur-complet"
SRC_POKEMON = EC / "assets" / "pokemon"
SOL_AUBE = (HERE.parents[2] / "version-validee-ambiances-vides"
            / "ambiances" / "reverie_marche_noir_aube.png")
GEN_FUMEE = HERE / "amas_fumee_calinerie_blanc_genere.png"
GEN_BRAS = HERE / "bras_ombre_mimiqui_genere.png"

CROP = (486, 110, 598, 232)           # 112×122 natif
SS = 3                                # suréchantillonnage des effets
W, H = (CROP[2] - CROP[0]) * SS, (CROP[3] - CROP[1]) * SS   # 336×366
OUT_W, OUT_H = W * 2, H * 2           # 672×732 final
PIEDS = (541, 178)
FX, FY = PIEDS[0] - CROP[0], PIEDS[1] - CROP[1]   # (55, 68) natif
P_CONV = (0, -44)                     # point de convergence devant lui (natif)

# palette Shadow Claw PMD (base/Content/Particle/Shadow_Claw.dir)
CLAW_D = (26, 14, 48)
CLAW_M = (46, 26, 84)
CLAW_REF = (64, 32, 160)
CLAW_HI = (150, 80, 220)
CLAW_EDGE = (205, 95, 255)
CLAW_TIP = (14, 8, 28)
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
MOTES = [(float(rng_motes.uniform(0, 112)), float(rng_motes.uniform(6, 112)),
          float(rng_motes.uniform(0, 6.28))) for _ in range(14)]


def S(x: float) -> float:
    return x * SS


def pt(x: float, y: float):
    return (S(FX + x), S(FY + y))


def blur_layer(layer: Image.Image, sigma: float) -> Image.Image:
    arr = cv2.GaussianBlur(np.asarray(layer), (0, 0), sigmaX=sigma)
    return Image.fromarray(arr, "RGBA")


def coller(img: Image.Image, layer: Image.Image, anc, cx: int, cy: int) -> None:
    x, y = cx - anc[0], cy - anc[1]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(img.width, x + layer.width), min(img.height, y + layer.height)
    if x1 <= x0 or y1 <= y0:
        return
    sub = layer.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    img.paste(sub, (x0, y0), sub)


# ---------------------------------------------------------------- amas produit (lisse)
def charger_amas() -> Image.Image:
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
    out = Image.fromarray(rgba, "RGBA").crop(Image.fromarray(rgba, "RGBA").getbbox())
    w = 150                                    # suréchantillonné, AUCUNE postérisation
    return out.resize((w, max(12, round(out.height * w / out.width))), Image.LANCZOS)


AMAS = charger_amas()


def placer_amas(img: Image.Image, scale: float, rot: float, af: float) -> None:
    layer = AMAS.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else AMAS.copy()
    nw, nh = max(10, round(layer.width * scale)), max(10, round(layer.height * scale))
    layer = layer.resize((nw, nh), Image.BICUBIC)
    if af < 1.0:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * af)))
    cx, cy = pt(P_CONV[0], P_CONV[1])
    coller(img, layer, (layer.width // 2, layer.height // 2), int(cx), int(cy))




# ---------------------------------------------------------------- bras produits
def charger_bras():
    """Bras d'ombre produit (références utilisateur) : détouré du fond
    magenta, réduit en suréchantillonnage. Retourne (gauche, droite
    flippée, ancrages racine, longueur native de référence)."""
    im = Image.open(GEN_BRAS).convert("RGB")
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
    h = 170
    out = out.resize((max(8, round(out.width * h / out.height)), h), Image.LANCZOS)
    a = np.asarray(out)
    ys, xs = np.where(a[:, :, 3] > 40)
    ymax = int(ys.max())
    ax = int(xs[ys >= ymax - 2].mean())
    anc_g = (ax, ymax)
    anc_d = (out.width - 1 - ax, ymax)
    return out, out.transpose(Image.FLIP_LEFT_RIGHT), anc_g, anc_d, out.height / SS


BRAS_G, BRAS_D, ANC_G, ANC_D, BRAS_LEN_NATIF = charger_bras()


def _transforme_bras(tex, anc0, ang, lsc, thick):
    """Rotation depuis la verticale + étirement longueur/épaisseur."""
    marque = Image.new("L", tex.size, 0)
    ImageDraw.Draw(marque).ellipse([anc0[0] - 2, anc0[1] - 2, anc0[0] + 2, anc0[1] + 2], fill=255)
    t = tex.rotate(-ang, resample=Image.BICUBIC, expand=True)
    m = marque.rotate(-ang, resample=Image.NEAREST, expand=True)
    ys, xs = np.where(np.asarray(m) >= 128)
    anc_r = (float(xs.mean()), float(ys.mean())) if len(xs) else (t.width / 2, t.height)
    rw, rh = t.width, t.height
    nw, nh = max(6, round(rw * thick)), max(6, round(rh * lsc))
    t = t.resize((nw, nh), Image.BICUBIC)
    return t, (anc_r[0] * nw / rw, anc_r[1] * nh / rh)


def _revele(tex, anc0, mat):
    """Révélation progressive de la racine (sous le déguisement) vers la
    pointe : mat=0 rien, mat=1 bras entier. Même rampe dans les deux sens
    (matérialisation 0->1, dématérialisation 1->0, la pointe se défait
    en premier). Fantôme doux aux extrêmes."""
    arr = np.asarray(tex).astype(np.float32)
    h = tex.height
    yy = np.arange(h)[:, None]
    t = np.clip((anc0[1] - yy) / max(anc0[1], 1), 0.0, 1.0)
    rampe = np.clip((mat - t) * 5.0 + 1.0, 0.0, 1.0)
    rampe = np.where(yy > anc0[1], 1.0, rampe)
    global_f = min(1.0, 0.7 + 0.5 * mat)
    arr[:, :, 3] *= rampe * global_f
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def placer_bras(img, side, base_pt, ang, lsc, thick, mat=1.0):
    if mat <= 0.01:
        return
    tex, anc0 = (BRAS_G, ANC_G) if side == "G" else (BRAS_D, ANC_D)
    tex = _revele(tex, anc0, mat)
    layer, anc = _transforme_bras(tex, anc0, ang, lsc, thick)
    anc = (int(round(anc[0])), int(round(anc[1])))
    glow = blur_layer(layer, 2.5)
    glow.putalpha(glow.getchannel("A").point(lambda v: int(v * 0.75)))
    coller(img, glow, anc, int(base_pt[0]), int(base_pt[1]))
    coller(img, layer, anc, int(base_pt[0]), int(base_pt[1]))


# ---------------------------------------------------------------- divers
def idle(direction: int, frame: int) -> Image.Image:
    im = Image.open(SRC_POKEMON / f"mimikyu_idle_{direction}.gif")
    im.seek(frame % im.n_frames)
    return im.convert("RGBA")


def eye_star(d: ImageDraw.ImageDraw, cx: float, cy: float, r: int) -> None:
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


def star_poly(cx: float, cy: float, r: float):
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        rr2 = r if i % 2 == 0 else r * 0.48
        pts.append((cx + rr2 * math.cos(a), cy + rr2 * math.sin(a)))
    return pts


def _bez(p0, p1, p2, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])


def _ribbon(d, base, ctrl, hand, wf, fills):
    """Ruban fuselé en couches (texture Shadow Claw) : à chaque passe,
    un polygone plus étroit décalé vers le côté convexe (reflet)."""
    refx, refy = ctrl[0] - (base[0] + hand[0]) / 2, ctrl[1] - (base[1] + hand[1]) / 2
    pts = [_bez(base, ctrl, hand, j / 14) for j in range(15)]
    for scale_w, off_frac, col in fills:
        left, right = [], []
        for j, (x, y) in enumerate(pts):
            t = j / 14
            jprev = pts[max(0, j - 1)]
            jnext = pts[min(14, j + 1)]
            txv, tyv = jnext[0] - jprev[0], jnext[1] - jprev[1]
            ln = math.hypot(txv, tyv) or 1.0
            nx, ny = -tyv / ln, txv / ln
            if nx * refx + ny * refy < 0:
                nx, ny = -nx, -ny
            w = (3.2 * (1 - t) + 1.1) * wf * SS * scale_w * (0.55 if j == 14 else 1.0)
            ox, oy = nx * w * off_frac, ny * w * off_frac
            left.append((x + ox + nx * w, y + oy + ny * w))
            right.append((x + ox - nx * w, y + oy - ny * w))
        d.polygon(left + right[::-1], fill=col)


def draw_shadow_arm(d, base, ctrl, hand, wf):
    """Bras d'ombre Shadow Claw : corps violet dégradé + reflet + liseré."""
    _ribbon(d, base, ctrl, hand, wf, [
        (1.00, 0.0, CLAW_M + (255,)),
        (0.55, 0.18, CLAW_REF + (255,)),
        (0.22, 0.30, CLAW_HI + (255,)),
    ])
    br = 3.4 * wf * SS
    d.ellipse([base[0] - br, base[1] - br * 0.8, base[0] + br, base[1] + br * 0.8],
              fill=CLAW_D + (255,))


def draw_shadow_claw_hand(d, hand, ang_deg, length_nat):
    """Main griffue Shadow Claw : 3 lames courbes fuselées texturées."""
    a0 = math.radians(ang_deg)
    L = length_nat * SS
    for off in (-30, 0, 30):
        a = a0 + math.radians(off)
        ux, uy = math.cos(a), math.sin(a)
        px, py = -uy, ux
        bend = 2.6 * SS * (1 if off >= 0 else -1)
        tip = (hand[0] + ux * L * (1 - abs(off) / 90), hand[1] + uy * L * (1 - abs(off) / 90))
        ctrl = (hand[0] + ux * L * 0.5 + px * bend, hand[1] + uy * L * 0.5 + py * bend)
        _ribbon(d, hand, ctrl, tip, 0.62, [
            (1.00, 0.0, CLAW_D + (255,)),
            (0.45, 0.15, CLAW_REF + (255,)),
        ])
        d.line([tip, (tip[0] - ux * 2 * SS, tip[1] - uy * 2 * SS)], fill=CLAW_EDGE, width=max(1, SS - 1))


# ---------------------------------------------------------------- chorégraphie
FRAMES: list[dict] = []


def sgn_of(side: str) -> int:
    return -1 if side == "G" else 1


def F(label, direction, idle_f, dur, eye=(), sparkle=False, lunge=(0, 0), squash=(1.0, 1.0),
      arms=(), hands=(), cloud=None, spawn=0, shadow_r=13, ooze=0.0, wisp=0):
    FRAMES.append(dict(label=label, dir=direction, idle=idle_f, dur=dur, eye=list(eye),
                       sparkle=sparkle, lunge=lunge, squash=squash, shadow_r=shadow_r,
                       arms=list(arms), hands=list(hands), cloud=cloud, spawn=spawn,
                       ooze=ooze, wisp=wisp))


ARM_BASE_OFF = {"G": -6, "D": 6}     # racines des bras : ourlet AVANT du déguisement (bas du costume)
ARM_BASE_Y = -1    # raccord VISIBLE sur l'ourlet, jamais masqué derrière le sprite


def ARM(side, hand, wf=1.0, sway=0, mat=1.0):
    bx = ARM_BASE_OFF[side]
    dx, dy = hand[0] - bx, hand[1] - ARM_BASE_Y
    ang = math.degrees(math.atan2(dx, -dy))
    lsc = math.hypot(dx, dy) / BRAS_LEN_NATIF * 1.18
    return (side, ang, lsc, wf, mat)


def arms_both(hl, hr, wf=1.0, sway=0, mat=1.0):
    return [ARM("G", hl, wf, -sway, mat), ARM("D", hr, wf, sway, mat)]


F("regard neutre", 0, 0, 170, eye=(1, 1))
F("les étoiles se dessinent", 0, 1, 120, eye=(3, 3))
F("ÉTOILES AUX YEUX !", 0, 2, 150, eye=(6, 6), sparkle=True, lunge=(0, 1), squash=(1.02, 0.98), shadow_r=14)
F("scintillement gauche", 0, 3, 120, eye=(6, 4), sparkle=True)
F("scintillement droite", 0, 0, 120, eye=(4, 6), sparkle=True)
F("éclat final des yeux", 0, 1, 170, eye=(6, 6), sparkle=True, lunge=(0, 1), shadow_r=14)
F("il se retourne", 1, 2, 110, eye=(4, 4))
F("profil, une étoile", 2, 3, 110, eye=(5,), sparkle=True)
F("dos 3/4", 3, 0, 110, lunge=(-1, 0))
F("dos au client", 4, 1, 130)
F("prêt à frapper, l'ombre remue sous le costume", 4, 2, 140, lunge=(0, 1), squash=(1.04, 0.94), ooze=0.3, wisp=4)

F("l'ombre se rassemble SOUS son déguisement…", 4, 2, 150, lunge=(0, 1),
  squash=(1.05, 0.95), shadow_r=14, ooze=0.45, wisp=7)
F("l'ombre gonfle sous le costume…", 4, 3, 140, lunge=(0, 1),
  squash=(1.08, 0.92), shadow_r=15, ooze=0.8, wisp=7)
F("les bras percent SOUS le déguisement !", 4, 0, 150, lunge=(0, 2),
  squash=(1.07, 0.94), shadow_r=16, ooze=1.0, wisp=5,
  arms=[ARM("G", (-16, -27), 0.85, mat=0.55), ARM("D", (16, -27), 0.85, mat=0.55)])
F("les bras se matérialisent hors du costume…", 4, 1, 140, lunge=(0, 2),
  squash=(1.05, 0.96), shadow_r=16, ooze=1.0, wisp=4,
  arms=[ARM("G", (-14, -35), 0.95, mat=0.85), ARM("D", (14, -35), 0.95, mat=0.85)])
F("les bras ont pris forme devant lui", 4, 2, 130, lunge=(0, 1),
  squash=(1.02, 0.98), shadow_r=16, ooze=1.0,
  arms=arms_both((-12, -38), (12, -38), wf=1.0))
for k, (hx, hy) in enumerate(((-13, -41), (-10, -43))):
    F(f"les bras s'allongent devant lui ({k + 1}/2)", 4, (k + 3) % 4, 115,
      lunge=(0, 1), squash=(1.04, 0.97), shadow_r=16, ooze=1.0,
      arms=arms_both((hx, hy), (-hx, hy), wf=1.0, sway=1 - k))


def strike(side, c_to, label, spawn=9):
    sg = sgn_of(side)
    other = "D" if side == "G" else "G"
    og = sgn_of(other)
    ang_hit = 15 if side == "G" else 165
    ang_idle = -155 if side == "G" else -25
    F(f"{label} : FRAPPE le point !", 4, len(FRAMES) % 4, 150, lunge=(sg * 2, 2),
      squash=(0.95, 1.06), shadow_r=17,
      arms=[ARM(side, (sg * 7, -43), 1.05, -2), ARM(other, (og * 17, -30), 0.95, 2)],
      hands=[(side, ang_hit, 12), (other, ang_idle, 8)],
      cloud=(c_to, -sg * 5, 0.98), spawn=spawn)
    F(f"{label} : la fumée gonfle…", 4, len(FRAMES) % 4, 115, lunge=(sg, 1),
      squash=(1.0, 1.0), shadow_r=16,
      arms=[ARM(side, (sg * 14, -38), 1.0, 1), ARM(other, (og * 14, -38), 0.95, -1)],
      hands=[(side, ang_idle, 9), (other, ang_idle, 8)],
      cloud=(c_to, sg * 3, 0.92), spawn=4)


strike("G", 0.62, "son bras gauche")
strike("D", 0.78, "son bras droit")
strike("G", 0.95, "son bras gauche, 2e rafale")
strike("D", 1.12, "son bras droit, 2e rafale")


def double_frame(label, dur, cloud, spawn):
    F(label, 4, len(FRAMES) % 4, dur, lunge=(0, 2), squash=(0.93, 1.09), shadow_r=17,
      arms=arms_both((-6, -42), (6, -42), wf=1.05, sway=1),
      hands=[("G", 15, 12), ("D", 165, 12)], cloud=cloud, spawn=spawn)


double_frame("LES DEUX BRAS frappent le point ensemble !", 165, (1.22, -6, 1.0), 14)
F("la fumée déborde du point…", 4, len(FRAMES) % 4, 115, lunge=(0, 1), squash=(1.0, 1.0),
  shadow_r=16, arms=arms_both((-14, -38), (14, -38), wf=1.0, sway=-1),
  hands=[("G", -155, 9), ("D", -25, 9)], cloud=(1.18, 3, 0.92), spawn=5)
double_frame("LES DEUX BRAS frappent encore !", 170, (1.30, -10, 1.0), 16)
F("les bras tiennent, tremblants", 4, len(FRAMES) % 4, 130, lunge=(0, 1), squash=(1.02, 0.97),
  shadow_r=16, arms=arms_both((-13, -39), (13, -39), wf=1.0, sway=2),
  hands=[("G", -150, 9), ("D", -30, 9)], cloud=(1.15, 0, 0.85), spawn=4)
F("les bras palissent, la fumée les ronge…", 4, len(FRAMES) % 4, 130, lunge=(0, 1),
  squash=(1.03, 0.95), shadow_r=15, ooze=1.0, wisp=5, spawn=4,
  arms=[ARM("G", (-8, -42), 1.0, mat=0.78), ARM("D", (8, -42), 1.0, mat=0.78)],
  cloud=(1.05, 0, 0.8))
F("les bras se défont en volutes sombres…", 4, (len(FRAMES) + 1) % 4, 135, lunge=(0, 1),
  squash=(1.05, 0.94), shadow_r=15, ooze=0.9, wisp=6,
  arms=[ARM("G", (-11, -34), 0.95, mat=0.5), ARM("D", (11, -34), 0.95, mat=0.5)],
  cloud=(0.65, 0, 0.4))
F("les bras rentrent sous le déguisement…", 4, (len(FRAMES) + 2) % 4, 135, lunge=(0, 1),
  squash=(1.06, 0.93), shadow_r=14, ooze=0.8, wisp=5,
  arms=[ARM("G", (-9, -24), 0.85, mat=0.3), ARM("D", (9, -24), 0.85, mat=0.3)],
  cloud=(0.4, 0, 0.15))
F("plus que l'ombre sous le costume…", 4, (len(FRAMES) + 3) % 4, 140, lunge=(0, 1),
  squash=(1.04, 0.94), shadow_r=14, ooze=0.55, wisp=4,
  arms=[ARM("G", (-7, -10), 0.8, mat=0.2), ARM("D", (7, -10), 0.8, mat=0.2)])
F("tout est rentré sous le déguisement, l'aura se referme", 4, 1, 150,
  squash=(1.02, 0.97), shadow_r=13, ooze=0.3, wisp=3)
F("dos, calme (il a fini)", 4, 2, 260, shadow_r=13)


# ---------------------------------------------------------------- fumée goofy (particules)
def ease_out_back(t: float) -> float:
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


class Puff:
    __slots__ = ("x", "y", "vx", "vy", "r0", "age", "life", "phase")

    def __init__(self, rng):
        ang = rng.uniform(0, 6.283)
        spd = rng.uniform(0.6, 2.4)
        self.x = P_CONV[0] + rng.uniform(-4, 4)
        self.y = P_CONV[1] + rng.uniform(-3, 3)
        self.vx = math.cos(ang) * spd
        self.vy = math.sin(ang) * spd * 0.6 - rng.uniform(0.2, 0.9)
        self.r0 = rng.uniform(3.2, 5.8)
        self.age = 0
        self.life = rng.uniform(15, 23)
        self.phase = rng.uniform(0, 6.28)

    def step(self):
        self.age += 1
        self.vx *= 0.93
        self.vy = self.vy * 0.94 - 0.045
        self.x += self.vx
        self.y += self.vy

    def state(self):
        t = self.age / self.life
        grow = ease_out_back(min(1.0, self.age / 9.0))
        r = self.r0 * (0.35 + 1.9 * grow) * (1 + 0.16 * math.sin(self.age * 0.9 + self.phase))
        alpha = int(238 * (1 - t) ** 1.25 * min(1.0, self.age / 2.5))
        return r, alpha


class Spark:
    __slots__ = ("x", "y", "vx", "vy", "age", "life", "r0", "pink", "phase")

    def __init__(self, rng):
        ang = rng.uniform(0, 6.283)
        spd = rng.uniform(1.0, 3.0)
        self.x = P_CONV[0] + rng.uniform(-3, 3)
        self.y = P_CONV[1] + rng.uniform(-3, 3)
        self.vx = math.cos(ang) * spd
        self.vy = math.sin(ang) * spd * 0.6 - 0.4
        self.age = 0
        self.life = rng.uniform(6, 10)
        self.r0 = rng.uniform(3.2, 5.6)
        self.pink = rng.random() < 0.5
        self.phase = rng.uniform(0, 6.28)

    def step(self):
        self.age += 1
        self.vx *= 0.9
        self.vy = self.vy * 0.92 - 0.05
        self.x += self.vx
        self.y += self.vy


# ---------------------------------------------------------------- rendu


class Wisp:
    """Volute d'ombre violette née dans l'aura au sol, qui spirale vers
    l'ourlet du déguisement (matérialisation) — même trajet retourné
    pendant la dématérialisation."""
    __slots__ = ("sx", "sy", "tx", "ty", "x", "y", "age", "life", "r0", "phase")

    def __init__(self, rng):
        side = -1 if rng.random() < 0.5 else 1
        self.sx = side * rng.uniform(9, 20)
        self.sy = rng.uniform(2, 7)
        self.tx = side * 6
        self.ty = -1
        self.x, self.y = self.sx, self.sy
        self.age = 0
        self.life = rng.uniform(12, 18)
        self.r0 = rng.uniform(2.0, 3.4)
        self.phase = rng.uniform(0, 6.28)

    def step(self):
        self.age += 1
        t = min(self.age / self.life, 1.0)
        e = t * t * (3 - 2 * t)
        self.x = self.sx + (self.tx - self.sx) * e + math.sin(self.age * 0.9 + self.phase) * (1 - e) * 2.5
        self.y = self.sy + (self.ty - self.sy) * e + math.cos(self.age * 0.7 + self.phase) * (1 - e) * 1.5 - math.sin(t * math.pi) * 2.0


def frame(idx: int, sp: dict, puffs, sparks, wisps) -> Image.Image:
    jx, jy = sp["lunge"]
    sx, sy = sp["squash"]
    direction = sp["dir"]
    aura = 1.0 if (sp["arms"] or sp["cloud"] is not None) else (0.55 if sp["sparkle"] else 0.3)

    img = Image.open(SOL_AUBE).convert("RGBA").crop(CROP).resize((W, H), Image.NEAREST)

    # --- aura violette au sol (flaque + halo flouté + vrilles)
    glayer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glayer)
    sr = sp["shadow_r"]
    for k in range(2):
        hr = sr * (1.6 - 0.28 * k)
        cxp, cyp = pt(jx, jy + 2)
        gd.ellipse([cxp - S(hr), cyp - S(hr * 0.38), cxp + S(hr), cyp + S(hr * 0.38)],
                   fill=(150, 60, 220, int(60 * aura)))
    img.alpha_composite(blur_layer(glayer, 5.0))
    gd = ImageDraw.Draw(glayer)
    if aura > 0.4:
        for i, frac in enumerate((-1.0, -0.6, -0.25, 0.0, 0.25, 0.6, 1.0)):
            L = 11 * aura * (0.75 + 0.25 * math.sin(i * 2.3 + idx * 0.05))
            x0, y0 = pt(jx + frac * sr * 0.72, jy + 2 + abs(frac) * sr * 0.16)
            x1, y1 = pt(jx + frac * (sr * 0.72 + L), jy + 3 + abs(frac) * sr * 0.2 + (2 if i % 2 else 4))
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + S(2 if i % 2 else -1)
            gd.line([(x0, y0), (mx, my), (x1, y1)], fill=(18, 12, 30, int(180 * aura)), width=2 * SS - 1)
            gd.point((int(x1), int(y1)), fill=(200, 120, 255, int(200 * aura)))
    cxp, cyp = pt(jx, jy + 2)
    gd.ellipse([cxp - S(sr), cyp - S(sr * 0.3), cxp + S(sr), cyp + S(sr * 0.3)],
               fill=(14, 9, 22, int(190 + 55 * aura)))
    img.alpha_composite(glayer)

    def arm_base(side):
        return pt(jx + ARM_BASE_OFF[side] * sx, jy + ARM_BASE_Y * sy)

    mat_max = max((a[4] for a in sp["arms"]), default=0.0)
    ooze_eff = max(sp.get("ooze", 0.0), mat_max * 0.9 if sp["arms"] else 0.0)

    # --- suintement d'ombre de sous le déguisement vers l'aura au sol
    if ooze_eff > 0.03:
        seep = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sdd = ImageDraw.Draw(seep)
        for side in ("G", "D"):
            x0, y0 = arm_base(side)
            x1, y1 = pt(jx + sgn_of(side) * 11 * sx, jy + 4 * sy)
            sdd.line([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 + 2 * SS), (x1, y1)],
                     fill=(18, 10, 32, int(190 * ooze_eff)), width=max(2, int(3 * SS * ooze_eff)))
        img.alpha_composite(blur_layer(seep, 1.8))

    # (les bras sont dessinés APRÈS le sprite : raccord visible à
    # l'ourlet du déguisement, aucune provenance masquée derrière lui)

    # --- volutes d'ombre qui se rassemblent sous le costume (ou y rentrent)
    if wisps:
        wlayer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        wd = ImageDraw.Draw(wlayer)
        for wp in wisps:
            t = wp.age / max(wp.life, 1)
            alpha = int(235 * math.sin(math.pi * min(t * 1.15, 1.0)))
            if alpha <= 3:
                continue
            cxp2, cyp2 = pt(wp.x, wp.y)
            rr = S(wp.r0 * (0.7 + 0.5 * math.sin(wp.age * 0.9 + wp.phase)))
            wd.ellipse([cxp2 - rr, cyp2 - rr * 0.8, cxp2 + rr, cyp2 + rr * 0.8], fill=(26, 13, 48, alpha))
            wd.point((int(cxp2 - rr * 0.3), int(cyp2 - rr * 0.4)), fill=(215, 110, 255, alpha))
        img.alpha_composite(blur_layer(wlayer, 1.4))

    # --- amas produit au point de convergence (pulse goofy)
    if sp["cloud"] is not None:
        csc, crot, caf = sp["cloud"]
        if caf > 0.02 and csc > 0.02:
            pulse = 1 + 0.10 * math.sin(idx * 2.1)
            placer_amas(img, csc * pulse, crot + 6 * math.sin(idx * 0.7), caf)

    # --- fumée goofy particules (bouffées molles)
    if puffs:
        player = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pd2 = ImageDraw.Draw(player)
        for pf in puffs:
            r, alpha = pf.state()
            if alpha <= 3:
                continue
            cxp2, cyp2 = pt(pf.x, pf.y)
            rr = S(r)
            for k in range(3):
                if k == 0:
                    ox, oy, rad = 0.0, 0.0, rr
                else:
                    a = pf.phase + pf.age * 0.16 + k * 2.1
                    ox, oy, rad = math.cos(a) * rr * 0.62, math.sin(a) * rr * 0.62, rr * 0.62
                pd2.ellipse([cxp2 + ox - rad, cyp2 + oy + rr * 0.18 - rad,
                             cxp2 + ox + rad, cyp2 + oy + rr * 0.18 + rad],
                            fill=(206, 200, 186, int(alpha * 0.5)))
                pd2.ellipse([cxp2 + ox - rad, cyp2 + oy - rad * 0.92,
                             cxp2 + ox + rad, cyp2 + oy + rad * 1.08],
                            fill=(248, 243, 230, alpha))
        img.alpha_composite(blur_layer(player, 2.2))

    # --- Mimikyu (pixels nets suréchantillonnés)
    sprite0 = idle(direction, sp["idle"]).resize(
        (max(4, round(32 * SS * sx)), max(4, round(48 * SS * sy))), Image.NEAREST)
    if aura > 0.05:
        arr = np.asarray(sprite0).copy()
        hh = arr.shape[0]
        yy = np.arange(hh)[:, None]
        mask = (arr[:, :, 3] > 0) & (yy > hh * 0.55)
        bb2 = 0.38 * aura
        purple = np.array([150, 80, 230], dtype=np.float32)
        arr[mask, :3] = (arr[mask, :3].astype(np.float32) * (1 - bb2) + purple * bb2).astype(np.uint8)
        sprite0 = Image.fromarray(arr, "RGBA")
    bb = sprite0.getbbox()
    if bb:
        paste_x = int(S(FX + jx) - (bb[0] + bb[2]) // 2)
        paste_y = int(S(FY + jy) - bb[3])
    else:
        paste_x, paste_y = int(S(FX - 16 + jx)), int(S(FY - 48 + jy))
    coller(img, sprite0, (0, 0), paste_x, paste_y)

    # --- bras d'ombre produits : soudés à l'ourlet avant du déguisement,
    # dessinés PAR-DESSUS le sprite pour un raccord continu et visible
    for (side, ang, lsc, wf, mat) in sp["arms"]:
        placer_bras(img, side, arm_base(side), ang, lsc, wf, mat)

    # manchon d'ombre par-dessus l'ourlet : le bras sort VISIBLEMENT
    # de dessous le costume, le raccord est couvert mais jamais caché
    # derrière le sprite
    if ooze_eff > 0.03:
        mats = {a[0]: a[4] for a in sp["arms"]}
        cuff = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cdm = ImageDraw.Draw(cuff)
        for side in ("G", "D"):
            shx, shy = arm_base(side)
            force = max(ooze_eff, mats.get(side, 0.0))
            radx = (2.0 + 3.5 * force) * SS
            rady = (1.5 + 2.2 * force) * SS
            cdm.ellipse([shx - radx, shy - rady, shx + radx, shy + rady],
                        fill=CLAW_D + (int(235 * force),))
            cdm.point((int(shx - sgn_of(side) * 2 * SS), int(shy - 2 * SS)),
                      fill=CLAW_EDGE + (int(220 * force),))
        img.alpha_composite(blur_layer(cuff, 1.3))
    d = ImageDraw.Draw(img)

    # étoiles des yeux (coordonnées du sprite suréchantillonné)
    for (ex, ey), r in zip(YEUX.get(direction, []), sp["eye"]):
        eye_star(d, paste_x + ex * sx * SS, paste_y + ey * sy * SS, max(1, round(r * SS * 0.8)))
    if sp["sparkle"]:
        rng = np.random.default_rng(idx * 31 + 7)
        for _ in range(5):
            gx = paste_x + int(rng.integers(6, int(28 * sx * SS)))
            gy = paste_y + int(rng.integers(6, int(24 * sy * SS)))
            d.point((gx, gy), fill=EYE_LIGHT)

    # --- étoiles scintillantes d'impact (glow flouté + cœur net)
    if sparks:
        sglow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd2 = ImageDraw.Draw(sglow)
        for sk in sparks:
            t = sk.age / sk.life
            rr = S(sk.r0 * (1 - t * 0.35) * (0.85 + 0.30 * math.sin(sk.age * 1.4 + sk.phase)))
            col = (STAR_PINK if sk.pink else STAR_YELLOW) + (int(200 * (1 - t)),)
            cxp2, cyp2 = pt(sk.x, sk.y)
            sd2.polygon(star_poly(cxp2, cyp2, rr * 1.5), fill=col)
        img.alpha_composite(blur_layer(sglow, 2.0))
        d = ImageDraw.Draw(img)
        for sk in sparks:
            t = sk.age / sk.life
            rr = S(sk.r0 * (1 - t * 0.35) * (0.85 + 0.30 * math.sin(sk.age * 1.4 + sk.phase)))
            col = (STAR_PINK if sk.pink else STAR_YELLOW) + (255,)
            cxp2, cyp2 = pt(sk.x, sk.y)
            d.polygon(star_poly(cxp2, cyp2, rr), fill=col, outline=OUT + (255,), width=max(1, int(SS * 0.8)))
            cr = max(1.5, rr * 0.16)
            d.ellipse([cxp2 - cr, cyp2 - cr, cxp2 + cr, cyp2 + cr], fill=(255, 255, 255, 255))

    # poussières ambiantes
    motes = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(motes)
    for (x0, y0, ph) in MOTES:
        mx = int(((x0 + idx * 1.6) % 112) * SS)
        my = int((y0 + math.sin(idx * 0.25 + ph) * 2.0) * SS)
        md.point((mx, my), fill=(255, 236, 200, 90))
    img.alpha_composite(motes)

    return img.resize((OUT_W, OUT_H), Image.NEAREST)


def main() -> None:
    rng = np.random.default_rng(2026)
    puffs: list[Puff] = []
    sparks: list[Spark] = []
    wisps: list[Wisp] = []
    frames = []
    for i, s in enumerate(FRAMES):
        for _ in range(s["spawn"]):
            puffs.append(Puff(rng))
        if s["spawn"] >= 6:
            for _ in range(5):
                sparks.append(Spark(rng))
        for _ in range(s.get("wisp", 0)):
            wisps.append(Wisp(rng))
        frames.append(frame(i, s, puffs, sparks, wisps))
        for pf in puffs:
            pf.step()
        puffs = [pf for pf in puffs if pf.age < pf.life]
        for sk in sparks:
            sk.step()
        sparks = [sk for sk in sparks if sk.age < sk.life]
        for wp in wisps:
            wp.step()
        wisps = [wp for wp in wisps if wp.age < wp.life]

    out = HERE / "apercu_mimiqui_griffes_ombre.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:],
                   duration=[s["dur"] for s in FRAMES], loop=0, disposal=2, optimize=False)
    print(f"GIF : {out.name} ({len(frames)} frames, {sum(s['dur'] for s in FRAMES)} ms)")

    # aperçu vidéo MP4 (méthode des aperçus des capacités signature, via ffmpeg)
    try:
        import imageio_ffmpeg
        mp4 = HERE / "apercu_mimiqui_griffes_ombre.mp4"
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-v", "error",
                        "-i", str(out), "-movflags", "+faststart", str(mp4)], check=True)
        print(f"MP4 : {mp4.name}")
    except Exception as e:  # noqa: BLE001
        print(f"MP4 ignoré : {e}")

    fdir = HERE / "frames_v12"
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
        "sujet": "Mimikyu (sans boîte) : étoiles dans les yeux, retournement, deux bras d'ombre Shadow Claw naissant SOUS SON DÉGUISEMENT (l'ombre se rassemble sous le costume, les bras y percent, se matérialisent, frappent, puis se dématérialisent et y rentrent) et martelant un point où bout une vraie fumée goofy animée + l'amas blanc produit style Câlinerie",
        "livraison": "aperçu seul : GIF + MP4 (ffmpeg, comme les aperçus vidéo des capacités signature) + planche + frames_v12/ + manifeste ; rien n'est installé (ni jeu, ni éditeur, ni catalogue)",
        "outils": "boîte de l'ancien agent vérifiée/installée dans le sandbox : PIL, numpy, scipy, OpenCV (flous gaussiens), ImageMagick, imageio-ffmpeg (MP4) — même famille d'outils que les prototypes Capacites-Z (dessin procédural PIL/numpy, .dir, aperçus vidéo)",
        "methode_v12": "provenance HONNÊTE, zéro masque : les bras d'ombre PRODUITS sont dessinés APRÈS le sprite (jamais cachés derrière le costume comme en v11) — racine posée à l'ourlet AVANT du déguisement (bas du costume, au contact du sol), manchon d'ombre par-dessus l'ourlet d'où le bras sort visiblement, raccord continu visible à chaque frame ; MATÉRIALISATION : les volutes se rassemblent, l'ombre gonfle SOUS l'ourlet, puis le bras s'allonge depuis l'ourlet (révélation racine->pointe toujours soudée au manchon) ; DÉMATÉRIALISATION : le bras palît légèrement, se défait vers la racine en se rétractant, et rentre SOUS l'ourlet — plus aucune disparition en l'air ni naissance derrière le sprite ; suintement ourlet->aura au sol ; fumée goofy particules + amas blanc produit pulsé ; anciennes étoiles jaunes/roses bordées à cœur blanc ; rendu suréchantillonné ×3, sol/sprite pixels nets",
        "textures_du_packs": "amas_fumee_calinerie_blanc_genere.png (fumée blanche Câlinerie d'après capture utilisateur) + bras_ombre_mimiqui_genere.png (bras d'ombre d'après références utilisateur image-41/42), tous deux produits par l'image generator, détourés du fond magenta, JAMAIS postérisés (rendu lisse suréchantillonné)",
        "choregraphie": [s["label"] for s in FRAMES],
        "frames": len(FRAMES),
        "durees_ms": [s["dur"] for s in FRAMES],
        "integration_possible": "rejouer frames_v12/ en banque .dir (cellules lisses façon Shadow_Claw.dir) avec ancrage à l'aura sous le lanceur ; l'amas produit reste réutilisable en sprite d'impact",
    }
    (HERE / "manifeste.json").write_text(json.dumps(manifeste, ensure_ascii=False, indent=2), encoding="utf-8")
    print("manifeste.json écrit")


if __name__ == "__main__":
    main()
