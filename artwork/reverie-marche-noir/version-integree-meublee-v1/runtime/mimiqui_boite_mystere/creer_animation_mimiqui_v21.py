#!/usr/bin/env python3
"""Animation Mimiqui v21 — SANS griffes d'ombre, juste les étoiles.

Corrections v21 : étoiles des yeux refaites FAÇON CÂLINERIE (design de
l'ancienne version : losanges jaunes à pointes larges + petites
étincelles satellites autour) et DÉPLACÉES PLUS BAS sur les vrais
yeux du sprite (les « deux petits trous » sont plus bas que mes
centres précédents : +2 px natifs, vérifié sur grille).

Corrections v20 : (1) la disparition se fait SUR LE CÔTÉ (à droite),
façon ninja à toute vitesse en une frame, avec image rémanente
horizontale ; (2) l'amas de fumée à sa place est façon CÂLINERIE :
gros nuage blanc-crème (bouffées Smoke_White natives teintées crème,
grosses et denses) qui éclate puis se dissipe ; (3) le retour se fait
DANS L'AUTRE SENS : il réapparaît par la droite et fonce vers la
gauche, de face, jusqu'à sa place d'origine. Les étoiles restent
calées sur les vrais yeux du sprite, frame par frame (v19).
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

CROP = (486, 110, 598, 232)
W, H = CROP[2] - CROP[0], CROP[3] - CROP[1]
UP = 5
PIEDS = (541, 178)
FX, FY = PIEDS[0] - CROP[0], PIEDS[1] - CROP[1]
YEUX = {(0, 0): [(13, 18), (19, 18)], (0, 1): [(12, 18), (18, 19)],
        (0, 2): [(13, 17), (19, 17)], (0, 3): [(14, 19), (20, 18)],
        1: [(13, 18), (18, 18)], 2: [(18, 19)], 7: [(13, 18), (19, 18)]}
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

def _cream(fr):
    """Teinte crème chaude : amas façon Câlinerie / Play Rough."""
    a = np.array(fr).astype(np.float32)
    a[..., 0] = np.clip(a[..., 0] * 1.03, 0, 255)
    a[..., 2] = np.clip(a[..., 2] * 0.88, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")

SMOKE_CREAM = [_cream(f) for f in SMOKE_WHITE]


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
    """Étoile losange à 4 pointes centrée sur l'œil (image-46) :
    pointe extérieure r, taille de guêpe 0.30r, cœur clair + centre blanc,
    4 étincelles cardinales détachées."""
    if r <= 1:
        return
    pts = []
    for i in range(8):
        a = math.radians(i * 45)
        rr = r if i % 2 == 0 else r * 0.28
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
    if r >= 4:  # satellites façon Câlinerie : petites étincelles autour de l'étoile
        for sx, sy in ((r + 3, 0), (-r - 3, 0), (0, -r - 4), (r + 2, -r - 1), (-r - 2, -r - 1)):
            d.point((cx + sx, cy + sy), fill=EYE_YELLOW)
            d.point((cx + sx, cy + sy - 1), fill=EYE_LIGHT)


class Puff:
    """Bouffée Smoke_White native ; position relative aux pieds d'origine."""
    def __init__(self, rng, x, y, vx=None, vy=None, maxs=None, life=None, bank=None):
        ang = rng.uniform(0, 6.28); rad = rng.uniform(0, 11)
        self.x, self.y = x + math.cos(ang) * rad, y + math.sin(ang) * rad * 0.5
        self.vx = rng.uniform(-0.8, 0.8) if vx is None else vx
        self.vy = rng.uniform(-0.9, -0.3) if vy is None else vy
        self.age = 0
        self.life = int(rng.uniform(18, 28)) if life is None else life
        self.max = rng.uniform(16, 28) if maxs is None else maxs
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
        paste_center(img, v, FX + self.x, FY + self.y, alpha * 0.96)


# ---------------------------------------------------------------- chorégraphie
# (label, dir, idle_f, durée ms, opts) — dy = décalage vertical du sprite (négatif = vers le haut/au loin)
SEQ = []
def add(label, dir_, idle_f, dur, dy=0, alpha=1.0, squash=(1.0, 1.0), stretch=(1.0, 1.0),
        eye=(), ghost=False, speed=False, vanish=False, **kw):
    SEQ.append(dict(label=label, dir=dir_, idle=idle_f, dur=dur, dy=dy, alpha=alpha,
                    squash=squash, stretch=stretch, eye=list(eye), ghost=ghost,
                    speed=speed, vanish=vanish, **kw))

# de face : les étoiles losange se dessinent sur les yeux (image-46)
add("face, regard neutre", 0, 0, 140, eye=(2, 2))
add("les étoiles losange se dessinent sur les yeux", 0, 1, 110, eye=(4, 4))
add("ÉTOILES SUR LES YEUX !", 0, 2, 130, eye=(6, 6), squash=(1.03, 0.97))
add("scintillement gauche", 0, 3, 105, eye=(6, 4))
add("scintillement droite", 0, 0, 105, eye=(4, 6))
add("ÉTOILES SUR LES YEUX ! (éclat)", 0, 1, 140, eye=(6, 6), squash=(1.02, 0.98))
# retournement dos au client, les étoiles suivent puis disparaissent du profil
add("il se retourne", 1, 2, 85, eye=(5, 5))
add("profil, les étoiles glissent", 2, 3, 85, eye=(4,))
add("dos 3/4, plus d'étoiles", 3, 0, 85)
add("dos au client", 4, 1, 110)
add("accroupi, prêt à partir", 4, 2, 115, squash=(1.06, 0.90), spawn_dust=2)
# DISPARITION NINJA : parti à toute vitesse en UNE frame — on ne le voit plus.
# Restent sur place : son image rémanente (fantôme dos qui s'estompe) + l'amas de
# fumée de l'ancienne version (bouffées natives qui éclatent à sa place).
add("POUF ! parti sur le côté, comme un ninja !", 4, 3, 110, vanish=True, speed=True, hdir=1, spawn_after=4, spawn_cluster=12)
add("l'image rémanente s'estompe dans la fumée…", 4, 0, 150, vanish=True)
add("l'amas façon Câlinerie, toujours personne…", 4, 2, 150, vanish=True)
add("la fumée se dissipe doucement…", 4, 1, 130, vanish=True)
# RETOUR de face, toute vitesse vers le bas (vers le client)
add("il réapparaît de face par la droite !", 0, 2, 55, dx=52, alpha=0.45, stretch=(1.12, 0.94), ghost=True, speed=True, hdir=-1)
add("il fonce vers la gauche !", 0, 3, 55, dx=30, alpha=0.7, stretch=(1.08, 0.96), ghost=True, speed=True, hdir=-1)
add("il arrive de face !", 0, 0, 55, dx=12, alpha=0.9, stretch=(1.04, 0.98), ghost=True, speed=True, hdir=-1)
add("atterrissage de face !", 0, 1, 80, dy=0, alpha=1.0, squash=(1.08, 0.88), spawn_land=4)
add("il se relève, les étoiles reviennent", 0, 2, 120, squash=(1.0, 1.0), eye=(5, 5))
add("ÉTOILES SUR LES YEUX, de retour !", 0, 3, 150, eye=(6, 6), squash=(1.02, 0.98))
add("de face, calme (il a fini)", 0, 0, 220, eye=(5, 5))


def build_frame(idx, sp, ghosts, puffs, rng):
    img = Image.open(SOL_AUBE).convert("RGBA").crop(CROP)
    dy = sp["dy"]; alpha_main = sp["alpha"]; dx = sp.get("dx", 0)
    # ombre au sol : suit le sprite, s'estompe avec lui en dash, absente quand il a disparu
    if not sp["vanish"]:
        glayer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glayer)
        sh_alpha = int(130 * alpha_main)
        gd.ellipse([FX + dx - 10, FY + dy + 1 - 2, FX + dx + 10, FY + dy + 2 + 2], fill=(12, 9, 8, sh_alpha))
        img.alpha_composite(glayer)
    # fumée d'abord (amas façon Câlinerie à sa place pendant l'absence)
    for pf in puffs:
        pf.draw(img)
    # fantômes : image rémanente / traînée, par-dessus la fumée
    for (gx, gy, gim, gal) in ghosts:
        paste_center(img, gim, gx, gy, gal)
    # sprite principal (sauf pendant les frames de disparition)
    px = py = None; spr = None
    if not sp["vanish"]:
        sx, sy = sp["squash"]; tx, ty = sp["stretch"]
        base = idle(sp["dir"], sp["idle"])
        spr = base.resize((max(4, round(32 * sx * tx)), max(4, round(48 * sy * ty))), Image.NEAREST)
        if alpha_main < 1.0:
            spr.putalpha(spr.getchannel("A").point(lambda q: round(q * alpha_main)))
        bb = spr.getbbox()
        if bb:
            px = int(FX + dx - (bb[0] + bb[2]) // 2); py = int(FY + dy - bb[3])
        else:
            px, py = FX + dx - 16, FY + dy - 48
        img.alpha_composite(spr, (px, py))
    # lignes de vitesse autour du sprite en dash
    if sp["speed"]:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        hdir = sp.get("hdir", 0)
        if hdir:
            for _ in range(6):
                ly = FY - 13 + float(rng.uniform(-15, 11))
                lx = FX + dx - hdir * float(rng.uniform(6, 22))
                ln = float(rng.uniform(7, 14))
                ld.line([(lx, ly), (lx - hdir * ln, ly)], fill=(255, 250, 225, 110), width=1)
        else:
            for _ in range(5):
                sgnl = -1 if rng.random() < 0.5 else 1
                lx = FX + dx + sgnl * float(rng.uniform(14, 28)); ly = FY + dy + float(rng.uniform(-26, 8))
                ln = float(rng.uniform(6, 12))
                ld.line([(lx, ly), (lx, ly - ln)], fill=(255, 250, 225, 95), width=1)
        img.alpha_composite(layer)
    # étoiles losange sur les yeux (de face / 3-4 face)
    if spr is not None and sp["eye"]:
        d = ImageDraw.Draw(img)
        kx, ky = spr.width / 32.0, spr.height / 48.0
        eyes = YEUX.get((sp["dir"], sp["idle"])) or YEUX.get(sp["dir"], [])
        for (ex, ey), r in zip(eyes, sp["eye"]):
            eye_star_diamond(d, px + round(ex * kx), py + round(ey * ky), int(round(r * kx)))
    return img.resize((W * UP, H * UP), Image.NEAREST)


def main():
    outdir = HERE / "frames_v21"; outdir.mkdir(exist_ok=True)
    rng = np.random.default_rng(21021)
    ghosts = []   # (x, y, image, alpha)
    puffs = []
    frames = []
    for idx, sp in enumerate(SEQ):
        # naissances de fumée selon la phase
        if sp.get("spawn_dust"):
            for _ in range(sp["spawn_dust"]):
                puffs.append(Puff(rng, 0, 1, vy=rng.uniform(-0.4, -0.1), maxs=rng.uniform(10, 15), life=int(rng.uniform(10, 15))))
        if sp.get("spawn_trail"):
            for _ in range(sp["spawn_trail"]):
                puffs.append(Puff(rng, 0, sp["dy"], vy=rng.uniform(-0.5, -0.1), maxs=rng.uniform(11, 17), life=int(rng.uniform(12, 18))))
        if sp.get("spawn_early"):
            for _ in range(sp["spawn_early"]):
                puffs.append(Puff(rng, 0, -3, maxs=rng.uniform(18, 26), life=int(rng.uniform(13, 18))))
        if sp.get("spawn_cluster"):
            for _ in range(sp["spawn_cluster"]):
                pf = Puff(rng, rng.uniform(-8, 8), rng.uniform(-12, 0), maxs=rng.uniform(24, 36), life=int(rng.uniform(14, 18)), bank=SMOKE_CREAM)
                pf.age = int(rng.integers(2, 5))  # amas façon Câlinerie : éclatement immédiat
                puffs.append(pf)
        if sp.get("spawn_land"):
            for _ in range(sp["spawn_land"]):
                sgn = -1 if rng.random() < 0.5 else 1
                puffs.append(Puff(rng, sgn * rng.uniform(4, 12), 1, vx=sgn * rng.uniform(0.9, 1.6),
                                  vy=rng.uniform(-0.5, -0.1), maxs=rng.uniform(12, 18), life=int(rng.uniform(14, 20))))
        if sp.get("spawn_after"):
            base_im = idle(4, sp["idle"])
            for k in range(sp["spawn_after"]):
                ghosts.append((FX + 9 * k, FY - 13, base_im, (0.65, 0.45, 0.3, 0.18)[min(k, 3)]))
        fr = build_frame(idx, sp, ghosts, puffs, rng)
        fr.save(outdir / f"frame_{idx:02d}.png")
        frames.append(fr)
        # fantômes : capture du sprite de cette frame (si dash), puis vieillissement
        if sp.get("ghost") and not sp["vanish"]:
            base = idle(sp["dir"], sp["idle"])
            sx, sy = sp["squash"]; tx, ty = sp["stretch"]
            gim = base.resize((max(4, round(32 * sx * tx)), max(4, round(48 * sy * ty))), Image.NEAREST)
            bb = gim.getbbox()
            gx = FX + sp.get("dx", 0); gy = FY + sp["dy"] - (bb[3] - gim.height // 2 if bb else 24)
            ghosts.append((gx, gy - 6, gim, 0.38 * sp["alpha"]))
        ghosts = [(x, y, im, a * 0.55) for (x, y, im, a) in ghosts if a > 0.03]
        for pf in puffs: pf.step()
        puffs = [pf for pf in puffs if pf.age < pf.life]
    out = HERE / "apercu_mimiqui_v21.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:],
                   duration=[s["dur"] for s in SEQ], loop=0, disposal=2, optimize=False)
    print(f"GIF v21 : {out.name} ({len(frames)} frames, {sum(s['dur'] for s in SEQ)} ms)")
    keys = [2, 5, 10, 11, 13, 15, 20, 21]
    keys = [k for k in keys if k < len(frames)]
    sheet = Image.new("RGBA", (frames[0].width * len(keys), frames[0].height), (40, 30, 20, 255))
    for i, k in enumerate(keys):
        sheet.alpha_composite(frames[k], (i * frames[0].width, 0))
    sheet.save(HERE / "planche_mimiqui_v21.png")
    try:
        import imageio_ffmpeg
        mp4 = HERE / "apercu_mimiqui_v21.mp4"
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-v", "error", "-i", str(out),
                        "-movflags", "+faststart", str(mp4)], check=True)
        print(f"MP4 : {mp4.name}")
    except Exception as e:
        print(f"MP4 ignoré : {e}")
    manifest = {"version": "v21 sans griffes d'ombre, étoiles façon Câlinerie plus bas sur les yeux",
                "demande": "étoiles losange calées sur les vrais yeux du sprite frame par frame, retournement dos, disparition NINJA à toute vitesse en une frame avec image rémanente (fantôme qui s'estompe) + amas de fumée de l'ancienne version (bouffées natives en éclatement), retour de face",
                "frames": len(frames), "duree_ms": sum(s["dur"] for s in SEQ),
                "sequence": [s["label"] for s in SEQ]}
    (HERE / "manifeste_v21.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
    print("planche_mimiqui_v21.png + manifeste_v21.json écrits")


if __name__ == "__main__":
    main()
