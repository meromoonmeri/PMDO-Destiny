#!/usr/bin/env python3
"""Capacité Mimikyu « Griffes du Déguisement » — package PMDO utilisable en donjon.

Méthode native PMDO (packs des agents précédents : Patati-Patattrape,
Dark-Body-Press, Griffes_Tenebreuses) :
  - .dir = <int64 len(PNG)> + <PNG RGBA> + <int32 x, int32 y, int32 canaux, int32 nbFrames>
  - tilesheet : cases 128x128, 8 colonnes (frames), 8 lignes (directions),
    lecture gauche->droite puis haut->bas, alpha binaire 0/255
  - branchement : fiche Skill HitFX.Emitter.Anim.Anim.AnimIndex = nom du .dir
  - son associé : HitFX.Sound = "DUN_Shadow_Claw" (banque de sons du basegame)

Animation (row dir0 = vers le bas/sud ; les autres lignes sont des rotations
de la cellule autour du centre, convention des packs précédents) :
  les griffes d'ombre PRODUITES (référence utilisateur) naissent à l'ourlet
  du déguisement (centre de la cellule = Mimikyu), s'allongent depuis
  l'ourlet, martèlent le point devant lui (amas blanc produit pulsé +
  anciennes étoiles jaunes/roses bordées), double frappe, puis se
  rétractent jusqu'à l'ourlet. 15 frames, pas de sprite ni de fond dans
  les cellules (FX overlay transparent, comme les .dir du moteur).

Livraison installée dans l'arbre du mod (aucun commit) :
  game/Content/Particle/Griffes_Mimikyu.dir (+ .Dir8.png, le tilesheet)
  game/Data/Skill/griffes_deguisement.json
Reste à brancher côté basegame : la compétence dans le learnset de Mimikyu
(données monstre absentes de ce repo) + test au banc en jeu (non fait ici).
"""
from __future__ import annotations

import io
import json
import math
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
GAME = REPO / "game"
GEN_BRAS = HERE / "bras_ombre_mimiqui_genere.png"
GEN_FUMEE = HERE / "amas_fumee_calinerie_blanc_genere.png"
TEMPLATE = (HERE.parents[1] / "runtime" / "mimiqui_etoiles" / "nouvelle_animation_griffes"
            / "lets_snuggle_forever-griffes-test-only.json")

NOM_DIR = "Griffes_Mimikyu"
CSC = 2                    # suréchantillonnage interne des cellules
N = 128                    # cellule native
S = N * CSC                # cellule suréchantillonnée (256)
DIRS = 8
ANGLES = {0: 0, 1: -45, 2: -90, 3: -135, 4: 180, 5: 135, 6: 90, 7: 45}
OUT = (10, 8, 20)
CLAW_D = (26, 14, 48)

RACINE = {"G": (57, 66), "D": (71, 66)}   # ourlet du déguisement, de part et d'autre du centre de cellule
STRIKE = (64, 27)                        # point devant lui (orientation de base = nord/dir4, comme le croquis)

# Trajectoires du croquis utilisateur : sortie sous l'ourlet, grande boucle
# basse vers le côté, remontée le long du corps, griffes convergentes en haut.
def _miroir(pts):
    return [(128 - x, y) for (x, y) in pts]


LOOP_G = [(57, 66), (49, 79), (38, 85), (29, 72), (25, 50), (27, 33), (37, 22), (51, 18)]
LOOP_D = _miroir(LOOP_G)
STRIKE_G = [(57, 66), (49, 79), (38, 85), (29, 72), (26, 52), (31, 36), (43, 27), (56, 25)]
STRIKE_D = _miroir(STRIKE_G)
CHEMINS = {"L": {"G": LOOP_G, "D": LOOP_D}, "S": {"G": STRIKE_G, "D": STRIKE_D}}

# (label, varianteG, pG, varianteD, pD, mat, échelle amas, alpha amas, étoiles, manchon)
PHASES = [
    ("l'ombre gonfle sous l'ourlet",        "L", 0.0,  "L", 0.0,  0.0,  0.0,  0.0,  0, 0.55),
    ("les griffes percent de l'ourlet",     "L", 0.30, "L", 0.30, 0.6,  0.0,  0.0,  0, 1.0),
    ("les griffes se matérialisent",        "L", 0.55, "L", 0.55, 0.85, 0.0,  0.0,  0, 1.0),
    ("les griffes bouclent autour de lui",  "L", 0.80, "L", 0.80, 1.0,  0.0,  0.0,  0, 1.0),
    ("griffes posées en haut, prêtes",      "L", 1.0,  "L", 1.0,  1.0,  0.0,  0.0,  0, 1.0),
    ("FRAPPE gauche !",                     "S", 1.0,  "L", 1.0,  1.0,  0.38, 0.95, 3, 1.0),
    ("FRAPPE droite !",                     "L", 1.0,  "S", 1.0,  1.0,  0.55, 0.95, 4, 1.0),
    ("FRAPPE gauche, 2e rafale !",          "S", 1.0,  "L", 1.0,  1.0,  0.70, 1.0,  5, 1.0),
    ("FRAPPE droite, 2e rafale !",          "L", 1.0,  "S", 1.0,  1.0,  0.85, 1.0,  6, 1.0),
    ("DOUBLE FRAPPE des deux griffes !",    "S", 1.0,  "S", 1.0,  1.0,  1.0,  1.0,  8, 1.0),
    ("la fumée déborde du point",           "L", 1.0,  "L", 1.0,  1.0,  1.08, 1.0,  5, 1.0),
    ("DOUBLE FRAPPE encore !",              "S", 1.0,  "S", 1.0,  1.0,  1.15, 1.0,  9, 1.0),
    ("les griffes tiennent, tremblantes",   "S", 1.0,  "S", 1.0,  1.0,  1.05, 0.95, 4, 1.0),
    ("dématérialisation : les griffes palissent", "L", 0.80, "L", 0.80, 0.8, 0.85, 0.9, 2, 0.9),
    ("les griffes débouclent et rentrent",  "L", 0.55, "L", 0.55, 0.6,  0.55, 0.75, 0, 0.75),
    ("les griffes rentrent sous l'ourlet",  "L", 0.30, "L", 0.30, 0.4,  0.30, 0.55, 0, 0.6),
    ("plus que l'ombre sous le déguisement", "L", 0.12, "L", 0.12, 0.25, 0.0,  0.0,  0, 0.45),
]
DURATIONS = [4, 3, 3, 3, 2, 3, 3, 2, 3, 4, 3, 4, 3, 3, 3, 4, 5]   # ticks @60fps (aperçu)


def _detoure(path: Path, hauteur: int) -> Image.Image:
    """Texture produite détourée du fond magenta, réduite en suréchantillonnage."""
    im = Image.open(path).convert("RGB")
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
    out = out.resize((max(8, round(out.width * hauteur / out.height)), hauteur), Image.LANCZOS)
    return out


def _ancrage_racine(tex: Image.Image):
    a = np.asarray(tex)
    ys, xs = np.where(a[:, :, 3] > 40)
    ymax = int(ys.max())
    return int(xs[ys >= ymax - 2].mean()), ymax


BRAS = _detoure(GEN_BRAS, 120)
BRAS_D = BRAS.transpose(Image.FLIP_LEFT_RIGHT)
ANC = {"G": _ancrage_racine(BRAS), "D": _ancrage_racine(BRAS_D)}
BRAS_LEN = 120 / CSC                       # 60 px natif
AMAS = _detoure(GEN_FUMEE, 90)


def _revele(tex, anc0, mat):
    arr = np.asarray(tex).astype(np.float32)
    yy = np.arange(tex.height)[:, None]
    t = np.clip((anc0[1] - yy) / max(anc0[1], 1), 0.0, 1.0)
    rampe = np.clip((mat - t) * 5.0 + 1.0, 0.0, 1.0)
    rampe = np.where(yy > anc0[1], 1.0, rampe)
    arr[:, :, 3] *= rampe * min(1.0, 0.7 + 0.5 * mat)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def _transforme(tex, anc0, ang, lsc, thick):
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


def _coller(img, layer, anc, cx, cy):
    x, y = cx - anc[0], cy - anc[1]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(img.width, x + layer.width), min(img.height, y + layer.height)
    if x1 <= x0 or y1 <= y0:
        return
    sub = layer.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    img.paste(sub, (x0, y0), sub)


def _placer_bras(img, side, racine_nat, main_nat, mat):
    tex = _revele(BRAS if side == "G" else BRAS_D, ANC[side], mat)
    dx = (main_nat[0] - racine_nat[0]) * CSC
    dy = (main_nat[1] - racine_nat[1]) * CSC
    ang = math.degrees(math.atan2(dx, -dy))
    lsc = math.hypot(dx, dy) / CSC / BRAS_LEN * 1.15
    layer, anc = _transforme(tex, ANC[side], ang, lsc, 1.0)
    anc = (int(round(anc[0])), int(round(anc[1])))
    _coller(img, layer, anc, racine_nat[0] * CSC, racine_nat[1] * CSC)


def _star_poly(cx, cy, r):
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        rr = r if i % 2 == 0 else r * 0.48
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def _catmull(points, par=10):
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for j in range(par):
            t = j / par
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                                    + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                                    + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    out.append(points[-1])
    return out


def _warp_bras(img, tex, anc0, chemin_nat, p_vis, thick=1.0):
    """Plaque la texture du bras produit le long de la courbe (déformation
    réelle) : la racine suit le début du tracé, la main suit la pointe
    visible (p_vis = fraction de parcours couverte)."""
    chemin = [(x * CSC, y * CSC) for (x, y) in _catmull(chemin_nat, 12)]
    cum = [0.0]
    for i in range(1, len(chemin)):
        cum.append(cum[-1] + math.hypot(chemin[i][0] - chemin[i - 1][0], chemin[i][1] - chemin[i - 1][1]))
    total = cum[-1]
    if total <= 0 or p_vis <= 0.01:
        return
    vis = total * p_vis
    pas = 2.0
    nb = max(2, int(total / pas) + 1)
    js = np.searchsorted(np.array(cum), np.linspace(0, total, nb))
    js = np.clip(js, 0, len(chemin) - 1)
    P = np.array([chemin[j] for j in js], dtype=np.float32)
    SV = np.array([cum[j] for j in js], dtype=np.float32)
    T = np.zeros_like(P)
    T[1:-1] = P[2:] - P[:-2]
    T[0] = P[1] - P[0]
    T[-1] = P[-1] - P[-2]
    T = T / np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-6)
    PERP = np.stack([-T[:, 1], T[:, 0]], axis=1)
    mrg = tex.width // 2 + 8
    x0 = max(0, int(P[:, 0].min()) - mrg); x1 = min(img.width, int(P[:, 0].max()) + mrg + 1)
    y0 = max(0, int(P[:, 1].min()) - mrg); y1 = min(img.height, int(P[:, 1].max()) + mrg + 1)
    if x1 <= x0 or y1 <= y0:
        return
    texarr = np.asarray(tex).astype(np.float32)
    dst = np.asarray(img).astype(np.float32)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    pix = np.stack([xx.ravel().astype(np.float32), yy.ravel().astype(np.float32)], axis=1)
    idx = np.empty(len(pix), dtype=int)
    for d0 in range(0, len(pix), 8000):
        bloc = pix[d0:d0 + 8000]
        d2 = ((bloc[:, None, :] - P[None, :, :]) ** 2).sum(axis=2)
        idx[d0:d0 + 8000] = np.argmin(d2, axis=1)
    rel = pix - P[idx]
    d_perp = (rel * PERP[idx]).sum(axis=1)
    s_cur = SV[idx]
    frac = np.clip(s_cur / max(vis, 1e-6), 0.0, 1.0)
    tx = np.round(anc0[0] + d_perp / (thick * (1.7 - 0.9 * frac))).astype(int)  # racine épaissie (texture pointue à la base)
    ty = np.round(anc0[1] * (1.0 - frac)).astype(int)
    dans = (s_cur <= vis + 3) & (tx >= 0) & (tx < tex.width) & (ty >= 0) & (ty < tex.height)
    if not dans.any():
        return
    txc = np.clip(tx, 0, tex.width - 1)
    tyc = np.clip(ty, 0, tex.height - 1)
    src = texarr[tyc, txc]
    al = np.clip(src[:, 3:4] / 255.0, 0, 1) * dans[:, None]
    vue = dst[y0:y1, x0:x1].reshape(-1, 4)
    vue[:, :3] = src[:, :3] * al + vue[:, :3] * (1 - al)
    vue[:, 3:4] = src[:, 3:4] * al + vue[:, 3:4] * (1 - al)
    dst[y0:y1, x0:x1] = vue.reshape(y1 - y0, x1 - x0, 4)
    img.paste(Image.fromarray(np.clip(dst, 0, 255).astype(np.uint8), "RGBA"), (0, 0))



def _etoiles(img, idx_phase, n, rayon):
    if n <= 0:
        return
    rng = np.random.default_rng(100 + idx_phase)
    d = ImageDraw.Draw(img)
    cx, cy = STRIKE[0] * CSC, STRIKE[1] * CSC
    for _ in range(n):
        a = rng.uniform(0, 6.283)
        dist = rng.uniform(0.15, 1.0) * rayon * CSC
        x, y = cx + math.cos(a) * dist, cy + math.sin(a) * dist * 0.8
        r = rng.uniform(3.5, 6.5) * CSC
        col = (255, 120, 180) if rng.random() < 0.5 else (255, 224, 60)
        d.polygon(_star_poly(x, y, r), fill=col + (255,), outline=OUT + (255,), width=1)
        cr = max(1.5, r * 0.18)
        d.ellipse([x - cr, y - cr, x + cr, y + cr], fill=(255, 255, 255, 255))


def _manchon(img, racine_nat, force):
    if force <= 0.03:
        return
    d = ImageDraw.Draw(img)
    x, y = racine_nat[0] * CSC, racine_nat[1] * CSC
    rx, ry = (1.5 + 1.8 * force) * CSC, (1.2 + 1.2 * force) * CSC
    d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=CLAW_D + (int(240 * force),))
    d.point((int(x), int(y - 2 * CSC)), fill=(205, 95, 255, int(220 * force)))


def frame_base(idx_phase: int) -> Image.Image:
    """Cellule suréchantillonnée (256) orientation de base = nord (dir4, comme le croquis)."""
    label, varG, pG, varD, pD, mat, csc, caf, nstars, cuff = PHASES[idx_phase]
    cell = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    _manchon(cell, RACINE["G"], cuff)
    _manchon(cell, RACINE["D"], cuff)
    if csc > 0.02 and caf > 0.02:
        pulse = 1 + 0.08 * math.sin(idx_phase * 2.1)
        w = max(8, round(AMAS.width * csc * pulse))
        h = max(8, round(AMAS.height * csc * pulse))
        amas = AMAS.resize((w, h), Image.LANCZOS).rotate(idx_phase * 6, resample=Image.BICUBIC, expand=True)
        if caf < 0.99:
            amas.putalpha(amas.getchannel("A").point(lambda v: int(v * caf)))
        _coller(cell, amas, (amas.width // 2, amas.height // 2), STRIKE[0] * CSC, STRIKE[1] * CSC)
        _etoiles(cell, idx_phase, nstars, rayon=26 * csc)
    if mat > 0.01:
        _warp_bras(cell, _revele(BRAS, ANC["G"], mat), ANC["G"], CHEMINS[varG]["G"], pG)
        _warp_bras(cell, _revele(BRAS_D, ANC["D"], mat), ANC["D"], CHEMINS[varD]["D"], pD)
    _manchon(cell, RACINE["G"], cuff)
    _manchon(cell, RACINE["D"], cuff)
    return cell


def _finaliser(cell_ss: Image.Image) -> Image.Image:
    """256 -> 128, alpha binaire 0/255 (convention moteur des packs précédents)."""
    petit = cell_ss.resize((N, N), Image.LANCZOS)
    a = np.asarray(petit).copy()
    a[:, :, 3] = np.where(a[:, :, 3] > 110, 255, 0).astype(np.uint8)
    a[a[:, :, 3] == 0, :3] = 0
    return Image.fromarray(a, "RGBA")


def toutes_frames():
    by_dir = {}
    for di in range(DIRS):
        rang = []
        for k in range(len(PHASES)):
            base = frame_base(k)
            rot = ANGLES[di] - 180
            if rot != 0:
                base = base.rotate(rot, resample=Image.BICUBIC, expand=False)
            rang.append(_finaliser(base))
        by_dir[di] = rang
    return by_dir


def ecrire_dir(by_dir, out_dir: Path, out_png: Path):
    T = len(PHASES)
    sheet = Image.new("RGBA", (N * T, N * DIRS), (0, 0, 0, 0))
    for di in range(DIRS):
        for k in range(T):
            sheet.alpha_composite(by_dir[di][k], (k * N, di * N))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)
    b = io.BytesIO()
    sheet.save(b, format="PNG")
    png = b.getvalue()
    out_dir.write_bytes(struct.pack("<q", len(png)) + png + struct.pack("<iiii", N, N, 4, T))
    return sheet, T


def apercu_gif(by_dir, out: Path):
    T = len(PHASES)
    z = 2
    frames = []
    for k in range(T):
        row = Image.new("RGBA", (DIRS * N * z + 40, N * z + 50), (110, 74, 44, 255))
        dd = ImageDraw.Draw(row)
        for di in range(DIRS):
            fr = by_dir[di][k]
            bg = Image.new("RGBA", fr.size, (110, 74, 44, 255))
            bg.alpha_composite(fr)
            row.paste(bg.convert("RGBA").resize((N * z, N * z), Image.NEAREST), (20 + di * N * z, 30))
            dd.text((20 + di * N * z + 6, 30 + N * z + 6), f"dir{di}", fill=(255, 224, 150))
        frames.append(row.convert("RGB"))
    dur = [max(15, round(t * 1000 / 60 / 10) * 10) for t in DURATIONS]
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=dur, loop=0, disposal=2, optimize=False)
    return out


def ecrire_fiche(out: Path):
    """Fiche Skill utilisable en donjon : modèle des packs Z, débarrassée
    des mécanismes Z (charge, terrain), puissance/élément/son de la capacité."""
    d = json.loads(TEMPLATE.read_text(encoding="utf-8"))
    o = d["Object"]
    o["Name"] = {"DefaultText": "Disguise Claws",
                 "LocalTexts": {"fr": "Griffes du Déguisement"}}
    o["Desc"] = {"DefaultText": "Mimikyu lashes out with shadow claws bursting from beneath its disguise, pummeling the target in a frenzy and bursting it with a cloud of stars.",
                 "LocalTexts": {"fr": "Mimikyu laisse ses griffes d'ombre jaillir de sous son déguisement et martèle l'adversaire en rafale, achevant la frappe dans un éclat d'étoiles."}}
    o["Released"] = True
    o["Comment"] = "Capacité signature Mimikyu (Destiny) : griffes du déguisement. .dir Griffes_Mimikyu (8 dirs, 15 frames), son DUN_Shadow_Claw."
    o["IndexNum"] = 950
    o["BaseCharges"] = 12
    o["Strikes"] = 1
    data = o["Data"]
    data["Element"] = "ghost"
    data["SkillStates"] = [
        {"$type": "PMDC.Dungeon.ContactState, PMDC"},
        {"$type": "RogueEssence.Dungeon.BasePowerState, RogueEssence", "Power": 70},
    ]
    data["BeforeTryActions"] = []
    data["BeforeActions"] = []
    data["OnHitTiles"] = []
    hf = data["HitFX"]
    hf["Delay"] = 18
    hf["AbsoluteDelay"] = True
    hf["Sound"] = "DUN_Shadow_Claw"
    anim = hf["Emitter"]["Anim"]["Anim"]
    anim["AnimIndex"] = NOM_DIR
    anim["FrameTime"] = 3
    hf["ScreenMovement"] = {"MinShake": 0, "MaxShake": 2, "MaxShakeTime": 12}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


if __name__ == "__main__":
    assert GAME.exists(), GAME
    assert TEMPLATE.exists(), TEMPLATE
    pack = HERE / "capacite_griffes_mimikyu"
    pack.mkdir(parents=True, exist_ok=True)

    by_dir = toutes_frames()

    # 1) tilesheet + .dir natif installés dans l'arbre du mod
    particle_dir = GAME / "Content" / "Particle"
    dir_path = particle_dir / f"{NOM_DIR}.dir"
    png_path = particle_dir / f"{NOM_DIR}.Dir8.png"
    sheet, T = ecrire_dir(by_dir, dir_path, png_path)
    print(f"[tilesheet] {png_path} : {sheet.width}x{sheet.height} (cases {N}px, {T} frames x {DIRS} dirs)")
    print(f"[.dir] {dir_path} : {dir_path.stat().st_size} octets")

    # 2) fiche Skill installée dans l'arbre du mod (+ copie dans le pack)
    fiche = ecrire_fiche(GAME / "Data" / "Skill" / "griffes_deguisement.json")
    print(f"[fiche] {fiche}")
    fiche_pack = ecrire_fiche(pack / "griffes_deguisement.json")

    # 3) aperçus pack : planche + gif 8 directions
    planche = Image.new("RGBA", sheet.size, (110, 74, 44, 255))
    planche.alpha_composite(sheet)
    planche.convert("RGB").save(pack / "planche_griffes_mimikyu.png")
    gif = apercu_gif(by_dir, pack / "apercu_capacite_8dirs.gif")
    print(f"[apercu] {pack / 'planche_griffes_mimikyu.png'} + {gif.name}")

    # 4) relecture de contrôle du .dir écrit
    brut = dir_path.read_bytes()
    (lg,) = struct.unpack_from("<q", brut, 0)
    x, y, canaux, nb = struct.unpack_from("<iiii", brut, 8 + lg)
    im_relue = Image.open(io.BytesIO(brut[8:8 + lg]))
    assert (x, y, canaux, nb) == (N, N, 4, T) and im_relue.size == sheet.size
    print(f"[contrôle] .dir relu : PNG {im_relue.size}, métadonnées x={x} y={y} canaux={canaux} frames={nb} OK")

    (pack / "manifeste.json").write_text(json.dumps({
        "capacite": "Griffes du Déguisement (Mimikyu) — capacité utilisable en donjon",
        "fichiers_installes_mod": [
            "game/Content/Particle/Griffes_Mimikyu.dir",
            "game/Content/Particle/Griffes_Mimikyu.Dir8.png (tilesheet source, 128x128, 15 frames x 8 directions)",
            "game/Data/Skill/griffes_deguisement.json",
        ],
        "format_dir": "<int64 len(PNG)> + <PNG RGBA> + <int32 x,y,canaux,frames> (méthode native des packs précédents)",
        "branchement": "HitFX.Emitter.Anim.AnimIndex = 'Griffes_Mimikyu', FrameTime=3, AnimDir=-1 (direction du lanceur)",
        "son": "HitFX.Sound = DUN_Shadow_Claw (banque de sons du basegame ; nom déjà référencé dans le repo)",
        "gameplay": "Spectre, physique, puissance 70, contact, dash portée 3 (HitboxAction du modèle), 12 charges, Released=true, IndexNum=950 (à remapper si collision à l'intégration)",
        "animation": [p[0] for p in PHASES],
        "durations_ticks_60fps": DURATIONS,
        "reste_a_faire": [
            "brancher la compétence dans le learnset de Mimikyu (données monstre du basegame, absentes de ce repo : ajouter griffes_deguisement au moveset de mimikyu)",
            "test au banc en jeu PMDO Dev 0.8.12 : lancer la capacité dans les 8 directions, régler HitFX.Delay/FrameTime si la frappe désynchronise",
            "vérifier en jeu que le son DUN_Shadow_Claw existe bien dans la banque installée",
        ],
        "livraison": "fichiers du mod écrits dans le repo (aucun commit/push) ; NON testé en jeu dans ce sandbox",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Terminé : capacité Mimikyu packagée (.dir + tilesheet + fiche Skill + son).")
