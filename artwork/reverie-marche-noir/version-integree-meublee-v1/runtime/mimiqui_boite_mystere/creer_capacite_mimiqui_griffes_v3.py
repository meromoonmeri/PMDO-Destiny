#!/usr/bin/env python3
"""Capacite Griffes de Mimikyu v3 - meme moteur que la scene v16.5.

Methode ancien agent retrouvee dans Capacites-Z/Sources (preparer-*.py) :
chaque image dessinee par programme, NEAREST partout, palette native
Shadow_Claw.dir, particles natives Smoke_White / etoiles programmees
ancien design, banque .dir = PNG + <int64 len> ... <iiii 128,128,4,n>.

v3 remplace la v2 (texture du projet deformee lisse) :
  - tentacules-griffes dessines pixel par pixel (draw_tentacle de la v16),
    epine qui ondule, main a 4 doigts en eventail ;
  - les points d'controle sont TOURNES vectoriellement pour les 8
    directions puis redessines : aucune rotation d'image ;
  - base = nord (dir4, comme le croquis image-44), pivot = centre des
    racines sous l'ourlet, point de frappe devant ;
  - 20 images : gonflement, emergence en boucle basse, eventail ouvert,
    jonction + 3 dechirures croisees (fumee native + etoiles), debouclage.

Sorties : pack capacite_griffes_mimikyu/ (planche fond brun, GIF 8 dirs,
manifeste) + installation locale game/Content/Particle/Griffes_Mimikyu.dir
(+ .Dir8.png) et synchro de game/Data/Skill/griffes_deguisement.json
(FrameTime=2, Delay=20 = image 10, premiere dechirure). Rien de commite.
"""
import importlib.util, io, json, math, struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("v16", HERE / "creer_animation_mimiqui_v16.py")
V = importlib.util.module_from_spec(spec); spec.loader.exec_module(V)

N = 128
PIVOT = (64, 66)          # centre des racines (sous l'ourlet), case 128
SCALE = 1.08              # géométrie scène -> case 128 (toutes directions dans la case)
# direction PMDO : 4=N,5=NE,6=E,7=SE,0=S,1=SW,2=W,3=NW (rotation horaire depuis le nord)
DIR_THETA = {4: 0, 5: 45, 6: 90, 7: 135, 0: 180, 1: 225, 2: 270, 3: 315}
STRIKE_LOCAL = (0, -42)   # relatif aux pieds (scène), devant/haut


def rot_point(x, y, theta_deg):
    th = math.radians(theta_deg); c, s = math.cos(th), math.sin(th)
    return (PIVOT[0] + (x * c - y * s) * SCALE, PIVOT[1] + (x * s + y * c) * SCALE)


def dir_ctrl(side, base_pts, theta):
    # base_pts relatifs aux pieds (scène) ; racines déjà en x=±ROOT_OFF autour de 0
    return [rot_point(x, y, theta) for x, y in V.mirror(base_pts, side)]


class Puff:
    def __init__(self, rng, cx, cy):
        ang = rng.uniform(0, 6.28); rad = rng.uniform(0, 13)
        self.x, self.y = cx + math.cos(ang) * rad, cy + math.sin(ang) * rad * 0.6
        self.vx, self.vy = math.cos(ang) * rng.uniform(0.8, 2.0), rng.uniform(-1.5, -0.5)
        self.age = 0; self.life = int(rng.uniform(10, 16)); self.max = rng.uniform(20, 34)

    def step(self):
        self.age += 1; self.x += self.vx; self.y += self.vy

    def draw(self, img):
        t = self.age / self.life
        if t >= 1: return
        f = V.SMOKE_WHITE[min(len(V.SMOKE_WHITE) - 1, int(t * len(V.SMOKE_WHITE)))]
        size = max(9, round(9 + (self.max - 9) * min(1.0, self.age / 5.0)))
        v = f.resize((size, max(6, round(size * f.height / max(1, f.width)))), Image.NEAREST)
        alpha = min(1.0, self.age / 2.5) * min(1.0, (1 - t) * 3)
        V.paste_center(img, v, self.x, self.y, alpha * 0.96)


class Star:
    def __init__(self, rng, cx, cy):
        self.x, self.y = cx + rng.uniform(-16, 16), cy + rng.uniform(-10, 10)
        self.vx, self.vy = rng.uniform(-0.7, 0.7), rng.uniform(-1.0, -0.3)
        self.age = 0; self.life = int(rng.uniform(7, 11)); self.size = rng.uniform(5, 8)
        self.pink = rng.random() < 0.45

    def step(self):
        self.age += 1; self.x += self.vx; self.y += self.vy

    def draw(self, img):
        t = self.age / self.life
        if t >= 1: return
        r = self.size * (0.7 + 0.5 * math.sin(math.pi * min(1.0, t * 1.2)))
        d = ImageDraw.Draw(img)
        col = (255, 120, 180, 255) if self.pink else (255, 224, 60, 255)
        d.polygon(V.star_poly(self.x, self.y, r), fill=col, outline=V.OUT, width=1)
        d.ellipse([self.x - 1.5, self.y - 1.5, self.x + 1.5, self.y + 1.5], fill=(255, 255, 255, 255))


# 20 images : (label, reveal, morph, fan, amp, tear, apex)
PHASES = [
    ("gonflement sous l'ourlet", 0.0, 0.0, 0.3, 0.0, 0.0, False),
    ("percent en boucle basse 1/4", 0.25, 0.0, 0.35, 1.4, 0.0, False),
    ("boucle basse 2/4", 0.5, 0.0, 0.35, 2.0, 0.0, False),
    ("boucle basse 3/4", 0.75, 0.0, 0.4, 2.6, 0.0, False),
    ("pointe en haut 4/4", 1.0, 0.0, 0.4, 3.0, 0.0, False),
    ("éventail qui s'ouvre 1/3", 1.0, 0.35, 0.7, 4.2, 0.0, False),
    ("ÉVENTAIL ouvert 2/3", 1.0, 0.7, 0.95, 4.8, 0.0, False),
    ("ÉVENTAIL grand ouvert 3/3", 1.0, 1.0, 1.0, 5.0, 0.0, False),
    ("les griffes se joignent", 1.0, 1.0, 0.5, 2.4, 0.0, False),
    ("première déchirure croisée", 1.0, 1.0, 0.8, 2.2, 1.0, True),
    ("retrait", 1.0, 1.0, 0.45, 2.4, 0.15, False),
    ("DEUXIÈME déchirure", 1.0, 1.0, 0.8, 2.2, 1.0, True),
    ("retrait", 1.0, 1.0, 0.45, 2.4, 0.15, False),
    ("TROISIÈME déchirure, fumée pleine", 1.0, 1.0, 0.85, 2.2, 1.0, True),
    ("les pointes s'écartent, la fumée flotte", 1.0, 0.85, 0.6, 3.0, 0.3, False),
    ("débouclage commence", 0.82, 0.5, 0.5, 2.4, 0.0, False),
    ("débouclage", 0.58, 0.2, 0.45, 2.0, 0.0, False),
    ("rentrent sous l'ourlet", 0.34, 0.0, 0.4, 1.6, 0.0, False),
    ("presque rentrés", 0.14, 0.0, 0.35, 1.2, 0.0, False),
    ("refermé", 0.0, 0.0, 0.3, 0.0, 0.0, False),
]
TIME_STEP = 0.7


def frame_base(ph, time, rng, puffs, stars):
    label, reveal, morph, fan, amp, tear, apex = ph
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    proot = rot_point(0, 0, 0)
    # ombre de racine sous l'ourlet (centre pivot), fusée dans la direction opposée au nord local
    return img, proot


def build_dir(theta, rng_seed):
    """Retourne les 20 images de cette direction (coordonnées tournées)."""
    rng = np.random.default_rng(rng_seed)
    puffs, starlist, frames = [], [], []
    time = 0.0
    for ph in PHASES:
        label, reveal, morph, fan, amp, tear, apex = ph
        time += TIME_STEP
        img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        # point de frappe tourné (absolu dans la case)
        sx, sy = rot_point(STRIKE_LOCAL[0], STRIKE_LOCAL[1], theta)
        if apex:
            for _ in range(7):
                puffs.append(Puff(rng, sx, sy))
            for _ in range(3):
                starlist.append(Star(rng, sx, sy))
        # racine : petite masse d'ombre au pivot, présente dès le gonflement
        d0 = ImageDraw.Draw(img)
        px, py = PIVOT
        # petite ombre de racine sous l'ourlet (pas de barre : rx contenu)
        d0.ellipse([px - 8, py - 2, px + 8, py + 4], fill=(24, 0, 74, 255))
        # fumée derrière les tentacules
        smoke_scale = 1.0 if reveal >= 0.98 else max(0.0, min(1.0, (reveal - 0.3) / 0.68))
        if smoke_scale > 0.05:
            for pf in puffs:
                pf.draw(img)
        if reveal > 0.02:
            base = V.lerp_pts(V.LOOP_G, V.FAN_G, morph)
            if tear:
                base = V.lerp_pts(base, V.TEAR_G, min(1.0, morph + 0.3))
                base = list(base)
                base[-1] = (base[-1][0] + tear * 15, base[-1][1] + tear * 9)
                base[-2] = (base[-2][0] + tear * 8, base[-2][1] + tear * 5)
            layer = Image.new("RGBA", (N, N), (0, 0, 0, 0))
            for side in ("G", "D"):
                ctrl = dir_ctrl(side, base, theta)
                # ondulation des points de contrôle (même langage que la scène)
                ph_side = 0.0 if side == "G" else 2.1
                wob = []
                for j, (cxp, cyp) in enumerate(ctrl):
                    amp_j = (j / max(1, len(ctrl) - 1)) * 2.4 * SCALE * min(1.0, amp / 2.5)
                    wob.append((cxp + math.sin(time * 2.0 + j * 0.95 + ph_side) * amp_j,
                                cyp + math.cos(time * 1.6 + j * 0.8 + ph_side) * amp_j * 0.7))
                V.draw_tentacle(layer, side, wob, reveal, amp * SCALE, time, fan, wscale=1.65)
            img.alpha_composite(layer)
            # manchons aux racines tournées
            dm = ImageDraw.Draw(img)
            for side in ("G", "D"):
                rx, ry = rot_point(V.ROOT_OFF[side], V.ROOT_Y, theta)
                f = min(1.0, reveal + 0.25)
                dm.ellipse([rx - 3.4 * f, ry - 2.4 * f, rx + 3.4 * f, ry + 2.4 * f], fill=(24, 0, 74, 255))
                dm.point((round(rx), round(ry - 2)), fill=V.C_EDGE)
        if reveal >= 0.9:
            for s in starlist:
                s.draw(img)
        frames.append(img)
        for pf in puffs: pf.step()
        puffs = [pf for pf in puffs if pf.age < pf.life]
        for s in starlist: s.step()
        starlist = [s for s in starlist if s.age < s.life]
    return frames


def main():
    pack = HERE / "capacite_griffes_mimikyu"; pack.mkdir(exist_ok=True)
    all_dirs = {}
    for d in range(8):
        all_dirs[d] = build_dir(DIR_THETA[d], 3100 + d * 17)
        print(f"dir {d} theta {DIR_THETA[d]} ok")
    n = len(PHASES)
    # planche fond brun : lignes = directions 0..7, colonnes = images
    sheet = Image.new("RGBA", (N * n, N * 8), (110, 74, 44, 255))
    bank = Image.new("RGBA", (N * n, N * 8), (0, 0, 0, 0))
    for d in range(8):
        for i, f in enumerate(all_dirs[d]):
            sheet.alpha_composite(f, (i * N, d * N))
            bank.alpha_composite(f, (i * N, d * N))
    sheet.save(pack / "planche_griffes_mimikyu_v3.png")
    bank.save(pack / "Griffes_Mimikyu_v3.Dir8.png")
    # GIF aperçu 8 directions (petit)
    gif_frames = []
    for d in (4, 5, 6, 7, 0, 1, 2, 3):
        for f in all_dirs[d]:
            big = Image.new("RGBA", f.size, (110, 74, 44, 255)); big.alpha_composite(f)
            gif_frames.append(big)
    gif_frames[0].save(pack / "apercu_capacite_8dirs_v3.gif", save_all=True,
                       append_images=gif_frames[1:], duration=110, loop=0, disposal=2)
    # .dir natif installable
    bio = io.BytesIO(); bank.save(bio, format="PNG", optimize=True); raw = bio.getvalue()
    blob = struct.pack("<q", len(raw)) + raw + struct.pack("<iiii", N, N, 4, n)
    game = HERE.parents[4]   # racine PMDO-Destiny (runtime>version>reverie>artwork>PMDO-Destiny)
    dest_dir = game / "game" / "Content" / "Particle"
    dest_dir.mkdir(parents=True, exist_ok=True)
    (dest_dir / "Griffes_Mimikyu.dir").write_bytes(blob)
    bank.save(dest_dir / "Griffes_Mimikyu.Dir8.png")
    print(f".dir installe : {len(blob)} octets, {n} images x 8 directions")
    # relecture de contrôle
    b = (dest_dir / "Griffes_Mimikyu.dir").read_bytes()
    k = struct.unpack_from("<q", b)[0]
    im = Image.open(io.BytesIO(b[8:8 + k]))
    w, h, c, nn = struct.unpack_from("<iiii", b, 8 + k)
    assert (im.size, w, h, nn) == ((N * n, N * 8), N, N, n), (im.size, w, h, nn)
    print("relecture .dir conforme :", im.size, (w, h, c, nn))
    # synchro fiche : FrameTime=2, Delay = image 10 x 2 = 20 (première déchirure)
    skill = game / "game" / "Data" / "Skill" / "griffes_deguisement.json"
    if skill.exists():
        z = json.loads(skill.read_text(encoding="utf-8-sig"))
        obj = z.get("Object", z)
        hitfx = obj["Data"]["HitFX"]
        anim = hitfx["Emitter"]["Anim"]["Anim"]   # <-- vrai chemin (HitFX, pas Hitbox)
        anim["FrameTime"] = 2
        anim["AnimIndex"] = "Griffes_Mimikyu"
        hitfx["Delay"] = 20; hitfx["AbsoluteDelay"] = True
        hitfx["Sound"] = "DUN_Shadow_Claw"
        skill.write_text(json.dumps(z, ensure_ascii=False, indent=2), encoding="utf-8")
        print("fiche synchronisée : FrameTime=2 Delay=20 Sound=", hitfx.get("Sound"))
    manifest = {"version": "capacite v3 (methode ancien agent)",
                "images": n, "directions": 8, "cellule": N,
                "phases": [p[0] for p in PHASES],
                "dir": str(dest_dir / "Griffes_Mimikyu.dir"), "taille_octets": len(blob)}
    (pack / "manifeste_v3.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
    print("pack v3 pret :", pack)


if __name__ == "__main__":
    main()
