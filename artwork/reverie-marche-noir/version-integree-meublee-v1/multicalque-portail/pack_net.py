#!/usr/bin/env python3
"""Pack NET : meme geometrie que pack_box.py, descente nearest-neighbor
au lieu de la moyenne 2x2. Les pixels de sortie sont des pixels sources
exactes (aucun melange de couleurs, aucun adoucissement) — reponse a la
demande « resolution incroyable sans denaturer les couleurs et le
pixel art ». Les fichiers *_pmdo_box.png restent en place (retour arriere).
"""
from PIL import Image
import numpy as np, pathlib, json

ED = pathlib.Path("/home/user/PMDO-Destiny/artwork/reverie-marche-noir/version-integree-meublee-v1")
MC = ED/"multicalque-portail"; AB = ED/"editeur-complet/assets/couloir-base"
W, H = 384, 672

def net_half(im):
    """768x1344 -> 384x672 en nearest-neighbor (pixels sources exacts)."""
    assert im.size == (768, 1344), im.size
    return im.resize((W, H), Image.NEAREST)

def load768(path):
    return Image.open(path).convert("RGBA").crop((0, 0, 768, 1344))

closed_n = net_half(load768(MC/"couloir_antechambre_portail_ferme_sans_fond.png"))
open_n = net_half(load768(MC/"couloir_antechambre_portail_ouvert_interieur_sans_fond.png"))
base_n = net_half(load768(AB/"base_sans_portail_pmdo.png"))
ba = np.asarray(base_n).copy()
ba[:, :, 3] = np.where(ba[:, :, 3] >= 128, 255, 0).astype(np.uint8)
base_n = Image.fromarray(ba, "RGBA")
base_n.save(AB/"base_sans_portail_pmdo_net.png"); base_n.save(MC/"couloir_base_sans_portail_pmdo_net.png")
closed_n.save(MC/"couloir_ferme_pmdo_net.png"); open_n.save(MC/"couloir_ouvert_pmdo_net.png")
print("base/ferme/ouverte NET OK")

ANCHOR = (192, 128)
rects = {"ferme": (144, 48, 96, 88), "ouvert": (144, 48, 96, 88)}  # meme rect/origine que BOX : swap sans saut
layers = {}
for name, (x, y, w, h) in rects.items():
    assert x % 8 == 0 and y % 8 == 0 and w % 8 == 0 and h % 8 == 0
    src = closed_n if name == "ferme" else open_n
    spr = src.crop((x, y, x + w, y + h))
    tw = th = 96
    ox, oy = (tw - w) // 2, (th - h) // 2
    padded = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    padded.alpha_composite(spr, (ox, oy))
    padded.save(AB/f"portail_{name}_pmdo_net.png"); padded.save(MC/f"portail_{name}_pmdo_net.png")
    layers[name] = {
        "file": f"portail_{name}_pmdo_net.png",
        "artwork_rect": {"x": x, "y": y, "w": w, "h": h},
        "padded_size": {"w": tw, "h": th},
        "offset_in_padded": {"x": ox, "y": oy},
        "origin_artwork": {"x": x - ox, "y": y - oy},
        "anchor_in_padded": {"x": ANCHOR[0] - (x - ox), "y": ANCHOR[1] - (y - oy)},
    }
    print(f"{name}: origine ({x-ox},{y-oy})")

def composite(spr, ox, oy):
    canv = np.asarray(base_n).astype(float).copy()
    s = np.asarray(spr).astype(float)
    a = s[:, :, 3:4] / 255.0
    region = canv[oy:oy+s.shape[0], ox:ox+s.shape[1]]
    region[:, :, :3] = s[:, :, :3] * a + region[:, :, :3] * (1 - a)
    region[:, :, 3] = np.maximum(s[:, :, 3], region[:, :, 3])
    canv[oy:oy+s.shape[0], ox:ox+s.shape[1]] = region
    return canv
for name, ref in [("ferme", closed_n), ("ouvert", open_n)]:
    L = layers[name]; spr = Image.open(AB/f"portail_{name}_pmdo_net.png").convert("RGBA")
    comp = composite(spr, L["origin_artwork"]["x"], L["origin_artwork"]["y"])
    r = np.asarray(ref).astype(float)
    both = (comp[:, :, 3] > 250) & (r[:, :, 3] > 250)
    drgb = (np.abs(comp[:, :, :3] - r[:, :, :3]).max(axis=2) > 0) & both
    print(f"base+{name} vs NET validee: RGB diff {int(drgb.sum())} px")

manifest = {
  "kind": "couloir-antechambre-pmdo-net",
  "methode": "nearest-neighbor 768->384 (pixels sources exacts, zero melange de couleurs)",
  "canvas": {"w": W, "h": H, "tuiles": [W//24, H//24]},
  "base": "base_sans_portail_pmdo_net.png",
  "anchor_seuil": {"x": ANCHOR[0], "y": ANCHOR[1]},
  "layers": layers,
  "notes": "Geometrie identique au pack box (rects/origines alignes 8px, alpha base binarise >=128) ; seul le reechantillonnage change."
}
(MC/"portail_layer_manifest_pmdo_net.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
print("manifest net sauvegarde")
