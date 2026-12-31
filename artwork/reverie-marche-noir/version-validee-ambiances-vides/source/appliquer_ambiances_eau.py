#!/usr/bin/env python3
"""
Post-traitement de la map du_pack (marche-noir-redu_pack.png) :
1) Retrait du magenta par rapport de canaux + desmelange de la frange antialiasée
2) Reduction uniforme a 672x448 (84x56 cases de 8 px), geometrie identique pour les 4 ambiances
3) Filtre coloré par ambiance + couleur des vitres :
   jour = blanc, aube = rose/orange clair, crepuscule = orange, nuit = bleu nuit
4) Eau animee (5 images, 180 ms) : oscilation de la chute + tourbillon/ondulation du bassin,
   appliquee dans la silhouette d'origine ; calque eau seul exporte aussi.
Sortie dans ambiances-4/ (ancienne version non ecrasee).
"""
from PIL import Image, ImageDraw, ImageFont
import numpy as np, os

SRC = "source/marche-noir-redu_pack.png"  # chemin relatif a adapter
OUT = "ambiances"  # chemin relatif a adapter
os.makedirs(OUT, exist_ok=True)
W, H = 672, 448

# ---------- 1) Détourage magenta ----------
im = Image.open(SRC).convert("RGB")
a = np.asarray(im).astype(np.float32)
# couleur magenta de reference (coin haut-gauche)
M = np.median(a[:20, :20].reshape(-1, 3), axis=0)
print("magenta ref:", M)
minRB = np.minimum(a[:, :, 0], a[:, :, 2])
# d : ~0.8-1.0 pour le magenta (son G n'est pas a 0 dans l'image du_pack),
# negatif pour la roche/le sol. Seuil agressif pour ne garder aucune frange.
d = (minRB - a[:, :, 1]) / 255.0
alpha = np.clip(1.0 - d / 0.55, 0, 1)
alpha[d > 0.55] = 0.0
# desmelange : obs = fg*alpha + M*(1-alpha)
fg = np.clip((a - (1 - alpha)[..., None] * M) / np.maximum(alpha[..., None], 1e-3), 0, 255)
fg[alpha < 0.02] = M

# ---------- 2) Reduction premultipliee a 672x448 ----------
prem = (fg * alpha[..., None]).astype(np.uint8)
prem_im = Image.fromarray(prem, "RGB").resize((W, H), Image.LANCZOS)
alpha_im = Image.fromarray((alpha * 255).astype(np.uint8), "L").resize((W, H), Image.LANCZOS)
pr = np.asarray(prem_im).astype(np.float32)
al = np.asarray(alpha_im).astype(np.float32) / 255.0
base_rgb = np.clip(pr / np.maximum(al[..., None], 1e-3), 0, 255)
base_rgb[al < 0.02] = 0
print("base native:", base_rgb.shape, "alpha moyen:", al.mean().round(3),
      "coins alpha:", al[0, 0], al[0, -1], al[-1, 0], al[-1, -1])

def to_rgba(rgb, alpha_arr):
    out = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), (alpha_arr * 255).astype(np.uint8)])
    return Image.fromarray(out, "RGBA")

# ---------- masque vitre (panneaux cyan, bande nord-centre) ----------
Hh, Ww = al.shape
win_region = np.zeros((Hh, Ww), bool)
win_region[: int(0.24 * Hh), int(0.43 * Ww): int(0.57 * Ww)] = True
R, G, B = base_rgb[:, :, 0], base_rgb[:, :, 1], base_rgb[:, :, 2]
pane_mask = win_region & (B > 120) & (G > 90) & (B - R > 50) & (G - R > 25) & (R < 170) & (al > 0.5)
print("pixels vitre detectes:", int(pane_mask.sum()),
      " x:", np.where(pane_mask.any(axis=0))[0].min(), "-", np.where(pane_mask.any(axis=0))[0].max(),
      " y:", np.where(pane_mask.any(axis=1))[0].min(), "-", np.where(pane_mask.any(axis=1))[0].max())

def recolor_panes(rgb, target):
    out = rgb.copy()
    lum = (0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]) / 255.0
    factor = (0.76 + 0.34 * lum)[..., None]
    newc = np.clip(np.array(target, float)[None, None, :] * factor, 0, 255)
    out[pane_mask] = newc[pane_mask]
    return out

# ---------- masque eau (hors vitre) ----------
water_mask = (B > R + 22) & (B >= G - 8) & (R < 165) & (al > 0.5) & ~win_region
# nettoyage : garder la bande nord (chutes + bassins, y < 45% hauteur)
water_mask[int(0.45 * Hh):, :] = False
print("pixels eau detectes:", int(water_mask.sum()))

def side_info(x0, x1):
    m = water_mask[:, x0:x1]
    ys, xs = np.where(m)
    y0, y1 = ys.min(), ys.max()
    pool = m.copy(); pool[: int(y0 + 0.60 * (y1 - y0)), :] = False
    pys, pxs = np.where(pool)
    cx, cy = pxs.mean() + x0, pys.mean()
    pool_top = pys.min()
    return dict(x0=x0, y0=int(y0), y1=int(y1), cx=float(cx), cy=float(cy),
                pool_top=int(pool_top))

sides = [side_info(0, Ww // 2), side_info(Ww // 2, Ww)]
for s in sides: print("bassin:", s)

# ---------- 3) Filtres d'ambiance ----------
def adjust_sat(rgb, sat):
    lum = (0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2])[..., None]
    return np.clip(lum + (rgb - lum) * sat, 0, 255)

AMBIANCES = {
    # nom: (multiplicateur RVB, exposition, saturation, couleur vitre)
    "jour":       ((1.05, 1.02, 0.98), 1.04, 1.02, (248, 250, 255)),   # blanc
    "aube":       ((1.07, 0.89, 0.96), 1.02, 1.07, (255, 168, 158)),   # rose clair
    "crepuscule": ((1.10, 0.85, 0.69), 0.95, 1.06, (255, 138, 32)),    # orange
    "nuit":       ((0.52, 0.62, 0.94), 0.78, 1.05, (38, 84, 186)),     # bleu nuit
}

# ---------- 4) Animation de l'eau ----------
yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)

def animate_frame(rgb, t):
    """rgb: image teintée (H,W,3 float). Retourne l'image avec l'eau du pas t."""
    phase = t * (2 * np.pi / 5)
    dx = np.zeros_like(xx); dy = np.zeros_like(yy)
    pool_dist = np.full_like(xx, 999.0)
    is_pool = np.zeros_like(water_mask)
    for s in sides:
        m_side = water_mask.copy()
        m_side[:, :s["x0"]] = False; m_side[:, s["x0"] + (Ww // 2 if s["x0"] == 0 else Ww // 2):] = False
        stream = m_side & (yy < s["pool_top"])
        pool = m_side & (yy >= s["pool_top"] - 3)
        is_pool |= pool
        # chute : balancement qui descend (phase fonction de y)
        dx[stream] = 2.2 * np.sin(0.10 * yy[stream] - phase)
        # bassin : tourbillon oscillant autour du centre
        ang = np.radians(10.0 * np.sin(phase))
        ca, sa = np.cos(ang), np.sin(ang)
        rx, ry = xx[pool] - s["cx"], yy[pool] - s["cy"]
        sx = ca * rx + sa * ry + s["cx"]; sy = -sa * rx + ca * ry + s["cy"]
        dx[pool] = sx - xx[pool]; dy[pool] = sy - yy[pool]
        d = np.sqrt((xx - s["cx"]) ** 2 + (yy - s["cy"]) ** 2)
        pool_dist = np.minimum(pool_dist, d)
    src_x = np.clip(np.round(xx + dx).astype(int), 0, Ww - 1)
    src_y = np.clip(np.round(yy + dy).astype(int), 0, Hh - 1)
    warped = rgb[src_y, src_x]
    out = rgb.copy()
    out[water_mask] = warped[water_mask]
    # ondulation lumineuse : anneaux dans les bassins, écume qui descend dans les chutes
    ripple = 1.0 + 0.13 * np.sin(pool_dist * 0.35 - phase)
    foam_band = (((yy / 10.0 - t * 0.85) % 1.0) < 0.25) & water_mask & ~is_pool
    out = out.copy()
    out[is_pool] = np.clip(out[is_pool] * ripple[is_pool, None], 0, 255)
    out[foam_band] = np.clip(out[foam_band] * 1.18 + np.array([6, 14, 18]), 0, 255)
    return out

# ---------- Export ----------
for name, (mult, expo, sat, pane_col) in AMBIANCES.items():
    tinted = adjust_sat(base_rgb * np.array(mult)[None, None, :] * expo, sat)
    tinted[al < 0.02] = 0
    tinted = recolor_panes(tinted, pane_col)
    # statique isolée
    to_rgba(tinted, al).save(f"{OUT}/reverie_marche_noir_{name}.png")
    # animée (eau) APNG 5 frames x 180 ms
    frames = []
    for t in range(5):
        fr = tinted if t == 0 else animate_frame(tinted, t)
        fr = recolor_panes(fr, pane_col)  # la vitre ne doit pas bouger
        frames.append(to_rgba(fr, al))
    frames[0].save(f"{OUT}/reverie_marche_noir_{name}_eau-animee.png",
                   save_all=True, append_images=frames[1:], duration=180, loop=0, disposal=0)
    # couleur moyenne de la vitre resultante (controle)
    wm = tinted[pane_mask].mean(axis=0).round(0) if pane_mask.any() else None
    print(f"{name}: vitre -> {wm} (cible {pane_col})")

# calque eau seul (couleurs de base, sans teinte d'ambiance)
water_frames = []
for t in range(5):
    fr_rgb = base_rgb if t == 0 else animate_frame(base_rgb, t)
    layer = np.zeros((Hh, Ww, 4), np.uint8)
    layer[water_mask, :3] = np.clip(fr_rgb[water_mask], 0, 255).astype(np.uint8)
    layer[water_mask, 3] = 255
    water_frames.append(Image.fromarray(layer, "RGBA"))
water_frames[0].save(f"{OUT}/calque_eau_anime.png", save_all=True,
                     append_images=water_frames[1:], duration=180, loop=0, disposal=0)
print("calque eau seul: OK")

# ---------- Planche comparative sur damier (transparence visible) ----------
def checker(w, h, s=16, c1=(210, 210, 210), c2=(150, 150, 150)):
    chk = np.zeros((h, w, 3), np.uint8)
    for i in range(h):
        for j in range(w):
            chk[i, j] = c1 if ((i // s + j // s) % 2 == 0) else c2
    return chk

try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
except Exception:
    font = ImageFont.load_default()
labels = {"jour": "JOUR — vitre blanche", "aube": "AUBE — vitre rose/orange clair",
          "crepuscule": "CREPUSCULE — vitre orange", "nuit": "NUIT — vitre bleu nuit"}
bar = 52
sheet = Image.new("RGB", (W * 2, 2 * (H + bar)), (25, 25, 25))
d = ImageDraw.Draw(sheet)
chk = checker(W, H)
for k, name in enumerate(["jour", "aube", "crepuscule", "nuit"]):
    cx, cy = (k % 2) * W, (k // 2) * (H + bar)
    base = Image.fromarray(chk)
    m = Image.open(f"{OUT}/reverie_marche_noir_{name}.png")
    base.paste(m, (0, 0), m)
    sheet.paste(base, (cx, cy + bar))
    d.text((cx + 16, cy + 10), labels[name], fill=(255, 255, 255), font=font)
sheet.save(f"{OUT}/comparaison_4_ambiances.png")
print("planche:", sheet.size)
print("fichiers:", sorted(os.listdir(OUT)))
