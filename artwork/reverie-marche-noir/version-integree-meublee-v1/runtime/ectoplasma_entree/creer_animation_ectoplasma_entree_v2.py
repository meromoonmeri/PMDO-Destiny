#!/usr/bin/env python3
"""Animation au Marché noir — ECTOPLASMA (v2, « hide » + phase obscure).

Changements v2 demandés :
- Ectoplasma rentre VRAIMENT devant l'entrée : il marche de face devant le
  stand jusqu'au seuil de l'entrée noire, puis il se cache en mode « hide »
  (comme Voltorbe dans la ville de base de PMDO) : une flaque d'ombre native
  (Shadow_Sneak_Shadow) se forme sous ses pieds, il s'enfonce et se tasse
  dans l'ombre jusqu'à disparaître entièrement, la fumée inversée native
  (Shadow_Force_Smoke_Reverse) se contractant sur lui.
- Phase obscure produite avec les textures de capacités Spectre EXISTANTES :
  portail Dark_Void_Front dans l'entrée, orbes Shadow_Ball qui s'en
  dégagent, fantômes Curse qui s'en échappent, flaque d'ombre qui rampe au
  sol, fumées Smoke_Purple/Smoke_Black, anneaux d'énergie au sol ; la scène
  s'assombrit pendant la phase.
- Il ressort ensuite de sa cachette : la flaque d'ombre se reforme devant
  l'entrée, il en émerge en se dépliant (inverse du hide), puis revient à
  sa place de face.

Placement éditeur 8124 : stand (88,56), Ectoplasma (136,136), entrée noire
locale du stand x47-79 / y62-79 (seuil carte ~(149,132)).
Aperçu seul : GIF + planche + manifeste. Rien d'installé.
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


def C(mx, my):
    return (mx - CROP[0], my - CROP[1])


STAND_POS = C(88, 56)
EX, EY = C(151, 126)           # centre entrée noire (87, 90)
THY = C(149, 132)[1]           # seuil bas (96)
FX_HOME, FY_HOME = C(150, 158)  # pieds devant le stand (86, 122)
FY_DOOR = 110                  # pieds devant l'entrée, prêt à se cacher


def bank(name):
    b = (REFSZ / f"{name}.dir").read_bytes()
    k = struct.unpack_from("<q", b)[0]
    im = Image.open(io.BytesIO(b[8:8 + k])).convert("RGBA")
    w, h, _c, n = struct.unpack_from("<iiii", b, 8 + k)
    return [im.crop((i * w, 0, (i + 1) * w, h)).copy() for i in range(n)]


SMOKE_P = bank("Smoke_Purple")
SMOKE_B = bank("Smoke_Black")
VOID = bank("Dark_Void_Front")
REVSMOKE = bank("Shadow_Force_Smoke_Reverse")
SHADOWBALL = bank("Shadow_Ball")
CURSE = bank("Curse")
SNEAKSHADOW = bank("Shadow_Sneak_Shadow")[0]
SNEAK_CROP = SNEAKSHADOW.crop(SNEAKSHADOW.getbbox())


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


def draw_gengar(img, fx, fy, direction, frame, dark=1.0, alpha=1.0, scale_y=1.0):
    spr = idle(direction, frame)
    if scale_y < 0.999:  # tassé dans l'ombre (hide) ou en train d'en émerger
        spr = spr.resize((spr.width, max(4, round(spr.height * scale_y))), Image.NEAREST)
    if dark < 0.999 or alpha < 0.999:
        spr = tint(spr, (dark, dark, dark * 1.04), alpha)
    bb = spr.getbbox()
    px = int(round(fx - (bb[0] + bb[2]) / 2))
    py = int(round(fy - bb[3]))
    img.alpha_composite(spr, (px, py))


def draw_puddle(img, cx, cy, wdt, alpha):
    """Flaque d'ombre native Shadow_Sneak_Shadow, aplatie au sol."""
    if alpha <= 0.02 or wdt < 4:
        return
    h2 = max(4, round(wdt * SNEAK_CROP.height / SNEAK_CROP.width * 0.55))
    p = tint(SNEAK_CROP.resize((round(wdt), h2), Image.BICUBIC), (0.55, 0.42, 0.85), alpha)
    img.alpha_composite(p, (round(cx - wdt / 2), round(cy - h2 + 2)))


def draw_bank_frame(img, frame_im, cx, cy, scale, alpha, tint_rgb=(1, 1, 1), anchor="center"):
    if alpha <= 0.02:
        return
    w2 = max(4, round(frame_im.width * scale))
    h2 = max(4, round(frame_im.height * scale))
    p = tint(frame_im.resize((w2, h2), Image.BICUBIC), tint_rgb, alpha)
    if anchor == "bottom":
        img.alpha_composite(p, (round(cx - w2 / 2), round(cy - h2)))
    else:
        img.alpha_composite(p, (round(cx - w2 / 2), round(cy - h2 / 2)))


def draw_rings(img, rings):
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
    img.alpha_composite(layer)


def draw_wisps(img, phase, strength):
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
    draw_rings(img, spec.get("rings", []))
    img.alpha_composite(STAND, STAND_POS)
    img.alpha_composite(BANDE, BANDE_POS)
    img.alpha_composite(CHEST, CHEST_POS)
    # flaque d'ombre (hide) au sol, devant l'entrée, sous Ectoplasma
    if spec.get("puddle"):
        draw_puddle(img, *spec["puddle"])
    if spec.get("gengar"):
        draw_shadow(img, spec["fx"], spec["fy"], spec.get("shadow", 1.0))
        draw_gengar(img, spec["fx"], spec["fy"], spec["dir"], spec["idle"],
                    spec.get("dark", 1.0), spec.get("alpha", 1.0), spec.get("scale_y", 1.0))
    # portail Dark_Void dans l'entrée noire
    if spec.get("void"):
        idx, sc, al = spec["void"]
        draw_bank_frame(img, VOID[idx % len(VOID)], EX, EY + 2, sc, al)
    # fumée inversée qui se contracte (hide) ou s'épanouit (émergence)
    if spec.get("rev"):
        idx, sc, al, cx, cy = spec["rev"]
        draw_bank_frame(img, REVSMOKE[idx % len(REVSMOKE)], cx, cy, sc, al)
    # énergie maléfique : halo, vrilles, fumée, orbes, fantômes
    draw_glow(img, spec.get("glow", 0.0))
    draw_wisps(img, spec.get("phase", 0.0), spec.get("wisps", 0.0))
    draw_puffs(img, spec.get("puffs", []))
    for idx, x, y, sc, al in spec.get("orbs", []):
        draw_bank_frame(img, SHADOWBALL[idx % len(SHADOWBALL)], x, y, sc, al)
    for idx, x, y, sc, al in spec.get("ghosts", []):
        draw_bank_frame(img, CURSE[idx % len(CURSE)], x, y, sc, al,
                        tint_rgb=(0.62, 0.52, 1.05), anchor="bottom")
    ds = spec.get("dark_scene", 1.0)
    if ds < 0.999:
        img = tint(img, (ds, ds, ds * 1.03), 1.0)
    return img.resize((W * UP, H * UP), Image.NEAREST)


def puffs_for(i):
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


def orbs_for(i):
    out = []
    for k, (off, side) in enumerate(((0, -1), (2, 1), (4, -1))):
        age = (i + off) % 5
        x = EX + side * (6 + age * 6) + (k - 1) * 4
        y = THY - 3 + age * 4
        out.append((age % 2, x, y, 0.85 + age * 0.16, 0.9 * (1.0 - age / 5.5)))
    return out


def ghosts_for(i):
    out = []
    for k, (off, side) in enumerate(((0, -1), (3, 1))):
        age = (i + off) % 5
        x = EX + side * (9 + age * 3)
        y = THY - 4 - age * 4
        out.append((age * 2, x, y, 0.5, 0.8 * (1.0 - age / 6.0)))
    return out


def sequence():
    S = []

    def add(label, dur, **kw):
        d = dict(label=label, dur=dur, gengar=True, fx=FX_HOME, fy=FY_HOME,
                 dir=0, idle=0, dark=1.0, alpha=1.0, scale_y=1.0, shadow=1.0,
                 rings=[], puffs=[], orbs=[], ghosts=[], glow=0.0, wisps=0.0,
                 phase=0.0, puddle=None, void=None, rev=None, dark_scene=1.0)
        d.update(kw)
        S.append(d)

    # 1. devant son stand, il se retourne et marche jusqu'à l'entrée (devant)
    add("Ectoplasma devant son stand, entrée noire sous la grande tête", 170, dir=0, idle=0)
    add("il ricane…", 150, dir=0, idle=4)
    add("il se retourne vers l'entrée noire…", 110, dir=3, idle=1)
    add("dos au joueur, il s'approche de l'entrée", 110, dir=4, idle=2)
    for j, fy in enumerate((118, 114, 111, 109)):
        add("il marche devant l'entrée noire…", 95, dir=4, idle=3 + j, fy=fy)
    # 2. HIDE : flaque d'ombre sous les pieds, il s'enfonce et disparaît
    hide_steps = ((0.82, 0.88, 30, 0.85, None), (0.64, 0.75, 38, 0.9, (10, 0.65, 0.5)),
                  (0.46, 0.62, 46, 0.95, (15, 0.75, 0.7)), (0.28, 0.50, 52, 1.0, (19, 0.85, 0.85)))
    for j, (sy, dk, pw, pa, rev) in enumerate(hide_steps):
        add("hide ! il se tasse dans l'ombre devant l'entrée…", 90, dir=4, idle=2 - j,
            fy=FY_DOOR, scale_y=sy, dark=dk, shadow=0.7,
            puddle=(EX, FY_DOOR + 2, pw, pa),
            rev=(rev[0], rev[1], rev[2], EX, FY_DOOR - 10) if rev else None,
            glow=0.3 * (j + 1) / 4)
    add("entièrement caché dans l'ombre du stand…", 115, gengar=False,
        puddle=(EX, FY_DOOR + 2, 44, 0.5),
        rev=(21, 0.9, 0.7, EX, FY_DOOR - 10), glow=0.4, wisps=0.2, phase=0.0)
    # 3. phase obscure : textures Spectre natives depuis l'entrée
    n_in = 10
    for i in range(n_in):
        glow = 0.55 + 0.40 * (max(0.0, math.sin(i * 1.7)) ** 2)
        add("phase obscure : le portail vomit son énergie maléfique…", 115,
            gengar=False, rings=rings_for(i), puffs=puffs_for(i),
            orbs=orbs_for(i), ghosts=ghosts_for(i),
            glow=min(0.95, glow), wisps=0.75 + 0.25 * math.sin(i * 1.3),
            phase=i * 0.9,
            puddle=(EX, THY + 7, 46 + int(10 * math.sin(i * 0.9)), 0.55 + 0.2 * math.sin(i * 1.1)),
            void=(10 + (i % 10), 0.62, 0.92),
            dark_scene=0.80 - 0.04 * math.sin(i * 0.7))
    # 4. émergence inverse du hide, de face, devant l'entrée
    rise_steps = ((0.28, 0.50, 54, 1.0, (19, 0.85, 0.85)), (0.46, 0.62, 48, 0.95, (15, 0.75, 0.7)),
                  (0.64, 0.75, 42, 0.9, (10, 0.65, 0.55)), (0.82, 0.88, 36, 0.8, (5, 0.55, 0.4)),
                  (1.0, 1.0, 30, 0.45, (1, 0.45, 0.25)))
    for j, (sy, dk, pw, pa, rev) in enumerate(rise_steps):
        add("l'ombre bouge devant l'entrée… il en émerge !", 95, dir=0, idle=1 + j,
            fy=112, scale_y=sy, dark=dk, shadow=0.4 + 0.12 * j,
            puddle=(EX, 114, pw, pa),
            rev=(rev[0], rev[1], rev[2], EX, 102),
            glow=0.35 * (1 - (j + 1) / 5), wisps=0.25 * (1 - (j + 1) / 5),
            phase=9.0 + j * 0.9,
            rings=[(0.5 + 0.1 * j, 0.45 - 0.08 * j)] if j < 2 else [],
            puffs=puffs_for(10 + j) if j < 2 else [])
    add("il revient à sa place devant son stand…", 95, dir=0, idle=6, fy=118, shadow=0.9)
    add("de retour devant son stand, sourire jusqu'aux oreilles", 160, dir=0, idle=2)
    add("il ricane, prêt à vendre", 150, dir=0, idle=6)
    add("Ectoplasma en place", 260, dir=0, idle=0)
    return S


def main():
    SEQ = sequence()
    frames = [build(sp) for sp in SEQ]
    outdir = HERE / "frames_v2"
    outdir.mkdir(exist_ok=True)
    for i, fr in enumerate(frames):
        fr.save(outdir / f"frame_{i:02d}.png")
    out = HERE / "apercu_ectoplasma_entree_v2.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:],
                   duration=[s["dur"] for s in SEQ], loop=0, disposal=2, optimize=False)
    total = sum(s["dur"] for s in SEQ)
    print(f"GIF {out.name} : {len(frames)} frames, {total} ms")
    t = 0
    for i, s in enumerate(SEQ):
        print(f"  f{i:02d} @{t:>4}ms dur={s['dur']:>3} {s['label']}")
        t += s["dur"]
    keys = [k for k in (0, 2, 5, 8, 11, 13, 16, 19, 24, 28, 32) if k < len(frames)]
    sheet = Image.new("RGBA", (frames[0].width * len(keys), frames[0].height), (40, 30, 20, 255))
    for j, k in enumerate(keys):
        sheet.alpha_composite(frames[k], (j * frames[0].width, 0))
    sheet.save(HERE / "planche_ectoplasma_entree_v2.png")
    manifest = {"version": "v2 hide devant l'entrée + phase obscure (textures Spectre natives) — Ectoplasma",
                "demande": "il rentre vraiment devant l'entrée, hide comme Voltorbe dans la ville de base PMDO, animation obscure avec les textures de capacités Spectre existantes",
                "textures_spectre": ["Shadow_Sneak_Shadow (flaque hide)", "Shadow_Force_Smoke_Reverse (fumée inversée)",
                                     "Dark_Void_Front (portail)", "Shadow_Ball (orbes)", "Curse (fantômes)",
                                     "Smoke_Purple / Smoke_Black", "anneaux d'énergie au sol"],
                "cadrage": "crop carte (64,36)-(228,190) éditeur 8124, stand (88,56), Ectoplasma (136,136)",
                "frames": len(frames), "duree_ms": total,
                "sequence": [s["label"] for s in SEQ]}
    (HERE / "manifeste_ectoplasma_entree_v2.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2))
    print("planche + manifeste écrits")


if __name__ == "__main__":
    main()
