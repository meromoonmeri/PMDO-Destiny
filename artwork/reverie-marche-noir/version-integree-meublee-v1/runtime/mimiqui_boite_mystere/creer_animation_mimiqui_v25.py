#!/usr/bin/env python3
"""Animation Mimikyu v22 — entrée dans le stand, étoiles + mains ténébreuses,
retour en courant vers le client avec images rémanentes.

Nouvelle chorégraphie demandée (2026-12-31), remplace la disparition ninja
latérale de la v20 (validée, conservée telle quelle) :
1. Mimikyu de face, étoiles sur les yeux (brève).
2. Il se retourne et rentre dans son stand : il marche vers l'ouverture
   noire sous la grande tête, rétrécit et se fait absorber par l'obscurité.
3. Dans le noir du stand : deux grandes étoiles jaunes apparaissent et
   scintillent, puis des mains ténébreuses (main-griffe v17 détourée,
   bordure violette) en sortent et s'étirent vers l'extérieur, avec des
   volutes de fumée sombre aux poignets.
4. Bouffée de fumée sombre : Mimikyu ressort en courant VERS LE CLIENT
   (de face, il grandit en approchant), traînée d'images rémanentes.
5. Atterrissage à sa place, les étoiles reviennent sur ses yeux, calme.
Fond : map aube (version vide) + stand + bandeau de comptoir composés
comme dans l'éditeur, crop autour du stand Mimikyu.
"""
from __future__ import annotations
import io, json, math, struct, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
EC = HERE.parents[1] / "editeur-complet"
SRC_POKEMON = EC / "assets" / "pokemon"
SOL_AUBE = HERE.parents[2] / "version-validee-ambiances-vides" / "ambiances" / "reverie_marche_noir_aube.png"
STAND = EC / "assets" / "mobilier" / "marche-noir" / "mimiqui_stand.png"
COMPTOIR = EC / "assets" / "mobilier" / "reverie-town" / "town_objects_over_03.png"
MAIN_REF = HERE / "griffe_main_reference_detouree.png"
NATIFS = HERE / "natifs_moteur"

CROP = (452, 36, 628, 244)   # autour du stand Mimikyu (stand en 480,64 123x86)
W, H = CROP[2] - CROP[0], CROP[3] - CROP[1]
UP = 4
_DISPO = json.loads((EC / "disposition_validee_8124.json").read_text(encoding="utf-8"))
_MIMI = next(i for i in _DISPO["items"] if i["id"] == "pokemon_mimikyu")
PIEDS = (545, 162)  # derrière son comptoir (spot par défaut de l'éditeur : sprite 529,114)
FX, FY = PIEDS[0] - CROP[0], PIEDS[1] - CROP[1]
OUVERTURE = (543 - CROP[0], 130 - CROP[1])  # centre de la poche noire existante du stand (516-571, 112-149)
SEUIL = (524 - CROP[0], 116 - CROP[1], 564 - CROP[0], 148 - CROP[1])  # rectangle noir du seuil (hide)
YEUX = {(0, 0): [(13, 16), (19, 16)], (0, 1): [(12, 16), (18, 17)],
        (0, 2): [(13, 15), (19, 15)], (0, 3): [(14, 17), (20, 16)],
        1: [(13, 16), (18, 16)], 2: [(18, 17)], 7: [(13, 16), (19, 16)]}
EYE_YELLOW = (255, 232, 60, 255); EYE_LIGHT = (255, 246, 150, 255); EYE_WHITE = (255, 255, 225, 255)


def native_frames(name):
    b = (NATIFS / f"{name}.dir").read_bytes()
    k = struct.unpack_from("<q", b)[0]
    im = Image.open(io.BytesIO(b[8:8 + k])).convert("RGBA")
    w, h, _c, n = struct.unpack_from("<iiii", b, 8 + k)
    out = []
    for i in range(n):
        f = im.crop((i * w, 0, (i + 1) * w, h)).copy()
        bb = f.getbbox(); out.append(f.crop(bb) if bb else f)
    return out


SMOKE_WHITE = native_frames("Smoke_White")


def _dark(fr):
    """Fumée sombre violacée (teinte des bouffées natives)."""
    a = np.array(fr).astype(np.float32)
    lum = a[..., :3].mean(axis=2, keepdims=True) / 255.0
    a[..., 0] = 14 + lum[..., 0] * 26
    a[..., 1] = 8 + lum[..., 0] * 14
    a[..., 2] = 20 + lum[..., 0] * 34
    return Image.fromarray(a.astype(np.uint8), "RGBA")


SMOKE_DARK = [_dark(f) for f in SMOKE_WHITE]


def paste_center(img, im, x, y, alpha=1.0):
    im = im.copy()
    if alpha < 1.0:
        im.putalpha(im.getchannel("A").point(lambda q: round(q * max(0.0, alpha))))
    img.alpha_composite(im, (round(x - im.width / 2), round(y - im.height / 2)))


def idle(direction, frame):
    im = Image.open(SRC_POKEMON / f"mimikyu_idle_{direction}.gif")
    im.seek(frame % im.n_frames)
    return im.convert("RGBA")


def eye_star_diamond(d, cx, cy, r):
    if r <= 1:
        return
    pts = []
    for i in range(8):
        a = math.radians(i * 45)
        rr = r if i % 2 == 0 else r * 0.22
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    pts_o = [(cx + (x - cx) * 1.22, cy + (y - cy) * 1.22) for x, y in pts]
    d.polygon(pts_o, fill=(52, 40, 26, 255))
    d.polygon(pts, fill=EYE_YELLOW)
    pts2 = [(cx + (x - cx) * 0.55, cy + (y - cy) * 0.55) for x, y in pts]
    d.polygon(pts2, fill=EYE_LIGHT)
    d.point((cx, cy), fill=EYE_WHITE)
    d.point((cx - 1, cy), fill=EYE_WHITE); d.point((cx, cy - 1), fill=EYE_WHITE)
    for ex, ey in ((0, r + 2), (0, -r - 2)):
        d.point((cx + ex, cy + ey), fill=EYE_LIGHT)


def glow_sprite(size):
    """Halo radial jaune doux (pour les étoiles dans le noir)."""
    yy, xx = np.mgrid[0:size, 0:size]
    d = np.sqrt((xx - size / 2) ** 2 + (yy - size / 2) ** 2) / (size / 2)
    a = np.clip(1 - d, 0, 1) ** 2
    arr = np.zeros((size, size, 4), dtype=np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = 255, 220, 90
    arr[..., 3] = (a * 150).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


GLOW = glow_sprite(64)


def hand_image(scale, mirror=False, rot=0):
    """Main ténébreuse v17 détourée, préparée (miroir/rotation/échelle)."""
    im = Image.open(MAIN_REF).convert("RGBA")
    bb = im.getbbox()
    if bb:
        im = im.crop(bb)
    if mirror:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    w = max(6, round(im.width * scale))
    h = max(6, round(im.height * scale))
    return im.resize((w, h), Image.LANCZOS)


class Puff:
    """Bouffée de fumée native ; position relative aux pieds d'origine."""
    def __init__(self, rng, x, y, vx=None, vy=None, maxs=None, life=None, bank=None, ox=None, oy=None):
        ang = rng.uniform(0, 6.28); rad = rng.uniform(0, 11)
        self.ox = FX if ox is None else ox
        self.oy = FY if oy is None else oy
        self.x, self.y = x + math.cos(ang) * rad, y + math.sin(ang) * rad * 0.5
        self.vx = rng.uniform(-0.8, 0.8) if vx is None else vx
        self.vy = rng.uniform(-0.9, -0.3) if vy is None else vy
        self.age = 0
        self.life = int(rng.uniform(14, 22)) if life is None else life
        self.max = rng.uniform(14, 24) if maxs is None else maxs
        self.phase = float(rng.uniform(0, 6.28))
        self.bank = bank if bank is not None else SMOKE_WHITE

    def step(self):
        self.age += 1; self.x += self.vx; self.y += self.vy; self.vy -= 0.015

    def draw(self, img):
        t = self.age / self.life
        if t >= 1: return
        f = self.bank[min(len(self.bank) - 1, int(t * len(self.bank)))]
        size = max(7, round(7 + (self.max - 7) * min(1.0, self.age / 6.0) * (1 + 0.13 * math.sin(self.age * 0.8 + self.phase))))
        v = f.resize((size, max(5, round(size * f.height / max(1, f.width)))), Image.NEAREST)
        alpha = min(1.0, self.age / 3.0) * min(1.0, ((1 - t) ** 1.4) * 1.8)
        paste_center(img, v, self.ox + self.x, self.oy + self.y, alpha * 0.95)


MAP_JOUR = EC / "assets" / "maps" / "reverie_marche_noir_jour_sans-eau.png"
LAYER_RANK = {"sol": 0, "objets": 1, "premier_plan": 2}


def background():
    """La map telle que l'éditeur l'affiche : fond jour, immobilier de la
    disposition (tri calque/y/z comme drawOrder), poche noire du stand
    remplie, walls peints en rouge translucide comme renderWalls."""
    bg = Image.open(MAP_JOUR).convert("RGBA").crop(CROP)
    items = [i for i in _DISPO["items"] if i["id"] != "pokemon_mimikyu"
             and i["id"] != "mimiqui_stand"
             and not (i["id"] == "town_objects_over_03" and i.get("x") == 504)]
    items.sort(key=lambda i: (LAYER_RANK.get(i.get("layer"), 1),
                              (i.get("y") or 0) + (i.get("hauteur") or 0), i.get("z") or 0))
    for it in items:
        path = EC / it.get("fichier_complet", "")
        x, y = (it.get("x") or 0) - CROP[0], (it.get("y") or 0) - CROP[1]
        w, h = it.get("largeur") or 0, it.get("hauteur") or 0
        if w <= 0 or h <= 0 or not path.exists():
            continue
        if x + w < 0 or y + h < 0 or x > W or y > H:
            continue
        im = Image.open(path).convert("RGBA")
        if im.size != (w, h):
            im = im.resize((w, h), Image.NEAREST)
        if it.get("retourne"):
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        bg.alpha_composite(im, (x, y))
    return bg


BG = background()
STAND_IM = Image.open(STAND).convert("RGBA")
STAND_POS = (480 - CROP[0], 64 - CROP[1])
COUNTER_IM = Image.open(COMPTOIR).convert("RGBA") if COMPTOIR.exists() else None
COUNTER_POS = (504 - CROP[0], 160 - CROP[1])


def draw_stand(img):
    img.alpha_composite(STAND_IM, STAND_POS)


def draw_counter(img):
    if COUNTER_IM is not None:
        img.alpha_composite(COUNTER_IM, COUNTER_POS)


def dark_overlay(alpha):
    """Le noir du stand qui absorbe Mimikyu quand il rentre."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = OUVERTURE
    d.ellipse([cx - 27, cy - 17, cx + 27, cy + 19], fill=(4, 2, 8, round(255 * alpha)))
    d.rectangle([cx - 24, cy - 14, cx + 24, cy + 20], fill=(4, 2, 8, round(255 * alpha)))
    return layer.filter(ImageFilter.GaussianBlur(2.2))


# ---------------------------------------------------------------- chorégraphie
# kind: face | turn | walkin | absorb | dark1 | hands | dark2 | burst | run | land | stars | calm
SEQ = [
    # entrée brève, étoiles sur les yeux
    dict(kind="face", label="de face, calme", dir=0, idle=0, dur=130, eye=(2, 2)),
    dict(kind="face", label="les étoiles se dessinent", dir=0, idle=1, dur=110, eye=(4, 4)),
    # retournement dos puis marche vers l'ouverture noire du stand
    dict(kind="turn", label="il se retourne", dir=1, idle=2, dur=85, eye=(4,)),
    dict(kind="turn", label="dos au client", dir=4, idle=3, dur=85),
    dict(kind="walkin", label="il rentre dans son stand", dir=4, idle=0, dur=95, t=0.0),
    dict(kind="walkin", label="il avance vers le noir", dir=4, idle=1, dur=95, t=0.33),
    dict(kind="walkin", label="près de l'ouverture", dir=4, idle=2, dur=95, t=0.66),
    dict(kind="absorb", label="il passe derrière le devant du stand", dir=4, idle=3, dur=110, t=0.0),
    dict(kind="absorb", label="hide ! disparu dans le noir du stand", dir=4, idle=0, dur=130, t=1.0),
    # dans le noir : les deux étoiles apparaissent
    dict(kind="dark1", label="deux étoiles jaunes dans le noir", dur=130, star=3),
    dict(kind="dark1", label="les étoiles brillent dans l'obscurité", dur=130, star=6),
    # les mains ténébreuses en sortent
    dict(kind="hands", label="des mains ténébreuses en sortent !", dur=120, ht=0.0, star=7),
    dict(kind="hands", label="les mains s'étirent hors du stand", dur=120, ht=0.5, star=8),
    dict(kind="hands", label="les mains ténébreuses bien dehors", dur=130, ht=1.0, star=8),
    dict(kind="dark2", label="les mains grattent, les étoiles éclatent", dur=150, star=9),
    # sortie : bouffée sombre puis course vers le client
    dict(kind="burst", label="POUF sombre ! il ressort…", dur=110, star=5),
    dict(kind="run", label="il court vers nous !", dir=0, idle=0, dur=80, t=0.0),
    dict(kind="run", label="course vers le client", dir=0, idle=1, dur=80, t=0.22),
    dict(kind="run", label="course, images rémanentes", dir=0, idle=2, dur=80, t=0.45),
    dict(kind="run", label="il fonce vers nous", dir=0, idle=3, dur=80, t=0.68),
    dict(kind="run", label="presque arrivé !", dir=0, idle=0, dur=80, t=0.88),
    dict(kind="land", label="atterrissage de face !", dir=0, idle=1, dur=90, spawn_land=5),
    dict(kind="stars", label="les étoiles reviennent sur ses yeux", dir=0, idle=2, dur=120, eye=(4, 4)),
    dict(kind="calm", label="ÉTOILES SUR LES YEUX, de retour !", dir=0, idle=3, dur=150, eye=(5, 5)),
    dict(kind="calm", label="de face, calme (il a fini)", dir=0, idle=0, dur=280, eye=(4, 4)),
]


def sprite_at(dir_, idle_f, scale, squash=(1.0, 1.0)):
    base = idle(dir_, idle_f)
    sx, sy = squash
    return base.resize((max(4, round(32 * scale * sx)), max(4, round(48 * scale * sy))), Image.NEAREST)


def draw_shadow(img, fx, fy, half=10, alpha=130):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([fx - half, fy - 2, fx + half, fy + 3], fill=(12, 9, 8, alpha))
    img.alpha_composite(layer)


def seuil_hide(img, spr, px, py):
    """Façon Voltorbe (Base Town) : la part du sprite dans le rectangle
    noir du seuil est cachée (noircie), le reste visible sous le seuil."""
    x0, y0, x1, y1 = SEUIL
    ix0, iy0 = max(px, x0), max(py, y0)
    ix1, iy1 = min(px + spr.width, x1), min(py + spr.height, y1)
    if ix1 <= ix0 or iy1 <= iy0:
        return
    sil = spr.copy()
    a = np.array(sil)
    op = a[:, :, 3] > 20
    a[op] = (5, 3, 9, 255)
    sil = Image.fromarray(a, "RGBA")
    cell = sil.crop((ix0 - px, iy0 - py, ix1 - px, iy1 - py))
    img.alpha_composite(cell, (ix0, iy0))


def hands_layer(ht, t_phase):
    """Mains ténébreuses émergeant de l'ouverture (progression ht 0→1)."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx, cy = OUVERTURE
    wob = math.sin(t_phase * 1.7) * 4
    # main gauche : sort du côté gauche du noir, griffes vers le bas-droit
    lg = hand_image(0.085, mirror=False, rot=-18 + wob)
    gx = cx - 26 - 6 * ht; gy = cy + 16 + 7 * ht
    layer.alpha_composite(lg, (round(gx - lg.width / 2), round(gy - lg.height / 2)))
    # main droite : miroir, sort du côté droit
    rg = hand_image(0.08, mirror=True, rot=18 - wob)
    dx_ = cx + 26 + 6 * ht; dy_ = cy + 17 + 6 * ht
    layer.alpha_composite(rg, (round(dx_ - rg.width / 2), round(dy_ - rg.height / 2)))
    return layer


def build_frame(idx, sp, ghosts, puffs, rng):
    img = BG.copy()
    kind = sp["kind"]
    ox, oy = OUVERTURE
    dark_phase = kind in ("dark1", "hands", "dark2")
    if not dark_phase:
        for pf in puffs:
            pf.draw(img)
    for (gx, gy, gim, gal) in ghosts:
        paste_center(img, gim, gx, gy, gal)

    def place_sprite(dir_, idle_f, feet_x, feet_y, scale, squash=(1.0, 1.0), alpha=1.0, eye=()):
        spr = sprite_at(dir_, idle_f, scale, squash)
        if alpha < 1.0:
            spr.putalpha(spr.getchannel("A").point(lambda q: round(q * alpha)))
        bb = spr.getbbox()
        if bb:
            px = int(feet_x - (bb[0] + bb[2]) // 2); py = int(feet_y - bb[3])
        else:
            px, py = int(feet_x - spr.width / 2), int(feet_y - spr.height)
        img.alpha_composite(spr, (px, py))
        if eye:
            d = ImageDraw.Draw(img)
            kx, ky = spr.width / 32.0, spr.height / 48.0
            eyes = YEUX.get((dir_, idle_f)) or YEUX.get(dir_, [])
            for (ex, ey), r in zip(eyes, eye):
                eye_star_diamond(d, px + round(ex * kx), py + round(ey * ky), int(round(r * kx)))
        return spr, px, py

    if kind in ("face", "turn"):
        draw_stand(img)
        draw_shadow(img, FX, FY)
        place_sprite(sp["dir"], sp["idle"], FX, FY, 1.0, eye=sp.get("eye", ()))
        draw_counter(img)  # derrière son comptoir
    elif kind == "walkin":
        t = sp["t"]
        fx = FX + (ox - FX) * t * 0.9
        fy = FY + (108 - FY) * t
        scale = 1.0 - 0.08 * t
        if t < 0.34:
            draw_stand(img)
        draw_shadow(img, fx, fy, half=round(10 * scale))
        place_sprite(sp["dir"], sp["idle"], fx, fy, scale)
        if t >= 0.34:
            draw_stand(img)  # il passe derrière le devant du stand : hide au seuil
        draw_counter(img)
    elif kind == "absorb":
        t = sp["t"]
        fx = ox + (FX - ox) * 0.1
        fy = 108 - 8 * t
        scale = 0.92 - 0.06 * t
        draw_shadow(img, fx, fy, half=round(10 * scale), alpha=80)
        place_sprite(sp["dir"], sp["idle"], fx, fy, scale)
        draw_stand(img)
        draw_counter(img)
    elif dark_phase:
        draw_stand(img)
        draw_counter(img)
        r = sp.get("star", 6)
        tw = 1 + 0.16 * math.sin(idx * 2.3)
        rr = max(1, round(r * tw))
        for sxoff in (-8, 8):
            paste_center(img, GLOW, ox + sxoff, oy - 2, min(1.0, rr / 7.0) * 0.85)
        d = ImageDraw.Draw(img)
        for sxoff in (-8, 8):
            eye_star_diamond(d, ox + sxoff, oy - 2, rr)
        if kind in ("hands", "dark2"):
            img.alpha_composite(hands_layer(sp.get("ht", 1.0), idx))
        for pf in puffs:
            pf.draw(img)
    elif kind == "burst":
        draw_stand(img)
        place_sprite(0, 2, ox, oy + 22, 0.85, alpha=0.8)
        draw_counter(img)  # il ressort du seuil, toujours derrière son comptoir
    elif kind == "run":
        t = sp["t"]
        fy = (oy + 22) + (FY - (oy + 22)) * t
        bob = math.sin(t * 22) * 2.0
        fx = ox + (FX - ox) * t + math.sin(t * 9) * 3
        scale = 0.85 + 0.17 * t
        draw_stand(img)
        draw_shadow(img, fx, FY, half=round(10 * scale), alpha=110)
        place_sprite(sp["dir"], sp["idle"], fx, fy + bob, scale)
        draw_counter(img)  # course vers le client mais derriere le comptoir : logique
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        for _ in range(5):
            sgn = -1 if rng.random() < 0.5 else 1
            lx = fx + sgn * rng.uniform(15, 30); ly = fy + bob + rng.uniform(-26, 8)
            ld.line([(lx, ly), (lx, ly - rng.uniform(6, 12))], fill=(255, 250, 225, 95), width=1)
        img.alpha_composite(layer)
    elif kind == "land":
        draw_stand(img)
        draw_shadow(img, FX, FY, half=11, alpha=140)
        place_sprite(0, 1, FX, FY, 1.04, squash=(1.09, 0.88))
        draw_counter(img)
    elif kind in ("stars", "calm"):
        draw_stand(img)
        draw_counter(img)
        draw_shadow(img, FX, FY)
        place_sprite(sp["dir"], sp["idle"], FX, FY, 1.0, eye=sp.get("eye", ()))
        draw_counter(img)
    return img.resize((W * UP, H * UP), Image.NEAREST)


def build_audio():
    """Mixage sonore natif PMDO (refsZ) calé sur la chorégraphie :
    whoosh d'entrée (Shadow Sneak), tintements d'étoiles, grondement du
    noir + coup de griffe (Nightmare/Dark Pulse), dash de retour,
    bouffée à l'atterrissage, scintillement final."""
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    refs = HERE.parents[5] / "refsZ"
    sr = 22050
    total = sum(s["dur"] for s in SEQ) / 1000.0 + 0.15
    buf = np.zeros(int(total * sr), dtype=np.float32)

    def load_ogg(name):
        raw = subprocess.run([ff, "-v", "error", "-i", str(refs / name), "-f", "f32le",
                              "-ac", "1", "-ar", str(sr), "-"],
                             capture_output=True, check=True).stdout
        return np.frombuffer(raw, dtype=np.float32).copy()

    def place(sig, start_s, gain=1.0, dur_s=None, fade=0.08):
        i0 = int(start_s * sr)
        seg = sig[:int(dur_s * sr)] if dur_s else sig
        n = min(len(seg), len(buf) - i0)
        if n <= 0:
            return
        env = np.ones(n, dtype=np.float32)
        f = int(fade * sr)
        if f > 0:
            env[:f] *= np.linspace(0, 1, f)
            env[-f:] *= np.linspace(1, 0, f)
        buf[i0:i0 + n] += seg[:n] * gain * env

    def bell(freq, start_s, gain=0.16):
        t = np.arange(int(0.4 * sr)) / sr
        sig = (np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(2 * np.pi * freq * 2.76 * t)) * np.exp(-t * 9)
        place(sig.astype(np.float32), start_s, gain, fade=0.005)

    def poof(start_s, gain=0.5):
        rng = np.random.default_rng(7)
        sig = rng.standard_normal(int(0.35 * sr)).astype(np.float32)
        k = np.ones(24, dtype=np.float32) / 24
        sig = np.convolve(sig, k, "same")
        t = np.arange(len(sig)) / sr
        sig *= np.exp(-t * 7)
        place(sig, start_s, gain, fade=0.01)

    sneak = load_ogg("DUN_Shadow_Sneak.ogg")
    place(sneak, 0.69, 0.8, 0.5)            # il se fait hide dans le noir
    bell(1568, 0.94); bell(2093, 1.08)      # les étoiles dans le noir
    place(load_ogg("DUN_Nightmare.ogg"), 1.18, 0.5, 1.05)   # grondement des mains
    place(load_ogg("DUN_Dark_Pulse.ogg"), 1.30, 0.5, 0.5)   # coup de griffe
    place(sneak, 1.70, 0.85, 0.5)           # dash de retour derriere le comptoir
    poof(2.22)                              # atterrissage
    bell(1568, 2.42, 0.13); bell(2093, 2.57, 0.10)
    peak = np.max(np.abs(buf)) or 1.0
    buf *= 0.89 / peak
    out = HERE / "audio_mimiqui_v25.wav"
    import wave
    with wave.open(str(out), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes((buf * 32767).astype(np.int16).tobytes())
    return out

def main():
    outdir = HERE / "frames_v25"; outdir.mkdir(exist_ok=True)
    rng = np.random.default_rng(22022)
    ghosts = []
    puffs = []
    frames = []
    for idx, sp in enumerate(SEQ):
        kind = sp["kind"]
        if kind == "walkin" and idx % 2 == 0:
            t = sp["t"]
            fx = FX + (OUVERTURE[0] - FX) * t * 0.9
            fy = FY + (108 - FY) * t
            puffs.append(Puff(rng, 0, 0, ox=fx, oy=fy + 1, vy=rng.uniform(-0.4, -0.1),
                              maxs=rng.uniform(9, 14), life=int(rng.uniform(8, 12)),
                              bank=SMOKE_WHITE))
        if kind == "hands" and sp.get("ht", 0) > 0.3:
            for sgn in (-1, 1):
                puffs.append(Puff(rng, 0, 0, ox=OUVERTURE[0] + sgn * 24, oy=OUVERTURE[1] + 14,
                                  vx=sgn * rng.uniform(0.3, 0.7), vy=rng.uniform(-0.5, -0.1),
                                  maxs=rng.uniform(12, 18), life=int(rng.uniform(10, 15)),
                                  bank=SMOKE_DARK))
        if kind == "burst":
            for _ in range(10):
                puffs.append(Puff(rng, rng.uniform(-14, 14), rng.uniform(-4, 10),
                                  ox=OUVERTURE[0], oy=OUVERTURE[1] + 8,
                                  vx=rng.uniform(-1.2, 1.2), vy=rng.uniform(-0.6, 0.1),
                                  maxs=rng.uniform(16, 26), life=int(rng.uniform(10, 15)),
                                  bank=SMOKE_DARK))
        if sp.get("spawn_land"):
            for _ in range(sp["spawn_land"]):
                sgn = -1 if rng.random() < 0.5 else 1
                puffs.append(Puff(rng, sgn * rng.uniform(4, 12), 1, vx=sgn * rng.uniform(0.9, 1.6),
                                  vy=rng.uniform(-0.5, -0.1), maxs=rng.uniform(12, 18),
                                  life=int(rng.uniform(12, 18)), bank=SMOKE_WHITE))
        fr = build_frame(idx, sp, ghosts, puffs, rng)
        fr.save(outdir / f"frame_{idx:02d}.png")
        frames.append(fr)
        # images rémanentes : capture de la position de course, puis estompage
        if kind in ("run", "burst"):
            t = sp.get("t", 0.0)
            fy = (OUVERTURE[1] + 22) + (FY - (OUVERTURE[1] + 22)) * t
            fx = OUVERTURE[0] + (FX - OUVERTURE[0]) * t
            scale = 0.85 + 0.17 * t
            gim = sprite_at(sp.get("dir", 0), sp.get("idle", 0), scale)
            ghosts.append((fx, fy - gim.height // 2, gim, 0.5))
        ghosts = [(x, y, im, a * 0.68) for (x, y, im, a) in ghosts if a > 0.03]
        for pf in puffs:
            pf.step()
        puffs = [pf for pf in puffs if pf.age < pf.life]
    out = HERE / "apercu_mimiqui_v25.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:],
                   duration=[s["dur"] for s in SEQ], loop=0, disposal=2, optimize=False)
    print(f"GIF v22 : {out.name} ({len(frames)} frames, {sum(s['dur'] for s in SEQ)} ms)")
    keys = [0, 2, 5, 7, 10, 12, 14, 15, 18, 21, 24]
    keys = [k for k in keys if k < len(frames)]
    sheet = Image.new("RGBA", (frames[0].width * len(keys), frames[0].height), (40, 30, 20, 255))
    for i, k in enumerate(keys):
        sheet.alpha_composite(frames[k], (i * frames[0].width, 0))
    sheet.save(HERE / "planche_mimiqui_v25.png")
    try:
        import imageio_ffmpeg
        mp4 = HERE / "apercu_mimiqui_v25.mp4"
        wav = build_audio()
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-v", "error", "-i", str(out),
                        "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
                        "-movflags", "+faststart", str(mp4)], check=True)
        print(f"MP4 sonore : {mp4.name} (audio {wav.name})")
    except Exception as e:
        print(f"MP4 sonore ignoré : {e}")
        try:
            import imageio_ffmpeg
            mp4 = HERE / "apercu_mimiqui_v25.mp4"
            subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-v", "error", "-i", str(out),
                            "-movflags", "+faststart", str(mp4)], check=True)
            print(f"MP4 muet : {mp4.name}")
        except Exception as e2:
            print(f"MP4 ignoré : {e2}")
    manifest = {"version": "v25 retour derrière le comptoir (pas de sortie par le comptoir), sans walls, son natif PMDO",
                "demande": "Comme la v24 mais : au retour il reste derrière son comptoir et se replace à sa place (aucune sortie par-dessus le comptoir) ; aucun wall visible dans l'aperçu ni le MP4 ; mixage sonore natif PMDO (Shadow Sneak, Nightmare, Dark Pulse, tintements).",
                "frames": len(frames), "duree_ms": sum(s["dur"] for s in SEQ),
                "sequence": [s["label"] for s in SEQ]}
    (HERE / "manifeste_v25.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
    print("planche_mimiqui_v25.png + manifeste_v25.json écrits")


if __name__ == "__main__":
    main()
