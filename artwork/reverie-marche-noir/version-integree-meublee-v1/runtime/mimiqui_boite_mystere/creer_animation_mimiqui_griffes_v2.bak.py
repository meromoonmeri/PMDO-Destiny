#!/usr/bin/env python3
"""Animation fanfare Mimiqui v2 (sans boîte) — design de griffe produit
d'après la référence fournie par l'utilisateur (bras allongé, griffe
géante noire bordée de violet fluo qui en sort), vraie séquence animée
façon capacité signature : chaque coup est décomposé en élancement,
balayage en arc (rotation + échelle interpolées, traînée fantôme),
impact (fumée + étoiles), suivi et recul.

Chorégraphie (45 frames) :
  0-5   de face : les étoiles DANS les yeux scintillent (rayons jusqu'à 6,
        éclats décalés + étincelles autour de la tête) ;
  6-10  il se retourne (dir 1→2→3→4), les étoiles accompagnent puis
        disparaissent : dos au client ;
  11-34 furie : son bras s'allonge (streak sombre de l'épaule à la main)
        et la griffe produite en sort — frappes au sol gauche/droite,
        frappes hautes gauche/droite, Mimiqui trépigne et se rue ;
  35-39 DOUBLE FRAPPE FURIEUSE au sol des deux côtés ;
  40-41 les deux griffes se lèvent de chaque côté ;
  42-44 les griffes rentrent dans son ombre, la fumée retombe, calme.

Texture : ``griffe_mimikyu_shadow_du_pack.png``, produite par le
outil de production du projet à partir de la référence de l'utilisateur
(``~/uploads/image-38.png`` : Mimikyu, bras tendu, lame-croissant noire
à bordures magenta/violettes), détourée du fond blanc puis animée par
transformations (flip selon le côté, rotation d'arc, échelle,
fantômes de traînée). Corps : GIF Idle SpriteCollab
``mimikyu_idle_0..7.gif``. Décor : sol aube, cadrage élargi.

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

CROP = (466, 104, 618, 244)          # 152×140, cadrage élargi pour les arcs
SCALE = 5
PIEDS = (541, 178)
FX, FY = PIEDS[0] - CROP[0], PIEDS[1] - CROP[1]   # (75, 74)

OUT = (10, 8, 20)
SLEEVE = (22, 14, 42)
ARM_EDGE = (96, 44, 160)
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


# ---------------------------------------------------------------- texture
def charger_griffe() -> tuple[Image.Image, tuple[int, int]]:
    """Détoure la griffe produite du fond blanc (distance à la blancheur),
    décontamine le halo, recadre sur le contenu. Retourne la texture
    (largeur native 54 px) et son point d'émanation (la main, côté droit
    dans l'orientation de base = la griffe s'étend vers la gauche)."""
    rgb = np.asarray(Image.open(GEN).convert("RGB")).astype(np.int16)
    blanc = rgb.min(axis=2)                                   # 255 = fond
    alpha = np.clip((240 - blanc) * 2.2, 0, 255).astype(np.uint8)
    out = rgb.copy()
    m = (alpha > 0) & (alpha < 255)
    out[m] = np.clip(rgb[m] * (255.0 / np.maximum(alpha[m][:, None], 60)), 0, 255)
    out[alpha == 0] = (16, 8, 28)                             # évite les franges blanches
    rgba = np.dstack([out.astype(np.uint8), alpha])
    im = Image.fromarray(rgba, "RGBA")
    im = im.crop(im.getbbox())
    w = 54
    im = im.resize((w, max(8, round(im.height * w / im.width))), Image.LANCZOS)
    ancrage = (int(w * 0.90), im.height // 2)                 # convergence des lames
    return im, ancrage


BASE, ANCHOR = charger_griffe()


def transformer_griffe(side: str, scale: float, rot: float, alpha_f: float = 1.0):
    """Applique flip (côté droit), rotation d'arc et échelle à la griffe ;
    retourne (calque, point d'ancrage du calque après transformation)."""
    tex = BASE if side == "G" else BASE.transpose(Image.FLIP_LEFT_RIGHT)
    ax, ay = ANCHOR if side == "G" else (BASE.width - 1 - ANCHOR[0], ANCHOR[1])
    marque = Image.new("L", BASE.size, 0)
    ImageDraw.Draw(marque).ellipse([ax - 1, ay - 1, ax + 1, ay + 1], fill=255)
    tex = tex.rotate(rot, resample=Image.BICUBIC, expand=True)
    marque = marque.rotate(rot, resample=Image.NEAREST, expand=True)
    nw, nh = max(6, round(tex.width * scale)), max(6, round(tex.height * scale))
    tex = tex.resize((nw, nh), Image.BICUBIC)
    marque = marque.resize((nw, nh), Image.NEAREST)
    a = np.asarray(marque)
    ys, xs = np.where(a >= 128)
    anc = (int(xs.mean()), int(ys.mean())) if len(xs) else (nw // 2, nh // 2)
    if alpha_f < 1.0:
        al = tex.getchannel("A").point(lambda v: int(v * alpha_f))
        tex.putalpha(al)
    return tex, anc


def coller(img: Image.Image, layer: Image.Image, anc, cx: int, cy: int) -> None:
    """Colle `layer` de sorte que son point d'ancrage tombe en (cx, cy),
    avec rognage propre si le calque déborde du cadre."""
    x, y = cx - anc[0], cy - anc[1]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(img.width, x + layer.width), min(img.height, y + layer.height)
    if x1 <= x0 or y1 <= y0:
        return
    sub = layer.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    img.paste(sub, (x0, y0), sub)


# ---------------------------------------------------------------- divers
def idle(direction: int, frame: int) -> Image.Image:
    im = Image.open(SRC_POKEMON / f"mimikyu_idle_{direction}.gif")
    im.seek(frame % im.n_frames)
    return im.convert("RGBA")


def eye_star(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    """Étoile 4 branches concave (masque validé) + cœur blanc."""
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
    if r >= 4:   # étincelles cardinales autour de l'étoile
        for ex, ey in ((r + 2, 0), (-r - 2, 0), (0, r + 2), (0, -r - 2)):
            d.point((cx + ex, cy + ey), fill=EYE_LIGHT)
            d.point((cx + ex, cy + ey - 1), fill=EYE_YELLOW)


def impact_star(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int, pink: bool) -> None:
    base = STAR_PINK if pink else STAR_YELLOW
    d.polygon([(cx, cy - r), (cx + 1, cy - 1), (cx + r, cy), (cx + 1, cy + 1),
               (cx, cy + r), (cx - 1, cy + 1), (cx - r, cy), (cx - 1, cy - 1)],
              fill=base, outline=OUT)
    d.point((cx, cy), fill=(255, 255, 240))


def draw_smoke(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int, seed: int) -> None:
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


def draw_arm(d: ImageDraw.ImageDraw, sx: float, sy: float, tx: float, ty: float, w0: float = 3.0) -> None:
    """Bras allongé de Mimiqui : streak sombre fuselé de l'épaule (sx,sy)
    à la main (tx,ty), liseré violet sur le dessus."""
    dx, dy = tx - sx, ty - sy
    L = math.hypot(dx, dy)
    if L < 3:
        return
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    w1 = w0 * 0.45
    d.polygon([(sx + px * w0, sy + py * w0), (sx - px * w0, sy - py * w0),
               (tx - px * w1, ty - py * w1), (tx + px * w1, ty + py * w1)], fill=SLEEVE)
    d.line([(sx - px * w0, sy - py * w0), (tx - px * w1, ty - py * w1)], fill=ARM_EDGE, width=1)


def wisps(d: ImageDraw.ImageDraw, cx: int, cy: int, side: int, seed: int, n: int = 6) -> None:
    """Gouttelettes d'énergie magenta éjectées le long de l'arc."""
    rng = np.random.default_rng(seed)
    for _ in range(n):
        ang = math.radians(rng.uniform(-70, 25))
        dist = rng.uniform(14, 34)
        gx = cx + side * dist * math.cos(ang) * 0.9
        gy = cy + dist * math.sin(ang) * 0.55 + rng.uniform(-3, 6)
        d.point((int(gx), int(gy)), fill=WISP)
        d.point((int(gx), int(gy) - 1), fill=(255, 190, 255))


# ---------------------------------------------------------------- chorégraphie
# frame : label, dir, idle, dur, eye_radii, sparkles, lunge(dx,dy),
#         claws [(side, adx, ady, rot, scale, alpha_f)], ghosts idem,
#         impacts [(dx, dy, r)], wisp_side (0 = aucun)
FRAMES: list[dict] = []


def F(label, direction, idle_f, dur, eye=(), sparkle=False, lunge=(0, 0),
      claws=(), ghosts=(), impacts=(), wisp_side=0):
    FRAMES.append(dict(label=label, dir=direction, idle=idle_f, dur=dur, eye=list(eye),
                       sparkle=sparkle, lunge=lunge, claws=list(claws), ghosts=list(ghosts),
                       impacts=list(impacts), wisp_side=wisp_side))


# phase yeux (de face) — étoiles grosses et lumineuses
F("regard neutre", 0, 0, 170, eye=(1, 1))
F("les étoiles se dessinent", 0, 1, 120, eye=(3, 3))
F("ÉTOILES AUX YEUX !", 0, 2, 150, eye=(6, 6), sparkle=True, lunge=(0, 1))
F("scintillement gauche", 0, 3, 120, eye=(6, 4), sparkle=True)
F("scintillement droite", 0, 0, 120, eye=(4, 6), sparkle=True)
F("éclat final des yeux", 0, 1, 170, eye=(6, 6), sparkle=True, lunge=(0, 1))
# retournement
F("il se retourne", 1, 2, 110, eye=(4, 4))
F("profil, une étoile", 2, 3, 110, eye=(5,), sparkle=True)
F("dos 3/4", 3, 0, 110, lunge=(-1, 0))
F("dos au client", 4, 1, 130)
F("prêt à frapper", 4, 2, 140, lunge=(0, 1))


def strike(nom: str, side: str, kind: str, big: float = 1.0):
    """Séquence de coup complète : élancement, émergence du bras+griffe,
    balayage (fantôme), IMPACT (fumée+étoiles), suivi, recul."""
    sgn = -1 if side == "G" else 1                    # gauche écran : x négatif
    base_rot = [-28, -14, 2, 20, 36, 28]              # rotation de balayage (vue côté gauche)
    scales = [0.38, 0.52, 0.78, 1.05, 0.95, 0.60]
    scales = [v * big for v in scales]
    alphas = [1.0, 1.0, 1.0, 1.0, 0.85, 0.65]
    if kind == "sol":
        anchors = [(sgn * 13, -30), (sgn * 18, -26), (sgn * 24, -16),
                   (sgn * 26, -6), (sgn * 25, -2), (sgn * 18, -14)]
        impact = (sgn * 34, -2, 9)
    else:  # haut
        anchors = [(sgn * 13, -24), (sgn * 17, -30), (sgn * 23, -30),
                   (sgn * 26, -23), (sgn * 25, -15), (sgn * 18, -20)]
        impact = (sgn * 35, -24, 8)
    rots = [r * (1 if side == "G" else -1) for r in base_rot]
    poses = [(side, anchors[i][0], anchors[i][1], rots[i], scales[i], alphas[i]) for i in range(6)]

    F(f"{nom} : élancement", 4, 0, 130, lunge=(-sgn, -1), claws=[poses[0]])
    F(f"{nom} : le bras s'allonge !", 4, 1, 110, lunge=(0, 0), claws=[poses[1]])
    F(f"{nom} : balayage !", 4, 2, 80, lunge=(sgn, 1), claws=[poses[2]], ghosts=[poses[1][:5] + (0.45,)], wisp_side=sgn)
    F(f"{nom} : IMPACT !", 4, 3, 150, lunge=(sgn * 2, 2), claws=[poses[3]], ghosts=[poses[2][:5] + (0.5,)],
      impacts=[impact], wisp_side=sgn)
    F(f"{nom} : suivi de l'arc", 4, 2, 110, lunge=(sgn, 2), claws=[poses[4]], impacts=[(impact[0], impact[1], 6)])
    F(f"{nom} : recul", 4, 1, 130, lunge=(0, 1), claws=[poses[5]])


strike("griffe gauche au sol", "G", "sol")
strike("griffe droite au sol", "D", "sol")
strike("griffe gauche haute", "G", "haut")
strike("griffe droite haute", "D", "haut")

# DOUBLE FRAPPE finale au sol (les deux griffes projetées ensemble)
def double():
    sides = ["G", "D"]
    anchors_i = {"G": (-24, -6), "D": (24, -6)}
    anchors_w = {"G": (-13, -30), "D": (13, -30)}
    anchors_s = {"G": (-22, -18), "D": (22, -18)}
    anchors_f = {"G": (-23, -2), "D": (23, -2)}
    anchors_r = {"G": (-17, -14), "D": (17, -14)}
    seq = [
        ("double frappe : élancement", anchors_w, -28, 0.40, 1.0, 130, (0, -1), False),
        ("double frappe : les bras s'allongent !", anchors_s, -6, 0.72, 1.0, 100, (0, 0), False),
        ("DOUBLE FRAPPE FURIEUSE !", anchors_i, 20, 1.18, 1.0, 190, (0, 3), True),
        ("double frappe : suivi", anchors_f, 36, 1.02, 0.85, 120, (0, 2), False),
        ("double frappe : recul", anchors_r, 28, 0.62, 0.65, 130, (0, 1), False),
    ]
    prev = None
    for label, anch, rot, sc, al, dur, lunge, hit in seq:
        claws = [(sd, anch[sd][0], anch[sd][1], rot if sd == "G" else -rot, sc, al) for sd in sides]
        ghosts = [(g[0], g[1], g[2], g[3], g[4], 0.45) for g in prev] if prev and hit else []
        impacts = [(-33, -2, 11), (33, -2, 11), (0, -4, 8)] if hit else ([(-32, -2, 7), (32, -2, 7)] if label.startswith("double frappe : suivi") else [])
        F(label, 4, 3 if hit else 1, dur, lunge=lunge, claws=claws, ghosts=ghosts, impacts=impacts)
        prev = claws


double()

# les deux griffes se lèvent, puis rentrent
F("les deux griffes se lèvent !", 4, 0, 130, lunge=(0, -2),
  claws=[("G", -21, -31, -16, 0.85, 1.0), ("D", 21, -31, 16, 0.85, 1.0)],
  impacts=[(-30, -30, 6), (30, -30, 6)])
F("griffes levées, éclat !", 4, 2, 150, lunge=(0, -1),
  claws=[("G", -22, -33, -24, 0.98, 1.0), ("D", 22, -33, 24, 0.98, 1.0)])
F("les griffes rentrent", 4, 1, 150, lunge=(0, 1),
  claws=[("G", -13, -24, -10, 0.5, 0.75), ("D", 13, -24, 10, 0.5, 0.75)], impacts=[(0, -3, 7)])
F("la fumée retombe", 4, 3, 180, impacts=[(0, -2, 5)])
F("dos, calme (il a fini)", 4, 0, 240)


# ---------------------------------------------------------------- rendu
def frame(idx: int, sp: dict) -> Image.Image:
    img = Image.open(SOL_AUBE).convert("RGBA").crop(CROP)
    d = ImageDraw.Draw(img)
    jx, jy = sp["lunge"]
    direction = sp["dir"]
    sprite0 = idle(direction, sp["idle"])
    bb = sprite0.getbbox()
    paste_x, paste_y = FX - 16 + jx, FY - 48 + jy
    # ombre au sol sous les pieds réels, qui s'étale pendant la furie
    if bb:
        scx = paste_x + (bb[0] + bb[2]) // 2
        scy = paste_y + bb[3]
        hw = max(7, (bb[2] - bb[0]) // 2 - 2) + (5 if sp["claws"] else 0)
        d.ellipse([scx - hw, scy - 1, scx + hw, scy + 2], fill=(48, 36, 30))
    SHOULDER = {"G": (FX - 6 + jx, FY - 26 + jy), "D": (FX + 6 + jx, FY - 26 + jy)}

    def draw_claw_set(claw_list, front: bool):
        for (side, adx, ady, rot, sc, al) in claw_list:
            cx, cy = FX + adx, FY + ady
            if front:
                sx, sy = SHOULDER[side]
                draw_arm(d, sx, sy, cx, cy)
            layer, anc = transformer_griffe(side, sc, rot, al)
            coller(img, layer, anc, cx, cy)

    draw_claw_set(sp["ghosts"], front=False)
    draw_claw_set(sp["claws"], front=True)
    img.alpha_composite(sprite0, (paste_x, paste_y))
    d = ImageDraw.Draw(img)
    # étoiles dans les yeux (avant le retournement)
    for (ex, ey), r in zip(YEUX.get(direction, []), sp["eye"]):
        eye_star(d, FX - 16 + jx + ex, FY - 48 + jy + ey, r)
    if sp["sparkle"]:
        rng = np.random.default_rng(idx * 31 + 7)
        for _ in range(5):
            gx = FX - 16 + jx + int(rng.integers(6, 27))
            gy = FY - 48 + jy + int(rng.integers(6, 24))
            d.point((gx, gy), fill=EYE_LIGHT)
            d.point((gx, gy - 1), fill=EYE_YELLOW)
            d.point((gx - 1, gy), fill=EYE_YELLOW)
    # fumée + étoiles d'impact
    for k, (idx_dx, idy, ir) in enumerate(sp["impacts"]):
        draw_smoke(d, FX + idx_dx, FY + idy, ir, seed=idx * 7 + k * 13 + 5)
        impact_star(d, FX + idx_dx - 6, FY + idy - 9, 4, pink=(idx + k) % 2 == 0)
        impact_star(d, FX + idx_dx + 7, FY + idy - 14, 3, pink=(idx + k) % 2 == 1)
    if sp["wisp_side"]:
        for (side, adx, ady, rot, sc, al) in sp["claws"]:
            wisps(d, FX + adx, FY + ady, sp["wisp_side"], seed=idx * 17 + 3)
    return img.resize((img.width * SCALE, img.height * SCALE), Image.NEAREST)


def main() -> None:
    frames = [frame(i, s) for i, s in enumerate(FRAMES)]
    out = HERE / "apercu_mimiqui_griffes_ombre.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:],
                   duration=[s["dur"] for s in FRAMES], loop=0, disposal=2, optimize=False)
    print(f"GIF : {out.name} ({len(frames)} frames, {sum(s['dur'] for s in FRAMES)} ms)")

    fdir = HERE / "frames_v2"
    fdir.mkdir(exist_ok=True)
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
        "sujet": "Mimiqui de dos (sans boîte) : étoiles dans les yeux, retournement, bras allongés et griffes géantes façon référence anime / Shadow Claw, en furie",
        "livraison": "aperçu seul : GIF + planche + frames_v2/ + manifeste ; rien n'est installé (ni jeu, ni éditeur, ni catalogue)",
        "design_griffe": "griffe_mimikyu_shadow_du_pack.png produite par le outil de production du projet à partir de la référence utilisateur ~/uploads/image-38.png (lame-croissant noire immense, 3 lames, bordures magenta/violet fluo, émanant de la main) ; détourée du fond blanc (alpha par distance à la blancheur) puis animée par transformations",
        "methode_animation": "vraie séquence interpolée type capacité signature : chaque coup = élancement (griffe petite, en arrière) → le bras s'allonge (streak épaule→main) → balayage en arc (rotation -28°→+36° échelonnée, échelle 0.38→1.05, fantôme de la pose précédente) → impact au sol (fumée granulaire + étoiles roses/jaunes + gouttelettes magenta) → suivi → recul ; 4 frappes alternées + double frappe finale + levée des deux griffes",
        "yeux": "étoiles 4 branches dans les yeux portées au rayon 6 (le double du v1), cœur blanc, scintillement décalé gauche/droite, étincelles autour de la tête",
        "choregraphie": [s["label"] for s in FRAMES],
        "frames": len(FRAMES),
        "durees_ms": [s["dur"] for s in FRAMES],
        "integration_possible": "rejouer les PNG de frames_v2/ en banque .dir (type Griffes_Tenebreuses de ../mimiqui_etoiles/) en émetteur sur l'achat mystère, étoiles des yeux en émote ; cadrage et ancrage main déjà calculés dans le script",
    }
    (HERE / "manifeste.json").write_text(json.dumps(manifeste, ensure_ascii=False, indent=2), encoding="utf-8")
    print("manifeste.json écrit")


if __name__ == "__main__":
    main()
