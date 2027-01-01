#!/usr/bin/env python3
"""Aperçu du move natif ENCORE (banques .dir du moteur, branche PMDO).

Séquence d'après base/Data/Skill/encore.json :
- PreActions[0] : Encore_Clap (FrameTime 3, 30 f.) + son DUN_Encore
  -> les petites mains applaudissent au-dessus de la cible.
- HitFX (Delay 20) : Encore_Spotlight_Base (derrière, FrameTime 2, 26 f.)
  + Encore_Spotlight_Front (devant, FrameTime 2, 26 f.) + son DUN_Encore_2
  -> la cible (ici Mimikyu de face) passe sous le projecteur :
     flaque de lumière au sol + cône lumineux qui la recouvre.

Ancrage des banques mesuré sur leurs pixels : centre de la flaque
(Base) et base du cône (Front) ramenés aux pieds de la cible.
Rendu sur le sol aube du Marché noir, résolution native, NEAREST.
Aperçu seul : GIF + planche. Rien d'installé.
"""
from __future__ import annotations
import io, struct
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
EC = HERE.parents[1] / "editeur-complet"
SOL_AUBE = HERE.parents[2] / "version-validee-ambiances-vides" / "ambiances" / "reverie_marche_noir_aube.png"
REFSZ = Path("/home/user/refsZ")
CROP = (360, 130, 640, 370)
W, H = CROP[2] - CROP[0], CROP[3] - CROP[1]
UP = 3
FX, FY = 500 - CROP[0], 262 - CROP[1]  # pieds de la cible (sol aube)


def bank(name):
    b = (REFSZ / f"{name}.dir").read_bytes()
    k = struct.unpack_from("<q", b)[0]
    im = Image.open(io.BytesIO(b[8:8 + k])).convert("RGBA")
    w, h, _c, n = struct.unpack_from("<iiii", b, 8 + k)
    return [im.crop((i * w, 0, (i + 1) * w, h)).copy() for i in range(n)]


CLAP = bank("Encore_Clap")
BASE = bank("Encore_Spotlight_Base")
FRONT = bank("Encore_Spotlight_Front")


def anchor_list(frames, mode):
    """Ancrage PAR FRAME mesuré sur les pixels : 'center' (centre bbox),
    'bottom' (base centre) ou 'bigcenter' (centre de la plus grosse
    composante — la flaque, hors points parasites). None si vide."""
    out = []
    for f in frames:
        b = f.getbbox()
        if not b:
            out.append(None); continue
        if mode == "bigcenter":
            from scipy import ndimage
            import numpy as _np
            m = _np.array(f)[:, :, 3] > 10
            lab, n = ndimage.label(m)
            if n == 0:
                out.append(None); continue
            sizes = ndimage.sum(m, lab, range(1, n + 1))
            sl = ndimage.find_objects(lab)[int(_np.argmax(sizes))]
            out.append(((sl[1].start + sl[1].stop) / 2, (sl[0].start + sl[0].stop) / 2))
        elif mode == "center":
            out.append(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2))
        else:
            out.append(((b[0] + b[2]) / 2, b[3] - 1))
    return out


A_BASE = anchor_list(BASE, "bigcenter")    # centre de la flaque, frame par frame
A_FRONT = anchor_list(FRONT, "bottom")  # base du cône, frame par frame
A_CLAP = anchor_list(CLAP, "center")    # centre des mains, frame par frame


def soft(im, k=0.6):
    """Cône adouci pour l'aperçu : dans le jeu la banque est telle quelle."""
    im = im.copy()
    im.putalpha(im.getchannel("A").point(lambda q: round(q * k)))
    return im


def paste_anchor(img, im, anch, tx, ty):
    img.alpha_composite(im, (round(tx - anch[0]), round(ty - anch[1])))


def idle0():
    im = Image.open(EC / "assets" / "pokemon" / "mimikyu_idle_0.gif")
    im.seek(0)
    return im.convert("RGBA")


def frame(clap_i=None, spot_i=None):
    img = Image.open(SOL_AUBE).convert("RGBA").crop(CROP)
    spr = idle0()
    bb = spr.getbbox()
    px = FX - (bb[0] + bb[2]) // 2
    py = FY - bb[3]
    if spot_i is not None and A_BASE[spot_i]:
        paste_anchor(img, BASE[spot_i], A_BASE[spot_i], FX, FY - 3)  # flaque aux pieds
    img.alpha_composite(spr, (px, py))
    if spot_i is not None and A_FRONT[spot_i]:
        paste_anchor(img, soft(FRONT[spot_i]), A_FRONT[spot_i], FX, FY + 4)  # cône adouci
    if clap_i is not None and A_CLAP[clap_i]:
        paste_anchor(img, CLAP[clap_i], A_CLAP[clap_i], FX, FY - 36)  # mains au-dessus de la tête
    return img.resize((W * UP, H * UP), Image.NEAREST)


def main():
    frames, durs = [], []
    for i in range(len(CLAP)):            # phase applaudissements
        frames.append(frame(clap_i=i)); durs.append(45)
    for i in range(len(BASE)):            # phase projecteur
        frames.append(frame(spot_i=i)); durs.append(70)
    out = HERE / "apercu_encore.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=durs,
                   loop=0, disposal=2, optimize=False)
    print(f"GIF {out.name} : {len(frames)} frames, {sum(durs)} ms")
    keys = [4, 14, 29, 36, 43, 55]
    sheet = Image.new("RGBA", (frames[0].width * len(keys), frames[0].height), (40, 30, 20, 255))
    for j, k in enumerate(keys):
        sheet.alpha_composite(frames[k], (j * frames[0].width, 0))
    sheet.save(HERE / "planche_encore.png")
    print("planche_encore.png écrite")


if __name__ == "__main__":
    main()
