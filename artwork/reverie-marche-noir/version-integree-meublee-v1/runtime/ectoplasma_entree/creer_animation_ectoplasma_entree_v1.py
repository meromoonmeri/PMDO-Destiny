#!/usr/bin/env python3
"""Animation au Marché noir — ECTOPLASMA (v1).

Placement réel de l'éditeur 8124 (disposition_validee_8124.json) :
- stand Ectoplasma : x=88, y=56 (123x85) — grande tête violette, entrée noire
  au centre bas (bbox noire locale x47-79, y62-79 ; seuil bas ~(149,132) carte)
- Ectoplasma PNJ : x=136, y=136, pieds ~(148,158) carte, dir 0
- devant le stand : bande tissée town_objects_over_03 à y=160
  (PAS de comptoir classique devant les stands dans la disposition validée)

Déroulement demandé :
1. Ectoplasma se retourne (dos au joueur) et rentre dans son stand par
   l'entrée noire, en s'enfonçant dans l'obscurité de l'ouverture.
2. Pendant qu'il est dedans, des vagues d'énergie maléfique se dégagent de
   l'entrée : anneaux violets au sol qui s'étendent depuis le seuil,
   bouffées de fumée violette/noire (banques natives Smoke_Purple /
   Smoke_Black), vrilles d'énergie sombre qui rampent hors de l'ouverture,
   halo violet pulsant dans l'entrée.
3. Il ressort de l'entrée noire, de face, et revient à sa place devant
   le stand.

Cadrage : crop carte (64,36)-(228,190), résolution native, upscale x4
NEAREST pour l'aperçu. Aperçu seul : GIF + planche + manifeste. Rien d'installé.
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
CROP = (64, 36, 228, 190)
W, H = CROP[2] - CROP[0], CROP[3] - CROP[1]
UP = 4

# repères carte -> crop
def C(mx, my):
    return (mx - CROP[0], my - CROP[1])


STAND_POS = C(88, 56)          # (24, 20)
EX, EY = C(151, 126)           # centre de l'entrée noire (87, 90)
THY = C(149, 132)[1]           # seuil bas de l'entrée (96)
FX_HOME, FY_HOME = C(150, 158)  # pieds d'Ectoplasma devant le stand (86, 122)


def bank(name):
    b = (REFSZ / f"{name}.dir").read_bytes()
    k = struct.unpack_from("<q", b)[0]
    im = Image.open(io.BytesIO(b[8:8 + k])).convert("RGBA")
    w, h, _c, n = struct.unpack_from("<iiii", b, 8 + k)
    return [im.crop((i * w, 0, (i + 1) * w, h)).copy() for i in range(n)]


SMOKE_P = bank("Smoke_Purple")
SMOKE_B = bank("Smoke_Black")


def tint(im, rgb_scale, alpha_scale):
    a = np.array(im).astype(np.float32)
    a[..., 0] = np.clip(a[..., 0] * rgb_scale[0], 0, 255)
    a[..., 1] = np.clip(a[..., 1] * rgb_scale[1], 0, 255)
    a[..., 2] = np.clip(a[..., 2] * rgb_scale[2], 0, 255)
    a[..., 3] = np.clip(a[..., 3] * alpha_scale, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def idle(direction, frame):
    im = Image.open(EC / "assets" / "pokemon" / f"gengar_idle_{direction}.gif")
    im.seek(frame % im.n_frames)
    return im.convert("RGBA")


def load_item(fichier, lw, lh):
    im = Image.open(EC / fichier)
    if getattr(im, "is_animated", False):
        im.seek(0)
    im = im.convert("RGBA")
    if im.size != (lw, lh):
        im = im.resize((lw, lh), Image.NEAREST)
    return im


_disp = json.loads((EC / "disposition_validee_8124.json").read_text(encoding="utf-8"))
_items = {it["x"]: it for it in _disp["items"] if it["id"] == "town_objects_over_03"}
STAND = load_item("assets/mobilier/marche-noir/ectoplasma_stand.png", 123, 85)
BANDE = load_item(_items[112]["fichier"], 80, 16)
CHEST = load_item("assets/mobilier/pmu/Guilde_PMU_Mob_125.png", 32, 34)
BANDE_POS = C(112, 160)
CHEST_POS = C(184, 128)


def draw_shadow(img, fx, fy, alpha):
    if alpha <= 0:
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([fx - 10, fy - 2, fx + 10, fy + 3], fill=(14, 10, 16, int(130 * alpha)))
    img.alpha_composite(layer)


def draw_gengar(img, fx, fy, direction, frame, dark=1.0, alpha=1.0):
    spr = idle(direction, frame)
    if dark < 0.999 or alpha < 0.999:
        spr = tint(spr, (dark, dark, dark * 1.04), alpha)
    bb = spr.getbbox()
    px = int(round(fx - (bb[0] + bb[2]) / 2))
    py = int(round(fy - bb[3]))
    img.alpha_composite(spr, (px, py))


def draw_rings(img, rings):
    """Anneaux d'énergie au sol depuis le seuil (sous le stand : la partie
    haute de l'anneau est masquée par le stand, la vague semble en sortir)."""
    if not rings:
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for p, amax in rings:
        for lag, col, wd in ((0.0, (178, 122, 238), 3), (0.13, (122, 68, 186), 2),
                             (0.26, (86, 46, 140), 2)):
            q = p - lag
            if q <= 0:
                continue
            rx = 8 + 58 * q
            ry = 3 + 18 * q
            al = int(amax * 215 * (1.0 - q) ** 0.85)
            if al < 10:
                continue
            d.ellipse([EX - rx, THY - ry, EX + rx, THY + ry],
                      outline=col + (al,), width=wd)
    # flaque sombre violacée sous le seuil
    img.alpha_composite(layer)


def draw_wisps(img, phase, strength):
    """Vrilles d'énergie sombre rampant hors de l'entrée, au sol."""
    if strength <= 0.02:
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ox, oy = EX, THY - 3
    for j, ang in enumerate((-62, -34, 0, 34, 62)):
        flick = 0.70 + 0.30 * math.sin(phase * 2.2 + j * 1.7)
        length = (24 + 28 * strength) * flick
        a = math.radians(ang)
        ex = ox + math.sin(a) * length
        ey = oy + math.cos(a) * length * 0.48
        mx = ox + math.sin(a) * length * 0.5 + 3 * math.sin(phase + j)
        my = oy + math.cos(a) * length * 0.24
        al = int(190 * strength * flick)
        d.line([(ox, oy), (mx, my), (ex, ey)], fill=(74, 38, 126, al), width=4)
        d.line([(ox, oy), (mx, my), (ex, ey)], fill=(204, 158, 248, int(al * 0.9)), width=2)
    img.alpha_composite(layer)


def draw_puffs(img, puffs):
    for bank_frames, idx, x, y, scale, alpha, tint_rgb in puffs:
        src = bank_frames[max(0, min(len(bank_frames) - 1, idx))]
        if src.getbbox() is None:
            continue
        w2 = max(4, round(src.width * scale))
        h2 = max(4, round(src.height * scale))
        p = tint(src.resize((w2, h2), Image.BICUBIC), tint_rgb, alpha)
        img.alpha_composite(p, (round(x - w2 / 2), round(y - h2 / 2)))


def draw_glow(img, glow):
    if glow <= 0.02:
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for k in range(3):
        rx = 17 - 4 * k
        ry = 10 - 3 * k
        al = int(glow * (16 + 15 * k))
        d.ellipse([EX - rx, EY + 3 - ry, EX + rx, EY + 3 + ry],
                  fill=(120, 60, 180, al))
    img.alpha_composite(layer)


def build(spec):
    img = Image.open(SOL_AUBE).convert("RGBA").crop(CROP)
    # vagues au sol (avant le stand : elles semblent sortir de dessous)
    draw_rings(img, spec.get("rings", []))
    # Ectoplasma derrière le stand pendant l'entrée/sortie (il disparaît
    # sous la frange et dans le noir de l'entrée, puis en émerge)
    if spec.get("gengar") and spec.get("behind"):
        draw_shadow(img, spec["fx"], spec["fy"], spec.get("shadow", 1.0))
        draw_gengar(img, spec["fx"], spec["fy"], spec["dir"], spec["idle"], spec.get("dark", 1.0), spec.get("alpha", 1.0))
    # décor validé 8124 : stand, bande tissée, coffre à droite
    img.alpha_composite(STAND, STAND_POS)
    img.alpha_composite(BANDE, BANDE_POS)
    img.alpha_composite(CHEST, CHEST_POS)
    # Ectoplasma de face, devant le stand, à sa place
    if spec.get("gengar") and not spec.get("behind"):
        draw_shadow(img, spec["fx"], spec["fy"], spec.get("shadow", 1.0))
        draw_gengar(img, spec["fx"], spec["fy"], spec["dir"], spec["idle"], spec.get("dark", 1.0), spec.get("alpha", 1.0))
    # énergie maléfique au premier plan de l'entrée : halo, vrilles, fumée
    draw_glow(img, spec.get("glow", 0.0))
    draw_wisps(img, spec.get("phase", 0.0), spec.get("wisps", 0.0))
    draw_puffs(img, spec.get("puffs", []))
    return img.resize((W * UP, H * UP), Image.NEAREST)


def puffs_for(i, dark=False):
    """Bouffées pour la frame i de la phase intérieure (spawn toutes les
    2 frames, vie de 6 ticks dans les banques natives)."""
    out = []
    for k, spawn in enumerate((0, 2, 4, 6, 8)):
        age = i - spawn
        if age < 0 or age > 5:
            continue
        side = -1 if k % 2 == 0 else 1
        x = EX + side * (5 + age * 4.5) + (k - 2) * 4
        y = THY - 2 + age * 4
        scale = 0.75 + age * 0.16
        alpha = 0.55 * (1.0 - age / 6.5)
        out.append((SMOKE_P, age * 2, x, y, scale, alpha, (0.74, 0.50, 1.14)))
        if age <= 2:
            out.append((SMOKE_B, age * 2, EX + side * 3, THY - 4 + age * 2,
                        scale * 0.75, alpha * 0.7, (0.45, 0.38, 0.80)))
    return out


def rings_for(i):
    out = []
    for start in (0, 3, 6):
        age = i - start
        if 0 <= age <= 6:
            out.append((age / 6.0, 1.0))
    return out


def sequence():
    S = []

    def add(label, dur, **kw):
        d = dict(label=label, dur=dur, gengar=True, behind=False,
                 fx=FX_HOME, fy=FY_HOME, dir=0, idle=0, dark=1.0, alpha=1.0, shadow=1.0,
                 rings=[], puffs=[], glow=0.0, wisps=0.0, phase=0.0)
        d.update(kw)
        S.append(d)

    # 1. Ectoplasma ricane devant son stand, puis se retourne vers l'entrée
    add("Ectoplasma devant son stand, entrée noire dans l'ombre de la tête", 170, dir=0, idle=0)
    add("il ricane…", 150, dir=0, idle=4)
    add("il se retourne vers l'entrée noire…", 110, dir=3, idle=1)
    add("dos au joueur, il s'approche de l'entrée", 110, dir=4, idle=2)
    # 2. il rentre dans le stand par l'entrée noire (derrière la frange)
    entry_fy = (118, 114, 109, 104, 100)
    for j, fy in enumerate(entry_fy):
        t = (j + 1) / len(entry_fy)
        add("il rentre dans l'entrée noire…", 95, dir=4, idle=3 + j,
            behind=True, fy=fy, dark=1.0 - 0.42 * t, shadow=1.0 - 0.55 * t)
    add("englouti dans le noir du stand…", 110, dir=4, idle=0,
        behind=True, fy=96, dark=0.55, shadow=0.3, glow=0.35, wisps=0.25, phase=0.0)
    # 3. vagues d'énergie maléfique pendant qu'il est dedans
    n_in = 10
    for i in range(n_in):
        p = i / max(1, n_in - 1)
        glow = 0.55 + 0.40 * (max(0.0, math.sin(i * 1.7)) ** 2)
        add("vagues d'énergie maléfique hors de l'entrée…", 115,
            gengar=False, rings=rings_for(i), puffs=puffs_for(i),
            glow=min(0.95, glow), wisps=0.75 + 0.25 * math.sin(i * 1.3),
            phase=i * 0.9)
    # 4. il ressort de l'entrée noire, de face : il émerge de l'obscurité
    # dans l'embrasure (fondu depuis le noir), puis marche vers sa place
    exit_steps = ((104, 0.55, 0.70), (108, 0.78, 0.82), (112, 0.95, 0.93),
                  (116, 1.0, 1.0), (120, 1.0, 1.0))
    for j, (fy, alpha, dark) in enumerate(exit_steps):
        t = (j + 1) / len(exit_steps)
        add("il ressort de l'entrée noire…", 95, dir=0, idle=1 + j,
            behind=False, fy=fy, dark=dark, alpha=alpha, shadow=0.4 + 0.6 * t,
            rings=[(0.55 + 0.09 * j, 0.5 - 0.09 * j)] if j < 3 else [],
            glow=0.45 * (1 - t), wisps=0.3 * (1 - t), phase=9.0 + j * 0.9,
            puffs=puffs_for(10 + j) if j < 2 else [])
    # 5. retour à sa place, de face
    add("de retour devant son stand, sourire jusqu'aux oreilles", 160, dir=0, idle=2)
    add("il ricane, prêt à vendre", 150, dir=0, idle=6)
    add("Ectoplasma en place", 260, dir=0, idle=0)
    return S


def main():
    SEQ = sequence()
    frames = [build(sp) for sp in SEQ]
    outdir = HERE / "frames_v1"
    outdir.mkdir(exist_ok=True)
    for i, fr in enumerate(frames):
        fr.save(outdir / f"frame_{i:02d}.png")
    out = HERE / "apercu_ectoplasma_entree_v1.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:],
                   duration=[s["dur"] for s in SEQ], loop=0, disposal=2, optimize=False)
    total = sum(s["dur"] for s in SEQ)
    print(f"GIF {out.name} : {len(frames)} frames, {total} ms")
    t = 0
    for i, s in enumerate(SEQ):
        print(f"  f{i:02d} @{t:>4}ms dur={s['dur']:>3} {s['label']}")
        t += s["dur"]
    keys = [k for k in (0, 2, 5, 8, 11, 14, 17, 20, 24, 28) if k < len(frames)]
    sheet = Image.new("RGBA", (frames[0].width * len(keys), frames[0].height), (40, 30, 20, 255))
    for j, k in enumerate(keys):
        sheet.alpha_composite(frames[k], (j * frames[0].width, 0))
    sheet.save(HERE / "planche_ectoplasma_entree_v1.png")
    manifest = {"version": "v1 entrée dans le stand — Ectoplasma",
                "demande": "Ectoplasma rentre dans son stand par l'entrée noire, vagues d'énergie maléfique qui s'en dégagent, puis il ressort",
                "cadrage": "crop carte (64,36)-(228,190) éditeur 8124, stand (88,56), Ectoplasma (136,136)",
                "frames": len(frames), "duree_ms": total,
                "sequence": [s["label"] for s in SEQ]}
    (HERE / "manifeste_ectoplasma_entree_v1.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2))
    print("planche + manifeste écrits")


if __name__ == "__main__":
    main()
