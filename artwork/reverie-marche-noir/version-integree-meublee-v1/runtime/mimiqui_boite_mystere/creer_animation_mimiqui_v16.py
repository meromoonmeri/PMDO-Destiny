#!/usr/bin/env python3
"""Animation Mimiqui v16.5 - methode de l'ancien agent (Capacites Z) retrouvee.

Reference : experiments/ateliers-destiny-2026/Capacites-Z/Sources/
  preparer-patati-v5.py, preparer-trois-dernieres-z.py,
  preparer-fureur-plumes-v2-pmd.py  et Inventaire/Methodes-PMDO...md :
  "Chaque image des nouveaux effets a ete dessinee par programme, et non
  du_pack independamment par un modele d'image".

Donc v16 INVERSE la v15 (texture du projet deformee lisse) :
  - aucun generateur d'image, aucune texture deformee au bicubique ;
  - tentacules-griffes DESSINES pixel par pixel par programme, a la
    resolution native 1x, palette exacte de base/.../Shadow_Claw.dir
    relevee telle quelle : (24,0,74) (41,8,99) (57,24,123) (66,33,156)
    (82,49,181) (115,74,148) ;
  - fumée = frames NATIVES de Smoke_White.dir / Smoke_Purple.dir du
    moteur, redimensionnees NEAREST (comme preparer-patati-v5.py) ;
  - etoiles = frames NATIVES de Lucky_Chant_Star_Yellow.dir ;
  - deformation seulement en NEAREST : ondulation sinusoïdale de
    l'epime (comme le remap sinusoidal de Patati V5), squash NEAREST ;
  - rendu final upscale NEAREST x5 : le pixel reste net comme en jeu.

Chorégraphie demandee : etoiles devant les yeux (face) -> retournement
dos -> deux tentacules naissent VISIBLEMENT sous l'ourlet, sortent en
boucle basse (croquis image-44), montent en s'enroulant -> s'ouvrent
EN EVENTAIL (griffes-tentacules ondulees, doigts-griffes ecartes) ->
se JOIGNENT au point haut devant lui et DECHIRENT en va-et-vient
croise (tabasser/dechirer) -> l'amas de fumée blanche natif et les
etoiles natives jaillissent a chaque dechirure -> les tentacules
debouclent et rentrent sous l'ourlet. Aucun halo violet au sol, aucune
brume, aucune teinte violette sur le costume (retraits v13/v14 conserves).

Apercu seul : GIF + MP4 + planche + frames + manifeste. Rien d'installe.
"""
from __future__ import annotations
import io, json, math, struct, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EC = HERE.parents[1] / "editeur-complet"
SRC_POKEMON = EC / "assets" / "pokemon"
SOL_AUBE = HERE.parents[2] / "version-validee-ambiances-vides" / "ambiances" / "reverie_marche_noir_aube.png"
NATIFS = HERE / "natifs_moteur"

CROP = (486, 110, 598, 232)                 # 112x122 natif
W, H = CROP[2] - CROP[0], CROP[3] - CROP[1]
UP = 5                                       # upscale final NEAREST x5
PIEDS = (541, 178)
FX, FY = PIEDS[0] - CROP[0], PIEDS[1] - CROP[1]   # (55,68) natif
STRIKE = (0, -45)                            # point haut devant lui

# palette exacte Shadow_Claw.dir natif + contour PMD
OUT = (18, 6, 38, 255)
C_DARK = (24, 0, 74, 255)
C_MID1 = (41, 8, 99, 255)
C_MID2 = (57, 24, 123, 255)
C_LIGHT = (82, 49, 181, 255)
C_EDGE = (115, 74, 148, 255)
EYE_OUTLINE = (68, 56, 48, 255); EYE_YELLOW = (255, 232, 60, 255)
EYE_LIGHT = (255, 246, 150, 255); EYE_WHITE = (255, 255, 225, 255)
YEUX = {0: [(13, 15), (19, 15)], 1: [(13, 15), (18, 15)], 2: [(18, 16)], 7: [(13, 15), (19, 15)]}
ROOT_OFF = {"G": -6, "D": 6}; ROOT_Y = -1    # ourlet avant, visible


def native_frames(name, folder=NATIFS):
    b = (folder / f"{name}.dir").read_bytes()
    k = struct.unpack_from("<q", b)[0]
    im = Image.open(io.BytesIO(b[8:8 + k])).convert("RGBA")
    w, h, _c, n = struct.unpack_from("<iiii", b, 8 + k)
    return [im.crop((i * w, 0, (i + 1) * w, h)).copy() for i in range(n)]

def _crop_bbox(frames):
    out = []
    for f in frames:
        bb = f.getbbox()
        out.append(f.crop(bb) if bb else f)
    return out

SMOKE_WHITE = _crop_bbox(native_frames("Smoke_White"))   # 12 poses natives recadrées
SMOKE_PURPLE = _crop_bbox(native_frames("Smoke_Purple")) # accent Patati V5
STARS = native_frames("Lucky_Chant_Star_Yellow")      # 8 poses natives (petites particules)


def paste_center(img, im, x, y, alpha=1.0):
    im = im.copy()
    if alpha < 1.0:
        im.putalpha(im.getchannel("A").point(lambda q: round(q * max(0.0, alpha))))
    img.alpha_composite(im, (round(x - im.width / 2), round(y - im.height / 2)))


def catmull(points, samples=44):
    p = [points[0]] + list(points) + [points[-1]]
    out = []
    segs = len(p) - 3
    for i in range(samples + 1):
        f = i / samples * segs
        j = min(segs - 1, int(f)); t = f - j
        p0, p1, p2, p3 = p[j], p[j + 1], p[j + 2], p[j + 3]
        out.append(tuple(0.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t +
                                (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t +
                                (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t * t * t) for c in (0, 1)))
    return out


def truncate(pts, frac):
    if frac >= 1.0:
        return pts
    segs = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    total = sum(segs) or 1.0; target = frac * total; acc = 0.0; out = [pts[0]]
    for i, s in enumerate(segs):
        if acc + s >= target:
            r = 0.0 if s == 0 else (target - acc) / s
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * r,
                        pts[i][1] + (pts[i + 1][1] - pts[i][1]) * r))
            return out
        out.append(pts[i + 1]); acc += s
    return out


def normals(pts):
    out = []
    for i in range(len(pts)):
        a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; ln = math.hypot(dx, dy) or 1.0
        out.append((-dy / ln, dx / ln))
    return out


def ribbon(d, pts, halfw, fill, off=0.0):
    ns = normals(pts); left, right = [], []
    for (x, y), (nx, ny), w in zip(pts, ns, halfw):
        ox, oy = nx * w * off, ny * w * off
        left.append((x + ox + nx * w, y + oy + ny * w))
        right.append((x + ox - nx * w, y + oy - ny * w))
    d.polygon(left + right[::-1], fill=fill)


def taper(n, w0, w1, bulge=1.0):
    return [ (w0 + (w1 - w0) * (i / max(1, n - 1))) * (1 + (bulge - 1) * math.sin(math.pi * i / max(1, n - 1)) * 0.35)
             for i in range(n) ]


# points de controle (relatifs aux pieds, G ; D = miroir x)
LOOP_G = [(-6, -1), (-15, 6), (-26, 11), (-33, 2), (-34, -16), (-29, -32), (-19, -41), (-11, -45)]
FAN_G  = [(-6, -1), (-16, 6), (-28, 10), (-37, 3), (-39, -15), (-30, -31), (-23, -40), (-15, -43)]
TEAR_G = [(-6, -1), (-16, 6), (-27, 9), (-33, 0), (-29, -18), (-20, -32), (-11, -41), (-7, -47)]


def mirror(pts, side):
    return pts if side == "G" else [(-x, y) for x, y in pts]


def lerp_pts(a, b, t):
    return [(a[i][0] + (b[i][0] - a[i][0]) * t, a[i][1] + (b[i][1] - a[i][1]) * t) for i in range(len(a))]


def draw_tentacle(layer, side, ctrl, reveal, amp, time, fan_open, alpha=1.0, wscale=1.0):
    """Tentacule dessine par programme : epine ondulante + ruban en couches
    pixel net + main a 4 doigts-griffes en eventail quand la pointe est sortie."""
    if reveal <= 0.02:
        return
    pts = catmull(ctrl, 44)
    ns0 = normals(pts)
    waved = []
    for i, (x, y) in enumerate(pts):
        f = i / (len(pts) - 1)
        ph = 0.0 if side == "G" else 1.7
        off = (math.sin(f * 11.0 - time * 1.5 + ph) * 0.75 + math.sin(f * 23.0 - time * 2.6 + ph * 2) * 0.25) * amp * (f ** 1.3)
        waved.append((x + ns0[i][0] * off, y + ns0[i][1] * off))
    pts = truncate(waved, reveal)
    if len(pts) < 3:
        return
    d = ImageDraw.Draw(layer)
    n = len(pts)
    w_tip = 1.15 if reveal > 0.98 else 0.25          # pointe serpent fuselée tant qu'elle avance
    widths = [w * wscale for w in taper(n, 2.6, w_tip)]
    if reveal < 0.98:
        widths = [w * (max(0.12, 1 - (i / max(1, n - 1) - 0.78) / 0.22 * 0.9) if i / max(1, n - 1) > 0.78 else 1.0)
                  for i, w in enumerate(widths)]
    ribbon(d, pts, [w + 0.8 * min(1.0, w / 1.5) for w in widths], OUT)
    ribbon(d, pts, widths, C_DARK)
    ribbon(d, pts, [w * 0.58 for w in widths], C_MID1, off=0.22)
    ribbon(d, pts, [max(0.3, w * 0.26) for w in widths], C_MID2, off=0.4)
    ns = normals(pts)
    hl = [(x + nx * w * 0.66, y + ny * w * 0.66) for (x, y), (nx, ny), w in zip(pts, ns, widths)]
    if len(hl) > 2:
        d.line(hl, fill=C_LIGHT, width=1)
    # anneaux de segmentation : dessert pixel-art du tentacule, casse le tube lisse
    for i in range(3, n - 2, 4):
        x, y = pts[i]; nx, ny = ns[i]; w = widths[i] * 0.82
        d.line([(x - nx * w, y - ny * w), (x + nx * w, y + ny * w)], fill=OUT, width=1)
        d.line([(x - nx * w * 0.7 + nx, y - ny * w * 0.7 + ny), (x + nx * w * 0.7 + nx, y + ny * w * 0.7 + ny)],
               fill=C_MID2, width=1)

    # main + doigts-griffes en eventail (seulement pointe sortie)
    grow = max(0.0, min(1.0, (reveal - 0.90) / 0.10))
    if grow <= 0:
        return
    tip = pts[-1]; prev = pts[-2]
    base_ang = math.atan2(tip[1] - prev[1], tip[0] - prev[0])
    sgn = -1 if side == "G" else 1
    hx = math.cos(base_ang) * (1 - 0.55 * fan_open) + sgn * 0.28 * fan_open
    hy = math.sin(base_ang) * (1 - 0.55 * fan_open) - 0.8 * fan_open
    base_ang = math.atan2(hy, hx)
    px, py = -math.sin(base_ang), math.cos(base_ang)
    # paume : losange sombre allongé dans l'axe du tentacule
    ux, uy = math.cos(base_ang), math.sin(base_ang)
    palm = [(tip[0] + ux * 5 * grow, tip[1] + uy * 5 * grow),
            (tip[0] + px * 3.2 * grow, tip[1] + py * 3.2 * grow),
            (tip[0] - ux * 2.5 * grow, tip[1] - uy * 2.5 * grow),
            (tip[0] - px * 3.2 * grow, tip[1] - py * 3.2 * grow)]
    d.polygon(palm, fill=C_DARK)
    d.point((round(tip[0] + px * 1.2), round(tip[1] + py * 1.2)), fill=C_MID2)
    spread = math.radians(56) * fan_open
    offsets = [-spread, -spread * 0.36, spread * 0.36, spread]
    lens = [11.0, 15.0, 15.0, 11.0]
    for k, (oang, ln) in enumerate(zip(offsets, lens)):
        ang = base_ang + oang
        L = ln * grow * (0.75 + 0.45 * wscale)
        bend = 1.6 * math.sin(time * 1.9 + k * 1.3 + (0 if side == "G" else 2.0))
        curl = (2.0 + 3.4 * fan_open) * (1 if oang >= 0 else -1)  # recourbement en griffe
        start = (tip[0] + px * (k - 1.5) * 1.9 + ux * 2.5 * grow, tip[1] + py * (k - 1.5) * 1.9 + uy * 2.5 * grow)
        mid = (start[0] + math.cos(ang) * L * 0.55 - math.sin(ang) * bend,
               start[1] + math.sin(ang) * L * 0.55 + math.cos(ang) * bend)
        end = (start[0] + math.cos(ang + curl * 0.09) * L * 0.55 + math.cos(ang) * L * 0.45,
               start[1] + math.sin(ang + curl * 0.09) * L * 0.55 + math.sin(ang) * L * 0.45)
        seg = catmull([start, mid, end], 10)
        w = [x * wscale for x in taper(len(seg), 1.6, 0.18)]
        ribbon(d, seg, [x + 0.65 for x in w], OUT)
        ribbon(d, seg, w, C_DARK)
        ribbon(d, seg, [max(0.25, x * 0.45) for x in w], C_MID2, off=0.3)
        d.line([seg[-1], (seg[-1][0] + math.cos(ang) * 1.5, seg[-1][1] + math.sin(ang) * 1.5)], fill=C_LIGHT, width=1)


def idle(direction, frame):
    im = Image.open(SRC_POKEMON / f"mimikyu_idle_{direction}.gif")
    im.seek(frame % im.n_frames)
    return im.convert("RGBA")


def eye_star(d, cx, cy, r):
    if r <= 0:
        return
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    ax, ay = np.abs(xx) / r, np.abs(yy) / r
    m = ax ** .62 + ay ** .62 <= 1.0
    er = m.copy(); er[1:-1, 1:-1] = (m[1:-1, 1:-1] & m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:])
    bord = m & ~er
    for dy, dx in zip(*np.where(m)):
        d.point((cx + int(dx) - r, cy + int(dy) - r), fill=EYE_OUTLINE if bord[dy, dx] else EYE_YELLOW)
    d.point((cx, cy - 1), fill=EYE_WHITE)
    if r >= 4:
        for ex, ey in ((r + 2, 0), (-r - 2, 0), (0, r + 2), (0, -r - 2)):
            d.point((cx + ex, cy + ey), fill=EYE_LIGHT); d.point((cx + ex, cy + ey - 1), fill=EYE_YELLOW)


class NPuff:
    """Bouffee de fumée native (Smoke_White/Purple), age comme les particules
    des scripts de l'ancien agent : taille par age, alpha aux extremites."""
    def __init__(self, rng, x, y, purple=False):
        ang = rng.uniform(0, 6.28); rad = rng.uniform(0, 9)
        self.x, self.y = x + math.cos(ang) * rad, y + math.sin(ang) * rad * 0.6
        self.vx, self.vy = math.cos(ang) * rng.uniform(0.6, 1.5), rng.uniform(-1.1, -0.35)
        self.age = 0; self.life = int(rng.uniform(11, 16))
        self.max = rng.uniform(14, 22); self.purple = purple; self.src = float(rng.uniform(0, 6.28))

    def step(self):
        self.age += 1; self.x += self.vx; self.y += self.vy; self.vy -= 0.02

    def draw(self, img, alpha_scale=1.0):
        t = self.age / self.life
        if t >= 1:
            return
        frames = SMOKE_PURPLE if self.purple else SMOKE_WHITE
        fidx = min(len(frames) - 1, int(t * len(frames)))
        size = max(7, round(7 + (self.max - 7) * min(1.0, self.age / 6.0) * (1 + 0.14 * math.sin(self.age * 0.8 + self.src))))
        alpha = min(1.0, self.age / 3.0) * min(1.0, (1 - t) * 3.0)
        srcf = frames[fidx]; v = srcf.resize((size, max(5, round(size * srcf.height / max(1, srcf.width)))), Image.NEAREST)
        paste_center(img, v, FX + self.x, FY + self.y, alpha * 0.96 * alpha_scale)


def star_poly(cx, cy, r):
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36); rr = r if i % 2 == 0 else r * 0.48
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


class NStar:
    """Ancienne étoile d'impact du dessin v8-v15 : 5 pointes pleines,
    bord sombre, coeur blanc, rose ou jaune. Naissance/eclat/declin."""
    def __init__(self, rng, x, y):
        self.x = x + rng.uniform(-12, 12); self.y = y + rng.uniform(-8, 8)
        self.vx = rng.uniform(-0.5, 0.5); self.vy = rng.uniform(-0.7, -0.2)
        self.age = 0; self.life = int(rng.uniform(8, 12)); self.size = rng.uniform(3.0, 4.8)
        self.pink = rng.random() < 0.45; self.phase = float(rng.uniform(0, 6.28))

    def step(self):
        self.age += 1; self.x += self.vx; self.y += self.vy

    def draw(self, img, alpha_scale=1.0):
        t = self.age / self.life
        if t >= 1:
            return
        r = self.size * (0.7 + 0.5 * math.sin(math.pi * min(1.0, t * 1.2))) * (1 + 0.18 * math.sin(self.age * 1.3 + self.phase))
        cx, cy = FX + self.x, FY + self.y
        d = ImageDraw.Draw(img)
        col = (255, 120, 180, 255) if self.pink else (255, 224, 60, 255)
        d.polygon(star_poly(cx, cy, r), fill=col, outline=OUT, width=1)
        d.ellipse([cx - 1.2, cy - 1.2, cx + 1.2, cy + 1.2], fill=(255, 255, 255, 255))


# --------------------------------------------------------------- chorégraphie
# chaque entree : (label, direction, idle_f, duree_ms, eye_r tuple, opts)
SEQ = []
def add(label, dir_, idle_f, dur, eye=(), phase=None, **kw):
    SEQ.append(dict(label=label, dir=dir_, idle=idle_f, dur=dur, eye=list(eye), phase=phase, **kw))

add("face, regard neutre", 0, 0, 150, eye=(1, 1))
add("les étoiles des yeux se dessinent", 0, 1, 110, eye=(3, 3))
add("ÉTOILES AUX YEUX !", 0, 2, 130, eye=(5, 5), lunge=(0, 1), squash=(1.03, 0.97))
add("scintillement gauche", 0, 3, 100, eye=(5, 3), lunge=(0, 1))
add("scintillement droite", 0, 0, 100, eye=(3, 5), lunge=(0, 1))
add("éclat final des yeux", 0, 1, 140, eye=(5, 5), lunge=(0, 1))
add("il se retourne", 1, 2, 90, eye=(3, 3))
add("profil, une étoile", 2, 3, 90, eye=(4,))
add("dos 3/4", 3, 0, 95)
add("dos au client", 4, 1, 110)
add("prêt à frapper, l'ombre remue sous le costume", 4, 2, 120, lunge=(0, 1), squash=(1.04, 0.94), shadow=13.5)

# émergence : la pointe avance le long de la boucle basse, en ondulant
for i, (rev, amp) in enumerate([(0.22, 1.0), (0.45, 1.6), (0.68, 2.2), (0.88, 2.8), (1.0, 3.2)]):
    add(f"les tentacules percent sous l'ourlet et bouclent ({i+1}/5)", 4, (i + 2) % 4, 100,
        lunge=(0, 1), squash=(1.05, 0.95), shadow=14.5, reveal=rev, amp=amp, morph=0.0, fan=0.35)

# éventail : les deux mains s'ouvrent grand, les tentacules onduleent librement
for i in range(6):
    morph = i / 5
    add(f"ÉVENTAIL ouvert, les tentacules ondulent ({i+1}/6)", 4, (i + 1) % 4, 105,
        lunge=(0, 1), squash=(1.03 - 0.01 * i, 0.97 + 0.01 * i), shadow=15,
        reveal=1.0, amp=4.2 + 1.6 * math.sin(i * 1.1), morph=morph, fan=0.55 + 0.45 * morph)

# jonction + déchirure : les pointes se joignent et ratissent en croisant
for i in range(10):
    tear = 0.5 - 0.5 * math.cos(i * 2.2)          # va-et-vient
    apex = i in (2, 5, 8)
    add(("DÉCHIRURE ! la fumée jaillit" if apex else "les griffes se joignent et déchirent"),
        4, (i + 2) % 4, 75 if not apex else 105,
        lunge=(0, 2), squash=(0.96, 1.05) if apex else (1.0, 1.0), shadow=15.5,
        reveal=1.0, amp=2.0, morph=1.0, fan=0.35 + 0.4 * tear, tear=tear, apex=apex, spawn=6 if apex else 0)

# débouclage : les tentacules se referment et rentrent sous l'ourlet
for i, (rev, mm) in enumerate([(1.0, 0.7), (0.82, 0.4), (0.58, 0.15), (0.34, 0.0), (0.14, 0.0)]):
    add(f"les tentacules débouclent et rentrent ({i+1}/5)", 4, (i + 3) % 4, 100,
        lunge=(0, 1), squash=(1.04, 0.95), shadow=14, reveal=rev, amp=2.2, morph=mm, fan=0.45, fade=1.0 - i * 0.06)

add("tout est rentré sous le déguisement", 4, 1, 130, squash=(1.02, 0.97), shadow=13)
add("dos, calme (il a fini)", 4, 2, 240, shadow=13)


def build_frame(idx, sp, puffs, stars, time):
    img = Image.open(SOL_AUBE).convert("RGBA").crop(CROP)
    jx, jy = sp.get("lunge", (0, 0)); sx, sy = sp.get("squash", (1.0, 1.0))
    # ombre de contact neutre resserrée (aucun halo)
    sr = sp.get("shadow", 13)
    glayer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glayer)
    gd.ellipse([FX + jx - sr * 0.66, FY + jy + 1 - sr * 0.16, FX + jx + sr * 0.66, FY + jy + 2 + sr * 0.16],
               fill=(12, 9, 8, 130))
    img.alpha_composite(glayer)

    # sprite (pixels nets)
    spr = idle(sp["dir"], sp["idle"])
    spr = spr.resize((max(4, round(32 * sx)), max(4, round(48 * sy))), Image.NEAREST)
    bb = spr.getbbox()
    if bb:
        px = int(FX + jx - (bb[0] + bb[2]) // 2); py = int(FY + jy - bb[3])
    else:
        px, py = FX - 16, FY - 48
    img.alpha_composite(spr, (px, py))

    # fumée native DERRIÈRE les tentacules : l'amas sert de fond clair,
    # les griffes sombres déchirent dessus et restent lisibles
    rev_now = sp.get("reveal", 0.0)
    smoke_scale = 1.0 if rev_now >= 0.98 else max(0.0, min(1.0, (rev_now - 0.35) / 0.63))
    for pf in puffs:
        pf.draw(img, smoke_scale)

    # tentacules PAR-DESSUS le sprite, racines visibles à l'ourlet
    reveal = sp.get("reveal", 0.0); morph = sp.get("morph", 0.0)
    if reveal > 0.02:
        base = lerp_pts(mirror(LOOP_G, "G"), mirror(FAN_G, "G"), morph)
        tear = sp.get("tear", 0.0)
        if tear:
            base = lerp_pts(base, mirror(TEAR_G, "G"), min(1.0, morph + 0.3))
            # la pointe ratisse : G balaie vers la droite en bas, D vers la gauche (croisement)
            base[-1] = (base[-1][0] + tear * 15, base[-1][1] + tear * 9)
            base[-2] = (base[-2][0] + tear * 8, base[-2][1] + tear * 5)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for side in ("G", "D"):
            ctrl = mirror(base, side)  # base deja croisee : le miroir croise l'autre cote
            ctrl_abs = [(FX + x * sx + jx, FY + y * sy + jy) for x, y in ctrl]
            ph = 0.0 if side == "G" else 2.1
            wob = []
            for j, (cxp, cyp) in enumerate(ctrl_abs):
                amp_j = (j / max(1, len(ctrl_abs) - 1)) * 2.4 * min(1.0, sp.get("amp", 2.0) / 2.5)
                wob.append((cxp + math.sin(time * 2.0 + j * 0.95 + ph) * amp_j,
                            cyp + math.cos(time * 1.6 + j * 0.8 + ph) * amp_j * 0.7))
            ctrl_abs = wob
            draw_tentacle(layer, side, ctrl_abs, reveal, sp.get("amp", 2.0), time, sp.get("fan", 0.5))
        fade = sp.get("fade", 1.0)
        if fade < 1.0:
            layer.putalpha(layer.getchannel("A").point(lambda q: round(q * fade)))
        img.alpha_composite(layer)
        # manchon d'ombre à l'ourlet : raccord continu, jamais caché
        md = ImageDraw.Draw(img)
        for side in ("G", "D"):
            rx, ry = FX + ROOT_OFF[side] * sx + jx, FY + ROOT_Y * sy + jy
            f = min(1.0, reveal + 0.25)
            md.ellipse([rx - 3.2 * f, ry - 2.2 * f, rx + 3.2 * f, ry + 2.2 * f],
                       fill=(C_DARK[0], C_DARK[1], C_DARK[2], int(240 * f)))
            md.point((round(rx - (2 if side == "G" else -2)), round(ry - 1)), fill=C_EDGE)

    # traits de déchirure : 3 entailles courtes diagonales au point frappé
    if sp.get("apex"):
        dd = ImageDraw.Draw(img)
        cx, cy = FX + STRIKE[0], FY + STRIKE[1]
        for (dx, dy, ln) in ((-7, -5, 9), (-1, -7, 11), (5, -4, 8)):
            x1, y1 = cx + dx, cy + dy
            dd.line([(x1, y1), (x1 + ln * 0.7, y1 + ln * 0.7)], fill=(82, 49, 181, 255), width=2)
            dd.line([(x1, y1), (x1 + ln * 0.7, y1 + ln * 0.7)], fill=(247, 231, 255, 255), width=1)

    if sp.get("reveal", 1.0) >= 0.9:
        for pf in stars:
            pf.draw(img)

    d = ImageDraw.Draw(img)
    for (ex, ey), r in zip(YEUX.get(sp["dir"], []), sp["eye"]):
        eye_star(d, px + round(ex * sx), py + round(ey * sy), int(r))
    return img.resize((W * UP, H * UP), Image.NEAREST)


def tear_x(sp):
    return 0


def main():
    outdir = HERE / "frames_v16"; outdir.mkdir(exist_ok=True)
    rng = np.random.default_rng(16016)
    puffs, stars, frames, time = [], [], [], 0.0
    for idx, sp in enumerate(SEQ):
        time += 0.55
        if sp.get("spawn"):
            for _ in range(sp["spawn"]):
                puffs.append(NPuff(rng, STRIKE[0], STRIKE[1], purple=False))
            for _ in range(2):
                stars.append(NStar(rng, STRIKE[0], STRIKE[1]))
        fr = build_frame(idx, sp, puffs, stars, time)
        fr.save(outdir / f"frame_{idx:02d}.png")
        frames.append(fr)
        for pf in puffs: pf.step()
        puffs = [pf for pf in puffs if pf.age < pf.life]
        for s in stars: s.step()
        stars = [s for s in stars if s.age < s.life]
    out = HERE / "apercu_mimiqui_griffes_ombre_v16.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:],
                   duration=[s["dur"] for s in SEQ], loop=0, disposal=2, optimize=False)
    total = sum(s["dur"] for s in SEQ)
    print(f"GIF v16 : {out.name} ({len(frames)} frames, {total} ms)")
    # planche de controle : vitesse des poses clefs
    keys = [2, 12, 15, 21, 24, 28, 33]
    keys = [k for k in keys if k < len(frames)]
    sheet = Image.new("RGBA", (frames[0].width * len(keys), frames[0].height), (40, 30, 20, 255))
    for i, k in enumerate(keys):
        sheet.alpha_composite(frames[k], (i * frames[0].width, 0))
    sheet.save(HERE / "planche_mimiqui_v16.png")
    try:
        import imageio_ffmpeg
        mp4 = HERE / "apercu_mimiqui_griffes_ombre_v16.mp4"
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-v", "error", "-i", str(out),
                        "-movflags", "+faststart", str(mp4)], check=True)
        print(f"MP4 : {mp4.name}")
    except Exception as e:
        print(f"MP4 ignore : {e}")
    manifest = {
        "version": "v16 (methode ancien agent retrouvee)",
        "methode": "dessin programme pixel par pixel, NEAREST partout, palette Shadow_Claw.dir native, fumee/etoiles natives Smoke_White + Lucky_Chant_Star_Yellow",
        "interdit_retire": ["texture du projet deformee (v15)", "amas genere du projet", "halo violet au sol", "brume autour de Mimikyu", "vrilles au sol"],
        "frames": len(frames), "duree_ms": total,
        "sequence": [s["label"] for s in SEQ],
    }
    (HERE / "manifeste_v16.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
    print("planche + manifeste_v16.json ecrits")


if __name__ == "__main__":
    main()
