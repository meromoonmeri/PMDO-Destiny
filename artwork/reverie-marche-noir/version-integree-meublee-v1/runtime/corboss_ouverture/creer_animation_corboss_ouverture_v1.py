#!/usr/bin/env python3
"""Animation théâtrale d'ouverture de boîte au Marché noir — CORBOSS (v1.2).

Déroulement demandé :
1. Extinction progressive des lumières (noir quasi complet).
2. Projecteurs de scène (cônes lumineux des banques natives Encore,
   Encore_Spotlight_Front, tournés et balayant en diagonale, se croisant
   au-dessus de la scène ; flaque Encore_Spotlight_Base aux pieds).
3. Corboss tourne ostensiblement le dos et semble préparer quelque chose
   (petits reflets mystérieux, rien n'est révélé).
4. Il se retourne lentement face au joueur ; les faisceaux convergent sur lui.
5. Flash blanc puissant qui illumine brièvement toute la scène.

Rendu : sol aube du Marché noir, résolution native, sprite Corboss PMDO,
faisceaux = cônes natifs Encore_Spotlight_Front pivotés autour de leur
apex (source), adoucis en transparence. Aperçu seul : GIF + planche.
Rien d'installé.
"""
from __future__ import annotations
import io, json, math, struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EC = HERE.parents[1] / "editeur-complet"
SOL_AUBE = HERE.parents[2] / "version-validee-ambiances-vides" / "ambiances" / "reverie_marche_noir_aube.png"
REFSZ = Path("/home/user/refsZ")
CROP = (486, 110, 598, 232)
W, H = CROP[2] - CROP[0], CROP[3] - CROP[1]
UP = 5
FX, FY = 541 - CROP[0], 178 - CROP[1]  # pieds de Corboss


def bank(name):
    b = (REFSZ / f"{name}.dir").read_bytes()
    k = struct.unpack_from("<q", b)[0]
    im = Image.open(io.BytesIO(b[8:8 + k])).convert("RGBA")
    w, h, _c, n = struct.unpack_from("<iiii", b, 8 + k)
    return [im.crop((i * w, 0, (i + 1) * w, h)).copy() for i in range(n)]


FRONT = bank("Encore_Spotlight_Front")
BASE = bank("Encore_Spotlight_Base")


def cone_art():
    """Cône Encore le plus grand, recadré ; apex = (x, y) dans le crop."""
    best, bb = None, None
    for f in FRONT:
        b = f.getbbox()
        if b and (bb is None or (b[3] - b[1]) > (bb[3] - bb[1])):
            best, bb = f, b
    crop = best.crop(bb)
    apex = ((bb[0] + bb[2]) / 2 - bb[0], 1.0)
    return crop, apex


CONE, APEX = cone_art()
def _largest_crop(frames):
    from scipy import ndimage
    best = None
    for f in frames:
        m = np.array(f)[:, :, 3] > 10
        lab, n = ndimage.label(m)
        if n == 0:
            continue
        sizes = ndimage.sum(m, lab, range(1, n + 1))
        sl = ndimage.find_objects(lab)[int(np.argmax(sizes))]
        crop = f.crop((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
        if best is None or crop.width * crop.height > best.width * best.height:
            best = crop
    return best


POOL = _largest_crop(BASE)  # ellipse seule, sans le point parasite en haut de cellule


def idle(direction, frame):
    im = Image.open(EC / "assets" / "pokemon" / f"honchkrow_idle_{direction}.gif")
    im.seek(frame % im.n_frames)
    return im.convert("RGBA")


BEAM_CANVAS = (280, 240)
BEAM_ORIGIN = (140, 18)


def make_beam(src, aim, alpha_scale):
    """Faisceau depuis src vers aim : cône Encore pivoté autour de son apex."""
    dx, dy = aim[0] - src[0], aim[1] - src[1]
    dist = math.hypot(dx, dy)
    tilt = math.degrees(math.atan2(dx, dy))  # + : base vers la droite
    length = dist * 1.25
    scale = length / CONE.height
    w2 = max(6, round(CONE.width * scale))
    cone = CONE.resize((w2, max(8, round(length))), Image.BICUBIC)
    a = np.array(cone).astype(np.float32)
    a[..., 0] = np.clip(a[..., 0] * 1.0, 0, 255)
    a[..., 1] = np.clip(a[..., 1] * 0.99, 0, 255)
    a[..., 2] = np.clip(a[..., 2] * 0.90, 0, 255)
    a[..., 3] = np.clip(a[..., 3] * alpha_scale, 0, 255)
    cone = Image.fromarray(a.astype(np.uint8), "RGBA")
    canvas = Image.new("RGBA", BEAM_CANVAS, (0, 0, 0, 0))
    ax, ay = APEX[0] * scale, APEX[1] * scale
    canvas.alpha_composite(cone, (round(BEAM_ORIGIN[0] - ax), round(BEAM_ORIGIN[1] - ay)))
    rot = canvas.rotate(tilt, resample=Image.BICUBIC, center=BEAM_ORIGIN)
    return rot


def paste_beam(img, src, aim, alpha_scale):
    rot = make_beam(src, aim, alpha_scale)
    img.alpha_composite(rot, (round(src[0] - BEAM_ORIGIN[0]), round(src[1] - BEAM_ORIGIN[1])))


def darken(img, factor):
    if factor >= 0.999:
        return img
    a = np.array(img).astype(np.float32)
    a[..., 0] *= factor; a[..., 1] *= factor; a[..., 2] *= factor
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def sparkle(d, cx, cy, r, alpha):
    col = (255, 240, 170, alpha)
    pts = []
    for i in range(8):
        ang = math.radians(i * 45)
        rr = r if i % 2 == 0 else r * 0.25
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=col)
    d.point((cx, cy), fill=(255, 255, 240, alpha))


SRC_L = (6, 2); SRC_R = (W - 6, 2); SRC_C = (W // 2, 0)


def build(spec):
    img = Image.open(SOL_AUBE).convert("RGBA").crop(CROP)
    spr = idle(spec["dir"], spec["idle"])
    bb = spr.getbbox()
    px = int(FX - (bb[0] + bb[2]) / 2); py = int(FY - bb[3])
    # ombre de contact (assombrie avec la scène)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse([FX - 9, FY - 1, FX + 9, FY + 3], fill=(12, 9, 8, 130))
    img.alpha_composite(layer)
    img.alpha_composite(spr, (px, py))
    img = darken(img, spec["dark"])
    # flaque de lumière aux pieds (banque Base native, réduite)
    pa = spec.get("pool", 0.0)
    if pa > 0:
        pw = max(10, round(POOL.width * 0.62))
        pool = POOL.resize((pw, max(6, round(POOL.height * pw / POOL.width))), Image.BICUBIC)
        pool.putalpha(pool.getchannel("A").point(lambda q: round(q * pa)))
        img.alpha_composite(pool, (round(FX - pw / 2), round(FY - 3 - pool.height / 2)))
    # faisceaux
    for src, aim, al in spec.get("beams", []):
        paste_beam(img, src, aim, al)
    d = ImageDraw.Draw(img)
    # reflets mystérieux pendant que Corboss prépare (dos tourné) :
    # petit amas d'étincelles basses près de sa griffe, scintillement intermittent
    if spec.get("glint"):
        ph = spec["glint_phase"]
        cluster = ((FX + 12, FY - 7, 2.2, 0.0), (FX + 17, FY - 9, 1.6, 1.3), (FX + 8, FY - 5, 1.8, 2.6),
                   (FX + 15, FY - 4, 1.3, 3.9), (FX + 10, FY - 11, 1.5, 5.2), (FX - 10, FY - 4, 1.4, 4.4))
        for (gx, gy, gr, off) in cluster:
            aa = int(170 * (max(0.0, math.sin(ph * 2.0 + off)) ** 2))
            if aa > 25:
                sparkle(d, gx, gy, gr, aa)
    # Corboss éclairé par les faisceaux (copie du sprite par-dessus, alpha selon phase)
    lit = spec.get("lit", 0.0)
    if lit > 0:
        spr2 = spr.copy()
        spr2.putalpha(spr.getchannel("A").point(lambda q: round(q * lit)))
        img.alpha_composite(spr2, (px, py))
    # flash final
    fa = spec.get("flash", 0)
    if fa > 0:
        img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, fa)), (0, 0))
    return img.resize((W * UP, H * UP), Image.NEAREST)


def sweep_aims(p):
    """Point visé par chaque projecteur pendant le balayage (phase dos)."""
    s = math.sin(p * math.tau * 1.2)
    return {
        "L": (FX + 30 * s, FY - 20 - 6 * math.sin(p * math.tau * 2.4)),
        "R": (FX - 30 * math.sin(p * math.tau * 1.2 + 1.1), FY - 20 - 6 * math.cos(p * math.tau * 2.0)),
        "C": (FX + 13 * math.sin(p * math.tau * 0.8 + 2.0), FY - 28),
    }


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_pt(p, q, t):
    return (lerp(p[0], q[0], t), lerp(p[1], q[1], t))


def sequence():
    S = []
    def add(label, dir_, idle_f, dur, dark=1.0, beams=(), pool=0.0, glint=False, gp=0.0, flash=0, lit=0.0):
        S.append(dict(label=label, dir=dir_, idle=idle_f, dur=dur, dark=dark,
                      beams=list(beams), pool=pool, glint=glint, glint_phase=gp, flash=flash, lit=lit))
    # scène normale, Corboss de face
    add("Corboss de face, marché noir éclairé", 0, 0, 150)
    add("le joueur confirme l'ouverture…", 0, 1, 120)
    # 1. extinction progressive
    for i, dk in enumerate((0.78, 0.55, 0.34, 0.18, 0.07)):
        add(f"extinction des lumières ({i+1}/5)", 0, 2 + (i % 2), 95, dark=dk)
    # 2-3. projecteurs successifs, Corboss se retourne (dos au joueur)
    a0 = sweep_aims(0.0)
    add("1er projecteur ! Corboss se retourne…", 1, 2, 95, dark=0.07,
        beams=[(SRC_L, a0["L"], 0.62)])
    add("2e projecteur !", 2, 3, 95, dark=0.07,
        beams=[(SRC_L, a0["L"], 0.62), (SRC_R, a0["R"], 0.62)])
    add("3e projecteur ! dos au joueur", 3, 0, 95, dark=0.07,
        beams=[(SRC_L, a0["L"], 0.62), (SRC_R, a0["R"], 0.62), (SRC_C, a0["C"], 0.40)])
    # dos tourné : il prépare quelque chose, les faisceaux se croisent
    n_back = 6
    for i in range(n_back):
        p = i / n_back
        a = sweep_aims(p)
        add("il prépare quelque chose, dos tourné…", 4, i % 4, 125, dark=0.07,
            beams=[(SRC_L, a["L"], 0.62), (SRC_R, a["R"], 0.62), (SRC_C, a["C"], 0.40)],
            pool=0.35, glint=True, gp=i * 1.7, lit=0.3)
    # 4. révélation : il se retourne lentement, les faisceaux convergent
    a_end = sweep_aims(1.0)
    conv = {"L": (FX - 7, FY - 15), "R": (FX + 7, FY - 15), "C": (FX, FY - 19)}
    for j, (dr, idf) in enumerate(((3, 1), (2, 2), (1, 3))):
        t = (j + 1) / 3
        a = {k: lerp_pt(a_end[k], conv[k], t) for k in conv}
        add("il se retourne lentement…", dr, idf, 110, dark=0.07,
            beams=[(SRC_L, a["L"], lerp(0.62, 0.82, t)), (SRC_R, a["R"], lerp(0.62, 0.82, t)),
                   (SRC_C, a["C"], lerp(0.40, 0.58, t))],
            pool=lerp(0.35, 0.85, t), lit=lerp(0.3, 0.8, t))
    add("RÉVÉLATION ! face au joueur, faisceaux sur lui", 0, 0, 140, dark=0.07,
        beams=[(SRC_L, conv["L"], 0.85), (SRC_R, conv["R"], 0.85), (SRC_C, conv["C"], 0.60)],
        pool=0.95, lit=0.9)
    # 5. flash final
    add("FLASH !", 0, 1, 80, dark=0.07, flash=255)
    add("le flash s'estompe…", 0, 2, 70, dark=0.25, flash=150)
    add("retour à la lumière", 0, 3, 70, dark=0.6, flash=55)
    add("Corboss de face, prêt à révéler la boîte", 0, 0, 240, dark=1.0)
    return S


def main():
    SEQ = sequence()
    frames = [build(sp) for sp in SEQ]
    outdir = HERE / "frames_v1"; outdir.mkdir(exist_ok=True)
    for i, fr in enumerate(frames):
        fr.save(outdir / f"frame_{i:02d}.png")
    out = HERE / "apercu_corboss_ouverture_v1.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:],
                   duration=[s["dur"] for s in SEQ], loop=0, disposal=2, optimize=False)
    print(f"GIF {out.name} : {len(frames)} frames, {sum(s['dur'] for s in SEQ)} ms")
    keys = [1, 6, 9, 13, 19, 20, 23]
    keys = [k for k in keys if k < len(frames)]
    sheet = Image.new("RGBA", (frames[0].width * len(keys), frames[0].height), (40, 30, 20, 255))
    for j, k in enumerate(keys):
        sheet.alpha_composite(frames[k], (j * frames[0].width, 0))
    sheet.save(HERE / "planche_corboss_ouverture_v1.png")
    manifest = {"version": "v1 ouverture de boîte théâtrale — Corboss",
                "demande": "extinction progressive des lumières, projecteurs Encore qui balayent en diagonale et se croisent, Corboss dos tourné qui prépare (mystère), retournement lent face joueur avec faisceaux convergents, flash blanc final",
                "frames": len(frames), "duree_ms": sum(s["dur"] for s in SEQ),
                "sequence": [s["label"] for s in SEQ]}
    (HERE / "manifeste_corboss_ouverture_v1.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
    print("planche + manifeste écrits")


if __name__ == "__main__":
    main()
