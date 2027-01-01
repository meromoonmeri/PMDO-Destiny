#!/usr/bin/env python3
"""Construit l'éditeur COMPLET du Marché noir (mobilier + PMU + Pokémon/collisions).

Base : l'éditeur validé (../version-validee-ambiances-vides/editeur/), copié et
étendu — l'original n'est pas modifié. Le nouvel éditeur garde les mêmes id de
pièces et lit l'ancien localStorage (marcheNoirEditorV1) en repli du nouveau
(marcheNoirEditorV2Complet) : les placements déjà faits sont repris.

Ajouts :
- Banques PMU Destiny : les 356 objets indépendants game/Content/Object/
  Guilde_PMU_*.dir + Guilde_Imm_pmu_*.dir, décodés en PNG détourés (recadrés
  au contenu), nommés via Destiny_PMU_Guilde_Manifest.json,
  Inventaire-sources-PMU.json et Modeles.txt (PMU-Orientations).
  Collision au sol proposée (rectangle dans la bande basse, ou aucune pour
  tapis/décors muraux) — indicative, à valider à l'intégration.
- Dojo de Ledian : objets extraits des banques de tuiles Ledian_Dojo_*
  (Objects/Over/Under/Animated) par segmentation en composantes connexes.
- Reverie Town : objets .dir réellement référencés par les Decorations des
  grounds de la ville (capitale WaterfallVillageCapital du payload + falaises
  cliffdaytest*/BG), sans collision ; plus tous les autres .dir Destiny de
  game/Content/Object (Guilde hors PMU, Quiz, effets DN1/Etang/...) en
  sections séparées. Planches animées multi-frames : 1re frame seulement.
  Cohérence d'échelle : réduction x0.5 répétée tant que la surface > 11 000.
- Ancien tapis central du Marché noir (tête de mort + tables + tabourets),
  extrait du calque Sol de l'ancien ground (ensemble, une pièce).
- Sprites Pokémon des 13 PNJ du marché : espèce réelle lue dans le .rsground
  (Data.BaseForm.Species), pose de face extraite du .chara (groupe Idle,
  direction avant, 1re frame, recadrée), pré-placés à leur position v1 avec
  leur collider réel (16x16, marchands 16x48). Orientation de face pour tous :
  la direction définitive se règle dans le script/.rsground à l'intégration.

Les fichiers du dépôt sont lus via `git cat-file --batch` (HEAD:<path>) quand
ils ne sont pas matérialisés localement (checkout sparse/partial).
Sorties : index.html, catalogue.json, assets/{maps,mobilier,pokemon}/,
README_EDITEUR_COMPLET.md (dans ce dossier).
"""
from __future__ import annotations

import gzip
import io
import json
import re
import shutil
import struct
import subprocess
import sys
import urllib.request
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
VALIDE_ED = HERE.parent.parent / "version-validee-ambiances-vides" / "editeur"
ASSETS = HERE / "assets"
PMU_DIR = ASSETS / "mobilier" / "pmu"
ANCIEN_DIR = ASSETS / "mobilier" / "ancien"
REVERIE_DIR = ASSETS / "mobilier" / "reverie-town"
AUTRES_DIR = ASSETS / "mobilier" / "destiny-autres"
POKE_DIR = ASSETS / "pokemon"

MARCHANDS_ESPECES = {"gengar", "honchkrow", "mimikyu"}
VARIANT_NAMES = {
    1: "Cheminée à portrait", 2: "Grande bibliothèque à corniche", 3: "Lit à baldaquin",
    4: "Trône royal", 5: "Orgue de guilde", 6: "Grande armoire", 7: "Comptoir de la Réserve",
    8: "Comptoir de l'Oracle", 9: "Comptoir des Techniques", 10: "Comptoir de la Banque",
}
WALL_MODES = {"sol", "panneau", "drapeau", "toile", "miroir", "paroi", "arche", "echelle"}
SCALED: list[tuple] = []  # pièces PMU réduites x0.5 pour cohérence d'échelle (voir pmu_entries)


# ------------------------------------------------------------------- git util
class Batch:
    def __init__(self, root: Path):
        self.p = subprocess.Popen(["git", "cat-file", "--batch"], cwd=root,
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def get(self, revpath: str) -> bytes:
        self.p.stdin.write((revpath + "\n").encode())
        self.p.stdin.flush()
        header = self.p.stdout.readline().decode().strip()
        parts = header.split()
        if len(parts) < 3 or parts[1] == "missing":
            raise KeyError(f"{revpath} -> {header}")
        size = int(parts[2])
        data = b""
        while len(data) < size:
            chunk = self.p.stdout.read(size - len(data))
            if not chunk:
                raise IOError(f"cat-file tronqué pour {revpath}")
            data += chunk
        self.p.stdout.read(1)  # LF de fin d'entrée
        return data

    def close(self):
        try:
            self.p.stdin.close()
            self.p.wait(timeout=10)
        except Exception:
            self.p.kill()


def git_tree_paths(prefix: str) -> list[str]:
    out = subprocess.run(["git", "ls-tree", "-r", "--name-only", "HEAD", prefix],
                         cwd=ROOT, capture_output=True, check=True, text=True).stdout
    return [l for l in out.splitlines() if l]


def read_repo(batch: Batch, path: str) -> bytes:
    local = ROOT / path
    if local.is_file() and local.stat().st_size > 0:
        return local.read_bytes()
    return batch.get(f"HEAD:{path}")


# ------------------------------------------------------------------ decoding
def unpremultiply(im: Image.Image) -> Image.Image:
    a = np.asarray(im).astype(np.float32)
    al = a[:, :, 3]
    keep = al > 0
    out = a.copy()
    if np.any(keep) and np.all(a[keep, :3] <= al[keep, None] + 1):
        out[keep, :3] = np.clip(np.rint(a[keep, :3] * 255.0 / al[keep, None]), 0, 255)
    out[al == 0] = 0
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def decode_dir(raw: bytes) -> Image.Image:
    """Décode un .dir : si la planche contient plusieurs frames (sw/sh =
    taille d'une frame), on ne garde que la 1re (coin haut-gauche) AVANT la
    désignation — les grosses planches (lumières DN1, auras Quiz, ciels)
    font plusieurs milliers de pixels et ne doivent pas passer en float."""
    n = struct.unpack_from("<q", raw, 0)[0]
    png = raw[8:8 + n]
    sw, sh, rot, frames = struct.unpack_from("<4i", raw, 8 + n)
    im = Image.open(io.BytesIO(png)).convert("RGBA")
    if frames and frames > 1 and sw > 0 and sh > 0 and (im.width > sw or im.height > sh):
        im = im.crop((0, 0, sw, sh))
    return unpremultiply(im)


def trim_alpha(im: Image.Image, thr: int = 0) -> Image.Image | None:
    a = np.asarray(im)[:, :, 3]
    ys, xs = np.where(a > thr)
    if len(xs) == 0:
        return None
    return im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))


def decode_dir_first_visible(raw: bytes) -> Image.Image:
    """Comme decode_dir, mais pour les planches multi-frames animées dont la
    1re frame est vide (fondu d'entrée), retourne la 1re frame visible."""
    n = struct.unpack_from("<q", raw, 0)[0]
    sw, sh, rot, frames = struct.unpack_from("<4i", raw, 8 + n)
    im = Image.open(io.BytesIO(raw[8:8 + n])).convert("RGBA")
    if not frames or frames <= 1 or sw <= 0 or sh <= 0 or (im.width <= sw and im.height <= sh):
        return unpremultiply(im)
    cols = (im.width + sw - 1) // sw
    for i in range(frames):
        fx, fy = (i % cols) * sw, (i // cols) * sh
        frame = unpremultiply(im.crop((fx, fy, fx + sw, fy + sh)))
        if trim_alpha(frame) is not None:
            return frame
    return unpremultiply(im.crop((0, 0, sw, sh)))


def collision_sol(im: Image.Image, mode: str | None) -> dict | None:
    """Rectangle de collision au sol proposé (bande basse), None si décor/tapis."""
    if mode in WALL_MODES:
        return None
    a = np.asarray(im)[:, :, 3]
    h, w = a.shape
    band = max(8, min(24, round(h * 0.25)))
    sub = a[h - band:h, :] > 10
    ys, xs = np.where(sub)
    if len(xs) == 0:
        sub = a > 10
        ys, xs = np.where(sub)
        if len(xs) == 0:
            return None
        y0 = max(0, int(ys.max()) - 15)
        return {"x": int(xs.min()), "y": y0, "w": int(xs.max() - xs.min() + 1), "h": int(ys.max() - y0 + 1)}
    return {"x": int(xs.min()), "y": int(h - band), "w": int(xs.max() - xs.min() + 1), "h": int(band)}


def fit_surface_note(im: Image.Image, prefix: str, stem: str):
    """Cohérence d'échelle avec la map validée : réduit par x0.5 répétés
    (nearest, pixels nets) tant que la surface dépasse le seuil du stand de
    référence (123x85 ~ 10 455 px ; seuil 11 000). Retourne (image, note|None)."""
    ow, oh = im.width, im.height
    n = 0
    while im.width * im.height > 11000 and n < 8:
        im = im.resize((max(1, round(im.width * 0.5)), max(1, round(im.height * 0.5))), Image.NEAREST)
        n += 1
    if n == 0:
        return im, None
    factor = 0.5 ** n
    note = (f"{prefix}, native {ow}x{oh}, réduite x{factor:g} ({im.width}x{im.height}) "
            f"pour rester cohérente avec le mobilier de la map (stand de référence 123x85).")
    SCALED.append((stem, ow, oh, im.width, im.height))
    return im, note


def beautify(stem: str) -> str:
    s = stem
    for pfx in ("Guilde_", "Quiz_"):
        if s.startswith(pfx):
            s = s[len(pfx):]
            break
    return s.replace("_", " ").strip()


# ---------------------------------------------------------------------- .chara
def _rd(fmt, data, pos):
    n = struct.calcsize(fmt)
    v = struct.unpack_from(fmt, data, pos)
    return (v[0] if len(v) == 1 else v), pos + n


def _read_node(data, pos=0):
    (position, count), pos = _rd("<qi", data, pos)
    kids = {}
    for _ in range(count):
        key, pos = _rd("<i", data, pos)
        sub, pos = _read_node(data, pos)
        kids[key] = sub
    return {"pos": position, "kids": kids}, pos


def _walk(node):
    yield node
    for k in sorted(node["kids"]):
        yield from _walk(node["kids"][k])


def _parse_blob(blob):
    pos = 0
    length, pos = _rd("<q", blob, pos)
    png = blob[pos:pos + length]
    pos += length
    image = Image.open(io.BytesIO(png)).convert("RGBA")
    (tw, th), pos = _rd("<ii", blob, pos)
    (_shadow, offcount), pos = _rd("<ii", blob, pos)
    pos += offcount * 32
    keycount, pos = _rd("<i", blob, pos)
    groups = {}
    for _ in range(keycount):
        (ft, internal, copyof), pos = _rd("<iii", blob, pos)
        g = {"internal": internal, "copy": copyof, "seqs": []}
        if copyof <= -1:
            (_r, _h, _ret, seqcount), pos = _rd("<iiii", blob, pos)
            for _s in range(seqcount):
                fc, pos = _rd("<i", blob, pos)
                frames = []
                for _f in range(fc):
                    (fx, fy, dur), pos = _rd("<iii", blob, pos)
                    flip, pos = _rd("?", blob, pos)
                    (ox, oy, sx, sy), pos = _rd("<iiii", blob, pos)
                    frames.append((fx, fy, dur, bool(flip), ox, oy, sx, sy))
                g["seqs"].append(frames)
        groups[ft] = g
    return {"image": image, "tw": tw, "th": th, "groups": groups}


def pokemon_sprite(raw_chara: bytes) -> Image.Image | None:
    """Pose de face : groupe FrameType 0 (Idle), séquence 0 (avant), 1re frame."""
    root, _hdr = _read_node(raw_chara)
    positions = sorted({nd["pos"] for nd in _walk(root) if nd["pos"]})
    for i, p in enumerate(positions):
        end = positions[i + 1] if i + 1 < len(positions) else len(raw_chara)
        try:
            d = _parse_blob(raw_chara[p:end])
        except Exception:
            continue
        g = d["groups"].get(0)
        if not g or g["copy"] > -1 or not g["seqs"] or not g["seqs"][0]:
            # repli : premier groupe réel avec des séquences
            g = next((x for x in d["groups"].values() if x["copy"] <= -1 and x["seqs"] and x["seqs"][0]), None)
            if not g:
                continue
        fx, fy, _dur, flip, _ox, _oy, _sx, _sy = g["seqs"][0][0]
        atlas = unpremultiply(d["image"])
        tile = atlas.crop((fx * d["tw"], fy * d["th"], fx * d["tw"] + d["tw"], fy * d["th"] + d["th"]))
        if flip:
            tile = tile.transpose(Image.FLIP_LEFT_RIGHT)
        trimmed = trim_alpha(tile)
        if trimmed is not None:
            return trimmed
    return None


# ------------------------------------------------------------------ manifests
def load_manifests(batch):
    man = json.loads(read_repo(batch, "art/guilde_destiny_reseau/banque_pmu_destiny/Destiny_PMU_Guilde_Manifest.json").decode("utf-8-sig"))
    inv = json.loads(read_repo(batch, "docs/atelier-destiny/Guilde/PMU-Orientations/Inventaire-sources-PMU.json").decode("utf-8-sig"))
    modeles = {}
    txt = read_repo(batch, "docs/atelier-destiny/Guilde/PMU-Orientations/Sources/Modeles.txt").decode("utf-8-sig")
    for line in txt.splitlines():
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        if len(parts) >= 3 and parts[0].strip().isdigit():
            modeles[int(parts[0])] = (parts[1].strip(), parts[2].strip())
    imm_names = {o["id"]: o.get("nom_atelier", "") for o in inv.get("objets", [])}
    return man, imm_names, modeles


def mode_from_name(rest: str, prefix_mode: str | None) -> str:
    if prefix_mode:
        return prefix_mode
    if rest.startswith(("tapis_", "paillasson_")):
        return "sol"
    if rest.startswith(("panneau_", "tableau_")):
        return "panneau"
    if rest.startswith("banniere_"):
        return "drapeau"
    if rest.startswith("caisse_"):
        return "caisse"
    if rest.startswith("coffre"):
        return "coffre"
    if rest.startswith("table_rondin_"):
        return "souche"
    specific = {"buches_bois": "pile", "fourneau_cuisine": "foyer", "lit_fourrure": "coussin",
                "table_banquet_seule": "banquet"}
    return specific.get(rest, "bloc")


def pmu_entries(batch, manifest, imm_names, modeles):
    paths = [p for p in git_tree_paths("game/Content/Object/") if "~" not in p and "PMU" in Path(p).name.upper()]
    paths = sorted(set(paths))
    dir_objects = manifest.get("dir_objects", {})
    entries, skipped = [], []
    for path in paths:
        stem = Path(path).stem
        try:
            raw = read_repo(batch, path)
            im = trim_alpha(decode_dir(raw))
        except Exception as e:
            skipped.append((stem, str(e)[:120]))
            continue
        if im is None:
            skipped.append((stem, "sprite vide"))
            continue
        # --- famille / nom / mode ---
        m_var = re.match(r"Guilde_PMU_Variante_0*(\d+)_", stem)
        m_num = re.match(r"Guilde_PMU_(Mob|Cpt|DecA|DecB)_0*(\d+)$", stem)
        if stem.startswith("Guilde_Imm_pmu_"):
            rest = stem[len("Guilde_Imm_pmu_"):]
            section = "PMU — Guilde nommé (Imm_pmu)"
            name = imm_names.get(stem) or rest.replace("_", " ")
            mode = mode_from_name(rest, None)
        elif m_var:
            section = "PMU — Variantes Destiny"
            name = VARIANT_NAMES.get(int(m_var.group(1)), stem)
            mode = "kiosque" if int(m_var.group(1)) >= 7 else "bloc"
        elif m_num:
            fam, num = m_num.group(1), int(m_num.group(2))
            section = {"Mob": "PMU — Mobilier (Mob)", "Cpt": "PMU — Comptoirs (Cpt)",
                       "DecA": "PMU — Décoratifs A (DecA)", "DecB": "PMU — Décoratifs B (DecB)"}[fam]
            label, mode = modeles.get(num, (stem, "bloc"))
            name = f"{label} ({fam} {num:03d})"
        else:
            section = "PMU — Autres objets .dir"
            name = (dir_objects.get(stem, {}) or {}).get("name") or stem
            mode = "bloc"
        # Cohérence d'échelle : les « coins de pièce » des banques PMU sont
        # réduits (voir fit_surface_note) ; la taille native reste en note.
        im, note = fit_surface_note(im, "Pièce de scène des banques PMU", stem)
        dest = PMU_DIR / f"{stem}.png"
        im.save(dest, optimize=True)
        entry = {
            "id": stem, "name": name, "section": section,
            "src": f"assets/mobilier/pmu/{stem}.png", "w": im.width, "h": im.height,
            "type": "meuble", "col": collision_sol(im, mode), "mode": mode,
            "source_dir": f"game/Content/Object/{stem}.dir",
        }
        if note:
            entry["note"] = note
        entries.append(entry)
    order = ["PMU — Guilde nommé (Imm_pmu)", "PMU — Mobilier (Mob)", "PMU — Comptoirs (Cpt)",
             "PMU — Décoratifs A (DecA)", "PMU — Décoratifs B (DecB)", "PMU — Variantes Destiny",
             "PMU — Autres objets .dir"]
    entries.sort(key=lambda e: (order.index(e["section"]) if e["section"] in order else 99, e["id"]))
    return entries, skipped


def _dominant_hue(im: Image.Image) -> float:
    """Teinte (0-360) de la couleur saturée médiane des pixels opaques."""
    a = np.asarray(im.convert("RGBA")).astype(int)
    m = a[:, :, 3] > 200
    px = a[m][:, :3]
    if len(px) == 0:
        return 0.0
    mx, mn = px.max(axis=1), px.min(axis=1)
    sel = px[(mx - mn) > 60]
    if len(sel) == 0:
        sel = px
    r, g, b = [x / 255.0 for x in np.median(sel, axis=0)]
    mxc, mnc = max(r, g, b), min(r, g, b)
    if mxc == mnc:
        return 0.0
    d = mxc - mnc
    if mxc == r:
        return (60 * ((g - b) / d) + 360) % 360
    if mxc == g:
        return 60 * ((b - r) / d) + 120
    return 60 * ((r - g) / d) + 240


def _hue_rotate(im: Image.Image, delta_deg: float) -> Image.Image:
    """Rotation de teinte HSV (préserve saturation, valeur et alpha)."""
    hsv = np.asarray(im.convert("HSV")).astype(int)
    hsv[:, :, 0] = (hsv[:, :, 0] + round(delta_deg * 255 / 360)) % 256
    out = Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def tapis_assortis_entries(batch):
    """Recoloration simple du tapis vert 96×40 (Reverie, reverie_town_06)
    aux couleurs dominantes des 3 stands du Marché noir (Ectoplasma violet,
    Corboss bleu, Mimikyu doré) : même image à taille native 96×40, seule la
    teinte est tournée vers la couleur du stand (aucun élargissement)."""
    valide_cat = {e["id"]: e for e in json.loads((VALIDE_ED / "catalogue.json").read_text(encoding="utf-8"))}
    stands = [("ectoplasma", "Ectoplasma", "violet"), ("corboss", "Corboss", "bleu"),
              ("mimiqui", "Mimikyu", "doré")]
    stand_hue = {slug: _dominant_hue(Image.open(VALIDE_ED / valide_cat[f"{slug}_stand"]["src"]).convert("RGBA"))
                 for slug, _, _ in stands}
    hsrc = valide_cat["reverie_town_06"]["src"]
    source_dir = f"version-validee-ambiances-vides/editeur/{hsrc}"
    base_im = Image.open(VALIDE_ED / hsrc).convert("RGBA")
    base_hue = _dominant_hue(base_im)
    entries = []
    for slug, stand_nom, couleur in stands:
        delta = (stand_hue[slug] - base_hue) % 360
        im = _hue_rotate(base_im, delta)
        im.save(ASSETS / "mobilier" / "marche-noir" / f"tapis_assorti_{slug}_reverievert.png", optimize=True)
        entries.append({
            "id": f"tapis_assorti_{slug}_reverievert",
            "name": f"Tapis vert 96×40 du stand {stand_nom} ({couleur})",
            "section": "Marché noir — tapis assortis aux stands",
            "src": f"assets/mobilier/marche-noir/tapis_assorti_{slug}_reverievert.png",
            "w": im.width, "h": im.height, "type": "meuble", "col": None, "mode": "sol",
            "source_dir": source_dir,
            "note": (f"Recoloration simple du tapis vert 96×40 (Reverie "
                     f"reverie_town_06, taille native, sans élargissement) teintée "
                     f"aux couleurs du stand {stand_nom} (rotation de teinte {delta:.0f}°)."),
        })
    return entries


def _bank_first_frame_sheet(raw: bytes) -> Image.Image:
    """Planche d'une banque .tile (1re tuile par cellule)."""
    tsize, n = struct.unpack_from("<ii", raw, 0)
    cells = {}
    for i in range(n):
        tx, ty, off = struct.unpack_from("<iiq", raw, 8 + 16 * i)
        ln = struct.unpack_from("<q", raw, off)[0]
        im = Image.open(io.BytesIO(raw[off + 8: off + 8 + ln])).convert("RGBA")
        cells.setdefault((tx, ty), im)
    out = Image.new("RGBA", ((max(x for x, y in cells) + 1) * tsize,
                             (max(y for x, y in cells) + 1) * tsize), (0, 0, 0, 0))
    for (x, y), im in cells.items():
        out.paste(im, (x * tsize, y * tsize))
    return out


def _bank_components(sheet_img: Image.Image) -> list[Image.Image]:
    """Composantes connexes (alpha>0 dilaté d'1 px, jointures de tuiles) de la
    planche, recadrées au contenu, en gardant les pixels de la composante.
    Les éclats de moins de 100 px dilatés (étincelles…) sont écartés."""
    a = np.asarray(sheet_img)
    mask = a[:, :, 3] > 0
    d = mask.copy()
    d[1:, :] |= mask[:-1, :]
    d[:-1, :] |= mask[1:, :]
    d[:, 1:] |= mask[:, :-1]
    d[:, :-1] |= mask[:, 1:]
    H, W = mask.shape
    labels = np.zeros(mask.shape, int)
    comps = []
    for y in range(H):
        for x in range(W):
            if d[y, x] and labels[y, x] == 0:
                cid = len(comps) + 1
                q = deque([(y, x)])
                labels[y, x] = cid
                pix = []
                while q:
                    cy, cx = q.popleft()
                    pix.append((cy, cx))
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= nx < W and 0 <= ny < H and d[ny, nx] and labels[ny, nx] == 0:
                            labels[ny, nx] = cid
                            q.append((ny, nx))
                comps.append(pix)
    out = []
    for i, pix in enumerate(comps, 1):
        if len(pix) < 100:
            continue
        ys = [p[0] for p in pix]
        xs = [p[1] for p in pix]
        y0, y1, x0, x1 = min(ys), max(ys) + 1, min(xs), max(xs) + 1
        crop = a[y0:y1, x0:x1].copy()
        crop[labels[y0:y1, x0:x1] != i] = 0
        alpha = crop[:, :, 3] > 0
        yy, xx = np.where(alpha)
        crop = crop[yy.min():yy.max() + 1, xx.min():xx.max() + 1]
        out.append(Image.fromarray(crop, "RGBA"))
    return out


def ledian_dojo_entries(batch):
    """Objets du dojo de Ledian : ils n'existent qu'en tuiles cuites dans les
    banques Ledian_Dojo_*.tile (ground ledian_dojo.rsground). Chaque banque
    est rendue en planche, segmentée en composantes connexes, dédupliquée au
    pixel exact. L'échelle en bambou (Objects_Over, haute et étroite) reçoit
    un nom propre. Over = premier plan, Under = sol, Animated = overlay."""
    import hashlib
    dest_dir = ASSETS / "mobilier" / "dojo-ledian"
    dest_dir.mkdir(parents=True, exist_ok=True)
    banks = [
        ("Objects", "objet", "bloc", ""),
        ("Objects_Over", "over_objet", "panneau", "premier plan"),
        ("Objects_Under", "under_objet", "sol", "sous les personnages"),
        ("Animated", "anime_objet", "overlay", "premier plan"),
    ]
    entries = []
    for bank_stem, id_prefix, mode, label in banks:
        path = f"game/Content/Tile/Ledian_Dojo_{bank_stem}.tile"
        sheet_img = _bank_first_frame_sheet(read_repo(batch, path))
        seen = set()
        idx = 0
        ladder_named = False
        for comp in _bank_components(sheet_img):
            hsh = hashlib.md5(np.asarray(comp).tobytes()).hexdigest()
            if hsh in seen:
                continue
            seen.add(hsh)
            idx += 1
            is_ladder = (bank_stem == "Objects_Over" and comp.height >= 100
                         and comp.width <= 40 and not ladder_named)
            if is_ladder:
                ladder_named = True
                eid, name = "ledian_dojo_echelle_bambou", "Échelle en bambou (dojo de Ledian)"
            else:
                eid = f"ledian_dojo_{id_prefix}_{idx:02d}"
                name = f"Objet du dojo de Ledian {idx:02d}" + (f" — {label}" if label else "")
            # Tapis plat déposé au sol dans la banque Objects : mode sol.
            mode_eff = "sol" if (bank_stem == "Objects" and comp.width >= 48
                                 and comp.height <= 44 and comp.height <= 0.75 * comp.width) else mode
            im, note_fit = fit_surface_note(comp, "Objet du dojo de Ledian", eid)
            im.save(dest_dir / f"{eid}.png", optimize=True)
            notes = [f"Extrait de la banque {path} (planche 1re frame, composante connexe) ; "
                     f"objet cuit en tuiles dans le ground ledian_dojo.rsground."]
            if note_fit:
                notes.append(note_fit)
            entries.append({
                "id": eid, "name": name,
                "section": "Dojo de Ledian — objets des banques",
                "src": f"assets/mobilier/dojo-ledian/{eid}.png", "w": im.width, "h": im.height,
                "type": "meuble",
                "col": None if mode_eff in ("overlay", "panneau", "sol") else collision_sol(im, mode_eff),
                "mode": mode_eff, "source_dir": path, "note": " ".join(notes),
            })
    return entries


def kingambit_dojo_entries(batch):
    """Animations du dojo Kingambit (ground dojo_kingambit_sanctuaire,
    couche « Portail et source », banque Destiny_dojo_kingambit_sanctuaire) :
    les clusters de cellules multi-frames sont rendus sur toutes leurs
    frames (5 frames, FrameLength 9 ticks = 150 ms) et assemblés en APNG —
    l'éditeur les affiche en <img>, l'animation est donc native. La source
    est le bec en bambou versant un filet d'eau dans un bassin de roche ;
    le portail est la colonne lumineuse verte. Mode overlay (premier plan,
    sans collision), comme les bois animés du dojo de Ledian."""
    ground_path = "game/Data/Ground/dojo_kingambit_sanctuaire.rsground"
    bank_path = "game/Content/Tile/Destiny_dojo_kingambit_sanctuaire.tile"
    ground = json.loads(read_repo(batch, ground_path).decode("utf-8-sig"))
    raw = read_repo(batch, bank_path)
    tsize, n = struct.unpack_from("<ii", raw, 0)
    bank = {}
    for i in range(n):
        tx, ty, off = struct.unpack_from("<iiq", raw, 8 + 16 * i)
        ln = struct.unpack_from("<q", raw, off)[0]
        bank.setdefault((tx, ty), Image.open(io.BytesIO(raw[off + 8:off + 8 + ln])).convert("RGBA"))
    dest_dir = ASSETS / "mobilier" / "dojo-kingambit"
    dest_dir.mkdir(parents=True, exist_ok=True)
    entries = []
    for layer in ground["Object"]["Layers"]:
        cells = {}
        frame_length = 9
        for x, col in enumerate(layer["Tiles"]):
            for y, cell in enumerate(col):
                tl = cell.get("Layers") or []
                if tl and tl[0].get("Frames") and len(tl[0]["Frames"]) > 1:
                    cells[(x, y)] = tl[0]["Frames"]
                    frame_length = int(tl[0].get("FrameLength", frame_length))
        if not cells:
            continue
        dur_ms = max(1, round(frame_length * 1000 / 60))
        seen, clusters = set(), []
        for c0 in cells:
            if c0 in seen:
                continue
            q = deque([c0])
            seen.add(c0)
            comp = []
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nb = (cx + dx, cy + dy)
                    if nb in cells and nb not in seen:
                        seen.add(nb)
                        q.append(nb)
            clusters.append(comp)
        for comp in clusters:
            if len(comp) < 4:
                continue
            nf = max(len(cells[c]) for c in comp)
            xs = [c[0] for c in comp]
            ys = [c[1] for c in comp]
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
            W, H = (x1 - x0 + 1) * tsize, (y1 - y0 + 1) * tsize
            frames = []
            for f in range(nf):
                fr_im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                for (x, y) in comp:
                    frs = cells[(x, y)]
                    fr = frs[f] if f < len(frs) else frs[-1]
                    t = bank.get((fr["TexLoc"]["X"], fr["TexLoc"]["Y"]))
                    if t is not None:
                        fr_im.paste(t, ((x - x0) * tsize, (y - y0) * tsize), t)
                frames.append(fr_im)
            # Rognage à l'union alpha>0 de toutes les frames (même cadre).
            union = np.zeros((H, W), bool)
            for fr_im in frames:
                union |= np.asarray(fr_im)[:, :, 3] > 0
            yy, xx = np.where(union)
            box = (int(xx.min()), int(yy.min()), int(xx.max()) + 1, int(yy.max()) + 1)
            frames = [fr_im.crop(box) for fr_im in frames]
            # Source (bleu dominant) vs portail (vert dominant), frame 0.
            a0 = np.asarray(frames[0]).astype(int)
            m0 = a0[:, :, 3] > 0
            R, G, B = a0[:, :, 0], a0[:, :, 1], a0[:, :, 2]
            blue = int((m0 & (B > R + 25) & (B >= G)).sum())
            green = int((m0 & (G > R + 20) & (G >= B)).sum())
            is_water = blue > green
            eid = "kingambit_dojo_source_eau" if is_water else "kingambit_dojo_portail"
            name = ("Source d'eau du dojo Kingambit (animée)" if is_water
                    else "Portail du dojo Kingambit (animé)")
            w0, h0 = frames[0].size
            note_fit = ""
            while frames[0].width * frames[0].height > 11000:
                frames = [f.resize((max(1, f.width // 2), max(1, f.height // 2)), Image.NEAREST)
                          for f in frames]
                note_fit = (f"Réduite ×0,5 de {w0}×{h0} (cohérence d'échelle, "
                            f"surface > 11 000 px).")
            frames[0].save(dest_dir / f"{eid}.png", format="PNG", save_all=True,
                           append_images=frames[1:], duration=dur_ms, loop=0, optimize=True)
            entries.append({
                "id": eid, "name": name,
                "section": "Dojo Kingambit — portail et source animés",
                "src": f"assets/mobilier/dojo-kingambit/{eid}.png",
                "w": frames[0].width, "h": frames[0].height,
                "type": "meuble", "col": None, "mode": "overlay",
                "source_dir": bank_path,
                "note": (f"Animation {nf} frames × {dur_ms} ms assemblée des cellules "
                         f"multi-frames du ground {ground_path} (banque {bank_path}, "
                         f"FrameLength {frame_length} ticks). {note_fit}").strip(),
            })
    return entries



# ---------------------------------------------------------- Reverie / Réverie Town
REVERIE_SRC_DIR = ASSETS / "sources-reverie"
REVERIE_REPO_RAW = ("https://raw.githubusercontent.com/meromoonmeri/"
                    "projet-creation-pmdo/main/source/cafe_multietage_v1/references/")

def _reverie_bank_png(fname):
    """Banque PNG Reverie (Café Métano) : cache local assets/sources-reverie,
    sinon téléchargement public du dépôt projet-creation (sans token)."""
    dest = REVERIE_SRC_DIR / fname
    if not dest.is_file():
        dest.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(REVERIE_REPO_RAW + fname, timeout=60) as r:
            dest.write_bytes(r.read())
    return Image.open(dest).convert("RGBA")

def reverie_cafe_under_fringe_entries():
    """Complète les 20 pièces du Café Métano (Objects/Over, éditeur validé)
    avec les banques du même dossier source restées de côté jusque-là :
    Objects_Under (dessus de table, calque sol) et Objects_Fringe
    (frange de toit, premier plan), découpées en composantes connexes
    dédupliquées comme les pièces Ledian."""
    import hashlib
    dest_dir = ASSETS / "mobilier" / "reverie-town"
    dest_dir.mkdir(parents=True, exist_ok=True)
    banks = [
        ("Town_Town_Cafe_Objects_Under.png", "under", "sol", "Dessus de table (Under)"),
        ("Town_Town_Cafe_Objects_Fringe.png", "fringe", "overlay", "Frange de toit (Fringe)"),
    ]
    entries = []
    for fname, tag, mode, label in banks:
        seen, idx = set(), 0
        for comp in _bank_components(_reverie_bank_png(fname)):
            hsh = hashlib.md5(np.asarray(comp).tobytes()).hexdigest()
            if hsh in seen:
                continue
            seen.add(hsh)
            idx += 1
            eid = f"reverie_town_{tag}_{idx:02d}"
            comp.save(dest_dir / f"{eid}.png", optimize=True)
            entries.append({
                "id": eid, "name": f"Café Métano — {label} {idx:02d}",
                "section": "Reverie — Café Métano (Under/Fringe)",
                "src": f"assets/mobilier/reverie-town/{eid}.png",
                "w": comp.width, "h": comp.height, "type": "meuble",
                "col": None, "mode": mode,
                "source_dir": ("Reveriedude/Reverie via meromoonmeri/projet-creation-pmdo "
                               f"source/cafe_multietage_v1/references/{fname} "
                               "(banque segmentée en composantes connexes, dédupliquée)"),
            })
    return entries

TOWN_BANKS = [
    # (banque Destiny .tile, étiquette courte, mode calque éditeur)
    ("Reverie_Town_Objects", "objects", "bloc"),
    ("Reverie_Town_Objects_Under", "objects_under", "sol"),
    ("Reverie_Town_Objects_Over", "objects_over", "overlay"),
    ("Reverie_Town_Fringe", "fringe", "overlay"),
    ("Reverie_Cafe_Inn_Objects", "cafe_inn", "bloc"),
    ("Reverie_Cafe_Dojo", "cafe_dojo", "bloc"),
    ("Reverie_Cafe_Kiosque", "cafe_kiosque", "bloc"),
    ("Reverie_Cafe_Qulbuto_Stand", "cafe_qulbuto", "bloc"),
    ("Reverie_Cafe_Rideau", "cafe_rideau", "overlay"),
    ("Reverie_Town_Electric_Home_Objects", "home_electric", "bloc"),
    ("Reverie_Town_Fire_Home_Objects", "home_fire", "bloc"),
    ("Reverie_Town_Grass_Home_Objects", "home_grass", "bloc"),
    ("Reverie_Town_Normal_Home_Objects", "home_normal", "bloc"),
    ("Reverie_Town_Rock_Home_Objects", "home_rock", "bloc"),
    ("Reverie_Town_Water_Home_Objects", "home_water", "bloc"),
]

def reverie_town_entries(batch):
    """Tous les objets Réverie Town / Reverie des banques Destiny converties
    (Réverie Town + Café + maisons), extraits comme ceux du dojo de Ledian :
    planche de 1re frame, composantes connexes, déduplication au pixel.
    Under = calque sol, Over/Fringe/Rideau = premier plan, reste = objets
    avec collision au sol proposée. Les banques « planche complète »
    (Reverie_Town_Cafe, Reverie_Cafe_Salle/Accueil/Etage : une seule
    composante = la feuille entière) et les sols (Base/Floor) sont exclues.
    La banque Café Objects de l'éditeur validé (20 pièces nommées) est déjà
    au catalogue : Reverie_Town_Cafe_Objects (même feuille) n'est pas redoublée."""
    import hashlib
    dest_dir = ASSETS / "mobilier" / "reverie-town"
    dest_dir.mkdir(parents=True, exist_ok=True)
    entries = []
    for bank_stem, tag, mode in TOWN_BANKS:
        path = f"game/Content/Tile/{bank_stem}.tile"
        try:
            sheet_img = _bank_first_frame_sheet(read_repo(batch, path))
        except Exception as e:
            print(f"banque Réverie Town ignorée ({bank_stem}): {e}")
            continue
        seen, idx = set(), 0
        for comp in _bank_components(sheet_img):
            hsh = hashlib.md5(np.asarray(comp).tobytes()).hexdigest()
            if hsh in seen:
                continue
            seen.add(hsh)
            idx += 1
            eid = f"town_{tag}_{idx:02d}"
            im, note_fit = fit_surface_note(comp, "Objet Réverie Town (Reverie)", eid)
            dalle_sol = False
            if im.size == (47, 33):
                _a = np.asarray(im).copy()
                _cols = {tuple(int(v) for v in c) for c in _a.reshape(-1, 4)[_a.reshape(-1, 4)[:, 3] > 0][:, :3]}
                if _cols == {(200, 168, 136), (192, 152, 96)}:
                    # Anneau de petites dalles de pierre (placé sous les
                    # braseros du Marché noir) : recoloré assorti au sol
                    # (même méthode que le socle des braseros complets,
                    # médiane du sable ×1,38 dessus / ×1,02 bord). Ids
                    # inchangés : les anneaux déjà placés dans l'éditeur
                    # se recolorent automatiquement au rechargement.
                    _sand = _sol_median()
                    _top = tuple(min(255, round(c * 1.38)) for c in _sand)
                    _edge = tuple(min(255, round(c * 1.02)) for c in _sand)
                    _m = _a[:, :, 3] > 0
                    _lum = _a[:, :, 0].astype(int) + _a[:, :, 1].astype(int)
                    _a[_m & (_lum >= 368)] = _top + (255,)
                    _a[_m & (_lum < 368)] = _edge + (255,)
                    im = Image.fromarray(_a, "RGBA")
                    dalle_sol = True
            im.save(dest_dir / f"{eid}.png", optimize=True)
            notes = [f"Extrait de la banque {path} (planche 1re frame, composante connexe dédupliquée ; assets Reverie Réverie Town convertis dans Destiny)."]
            if note_fit:
                notes.append(note_fit)
            if dalle_sol:
                notes.append(f"Anneau de petites dalles de pierre recoloré assorti au sol du Marché noir (dessus sable ×1,38, bord sable ×1,02 ; médiane du sable {_sand}) — pièce placée sous les braseros dans l'éditeur 8124 ; même pièce en jaune : dalle_pierre_jaune.")
            entries.append({
                "id": eid, "name": f"Réverie Town — {tag.replace('_', ' ')} {idx:02d}" + (" — dalles de pierre assorties au sol" if dalle_sol else ""),
                "section": "Reverie — Réverie Town (banques Destiny)",
                "src": f"assets/mobilier/reverie-town/{eid}.png",
                "w": im.width, "h": im.height, "type": "meuble",
                "col": None if mode in ("sol", "overlay") else collision_sol(im, mode),
                "mode": mode, "source_dir": path, "note": " ".join(notes),
            })
    return entries

def dalle_pierre_jaune_entry():
    """Même anneau de dalles de pierre (47×33, town_objects_under_25,
    déjà recoloré assorti au sol dans le catalogue) en jaune : dessus
    (238,204,92), bord (198,160,58), alpha et motif inchangés."""
    src = ASSETS / "mobilier" / "reverie-town" / "town_objects_under_25.png"
    im = Image.open(src).convert("RGBA")
    a = np.asarray(im).copy()
    from collections import Counter
    cols = Counter(map(tuple, a.reshape(-1, 4)[a.reshape(-1, 4)[:, 3] > 0][:, :3].tolist()))
    (topc, _), (edgec, _) = cols.most_common(2)
    a[(a[:, :, 0] == topc[0]) & (a[:, :, 1] == topc[1]) & (a[:, :, 2] == topc[2]) & (a[:, :, 3] > 0)] = (238, 204, 92, 255)
    a[(a[:, :, 0] == edgec[0]) & (a[:, :, 1] == edgec[1]) & (a[:, :, 2] == edgec[2]) & (a[:, :, 3] > 0)] = (198, 160, 58, 255)
    out = Image.fromarray(a, "RGBA")
    out.save(ASSETS / "mobilier" / "marche-noir" / "dalle_pierre_jaune.png", optimize=True)
    return {
        "id": "dalle_pierre_jaune", "name": "Dalles de pierre (anneau 47×33) — jaune",
        "section": "Marché noir — PMDO Destiny 0.9.9",
        "src": "assets/mobilier/marche-noir/dalle_pierre_jaune.png",
        "w": out.width, "h": out.height, "type": "meuble", "col": None, "mode": "sol",
        "source_dir": "game/Content/Tile/Reverie_Town_Objects_Under.tile (town_objects_under_25)",
        "note": ("Anneau de petites dalles de pierre (47×33) des banques Réverie Town, "
                 "recoloré en jaune (dessus (238,204,92), bord (198,160,58)) ; "
                 "la version assortie au sol est town_objects_under_25 (et son doublon town_objects_38). "
                 "Calque sol, sans collision, à placer sous les braseros."),
    }


# Centre X et pied central (mêmes coordonnées que
# tools/refine_marche_noir_braseros.py de la v0.9.8).
BRAZIERS_098 = {
    "haut_gauche": (260, 177),
    "haut_droit": (414, 177),
    "bas_gauche": (266, 342),
    "bas_droit": (412, 342),
}
BRASERO_PAD_X, BRASERO_PAD_B = 36, 18

def _sol_median():
    """Teinte médiane du sable de la map validée (jour), pour assortir le
    socle de pierre des braseros à la couleur du sol."""
    p = VALIDE_ED / "assets" / "maps" / "reverie_marche_noir_jour.png"
    if not p.is_file():
        return (176, 138, 88)
    a = np.asarray(Image.open(p).convert("RGBA"))[370:435, 280:400]
    m = a[:, :, 3] > 200
    if not m.any():
        return (176, 138, 88)
    med = np.median(a[m][:, :3], axis=0)
    return tuple(int(round(v)) for v in med)

def braseros_complets_entries():
    """Braseros du Marché noir complétés façon v0.9.8 + dojo de Ledian :
    lueur chaude pixelisée de refine_marche_noir_braseros.py (v0.9.8, aplats
    de 4 px, anneaux alpha 27/20/13/7, hors empreinte du sprite), socle de
    pierre recoloré assorti au sable de la map (les facettes v0.9.8 étaient
    gris foncé), ombres de contact courtes sous chaque pied (modèle Ledian :
    le trépied repose sur un support, pas une ombre isolée), hautes lumières
    de flamme adoucies comme en 0.9.8. Le tout est cuit dans une pièce
    unique (sprite par-dessus), livrée en plus des braseros nus du catalogue.
    Retourne (entrées, positions layout (id,x,y) aux places 0.9.8)."""
    from PIL import ImageDraw
    sand = _sol_median()
    def scaled(f):
        return tuple(min(255, max(0, round(c * f))) for c in sand) + (255,)
    slab_base, slab_low, slab_top = scaled(0.66), scaled(0.57), scaled(0.75)
    facet_l, facet_m = scaled(0.90), scaled(0.80)
    facet_d1, facet_d2 = scaled(0.60), scaled(0.64)
    shadow_c, contact_side, contact_ctr = (20, 14, 7, 82), (29, 19, 10, 100), (25, 16, 8, 118)
    noms = {"haut_gauche": "Brasero (haut, gauche)", "haut_droit": "Brasero (haut, droit)",
            "bas_gauche": "Brasero (bas, gauche)", "bas_droit": "Brasero (bas, droit)"}
    entries, positions = [], []
    for suffix, (cx_map, foot_map) in BRAZIERS_098.items():
        pid = f"brasero_{suffix}"
        sprite_path = ASSETS / "mobilier" / "marche-noir" / f"{pid}.png"
        sprite = Image.open(sprite_path).convert("RGBA")
        # Adoucissement des hautes lumières de flamme (comme v0.9.8).
        arr = np.asarray(sprite).astype(np.float32)
        r_, g_, b_ = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
        hot = (arr[:, :, 3] > 0) & (r_ > 150) & (g_ > 35) & (b_ < 100) & (r_ > g_ * 0.80)
        arr[hot, 0] *= 0.94
        arr[hot, 1] *= 0.94
        arr[hot, 2] *= 0.92
        sprite = Image.fromarray(arr.astype(np.uint8), "RGBA")
        w, h = sprite.size
        cx = (w - 1) // 2
        cy = h - 4
        side_y = h - 10
        left_x, right_x = cx - 9, cx + 9
        W2, H2 = w + 2 * BRASERO_PAD_X, h + BRASERO_PAD_B
        cx2, cy2 = cx + BRASERO_PAD_X, cy
        # 1) Lueur 0.9.8 (hors rectangle du sprite).
        halo = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
        hd = ImageDraw.Draw(halo)
        gx0 = ((cx2 - 36) // 4) * 4
        gy0 = ((cy2 - 16) // 4) * 4
        for yy in range(gy0, cy2 + 17, 4):
            for xx in range(gx0, cx2 + 36, 4):
                mx, my = xx + 2, yy + 2
                nx = abs(mx - cx2) / 36.0
                ny = abs(my - (cy2 - 1)) / 23.0
                rr = nx * nx + ny * ny
                if rr >= 1.0 or (BRASERO_PAD_X <= xx + 4 and xx < BRASERO_PAD_X + w and yy < h):
                    continue
                al = 27 if rr < 0.20 else 20 if rr < 0.48 else 13 if rr < 0.76 else 7
                hd.rectangle((xx, yy, xx + 3, yy + 3), fill=(226, 145, 61, al))
        out = halo
        # 2) Socle assorti au sol + ombre de pose.
        lay = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.polygon([(cx2 - 10, cy2 + 2), (cx2 - 7, cy2 + 1), (cx2 + 8, cy2 + 1), (cx2 + 11, cy2 + 3), (cx2 + 7, cy2 + 5), (cx2 - 8, cy2 + 5)], fill=shadow_c)
        d.polygon([(cx2 - 13, cy2 - 6), (cx2 - 10, cy2 - 8), (cx2 + 9, cy2 - 8), (cx2 + 13, cy2 - 5), (cx2 + 12, cy2 + 1), (cx2 + 8, cy2 + 3), (cx2 - 9, cy2 + 3), (cx2 - 13, cy2 + 1)], fill=slab_base)
        d.polygon([(cx2 - 12, cy2 - 2), (cx2 + 12, cy2 - 2), (cx2 + 12, cy2 + 1), (cx2 + 8, cy2 + 3), (cx2 - 9, cy2 + 3), (cx2 - 13, cy2 + 1)], fill=slab_low)
        d.polygon([(cx2 - 11, cy2 - 6), (cx2 - 9, cy2 - 7), (cx2 + 8, cy2 - 7), (cx2 + 11, cy2 - 5), (cx2 + 10, cy2 - 1), (cx2 + 7, cy2), (cx2 - 8, cy2), (cx2 - 11, cy2 - 2)], fill=slab_top)
        d.polygon([(cx2 - 8, cy2 - 6), (cx2 - 4, cy2 - 7), (cx2 - 2, cy2 - 5), (cx2 - 6, cy2 - 4)], fill=facet_l)
        d.rectangle((cx2 + 2, cy2 - 6, cx2 + 6, cy2 - 5), fill=facet_m)
        d.rectangle((cx2 - 5, cy2 - 2, cx2 - 2, cy2 - 1), fill=facet_d1)
        d.rectangle((cx2 + 5, cy2 - 2, cx2 + 8, cy2 - 1), fill=facet_d2)
        out = Image.alpha_composite(out, lay)
        # 3) Ombres de contact sous chaque pied (modèle dojo de Ledian).
        lay2 = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
        d2 = ImageDraw.Draw(lay2)
        d2.rectangle((left_x + BRASERO_PAD_X - 1, side_y + 1, left_x + BRASERO_PAD_X + 1, side_y + 1), fill=contact_side)
        d2.rectangle((cx2 - 1, cy2 + 1, cx2 + 1, cy2 + 2), fill=contact_ctr)
        d2.rectangle((right_x + BRASERO_PAD_X - 1, side_y + 1, right_x + BRASERO_PAD_X + 1, side_y + 1), fill=contact_side)
        out = Image.alpha_composite(out, lay2)
        # 4) Sprite (métal et flamme) par-dessus le socle.
        out.paste(sprite, (BRASERO_PAD_X, 0), sprite)
        eid = f"{pid}_complet"
        out.save(ASSETS / "mobilier" / "marche-noir" / f"{eid}.png", optimize=True)
        col0 = collision_sol(Image.open(sprite_path).convert("RGBA"), "bloc")
        col = {"x": col0["x"] + BRASERO_PAD_X, "y": col0["y"], "w": col0["w"], "h": col0["h"]} if col0 else None
        entries.append({
            "id": eid, "name": f"{noms[suffix]} — socle assorti, ombre et lumière",
            "section": "Marché noir — PMDO Destiny 0.9.9",
            "src": f"assets/mobilier/marche-noir/{eid}.png",
            "w": out.width, "h": out.height, "type": "meuble", "col": col, "mode": "bloc",
            "source_dir": "game/Content/Tile/Destiny_reverie_marche_noir.tile (brasero) + tools/refine_marche_noir_braseros.py (v0.9.8)",
            "note": (f"Lueur chaude, socle de pierre et ombres de contact cuits dans la pièce (méthode v0.9.8, modèle dojo de Ledian) ; "
                     f"socle recoloré assorti au sable de la map (médiane RVB {sand}), au lieu des facettes grises de la 0.9.8."),
        })
        positions.append([eid, int(cx_map - cx - BRASERO_PAD_X), int(foot_map - cy)])
    return entries, positions


SKYTEMPLE_FLAME_DIR = ASSETS / "sources-skytemple"
BRASERO_SKY_PAD_X, BRASERO_SKY_PAD_B = 64, 36
# Décalage de phase (en poses de la boucle aller-retour) propre à chaque
# brasero : les 4 flammes ne gonflent pas en parfaite synchro.
BRASERO_SKY_OFFSETS = {"haut_gauche": 0, "haut_droit": 2, "bas_gauche": 4, "bas_droit": 3}
BRASERO_SKY_DURATION_MS = 150  # rythme natif PMDO du projet (ex. eau : 5 poses × 150 ms)

def _gif_p_frames(frames_rgba):
    """Frames RGBA -> frames P (transparence réservée en index 255, palette
    attachée à chaque frame — les GIF animés s'affichent dans l'éditeur)."""
    out = []
    for fr in frames_rgba:
        fa = np.asarray(fr)
        pal = Image.fromarray(fa[:, :, :3].copy()).quantize(colors=255, method=Image.MEDIANCUT)
        pa = np.asarray(pal).copy()
        pa[fa[:, :, 3] <= 127] = 255
        gf = Image.fromarray(pa, mode="P")
        gf.putpalette(pal.getpalette())
        gf.info["transparency"] = 255
        out.append(gf)
    return out

def _keep_largest_component(im):
    """Ne garde que la plus grande composante connexe (alpha > 0, 8-voisins)
    d'un calque de flamme. Les poses échantillonnées dans l'APNG 0.9.8
    contiennent de petites étincelles DÉTACHÉES (4 à 24 px, loin du corps de
    flamme de 540 à 673 px) qui sautent de position d'une pose à l'autre :
    collées telles quelles sur le bol statique, elles donnent l'impression
    d'une animation plaquée, illogique. Retourne (image nettoyée, aire)."""
    arr = np.asarray(im).copy()
    mask = arr[:, :, 3] > 0
    h, w = mask.shape
    seen = np.zeros_like(mask)
    best = []
    for y0 in range(h):
        for x0 in range(w):
            if not mask[y0, x0] or seen[y0, x0]:
                continue
            comp = []
            q = deque([(y0, x0)])
            seen[y0, x0] = True
            while q:
                y, x = q.popleft()
                comp.append((y, x))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not seen[yy, xx]:
                            seen[yy, xx] = True
                            q.append((yy, xx))
            if len(comp) > len(best):
                best = comp
    keep = np.zeros_like(mask)
    for y, x in best:
        keep[y, x] = True
    arr[~keep] = (0, 0, 0, 0)
    return Image.fromarray(arr, "RGBA"), len(best)

def _looped_flame_frames(base_rgba, flame_layers_rgba, offset=0):
    """Frames complètes (bol statique + flamme nettoyée) en boucle SANS
    rupture : les 4 poses sont triées par aire de flamme croissante
    (petite -> grande) puis jouées en aller-retour [0,1,2,3,2,1], décalé de
    `offset` poses. L'ancien ordre échantillonné gonflait en continu
    (540->620->676->685 px) puis repartait brutalement à la plus petite
    pose à chaque boucle de 200 ms. Retourne 6 frames RGBA."""
    cleaned = []
    for lay in flame_layers_rgba:
        lay_c, area = _keep_largest_component(lay)
        cleaned.append((area, Image.alpha_composite(base_rgba, lay_c)))
    cleaned.sort(key=lambda t: t[0])
    frames = [f for _, f in cleaned]
    seq = [frames[i] for i in (0, 1, 2, 3, 2, 1)]
    off = offset % len(seq)
    return seq[off:] + seq[:off]

def braseros_skytemple_entries():
    """Braseros du Marché noir à la lumière des torches EoS (référence :
    les deux braseros de la guilde Wigglytuff la nuit — flamme vive orange/
    jaune, bassin de lumière chaude et stable au sol qui éclaire aussi les
    rochers et objets proches, tripode sombre posé à même le sol éclairé).

    - flamme animée **des braseros de base** (celle des versions précédentes :
      poses échantillonnées dans les APNG runtime de la v0.9.8, cache
      `assets/sources-098/`, nettoyées de leurs étincelles détachées puis
      jouées en boucle aller-retour 6 poses × 150 ms — l'ancien ordre
      4 × 50 ms gonflait en continu puis repartait brutalement à chaque
      boucle, d'où l'impression d'animation collée sur du statique) ;
    - **aucun socle** sous le tripode (le « rocher noir » des versions
      précédentes est retiré) : seules les dalles (pièce séparée) restent
      dessous, avec de minuscules ombres sous les pointes des pieds ;
    - la lumière est une **pièce séparée** `lumiere_brasero_skytemple`
      (fondu continu, bord irrégulier façon EoS, intensité par ambiance),
      affichée en fondu écran (`blend: screen`) dans l'éditeur pour qu'elle
      éclaire le sol, les dalles et les objets proches, comme la référence —
      avec un **masque de la silhouette du brasero et de la flamme** retiré
      du bassin, pour que le tripode et la flamme restent sombres/vifs au
      lieu d'être lavés par le fondu. Le GIF du brasero ne contient plus de
      trame ordonnée.
    Retourne (entrées, positions, entrée lumière, positions lumière)."""
    from PIL import ImageDraw
    # Flammes de base 0.9.8 : calques par ambiance déjà en coordonnées pièce
    # (160×110, marge haute 16 px pour les étincelles), chargés dans la boucle.
    noms = {"haut_gauche": "Brasero (haut, gauche)", "haut_droit": "Brasero (haut, droit)",
            "bas_gauche": "Brasero (bas, gauche)", "bas_droit": "Brasero (bas, droit)"}
    entries, positions, light_positions = [], [], []

    # --- Pièce lumière : bassin chaud continu (bords irréguliers), centre
    # local (LCX, LCY) = centre du bassin. Renforcée la nuit (référence). ---
    LW, LH, LCX, LCY = 150, 84, 75, 42
    yy_l, xx_l = np.mgrid[0:LH, 0:LW]
    # Profil du bassin MESURÉ sur la map de référence (image-5, même rendu
    # autour des braseros) : en fondu écran (couleur ~(255,185,105)), alpha
    # pic ~0,27 au centre (masqué par le brasero), ~0,25 à r=0,5, ~0,17 à
    # r=0,7, ~0,085 à r=0,9, extinction vers r=1,4 (ellipse 54×30) — bien
    # plus doux que l'ancien bassin EoS (pic 125) rejeté par l'utilisateur.
    r_l = np.sqrt(((xx_l - LCX) / 54.0) ** 2 + ((yy_l - LCY) / 30.0) ** 2)
    al_l = 69.0 / (1.0 + (r_l / 0.785) ** 5.6)
    light_mask = np.zeros((LH, LW), bool)  # silhouette brasero+flamme (remplie dans la boucle)
    light_strengths = {"jour": 0.38, "aube": 0.58, "crepuscule": 0.82, "nuit": 1.0}

    def write_light():
        al = al_l.copy()
        al[light_mask] = 0
        core = np.clip(al / 69.0, 0, 1)
        warm = np.zeros((LH, LW, 3), float)
        warm[:, :, 0] = 255
        warm[:, :, 1] = 182 + 8 * core
        warm[:, :, 2] = 100 + 10 * core
        def light_image(strength):
            a = np.zeros((LH, LW, 4), np.uint8)
            a[:, :, :3] = warm.astype(np.uint8)
            a[:, :, 3] = np.clip(al * strength, 0, 255).astype(np.uint8)
            return Image.fromarray(a, "RGBA")
        light_image(light_strengths["jour"]).save(
            ASSETS / "mobilier" / "marche-noir" / "lumiere_brasero_skytemple.png", optimize=True)
        for amb, st in light_strengths.items():
            dest = ASSETS / "amb" / amb / "mobilier" / "marche-noir" / "lumiere_brasero_skytemple.png"
            dest.parent.mkdir(parents=True, exist_ok=True)
            light_image(st).save(dest, optimize=True)
        return light_image(light_strengths["nuit"])

    for suffix, (cx_map, foot_map) in BRAZIERS_098.items():
        pid = f"brasero_{suffix}"
        sprite_path = ASSETS / "mobilier" / "marche-noir" / f"{pid}.png"
        sprite0 = Image.open(sprite_path).convert("RGBA")
        w, h = sprite0.size
        cx = (w - 1) // 2
        cy = h - 4
        side_y = h - 10
        left_x, right_x = cx - 9, cx + 9
        arr = np.asarray(sprite0).astype(int)
        # Tous les pixels de flamme du sprite ont R>=231 (coeur blanc-jaune
        # inclus) ; le métal du bol/tripode reste <=151 : seuil R>180.
        flame_mask = (arr[:, :, 3] > 0) & (arr[:, :, 0] > 180) & (arr[:, :, 0] > arr[:, :, 2] + 20)
        flame_mask[cy - 8:, :] = False
        arr2 = np.asarray(sprite0).copy()
        arr2[flame_mask] = (0, 0, 0, 0)
        sprite = Image.fromarray(arr2, "RGBA")
        TOP = 16  # marge haute de la pièce (étincelles de la flamme de base)
        W2, H2 = w + 2 * BRASERO_SKY_PAD_X, h + BRASERO_SKY_PAD_B + TOP
        cx2, cy2 = cx + BRASERO_SKY_PAD_X, TOP + cy
        flame_layers = {amb: [Image.open(ASSETS / "sources-098" / f"flame_{amb}_{suffix}_{k}.png").convert("RGBA")
                               for k in range(4)] for amb in AMBIANCE_GAINS}
        for amb in AMBIANCE_GAINS:
            for lay in flame_layers[amb]:
                assert lay.size == (W2, H2), f"{amb}/{suffix} calque {lay.size} != pièce {(W2, H2)}" 
        def make_base(sprite_rgba, W2=W2, H2=H2, cx2=cx2, cy2=cy2, side_y=side_y, left_x=left_x, right_x=right_x, TOP=TOP):
            out = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
            d = ImageDraw.Draw(out)
            fc = (26, 18, 10, 84)
            d.rectangle((left_x + BRASERO_SKY_PAD_X - 1, TOP + side_y + 1, left_x + BRASERO_SKY_PAD_X + 1, TOP + side_y + 1), fill=fc)
            d.rectangle((cx2 - 1, cy2 + 1, cx2 + 1, cy2 + 1), fill=fc)
            d.rectangle((right_x + BRASERO_SKY_PAD_X - 1, TOP + side_y + 1, right_x + BRASERO_SKY_PAD_X + 1, TOP + side_y + 1), fill=fc)
            out.paste(sprite_rgba, (BRASERO_SKY_PAD_X, TOP), sprite_rgba)
            return out
        base_day = make_base(sprite)
        _sky_off = BRASERO_SKY_OFFSETS.get(suffix, 0)
        frames_day = _looped_flame_frames(base_day, flame_layers["jour"], _sky_off)
        # Masque de silhouette (sprite + union des 4 poses de la flamme de
        # base, dilatée 1 px) reporté dans les coordonnées de la pièce
        # lumière : le bassin (design inchangé) ne lave pas la grande flamme.
        _m = np.asarray(base_day)[:, :, 3] > 0
        for lay in flame_layers["jour"]:
            _lay_c, _ = _keep_largest_component(lay)
            _m |= np.asarray(_lay_c)[:, :, 3] > 0
        _md = _m.copy()
        _md[1:, :] |= _m[:-1, :]; _md[:-1, :] |= _m[1:, :]; _md[:, 1:] |= _m[:, :-1]; _md[:, :-1] |= _m[:, 1:]
        # Coordonnées lumière = coordonnées pièce du brasero + décalage
        # (centre du bassin : pièce (cx2, cy2-6) -> lumière (LCX, LCY)).
        _sx, _sy = LCX - cx2, LCY - (cy2 - 6)
        _x0, _y0 = max(0, _sx), max(0, _sy)
        _x1, _y1 = min(LW, _sx + W2), min(LH, _sy + H2)
        if _x1 > _x0 and _y1 > _y0:
            light_mask[_y0:_y1, _x0:_x1] |= _md[_y0 - _sy:_y1 - _sy, _x0 - _sx:_x1 - _sx]
        eid = f"{pid}_skytemple"
        dest = ASSETS / "mobilier" / "marche-noir" / f"{eid}.gif"
        # disposal=2 + frames pleines : chaque pose repart d'un fond
        # transparent, aucun reste de la pose précédente ne peut se coller
        # par-dessus la suivante dans le navigateur (fantômes de flamme).
        gifs = _gif_p_frames(frames_day)
        gifs[0].save(dest, format="GIF", save_all=True, append_images=gifs[1:], duration=BRASERO_SKY_DURATION_MS, loop=0, transparency=255, optimize=False, disposal=2)
        for amb, g in AMBIANCE_GAINS.items():
            base_t = Image.fromarray(_teinte_array(np.asarray(base_day).astype(np.float32), g).astype(np.uint8), "RGBA")
            frames_t = _looped_flame_frames(base_t, flame_layers[amb], _sky_off)
            dest_t = ASSETS / "amb" / amb / "mobilier" / "marche-noir" / f"{eid}.gif"
            dest_t.parent.mkdir(parents=True, exist_ok=True)
            gt = _gif_p_frames(frames_t)
            gt[0].save(dest_t, format="GIF", save_all=True, append_images=gt[1:], duration=BRASERO_SKY_DURATION_MS, loop=0, transparency=255, optimize=False, disposal=2)
        col0 = collision_sol(sprite0, "bloc")
        col = {"x": col0["x"] + BRASERO_SKY_PAD_X, "y": col0["y"] + TOP, "w": col0["w"], "h": col0["h"]} if col0 else None
        entries.append({
            "id": eid, "name": f"{noms[suffix]} — flamme de base animée (sans socle)",
            "section": "Marché noir — PMDO Destiny 0.9.9",
            "src": f"assets/mobilier/marche-noir/{eid}.gif",
            "w": W2, "h": H2, "type": "meuble", "col": col, "mode": "bloc",
            "source_dir": "Brasero Destiny de l'éditeur + poses de flamme des braseros de base échantillonnées dans les APNG runtime v0.9.8 (assets/sources-098/) ; lumière : bassin des versions précédentes (référence guilde EoS nuit / map)",
            "note": ("Flamme animée des braseros de base (poses échantillonnées dans les APNG runtime v0.9.8, nettoyées de leurs étincelles détachées, GIF en boucle aller-retour 6 poses × 150 ms désynchronisée par brasero, disposal par pose) sur le bol débarrassé de sa flamme d'origine. "
                     "AUCUN socle : le tripode pose à même le sol (seules les dalles, pièce séparée, dessous), "
                     "minuscules ombres sous les pointes des pieds. La lumière du sol est la pièce séparée "
                     "lumiere_brasero_skytemple (fondu écran, silhouette du brasero masquée), pré-placée avec ce brasero."),
        })
        positions.append([eid, int(cx_map - cx - BRASERO_SKY_PAD_X), int(foot_map - TOP - cy)])
        light_positions.append(["lumiere_brasero_skytemple", int(cx_map - LCX), int(foot_map - 6 - LCY)])

    write_light()
    light_entry = {
        "id": "lumiere_brasero_skytemple",
        "name": "Lumière de brasero — bassin chaud de la map de référence (fondu écran, à poser sur le brasero)",
        "section": "Marché noir — PMDO Destiny 0.9.9",
        "src": "assets/mobilier/marche-noir/lumiere_brasero_skytemple.png",
        "w": LW, "h": LH, "type": "meuble", "col": None, "mode": "overlay", "blend": "screen",
        "source_dir": "Profil mesuré sur la map de référence du Marché noir (image-5 : même rendu de la lumière autour des braseros — bassin doux, pic alpha écran ~0,27, ellipse 54×30 étendue à r≈1,4) ; silhouette du brasero et de la grande flamme masquée",
        "note": ("Bassin de lumière chaude (150×84, profil doux mesuré sur la map de référence — même rendu qu'autour des braseros de la map, silhouette du brasero et de la flamme "
                 "masquée pour ne pas les laver) à placer CENTRÉ sur un brasero (centre du bassin = centre du "
                 "brasero, 6 px au-dessus du pied central). Affichée en fondu écran STABLE dans l'éditeur "
                 "(aucune pulsation CSS : l'ancien frémissement .6s désynchronisé de la flamme rendait la lumière « collée ») : elle éclaire le sol, "
                 "les dalles et les objets proches sans toucher au tripode sombre ni à la flamme. "
                 "Intensité par ambiance (jour 0,38 → nuit 1,0, écrite dans assets/amb/). Pré-placée avec chaque brasero "
                 "Sky Temple du layout ; à déplacer avec lui. Dans l'export PNG elle est dessinée en transparence normale."),
    }
    return entries, positions, light_entry, light_positions

# ---------------------------------------------------------- Reverie Town + autres
def _animindex_names(raw: bytes) -> list[str]:
    return sorted({m.decode("utf-8", "replace") for m in re.findall(rb'"AnimIndex":"([^"]+)"', raw)})


def reverie_town_entries(batch):
    """Objets .dir réellement référencés (Decorations/AnimIndex) par les
    grounds de Réverie Town : la capitale (payload WaterfallVillageCapital :
    fleurs Tropical/Town, sac Grassy_Bag) et la route des falaises
    (cliffdaytest* : ciels/nuages CLIFF_* de game/Content/BG). Les autres
    grounds reverie_* n'ont aucune décoration .dir (tout est en tuiles).
    Décorations sans collision ; planches animées -> 1re frame."""
    stem_path = {}
    for d in ("game/Content/Object/", "game/Content/BG/", "base/Content/Object/"):
        for pth in git_tree_paths(d):
            if pth.endswith(".dir") and "~" not in pth:
                stem_path.setdefault(Path(pth).stem, pth)
    provenance = {}
    payload = gzip.decompress(read_repo(batch, "payload/WaterfallVillageCapital.rsground.gz"))
    for nm in _animindex_names(payload):
        provenance[nm] = "référencé par les Decorations de WaterfallVillageCapital (capitale de Réverie Town)"
    del payload
    keys = ("reverie", "cliffdaytest", "crossroadreverie", "carrefour_falaises",
            "pont_reverie", "rive_est", "sentier_boise")
    for gp in git_tree_paths("game/Data/Ground/"):
        if not gp.endswith(".rsground"):
            continue
        low = Path(gp).name.lower()
        if not any(k in low for k in keys):
            continue
        for nm in _animindex_names(read_repo(batch, gp)):
            provenance.setdefault(nm, f"référencé par les Decorations de {Path(gp).stem} (falaises de Réverie)")
    entries, missing = [], []
    for stem in sorted(provenance):
        path = stem_path.get(stem)
        if path is None:
            missing.append(stem)
            continue
        try:
            im = trim_alpha(decode_dir_first_visible(read_repo(batch, path)))
        except Exception:
            missing.append(stem)
            continue
        if im is None:
            missing.append(stem)
            continue
        im, note_fit = fit_surface_note(im, "Décoration de Réverie Town", stem)
        notes = [provenance[stem]]
        if note_fit:
            notes.append(note_fit)
        im.save(REVERIE_DIR / f"{stem}.png", optimize=True)
        entries.append({
            "id": stem, "name": beautify(stem),
            "section": "Reverie Town — décorations des grounds",
            "src": f"assets/mobilier/reverie-town/{stem}.png", "w": im.width, "h": im.height,
            "type": "meuble", "col": None, "mode": "decoration",
            "source_dir": path, "note": " ".join(notes),
        })
    return entries, {e["id"] for e in entries}, missing


OVERLAY_KW = ["lumiere", "glow", "rayon", "ondes", "ombre", "aura", "fond", "ciel",
              "nuage", "sparkle", "reflet", "activation", "anima", "halo", "voile",
              "pulsation", "lune", "etoile"]
WALL_KW = ["fenetre", "tenture", "tableau", "panneau", "banniere", "tablette",
           "miroir", "paroi", "arche", "echelle"]


def destiny_autres_entries(batch, exclude_stems):
    """Tous les .dir de game/Content/Object hors banques PMU et hors
    décorations Reverie Town (Guilde hors PMU, Quiz, effets DN1/Etang/...).
    Planches animées : 1re frame. Overlays (lumières, ondes, auras, ciels…)
    et décors muraux : pas de collision ; reste : bande basse proposée."""
    paths = [p for p in git_tree_paths("game/Content/Object/")
             if p.endswith(".dir") and "~" not in p and "PMU" not in Path(p).name.upper()]
    entries, skipped = [], []
    for path in sorted(set(paths)):
        stem = Path(path).stem
        if stem in exclude_stems:
            continue
        try:
            im = trim_alpha(decode_dir_first_visible(read_repo(batch, path)))
        except Exception as e:
            skipped.append((stem, str(e)[:100]))
            continue
        if im is None:
            skipped.append((stem, "sprite vide"))
            continue
        low = stem.lower()
        if stem.startswith("Guilde_"):
            section = "Destiny — mobilier Guilde (hors PMU)"
        elif stem.startswith("Quiz_"):
            section = "Destiny — objets Quiz"
        else:
            section = "Destiny — effets et décors animés (.dir)"
        if any(k in low for k in OVERLAY_KW):
            mode = "overlay"
        elif any(k in low for k in WALL_KW):
            mode = "panneau"
        elif "tapis" in low or "paillasson" in low:
            mode = "sol"
        else:
            mode = "bloc"
        im, note = fit_surface_note(im, "Objet Destiny", stem)
        im.save(AUTRES_DIR / f"{stem}.png", optimize=True)
        entry = {
            "id": stem, "name": beautify(stem), "section": section,
            "src": f"assets/mobilier/destiny-autres/{stem}.png", "w": im.width, "h": im.height,
            "type": "meuble", "col": None if mode == "overlay" else collision_sol(im, mode),
            "mode": mode, "source_dir": path,
        }
        if note:
            entry["note"] = note
        entries.append(entry)
    order = ["Destiny — mobilier Guilde (hors PMU)", "Destiny — objets Quiz",
             "Destiny — effets et décors animés (.dir)"]
    entries.sort(key=lambda e: (order.index(e["section"]), e["id"]))
    return entries, skipped


# ------------------------------------------------------------------ ancien tapis
def ancien_tapis() -> dict | None:
    try:
        sys.path.insert(0, str(ROOT / "tools"))
        import render_ground_moteur as moteur
        obj = moteur.charge("reverie_marche_noir")
        sol = moteur._calque(obj, obj["Layers"][0], 8, 672, 448, 0)
    except Exception as e:
        print("ancien tapis ignoré (rendu ancien ground impossible):", e)
        return None
    crop_box = (188, 180, 478, 312)
    crop = sol.crop(crop_box)
    a = np.asarray(crop).astype(int)
    red = (a[:, :, 0] > 90) & (a[:, :, 0] - a[:, :, 1] > 35) & (a[:, :, 0] - a[:, :, 2] > 25) & (a[:, :, 3] > 150)
    h, w = red.shape
    # plus grande composante connexe du rouge du tapis
    seen = np.zeros_like(red)
    best = []
    for y in range(h):
        for x in range(w):
            if red[y, x] and not seen[y, x]:
                comp = []
                q = deque([(y, x)])
                seen[y, x] = True
                while q:
                    cy, cx = q.pop()
                    comp.append((cy, cx))
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= nx < w and 0 <= ny < h and red[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            q.append((ny, nx))
                if len(comp) > len(best):
                    best = comp
    main = np.zeros_like(red)
    for cy, cx in best:
        main[cy, cx] = True
    # trous = intérieur de l'ovale non atteint depuis la bordure
    reach = np.zeros_like(red)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if not main[y, x] and not reach[y, x]:
                reach[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if not main[y, x] and not reach[y, x]:
                reach[y, x] = True
                q.append((y, x))
    while q:
        cy, cx = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= nx < w and 0 <= ny < h and not main[ny, nx] and not reach[ny, nx]:
                reach[ny, nx] = True
                q.append((ny, nx))
    filled = ~reach

    def dilate(m, iters=2):
        for _ in range(iters):
            d = m.copy()
            d[1:, :] |= m[:-1, :]
            d[:-1, :] |= m[1:, :]
            d[:, 1:] |= m[:, :-1]
            d[:, :-1] |= m[:, 1:]
            m = d
        return m

    mask = filled | (red & dilate(filled, 3))
    out = np.asarray(crop).copy()
    out[~mask] = 0
    im = trim_alpha(Image.fromarray(out, "RGBA"))
    if im is None:
        return None
    im.save(ANCIEN_DIR / "ancien_tapis_central.png", optimize=True)
    return {
        "id": "ancien_tapis_central", "name": "Ancien tapis central + tables et tabourets (ensemble)",
        "section": "Marché noir — ancien sol (extrait)", "src": "assets/mobilier/ancien/ancien_tapis_central.png",
        "w": im.width, "h": im.height, "type": "meuble", "col": None, "mode": "sol",
        "source_dir": "game/Data/Ground/reverie_marche_noir.rsground (calque Sol, extrait)",
        "note": "Tapis ovale à tête de mort avec ses deux tables et ses tabourets, une seule pièce ; collision non définie (tapis).",
    }


# ---------------------------------------------------------------------- Pokémon
def pokemon_entries(batch, tree_set):
    ground = json.loads(read_repo(batch, "game/Data/Ground/reverie_marche_noir.rsground").decode("utf-8-sig"))
    chars = ground["Object"]["Entities"][0]["MapChars"]
    v1 = json.loads((HERE.parent / "collisions_marche_noir.json").read_text(encoding="utf-8"))
    npc_pos = v1["pnj"]
    by_slug: dict[str, dict] = {}
    layout_pokemon = []  # (npc, slug, entry_id, img_x, img_y, dir, is_merchant)
    for c in chars:
        slug = c["Data"]["BaseForm"]["Species"]
        npc = c["EntName"]
        loc = npc_pos[npc]
        coll_h = loc["boite_h"]
        if slug not in by_slug:
            mon = json.loads(read_repo(batch, f"base/Data/Monster/{slug}.json").decode("utf-8-sig"))["Object"]
            dex = mon["IndexNum"]
            fr = mon["Name"]["LocalTexts"].get("fr", mon["Name"]["DefaultText"])
            game_path = f"game/Content/Chara/{dex}.chara"
            base_path = f"base/Content/Chara/{dex}.chara"
            path = game_path if game_path in tree_set else base_path
            sprite = pokemon_sprite(read_repo(batch, path))
            if sprite is None:
                raise RuntimeError(f"sprite introuvable pour {slug} ({dex}, {path})")
            dest = POKE_DIR / f"{slug}.png"
            sprite.save(dest, optimize=True)
            entry = {
                "id": f"pokemon_{slug}", "name": f"{fr} ({slug})",
                "section": "Pokémon — PNJ du Marché noir (sprites + collision)",
                "src": f"assets/pokemon/{slug}.png", "w": sprite.width, "h": sprite.height,
                "type": "pokemon", "espece": slug, "dex": dex,
                "poke": {"w": 16, "h": 48 if slug in MARCHANDS_ESPECES else 16},
                "source_dir": path,
            }
            by_slug[slug] = entry
        e = by_slug[slug]
        img_x = int(round(loc["x"] + 8 - e["w"] / 2))
        img_y = int(loc["y"] + coll_h - e["h"])
        layout_pokemon.append((npc, slug, e["id"], img_x, img_y, int(c.get("serializationDir", 0)), slug in MARCHANDS_ESPECES))
    return list(by_slug.values()), layout_pokemon


# ------------------------------------------------------------------ existant 36
def existing_entries() -> list[dict]:
    cat = json.loads((VALIDE_ED / "catalogue.json").read_text(encoding="utf-8"))
    out = []
    for d in cat:
        im = Image.open(VALIDE_ED / d["src"]).convert("RGBA")
        pid = d["id"]
        if pid.endswith("_stand"):
            col = {"x": 0, "y": d["h"] - 16, "w": d["w"], "h": 16}
        elif pid.endswith("_comptoir") or "_caisse_" in pid:
            col = {"x": 0, "y": 0, "w": d["w"], "h": d["h"]}
        elif "tapis" in pid or "-over_" in pid:
            col = None
        else:
            col = collision_sol(im, "bloc")
        e = dict(d)
        e["type"] = "meuble"
        e["col"] = col
        out.append(e)
    return out


# ------------------------------------------------------------------------ HTML
TRACE_JS = 'function setCollMode(m){ collMode=m; const bf=$("btnCollFree"),bt=$("btnCollTrace"); if(bf)bf.classList.toggle("on",m==="libre"); if(bt)bt.classList.toggle("on",m==="objet"); if(m){ const c=$("collChk"); if(c)c.checked=true; renderItems(); } }\nfunction startCollTrace(ev){\n  const p0=nativePos(ev); const a={x:snapV(p0.x),y:snapV(p0.y)};\n  const pv=document.createElement("div"); pv.id="collPreview"; stage.appendChild(pv);\n  let r=null;\n  function move(e){ const p=nativePos(e); const b={x:snapV(p.x),y:snapV(p.y)};\n    r={x:Math.min(a.x,b.x),y:Math.min(a.y,b.y),w:Math.abs(b.x-a.x),h:Math.abs(b.y-a.y)};\n    pv.style.left=(r.x*scale)+"px"; pv.style.top=(r.y*scale)+"px"; pv.style.width=Math.max(1,r.w*scale)+"px"; pv.style.height=Math.max(1,r.h*scale)+"px"; }\n  function up(){ window.removeEventListener("pointermove",move); window.removeEventListener("pointerup",up); pv.remove();\n    const mode=collMode, uid=collTraceUid; setCollMode(null); collTraceUid=null;\n    if(!r||r.w<8||r.h<8){ setMsg("Collision trop petite (8 px min) — tracé annulé."); return; }\n    if(mode==="objet"){ const it=items.find(i=>i.uid===uid); if(!it){ setMsg("Objet introuvable — tracé annulé."); return; }\n      let lx=r.x-it.x, ly=r.y-it.y; if(it.flip) lx=it.w-(lx+r.w);\n      it.extra=it.extra||{}; it.extra.col={x:lx,y:ly,w:r.w,h:r.h}; selectedUid=it.uid; selectedFree=null;\n      renderItems(); saveLS(); setMsg(`Collision de « ${DEFS[it.id].name} » tracée : x${r.x}, y${r.y} (${r.w}×${r.h} px monde), exportée dans le JSON.`); return; }\n    const fc={uid:freeSeq++,x:r.x,y:r.y,w:r.w,h:r.h}; freeColls.push(fc); selectedFree=fc.uid; selectedUid=null;\n    renderItems(); saveLS(); setMsg(`Collision libre posée : x${r.x}, y${r.y} (${r.w}×${r.h} px). Glissez-la pour déplacer, Suppr pour la retirer.`); }\n  window.addEventListener("pointermove",move); window.addEventListener("pointerup",up);\n}\nstage.addEventListener("pointerdown",ev=>{ if(collMode){ ev.preventDefault(); startCollTrace(ev); } });\nfunction startDragFree(ev,fc){\n  if(collMode||armedDef) return;\n  ev.preventDefault(); ev.stopPropagation(); selectedFree=fc.uid; selectedUid=null; renderItems();\n  const start=nativePos(ev), ox=fc.x, oy=fc.y;\n  function move(e){ const p=nativePos(e); fc.x=Math.max(-fc.w+8,Math.min(W-8,snapV(ox+(p.x-start.x)))); fc.y=Math.max(-fc.h+8,Math.min(H-8,snapV(oy+(p.y-start.y)))); renderItems(); }\n  function up(){ window.removeEventListener("pointermove",move); window.removeEventListener("pointerup",up); saveLS(); }\n  window.addEventListener("pointermove",move); window.addEventListener("pointerup",up);\n}\n$("btnDel").onclick=()=>{ const s=selected(); if(s){ items=items.filter(i=>i.uid!==s.uid); selectedUid=null; renderItems(); saveLS(); } else if(selectedFree!=null){ freeColls=freeColls.filter(f=>f.uid!==selectedFree); selectedFree=null; renderItems(); saveLS(); setMsg("Collision libre retirée."); } else setMsg("Sélectionnez d’abord un meuble posé ou une collision libre."); };\n$("btnCollFree").onclick=()=>{ if(collMode==="libre"){ setCollMode(null); setMsg(""); return; } arm(null); collTraceUid=null; setCollMode("libre"); setMsg("Collision libre : glissez un rectangle sur la map (Échap pour annuler)."); };\n$("btnCollTrace").onclick=()=>{ if(collMode==="objet"){ setCollMode(null); collTraceUid=null; setMsg(""); return; } const s=selected(); if(!s){ setMsg("Sélectionnez d’abord un objet posé, puis lancez « Tracer la collision de l’objet »."); return; } arm(null); collTraceUid=s.uid; setCollMode("objet"); setMsg(`Tracez la collision de « ${DEFS[s.id].name} » : glissez un rectangle sur la map (Échap pour annuler).`); };\n$("btnCollAuto").onclick=()=>act(s=>{ if(s.extra&&s.extra.col) delete s.extra.col; setMsg(`Collision automatique restaurée pour « ${DEFS[s.id].name} ».`); });'


def build_html(catalogue, layout, eau_bassins=None):
    html = (VALIDE_ED / "index.html").read_text(encoding="utf-8")
    orig = html

    def rep(old, new, count=1, label=""):
        nonlocal html
        n = html.count(old)
        assert n == count, f"patch {label or old[:60]!r}: trouvé {n}, attendu {count}"
        html = html.replace(old, new)

    rep("<title>Éditeur — Marché noir : placer le mobilier</title>",
        "<title>Éditeur complet — Marché noir : mobilier PMU + Marché noir + Pokémon</title>", label="title")
    rep("<h1>Éditeur — Marché noir : placer l’immobilier</h1>",
        "<h1>Éditeur complet — Marché noir : placer mobilier et Pokémon</h1>", label="h1")
    rep("Nouvelle map isolée 672 × 448 (grille 8 px) · mobilier récupéré de la dernière version PMDO Destiny 0.9.9 (Marché noir) et d’Reverie (Café Métano). Cliquez un meuble dans la palette, puis cliquez la map pour le poser. Glissez les meubles pour les déplacer.",
        "Map validée 672 × 448 (grille 8 px) · <b>400+ pièces plaçables</b> : Marché noir Destiny 0.9.9, Reverie Café Métano, banques PMU Destiny (objets .dir) et sprites Pokémon des PNJ avec leur collision. Cliquez une pièce dans la palette (recherche disponible), puis cliquez la map pour la poser.", label="header p")
    rep("  footer{padding:8px 16px;",
        "  #paletteSearch{width:100%;padding:8px 10px;margin:2px 0 10px;background:#171310;color:var(--txt);border:1px solid var(--line);border-radius:8px;font-size:13px}\n"
        "  .coll{position:absolute;border:2px solid rgba(255,59,48,.95);background:rgba(255,59,48,.18);pointer-events:none;z-index:5000}\n"
        "  .coll.poke{border-color:#00e5ff;background:rgba(0,229,255,.15)}\n  .coll.free{border-style:dashed;cursor:move;pointer-events:auto}\n  .coll.free.sel{outline:2px solid #fff}\n  #collPreview{position:absolute;border:2px dashed #ffd60a;background:rgba(255,214,10,.15);pointer-events:none;z-index:6000;display:none}\n  @keyframes lumiereSync{0%{transform:scale(1);opacity:.92}16.667%{transform:scale(1.02);opacity:.95}33.333%{transform:scale(1.05);opacity:.99}50%{transform:scale(1.07);opacity:1}66.667%{transform:scale(1.05);opacity:.99}83.333%{transform:scale(1.02);opacity:.95}100%{transform:scale(1);opacity:.92}}\n"
        "  footer{padding:8px 16px;", label="css")
    rep('<p class="hint">Le layout d’origine du Marché noir est pré-chargé : déplacez ou supprimez librement, puis ajoutez les pièces Reverie. <b>Échap</b> annule la pose en cours.</p>',
        '<p class="hint">Layout d’origine + Pokémon PNJ pré-chargés : déplacez-les librement. Cherchez dans la palette (« tapis », « comptoir », « mob 012 », un nom Pokémon…). Rectangle <b>rouge</b> = collision du meuble, <b>cyan</b> = collision du Pokémon. Les objets suivent des <b>calques logiques</b> (tapis sous les meubles, lumières au-dessus ; tri par profondeur) — boutons <b>Calque ↑/↓</b> pour forcer. Boutons <b>Placer une collision libre</b> / <b>Tracer la collision de l’objet</b> : glissez un rectangle sur la map (8 px si magnétisme actif) ; la libre se déplace au glisser, <b>Suppr</b> la retire. <b>Échap</b> annule la pose en cours. <b>Peinture de murs (mode dev)</b> : boutons « Peindre les murs » / « Effacer les murs » / « Rectangle de murs » / « Effacer un rectangle » — glissez sur la map pour peindre/effacer des cellules de 8 px, ou tracez un rectangle entier au glisser (clic droit ou Maj pour effacer) ; exportées en <code>murs_peints</code> (+ rectangles fusionnés dans <code>collisions_libres</code>).</p>', label="hint")
    rep('<div id="paletteBody"></div>',
        '<input id="paletteSearch" type="search" placeholder="Rechercher : tapis, comptoir, caisse, table, mob 012, gengar…"><div id="paletteBody"></div>', label="search input")
    rep('<label class="chk"><input type="checkbox" id="gridChk" checked> Grille</label>',
        '<label class="chk"><input type="checkbox" id="gridChk" checked> Grille</label>\n      <label class="chk"><input type="checkbox" id="collChk" checked> Collisions</label>', label="collChk")
    rep("<span>Meubles posés : <b id=\"count\">0</b></span>", "<span>Objets posés : <b id=\"count\">0</b></span>", label="count label")
    html = re.sub(r"<footer>.*?</footer>",
                  "<footer><b>Éditeur complet (construit par construire_editeur_complet.py)</b> — Marché noir : éléments Destiny 0.9.9 du dépôt ; "
                  "Reverie : Café Métano ; <b>PMU : objets indépendants <code>game/Content/Object/Guilde_PMU_*.dir</code> et "
                  "<code>Guilde_Imm_pmu_*.dir</code> de Destiny (banques PMU converties), décodés et recadrés au contenu</b> ; "
                  "ancien tapis central extrait du calque Sol de l’ancien ground ; Pokémon : poses de face des sprites des PNJ "
                  "(<code>Content/Chara</code>), pré-placés à leur position v1 avec leur collider réel (16×16, marchands 16×48). "
                  "Les collisions des meubles PMU sont proposées automatiquement (bande basse ; aucune pour tapis/décors muraux) : "
                  "indicatives, à ajuster à l’intégration. L’export JSON donne, par objet : coordonnées natives, collision monde en px "
                  "(<code>collision</code>), et pour les Pokémon l’espèce, le n° Pokédex, le <code>collider</code> et le nom de PNJ si pré-placé. "
                  "Objets de Réverie Town (décorations des grounds de la capitale et des falaises) et autres .dir Destiny (Guilde hors PMU, Quiz, effets) inclus au catalogue. <b>Calques logiques</b> : sol (tapis, décors de sol, ciels) toujours sous les meubles, premier plan (bandeaux « over », lumières/effets) au-dessus, objets et Pokémon triés par profondeur (bas de l'objet devant) ; boutons <b>Calque ↑/↓</b> pour forcer le calque d'un objet (exporté en <code>layer</code>). L'eau de la salle est le <b>calque Eau natif de l'ancienne map du Marché noir</b> (0.9.6/0.9.7, cellules 8×8, 5 frames × 150 ms), affiché sur un <b>calque séparé</b> entre le sol et les objets, sur le fond de map sans eau — pour les 4 ambiances (également cuit dans le fond animé APNG/GIF de l'aperçu) ; décrit dans le JSON (<code>map.eau</code>). Les objets sont teintés par ambiance avec les <b>gains canoniques</b> du générateur de maps validé (variantes pré-teintées `assets/amb/`, aucun filtre CSS approximatif). Cliquer un objet déjà posé avec une pièce armée pose la nouvelle pièce <b>par-dessus</b> (premier plan). <b>Collisions plaçables</b> : boutons « Placer une collision libre » (rectangle libre sur la map) et « Tracer la collision de l’objet » (remplace la proposée pour l’objet sélectionné ; « Collision auto » la restaure) — grille 8 px si le magnétisme est actif ; les libres sont exportées en <code>collisions_libres</code> et dessinées en tirets sur le PNG. <b>Braseros complétés</b> (socle assorti au sol, ombre de contact façon dojo de Ledian, lueur 0.9.8) au catalogue ; les variantes <b>animées des braseros de base</b> (flammes échantillonnées dans les APNG runtime v0.9.8, nettoyées de leurs étincelles détachées, boucle aller-retour 6 poses × 150 ms désynchronisée par brasero, <b>sans socle</b> : tripode à même le sol) sont pré-placés aux places de la 0.9.8 (les braseros statiques placés sont conservés au chargement), avec un <b>anneau de petites dalles de pierre assorties au sol</b> dessous et leur <b>bassin de lumière chaude séparé en fondu écran</b> (<code>lumiere_brasero_skytemple</code> : éclaire sol, dalles et objets proches ; sur un brasero animé skytemple, le bassin pulse en synchronisation avec la flamme — même cycle 6×150 ms déphasé par brasero ; sur un brasero statique, il reste stable) (town_objects_under_25/_38 recolorés, ids inchangés ; même anneau en <b>jaune</b> : dalle_pierre_jaune). <b>Sauvegarder la disposition (serveur)</b> écrit la disposition exacte du navigateur dans <code>disposition_validee_8124.json</code> (POST api/disposition, servir_editeur_8124.py) ; repli : Exporter JSON. <b>Reverie complet</b> : Café Métano Under/Fringe + toutes les banques Réverie Town Destiny (Objects/Under/Over/Fringe, Inn, Dojo, Kiosque, Qulbuto, Rideau, maisons). <b>Non testé en jeu.</b> Layout par défaut restauré le 2026-12-30 depuis la capture du placement utilisateur (42 pièces : placement restauré au pixel près — bandes tissées town_objects_over_03 devant les trois stands, aucun comptoir classique ni tapis vert saillant, conformément à la capture — brasiers animés skytemple alignés sur les bols des statiques d’origine) ; localStorage versionné (v5) : un ancien placement enregistré est ignoré pour recharger ce layout. Aucun token n’est utilisé ni stocké.</footer>",
                  html, count=1, flags=re.S)
    assert html != orig and "Éditeur complet (construit" in html, "patch footer"

    # catalogue + layout
    cat_json = json.dumps(catalogue, ensure_ascii=False, separators=(",", ":"))
    html, n = re.subn(r"const CATALOG = \[.*?\];\nconst DEFS",
                      lambda m: "const CATALOG = " + cat_json + ";\nconst DEFS",
                      html, count=1, flags=re.S)
    assert n == 1, "patch CATALOG"
    lay_json = json.dumps(layout, ensure_ascii=False, separators=(",", ":"))
    html, n = re.subn(r"const DEFAULT_LAYOUT=\[.*?\];",
                      lambda m: "const DEFAULT_LAYOUT=" + lay_json + ";",
                      html, count=1, flags=re.S)
    assert n == 1, "patch DEFAULT_LAYOUT"

    eau_json = json.dumps(eau_bassins or [], ensure_ascii=False, separators=(",", ":"))
    rep("\nconst DEFS", f"\nconst EAU_BASSINS={eau_json};\nconst DEFS", label="EAU_BASSINS")
    rep("function defLayout(){ return DEFAULT_LAYOUT.map(([id,x,y])=>({id,x,y,flip:false})); }",
        "function defLayout(){ return DEFAULT_LAYOUT.map(([id,x,y,extra])=>({id,x,y,flip:!!(extra&&extra.flip),extra:extra||null})); }", label="defLayout")
    rep("function mkItem(id,x,y,flip){ const d=DEFS[id]; return {uid:uidSeq++,id,x,y,flip:!!flip,z:++maxZ,w:d.w,h:d.h}; }",
        "function mkItem(id,x,y,flip,extra){ const d=DEFS[id]; const it={uid:uidSeq++,id,x,y,flip:!!flip,z:++maxZ,w:d.w,h:d.h}; if(extra)it.extra=extra; return it; }", label="mkItem")
    rep('function saveLS(){ try{ localStorage.setItem("marcheNoirEditorV1",JSON.stringify({ambiance,items:items.map(({id,x,y,flip,z})=>({id,x,y,flip,z}))})); }catch(e){} }',
        'function saveLS(){ try{ const payload=JSON.stringify({v:6,ambiance,items:items.map(({id,x,y,flip,z,extra})=>({id,x,y,flip,z,...(extra?{extra}:{})})),collisionsLibres:freeColls.map(f=>({x:f.x,y:f.y,w:f.w,h:f.h})),wallCells:[...wallCells]}); localStorage.setItem("marcheNoirEditorV2Complet",payload); localStorage.setItem("marcheNoirEditorV1",payload); }catch(e){} }', label="saveLS")
    rep('function loadLS(){ try{ const s=JSON.parse(localStorage.getItem("marcheNoirEditorV1")); if(s&&Array.isArray(s.items)){ ambiance=s.ambiance||"jour"; maxZ=0; uidSeq=1; items=s.items.filter(i=>DEFS[i.id]).map(i=>{const it=mkItem(i.id,i.x,i.y,i.flip); it.z=i.z||++maxZ; maxZ=Math.max(maxZ,it.z); return it;}); return true; } }catch(e){} return false; }',
        'function loadLS(){ try{ const raw=localStorage.getItem("marcheNoirEditorV2Complet")||localStorage.getItem("marcheNoirEditorV1"); const s=JSON.parse(raw); if(s&&(s.v===5||s.v===6)&&Array.isArray(s.items)){ ambiance=s.ambiance||"jour"; maxZ=0; uidSeq=1; items=s.items.filter(i=>DEFS[i.id]).map(i=>{const it=mkItem(i.id,i.x,i.y,i.flip,i.extra||null); it.z=i.z||++maxZ; maxZ=Math.max(maxZ,it.z); return it;}); freeColls=(s.collisionsLibres||[]).filter(f=>f&&f.w>0&&f.h>0).map(f=>({uid:freeSeq++,x:f.x|0,y:f.y|0,w:f.w|0,h:f.h|0})); wallCells.clear(); (s.wallCells||[]).forEach(k=>{const p=String(k).split(","); const cx=+p[0],cy=+p[1]; if(Number.isInteger(cx)&&Number.isInteger(cy)) wallCells.add(cx+","+cy);}); renderWalls(); selectedFree=null; return true; } }catch(e){} return false; }', label="loadLS")

    # renderPalette remplacée (recherche + vignettes paresseuses + étiquette collision)
    new_palette = '''function normTxt(s){ return (s||"").toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g,""); }
function renderPalette(){
  const body=$("paletteBody"); body.innerHTML="";
  const q=normTxt(($("paletteSearch")&&$("paletteSearch").value)||"").trim();
  const sections=[...new Set(CATALOG.map(d=>d.section))];
  let shown=0;
  for(const sec of sections){
    const list=CATALOG.filter(x=>x.section===sec&&(!q||normTxt(x.name+" "+x.id+" "+x.section+" "+(x.espece||"")+" "+(x.dex||"")).includes(q)));
    if(!list.length) continue;
    const h=document.createElement("h2"); h.textContent=sec+" ("+list.length+")"; body.appendChild(h);
    for(const d of list){
      shown++;
      const b=document.createElement("button"); b.className="item"+(armedDef&&armedDef.id===d.id?" armed":""); b.draggable=true; b.dataset.id=d.id;
      const tag=d.type==="pokemon"?`Pokémon · collision ${d.poke.w}×${d.poke.h}`:(d.col?"collision au sol":"sans collision (tapis/décor)");
      b.innerHTML=`<span class="thumb"><img loading="lazy" src="${d.src}" alt=""></span><span><span class="nm">${d.name}</span><br><span class="sz">${d.w} × ${d.h} px · ${tag}</span></span>`;
      b.addEventListener("click",()=>{ arm(armedDef&&armedDef.id===d.id?null:d); });
      b.addEventListener("dragstart",e=>{ e.dataTransfer.setData("text/plain",d.id); e.dataTransfer.effectAllowed="copy"; });
      body.appendChild(b);
    }
  }
  if(q&&!shown){ const p=document.createElement("p"); p.className="hint"; p.textContent="Aucune pièce ne correspond à « "+q+" ». Essayez « tapis », « comptoir », « caisse », « table », « mob 012 »…"; body.appendChild(p); }
}
'''
    html, n = re.subn(r"function renderPalette\(\).*?\n}\nfunction arm\(", lambda m: new_palette + "function arm(", html, count=1, flags=re.S)
    assert n == 1, "patch renderPalette"

    helpers = '''function showCollOn(){ const c=$("collChk"); return c?c.checked:true; }
let freeColls=[],freeSeq=1,selectedFree=null,collMode=null,collTraceUid=null;
function collRect(it,d){
  let r=null;
  if(it.extra&&it.extra.col){ r={x:it.extra.col.x,y:it.extra.col.y,w:it.extra.col.w,h:it.extra.col.h}; }
  else if(d.type==="pokemon"&&d.poke){ r={x:Math.round((it.w-d.poke.w)/2),y:it.h-d.poke.h,w:d.poke.w,h:d.poke.h}; }
  else if(d.col){ r={x:d.col.x,y:d.col.y,w:d.col.w,h:d.col.h}; }
  if(r&&it.flip){ r={x:it.w-(r.x+r.w),y:r.y,w:r.w,h:r.h}; }
  return r;
}
function collWorld(it,d){ const r=collRect(it,d); return r?{x:it.x+r.x,y:it.y+r.y,w:r.w,h:r.h}:null; }
function srcAmb(d){ return d.src.replace("assets/","assets/amb/"+ambiance+"/")+(d.id.includes("_skytemple")?"?v=2":""); } // ?v=2 : casse-cache des GIF/lumière de brasero réproduits (les fichiers d'origine datent de 1980 -> cache navigateur heuristique quasi définitif sans Cache-Control)
const LAYERS=["sol","objets","premier_plan"];
function defaultLayer(it){
  const d=DEFS[it.id];
  if(d.mode==="sol"||/tapis|paillasson/i.test(d.id+" "+(d.name||""))) return 0;
  if(d.source_dir&&d.source_dir.includes("/BG/")) return 0;
  if(d.id.includes("-over")||d.id.includes("_over_")||d.mode==="overlay") return 2;
  return 1;
}
function layerOf(it){ return (it.extra&&typeof it.extra.layer==="number")?it.extra.layer:defaultLayer(it); }
function setLayer(it,n){ it.extra=it.extra||{}; if(n===defaultLayer(it)) delete it.extra.layer; else it.extra.layer=n; }
function drawOrder(){ return [...items].sort((a,b)=> (layerOf(a)-layerOf(b)) || ((a.y+a.h)-(b.y+b.h)) || (a.z-b.z)); }
const BRASERO_SKY_OFFSETS={haut_gauche:0,haut_droit:2,bas_gauche:4,bas_droit:3}; // déphasage en poses de 150 ms du cycle de flamme de chaque brasero skytemple (aligné sur les GIF produits par construire_editeur_complet.py)
function nearestSkyBrasero(lightIt){
  let best=null,bd=1e12;
  for(const o of items){ if(!/^brasero_/.test(o.id)||!o.id.endsWith("_skytemple")) continue;
    const dx=(o.x+o.w/2)-(lightIt.x+lightIt.w/2), dy=(o.y+o.h/2)-(lightIt.y+lightIt.h/2), dd=dx*dx+dy*dy;
    if(dd<bd){ bd=dd; best=o; } }
  if(!best||bd>160*160) return null;
  const m=best.id.match(/^brasero_(haut|bas)_(gauche|droit)_skytemple$/); return m?m[1]+"_"+m[2]:null;
}
function renderItems(){'''
    rep("function renderItems(){", helpers, label="helpers+renderItems")

    rep('    el.innerHTML=`<img src="${d.src}" style="width:${it.w*scale}px;height:${it.h*scale}px;transform:scaleX(${it.flip?-1:1})">`;',
        '    el.innerHTML=`<img src="${d.src}" style="width:${it.w*scale}px;height:${it.h*scale}px;transform:scaleX(${it.flip?-1:1})">`;\n'
        '    if(showCollOn()){ const cr=collRect(it,d); if(cr){ const c=document.createElement("div"); c.className="coll"+(d.type==="pokemon"?" poke":""); c.style.left=(cr.x*scale)+"px"; c.style.top=(cr.y*scale)+"px"; c.style.width=(cr.w*scale)+"px"; c.style.height=(cr.h*scale)+"px"; el.appendChild(c); } }',
        label="coll div")

    rep('  const s=selected(); $("selInfo").textContent=s?`${DEFS[s.id].name} — x${s.x}, y${s.y} (${Math.round(s.x/8)}, ${Math.round(s.y/8)} cases)${s.flip?" · retourné":""}`:"aucune";',
        '  const s=selected(); const scw=s?collWorld(s,DEFS[s.id]):null; $("selInfo").textContent=s?`${DEFS[s.id].name} — x${s.x}, y${s.y} (${Math.round(s.x/8)}, ${Math.round(s.y/8)} cases)${s.flip?" · retourné":""}${scw?` · collision x${scw.x}, y${scw.y} (${scw.w}×${scw.h})`:""}${" · calque "+LAYERS[layerOf(s)]}`:"aucune";',
        label="selInfo")

    rep('$("gridChk").onchange=()=>applyStage();',
        '$("gridChk").onchange=()=>applyStage();\n$("collChk").onchange=()=>renderItems();\n$("paletteSearch").addEventListener("input",()=>renderPalette());',
        label="listeners")

    rep('defLayout().map(([id,x,y])=>mkItem(id,x,y,false))',
        'defLayout().map(o=>mkItem(o.id,o.x,o.y,o.flip,o.extra))', count=2, label="defLayout usages")

    rep('$("btnDup").onclick=()=>act(s=>{ const n=mkItem(s.id,clampPos({x:s.x+16,y:s.y+16,w:s.w,h:s.h}).x,clampPos({x:s.x+16,y:s.y+16,w:s.w,h:s.h}).y,s.flip); items.push(n); selectedUid=n.uid; });',
        '$("btnDup").onclick=()=>act(s=>{ const ex=s.extra?{...s.extra,npc:null}:null; const n=mkItem(s.id,clampPos({x:s.x+16,y:s.y+16,w:s.w,h:s.h}).x,clampPos({x:s.x+16,y:s.y+16,w:s.w,h:s.h}).y,s.flip,ex); items.push(n); selectedUid=n.uid; });',
        label="btnDup extra")

    new_json = '''function exportPayload(){
  const out={source:"Editeur complet Marche noir — Marche noir Destiny 0.9.9 + Reverie Cafe Town + banques PMU Destiny (objets .dir) + sprites Pokemon des PNJ",map:{largeur:W,hauteur:H,grille:8,ambiance,fond_sans_eau:`assets/maps/reverie_marche_noir_${ambiance}_sans-eau.png`,fond_anime_apercu:`assets/maps/reverie_marche_noir_${ambiance}_eau-animee.png`,eau:{calque:"eau",fichier:`assets/maps/calque_eau_${ambiance}.gif`,animation:"calque Eau natif ancienne map Marche noir (tags v0.9.6/v0.9.7, cellules 8x8, 5 frames x 150 ms)",bassins:EAU_BASSINS}},items:drawOrder().map(i=>{ const d=DEFS[i.id]; const cw=collWorld(i,d); const o={nom:d.name,id:d.id,type:d.type||"meuble",fichier:d.src.replace("assets/mobilier/",""),fichier_complet:d.src,section:d.section,x:i.x,y:i.y,largeur:i.w,hauteur:i.h,retourne:i.flip,z:i.z,layer:LAYERS[layerOf(i)],collision:cw?{x:cw.x,y:cw.y,largeur:cw.w,hauteur:cw.h}:null}; if(d.type==="pokemon"){ o.espece=d.espece||null; o.dex=d.dex||null; o.collider=cw; o.npc=(i.extra&&i.extra.npc)||null; } else if(i.extra&&i.extra.npc){ o.npc=i.extra.npc; } return o; }),collisions_libres:[...freeColls.map(f=>({x:f.x,y:f.y,largeur:f.w,hauteur:f.h})),...wallRectsMerged()],murs_peints:[...wallCells]};
  return out;
}
$("btnJSON").onclick=()=>{
  const out=exportPayload();
  const a=document.createElement("a"); a.href=URL.createObjectURL(new Blob([JSON.stringify(out,null,1)],{type:"application/json"})); a.download="placements_marche_noir.json"; a.click(); URL.revokeObjectURL(a.href);
  setMsg(`JSON exporté : ${out.items.length} objets + ${out.collisions_libres.length} collisions libres (coordonnées natives + collisions monde en px).`);
};
$("btnSaveServer").onclick=async ()=>{
  try{
    const r=await fetch("api/disposition",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(exportPayload())});
    const j=await r.json().catch(()=>({}));
    setMsg(j.ok?`Disposition sauvegardée sur le serveur : ${j.count} objets + ${j.collisions_libres} collisions libres (disposition_validee_8124.json).`:`Sauvegarde serveur refusée : ${j.error||("HTTP "+r.status)} — utilisez « Exporter JSON » et joignez le fichier.`);
  }catch(e){ setMsg("Sauvegarde serveur impossible ("+e+") — utilisez « Exporter JSON » et joignez le fichier placements_marche_noir.json."); }
};'''
    html, n = re.subn(r'\$\("btnJSON"\)\.onclick=\(\)=>\{.*?\n\};', lambda m: new_json, html, count=1, flags=re.S)
    assert n == 1, "patch btnJSON"

    rep('  cx.filter="none";',
        '  if(!_eauDone){ cx.drawImage(await loadImg(`assets/maps/calque_eau_${ambiance}.gif`),0,0); _eauDone=true; } // aucun objet au-dessus du sol : calque eau en dernier\n'
        '  cx.filter="none";\n'
        '  if($("collChk")&&$("collChk").checked){ for(const k of wallCells){ const p=k.split(","); cx.fillStyle="rgba(255,45,25,.55)"; cx.fillRect(+p[0]*8,+p[1]*8,8,8); } for(const it of items){ const cw=collWorld(it,DEFS[it.id]); if(cw){ cx.strokeStyle=DEFS[it.id].type==="pokemon"?"#00e5ff":"#ff3b30"; cx.lineWidth=2; cx.strokeRect(cw.x,cw.y,cw.w,cw.h); } for(const f of freeColls){ cx.strokeStyle="#ff3b30"; cx.lineWidth=2; cx.setLineDash([5,3]); cx.strokeRect(f.x,f.y,f.w,f.h); cx.setLineDash([]); } } }',
        label="png collisions")

    # Calques logiques : sol (tapis, décors de sol, ciels) toujours sous les
    # objets ; premier plan (bandeaux over, overlays/lumières) au-dessus ;
    # entre les deux, tri par profondeur (bas de l'objet). Boutons Calque
    # ↑/↓ = forcer le calque d'un objet (extra.layer, sinon auto).
    rep("const sorted=[...items].sort((a,b)=>a.z-b.z);", "const sorted=drawOrder();", label="drawOrder renderItems")
    rep("for(const it of sorted){", "for(let _oi=0;_oi<sorted.length;_oi++){ const it=sorted[_oi];", label="renderItems index")
    rep("el.style.zIndex=it.z;", "el.style.zIndex=_oi;", label="renderItems zIndex")
    rep("for(const it of [...items].sort((a,b)=>a.z-b.z)){", "for(const it of drawOrder()){", label="drawOrder PNG")
    rep('<button id="btnPNG" class="primary">Exporter PNG</button>',
        '<button id="btnPNG" class="primary">Exporter PNG</button>\n      <button id="btnSaveServer" class="primary">Sauvegarder la disposition (serveur)</button>', label="btnSaveServer html")
    rep('<button id="btnFront">Devant</button>', '<button id="btnFront">Calque ↑</button>', label="btnFront label")
    rep('<button id="btnBack">Derrière</button>', '<button id="btnBack">Calque ↓</button>', label="btnBack label")
    rep('$("btnFront").onclick=()=>act(s=>{s.z=++maxZ;});',
        '$("btnFront").onclick=()=>act(s=>{ setLayer(s,Math.min(2,layerOf(s)+1)); });', label="btnFront handler")
    rep('$("btnBack").onclick=()=>act(s=>{ const min=Math.min(...items.map(i=>i.z)); s.z=min-1; });',
        '$("btnBack").onclick=()=>act(s=>{ setLayer(s,Math.max(0,layerOf(s)-1)); });', label="btnBack handler")

    # Eau : fond de map SANS eau + calque eau séparé GIF animé (Eau natif de
    # l'ancienne map Marché noir, 5 frames x 150 ms), entre le sol et les
    # objets, pour les 4 ambiances. Teintes canoniques par variantes
    # pré-teintées (assets/amb/), pose par-dessus les objets.
    rep('const FILTERS={jour:"none",aube:"sepia(0.22) saturate(1.08) brightness(1.02)",crepuscule:"sepia(0.5) saturate(1.3) hue-rotate(-14deg) brightness(0.97)",nuit:"brightness(0.6) saturate(0.8) sepia(0.3) hue-rotate(168deg)"};',
        'const FILTERS={jour:"none",aube:"none",crepuscule:"none",nuit:"none"}; // teinte canonique via variantes pré-teintées assets/amb/ (gains de appliquer_ambiances_eau.py)', label="FILTERS neutres")
    rep('  #mapImg{position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated;user-select:none;-webkit-user-drag:none}',
        '  #mapImg{position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated;user-select:none;-webkit-user-drag:none}\n'
        '  #waterImg{position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated;pointer-events:none;user-select:none;-webkit-user-drag:none}\n  #wallCanvas{position:absolute;left:0;top:0;pointer-events:none;z-index:4000}\n  #wallRectPreview{position:absolute;border:2px solid #ff2d19;background:rgba(255,45,25,.35);pointer-events:none;z-index:4001}', label="CSS waterImg")
    rep('<div id="stage"><img id="mapImg" alt="Map du Marché noir">',
        '<div id="stage"><img id="mapImg" alt="Map du Marché noir"><img id="waterImg" alt="Calque eau animée (ancienne map du Marché noir)"><canvas id="wallCanvas" width="672" height="448"></canvas>', label="stage waterImg")
    rep('const stage=$("stage"),mapImg=$("mapImg"),',
        'const stage=$("stage"),mapImg=$("mapImg"),waterImg=$("waterImg"),', label="const waterImg")
    rep('mapImg.src=`assets/maps/reverie_marche_noir_${ambiance}.png`;',
        'mapImg.src=`assets/maps/reverie_marche_noir_${ambiance}_sans-eau.png`; // fond sans eau\n'
        '  waterImg.src=`assets/maps/calque_eau_${ambiance}.gif`; // calque eau séparé GIF animé : Eau natif ancienne map (5x150 ms)', label="map sans eau + calque eau gif")
    rep('  $("count").textContent=items.length;',
        '  if(waterImg) waterImg.style.zIndex=sorted.filter(i=>layerOf(i)===0).length; // calque eau : au-dessus du sol, sous les objets\n'
        '  $("count").textContent=items.length;', label="waterImg zIndex")
    rep('cx.drawImage(await loadImg(`assets/maps/reverie_marche_noir_${ambiance}.png`),0,0);',
        'cx.drawImage(await loadImg(`assets/maps/reverie_marche_noir_${ambiance}_sans-eau.png`),0,0);', label="PNG fond sans eau")
    rep('  for(const it of drawOrder()){\n    const im=await loadImg(DEFS[it.id].src);',
        '  let _eauDone=false;\n'
        '  for(const it of drawOrder()){\n'
        '    if(!_eauDone&&layerOf(it)>0){ cx.drawImage(await loadImg(`assets/maps/calque_eau_${ambiance}.gif`),0,0); _eauDone=true; } // calque eau entre sol et objets\n'
        '    const im=await loadImg(DEFS[it.id].src);', label="PNG calque eau gif")
    rep('el.innerHTML=`<img src="${d.src}"',
        'el.innerHTML=`<img src="${srcAmb(d)}"', label="renderItems srcAmb")
    rep('el.style.zIndex=_oi;',
        'el.style.zIndex=_oi;\n    if(d.blend){ el.style.mixBlendMode=d.blend; const _sb=nearestSkyBrasero(it); if(_sb){ el.style.transformOrigin="50% 62%"; el.style.animation="lumiereSync .9s linear infinite"; el.style.animationDelay=(-BRASERO_SKY_OFFSETS[_sb]*150)+"ms"; } } // lumière de brasero : fondu écran ; brasero animé (skytemple) = bassin pulsant EN PHASE avec sa flamme (cycle 6×150 ms, déphasage propre au brasero) ; brasero statique = bassin stable', label="blend screen stable renderItems")
    rep("  #paletteSearch{width:100%;padding:8px 10px;",
        "  #paletteSearch{width:100%;padding:8px 10px;", label="keyframes lumiereBrasero (retirée : lumière stable)")
    rep('ghostImg.src=def.src;', 'ghostImg.src=srcAmb(def);', label="ghost srcAmb")
    rep('if(armedDef){ ghostImg.style.width=(armedDef.w*scale)+"px"; }',
        'if(armedDef){ ghostImg.style.width=(armedDef.w*scale)+"px"; ghostImg.src=srcAmb(armedDef); }', label="ghost refresh ambiance")
    rep('const im=await loadImg(DEFS[it.id].src);', 'const im=await loadImg(srcAmb(DEFS[it.id]));', label="PNG export srcAmb")
    rep('function startDrag(ev,it,el){',
        'function startDrag(ev,it,el){\n  if(wallMode) return; // peinture de murs en cours : laisser le glisser peindre\n  if(armedDef) return; // pose en cours : laisser le clic atteindre la map (poser par-dessus)\n  if(collMode) return; // tracé de collision en cours : laisser le glisser définir le rectangle', label="startDrag guard")
    rep('''  const s=snappedPos(ev,armedDef); const it=clampPos(mkItem(armedDef.id,s.x,s.y,false));
  items.push(it); selectedUid=it.uid; renderItems(); saveLS();''',
        '''  const s=snappedPos(ev,armedDef); const it=clampPos(mkItem(armedDef.id,s.x,s.y,false));
  const uhEl=ev.target&&ev.target.closest?ev.target.closest(".placed"):null;
  if(uhEl&&items.some(i=>i.uid===+uhEl.dataset.uid)){ it.extra=it.extra||{}; it.extra.layer=2; }
  items.push(it); selectedUid=it.uid; renderItems(); saveLS();''', label="pose par-dessus (clic)")
    rep('''  const s=snappedPos(ev,d); const it=clampPos(mkItem(d.id,s.x,s.y,false)); items.push(it); selectedUid=it.uid; renderItems(); saveLS();''',
        '''  const s=snappedPos(ev,d); const it=clampPos(mkItem(d.id,s.x,s.y,false));
  const uhEl2=ev.target&&ev.target.closest?ev.target.closest(".placed"):null;
  if(uhEl2&&items.some(i=>i.uid===+uhEl2.dataset.uid)){ it.extra=it.extra||{}; it.extra.layer=2; }
  items.push(it); selectedUid=it.uid; renderItems(); saveLS();''', label="pose par-dessus (drop)")


    # Collisions plaçables : boutons + tracé au glisser (libre ou par objet).
    rep('<button id="btnDel">Supprimer</button>',
        '<button id="btnDel">Supprimer</button>\n      <button id="btnCollFree">Placer une collision libre</button>\n      <button id="btnCollTrace">Tracer la collision de l’objet</button>\n      <button id="btnCollAuto">Collision auto</button>\n      <button id="btnWallPaint">Peindre les murs</button>\n      <button id="btnWallErase">Effacer les murs</button>\n      <button id="btnWallRect">Rectangle de murs</button>\n      <button id="btnWallRectErase">Effacer un rectangle</button>', label="btnColl buttons")
    rep('$("btnDel").onclick=()=>act(s=>{ items=items.filter(i=>i.uid!==s.uid); selectedUid=null; });',
        TRACE_JS, label="btnDel + trace handlers")
    rep('selectedUid=null; renderItems(); saveLS(); setMsg("Layout d’origine du Marché noir rechargé (positions.json).");',
        'selectedUid=null; freeColls=[]; wallCells.clear(); renderWalls(); selectedFree=null; renderItems(); saveLS(); setMsg("Layout d’origine du Marché noir rechargé (positions.json, collisions libres effacées).");', label="btnReset free")
    rep('$("btnClear").onclick=()=>{ items=[]; selectedUid=null; renderItems(); saveLS();',
        '$("btnClear").onclick=()=>{ items=[]; selectedUid=null; freeColls=[]; wallCells.clear(); renderWalls(); selectedFree=null; renderItems(); saveLS();', label="btnClear free")
    rep('if(ev.key==="Escape"&&armedDef){ arm(null); return; }',
        'if(ev.key==="Escape"&&wallMode){ setWallMode(null); return; }\n  if(ev.key==="Escape"&&collMode){ setCollMode(null); collTraceUid=null; setMsg("Tracé de collision annulé."); return; }\n  if(ev.key==="Escape"&&armedDef){ arm(null); return; }', label="escape coll")
    rep('  const s=selected(); if(!s) return;',
        '  if(!selected()&&selectedFree!=null&&(ev.key==="Delete"||ev.key==="Backspace")){ freeColls=freeColls.filter(f=>f.uid!==selectedFree); selectedFree=null; renderItems(); saveLS(); setMsg("Collision libre retirée."); return; }\n  const s=selected(); if(!s) return;', label="keydown free del")
    rep('function arm(def){ armedDef=def;',
        'function arm(def){ armedDef=def; if(def){ setCollMode(null); collTraceUid=null; }', label="arm clears collMode")
    rep('LAYERS[layerOf(s)]}`:"aucune";',
        'LAYERS[layerOf(s)]}`:(selectedFree!=null?`collision libre #${selectedFree} — glissez pour déplacer, Suppr pour retirer`:"aucune");', label="selInfo free")
    rep('  if(waterImg) waterImg.style.zIndex=sorted.filter(i=>layerOf(i)===0).length;',
        '  if(showCollOn()){ for(const fc of freeColls){ const c=document.createElement("div"); c.className="coll free"+(fc.uid===selectedFree?" sel":""); c.style.left=(fc.x*scale)+"px"; c.style.top=(fc.y*scale)+"px"; c.style.width=(fc.w*scale)+"px"; c.style.height=(fc.h*scale)+"px"; c.style.zIndex=9000; c.addEventListener("pointerdown",ev=>startDragFree(ev,fc)); itemsLayer.appendChild(c); } }\n  if(waterImg) waterImg.style.zIndex=sorted.filter(i=>layerOf(i)===0).length;', label="render free colls")

    # Lumière des braseros : tout brasero posé (layout existant du navigateur
    # via migration à chaque chargement, ou nouvelle pose par clic/glisser/duplication)
    # reçoit son bassin `lumiere_brasero_skytemple` centré sur lui, pour que
    # les braseros de la map émettent toujours leur lumière.
    rep('function loadLS(){',
        'function addLightFor(it){\n'
        '  const LID="lumiere_brasero_skytemple"; if(!DEFS[LID]||!/^brasero_/.test(it.id)) return;\n'
        '  let cx,foot;\n'
        '  if(it.id.endsWith("_skytemple")){ cx=it.x+Math.round(it.w/2); foot=it.y+it.h-40; }\n'
        '  else if(it.id.endsWith("_complet")){ cx=it.x+51; foot=it.y+it.h-4; }\n'
        '  else { cx=it.x+Math.round(it.w/2); foot=it.y+it.h-4; }\n'
        '  if(it.flip) cx=it.x+(it.w-(cx-it.x));\n'
        '  const lx=cx-75, ly=foot-6-42;\n'
        '  const exist=items.find(o=>o.id===LID&&Math.abs(o.x-lx)<=44&&Math.abs(o.y-ly)<=44);\n'
        '  if(exist){ exist.x=lx; exist.y=ly; } else items.push(mkItem(LID,lx,ly,false));\n'
        '}\n'
        'function migrateLights(){\n'
        '  const LID0="lumiere_brasero_skytemple";\n'
        '  // Braseros statiques conservés tels que placés (retrait automatique supprimé le 2026-12-30 : il effaçait le placement utilisateur au rechargement).\n'
        '  for(const it of items){ if(!it.id.endsWith("_skytemple")||!/^brasero_/.test(it.id)) continue;\n'
        '    const ex=it.x+Math.round(it.w/2)-75, ey=it.y+it.h-88;\n'
        '    const L=items.find(o=>o.id===LID0&&Math.abs(o.x-ex)<=44&&Math.abs(o.y-ey)<=44);\n'
        '    if(L){ const canonY=L.y-22; if(Math.abs(it.y-canonY)===16) it.y=canonY; }\n'
        '  }\n'
        '  const avant=items.length; for(const it of [...items]) addLightFor(it);\n'
        '  if(items.length>avant) setMsg("Lumière ajoutée sur "+(items.length-avant)+" brasero(s) déjà placés : chaque brasero émet maintenant son bassin de lumière (déplacez-les ensemble).");\n'
        '}\n'
        'function loadLS(){', label="addLightFor+migrateLights def")
    WALL_JS = '''let wallMode=null; // null | "paint" | "erase" — peinture de murs façon mode dev (cellules 8 px, glisser pour peindre)
const wallCells=new Set(); // clés "cx,cy" en coordonnées de grille (8 px)
const wallCanvas=document.getElementById("wallCanvas");
function renderWalls(){
  if(!wallCanvas) return;
  const sw=stage.clientWidth||W*scale, sh=stage.clientHeight||H*scale;
  if(wallCanvas.width!==sw||wallCanvas.height!==sh){ wallCanvas.width=sw; wallCanvas.height=sh; }
  wallCanvas.style.width=sw+"px"; wallCanvas.style.height=sh+"px";
  const ctx=wallCanvas.getContext("2d"); ctx.clearRect(0,0,sw,sh);
  const cs=sw/W, lw=Math.max(1,cs);
  ctx.fillStyle="rgba(255,45,25,.55)";
  for(const k of wallCells){ const p=k.split(","); ctx.fillRect(+p[0]*8*cs,+p[1]*8*cs,8*cs,8*cs); }
  ctx.strokeStyle="rgba(150,8,0,.85)"; ctx.lineWidth=lw; ctx.beginPath();
  for(const k of wallCells){ const p=k.split(","); ctx.rect(+p[0]*8*cs+lw/2,+p[1]*8*cs+lw/2,8*cs-lw,8*cs-lw); }
  ctx.stroke();
}
function setWallMode(m){
  wallMode=(wallMode===m)?null:m;
  const bp=$("btnWallPaint"),be=$("btnWallErase"),br=$("btnWallRect"),bre=$("btnWallRectErase");
  if(bp)bp.classList.toggle("on",wallMode==="paint");
  if(be)be.classList.toggle("on",wallMode==="erase");
  if(br)br.classList.toggle("on",wallMode==="rect");
  if(bre)bre.classList.toggle("on",wallMode==="recterase");
  if(wallMode){ arm(null); setCollMode(null); const c=$("collChk"); if(c)c.checked=true;
    const msgs={
      paint:"Peinture de murs : glissez sur la map pour peindre des cellules de 8 px (clic droit ou Maj = effacer). Échap pour quitter.",
      erase:"Efface-murs : glissez sur les murs peints pour les retirer. Échap pour quitter.",
      rect:"Rectangle de murs : glissez un rectangle sur la map pour le remplir de murs (clic droit ou Maj = effacer le rectangle). Échap pour quitter.",
      recterase:"Efface-rectangle : glissez un rectangle sur les murs peints pour les retirer. Échap pour quitter."};
    setMsg(msgs[wallMode]||""); }
  else setMsg("");
}
function startWallPaint(ev){
  const erase=(wallMode==="erase")||ev.button===2||ev.shiftKey;
  ev.preventDefault();
  function paint(e){ const p=nativePos(e);
    const cx=Math.max(0,Math.min(Math.ceil(W/8)-1,Math.floor(p.x/8)));
    const cy=Math.max(0,Math.min(Math.ceil(H/8)-1,Math.floor(p.y/8)));
    const k=cx+","+cy;
    if(erase)wallCells.delete(k); else wallCells.add(k);
    renderWalls(); }
  paint(ev);
  function move(e){ paint(e); }
  function up(){ window.removeEventListener("pointermove",move); window.removeEventListener("pointerup",up); saveLS(); }
  window.addEventListener("pointermove",move); window.addEventListener("pointerup",up);
}
function startWallRect(ev){
  const erase=(wallMode==="recterase")||ev.button===2||ev.shiftKey;
  ev.preventDefault();
  const p0=nativePos(ev);
  const pv=document.createElement("div"); pv.id="wallRectPreview";
  pv.style.borderColor=erase?"#ffb020":"#ff2d19";
  pv.style.background=erase?"rgba(255,176,32,.30)":"rgba(255,45,25,.35)";
  stage.appendChild(pv);
  function cur(e){ const p=nativePos(e);
    const x0=Math.min(p0.x,p.x), y0=Math.min(p0.y,p.y);
    const x1=Math.max(p0.x,p.x), y1=Math.max(p0.y,p.y);
    pv.style.left=(x0*scale)+"px"; pv.style.top=(y0*scale)+"px";
    pv.style.width=Math.max(1,(x1-x0)*scale)+"px"; pv.style.height=Math.max(1,(y1-y0)*scale)+"px";
    return {x0:x0,y0:y0,x1:x1,y1:y1}; }
  let r=cur(ev);
  function move(e){ r=cur(e); }
  function up(){ window.removeEventListener("pointermove",move); window.removeEventListener("pointerup",up); pv.remove();
    const cx0=Math.max(0,Math.floor(r.x0/8)), cy0=Math.max(0,Math.floor(r.y0/8));
    const cx1=Math.max(cx0,Math.min(Math.ceil(W/8)-1,Math.floor((r.x1-1)/8)));
    const cy1=Math.max(cy0,Math.min(Math.ceil(H/8)-1,Math.floor((r.y1-1)/8)));
    let n=0;
    for(let cy=cy0;cy<=cy1;cy++) for(let cx=cx0;cx<=cx1;cx++){ const k=cx+","+cy;
      if(erase){ if(wallCells.delete(k)) n++; } else if(!wallCells.has(k)){ wallCells.add(k); n++; } }
    renderWalls(); saveLS();
    setMsg(erase?("Rectangle effacé : "+n+" cellule(s) de mur retirée(s)."):("Rectangle de murs : "+n+" nouvelle(s) cellule(s) peinte(s) (au total "+wallCells.size+").")); }
  window.addEventListener("pointermove",move); window.addEventListener("pointerup",up);
}
stage.addEventListener("pointerdown",ev=>{ if(!wallMode) return; if(wallMode==="rect"||wallMode==="recterase") startWallRect(ev); else startWallPaint(ev); });
stage.addEventListener("contextmenu",ev=>{ if(wallMode) ev.preventDefault(); });
const _btnWallPaint=$("btnWallPaint"); if(_btnWallPaint)_btnWallPaint.onclick=()=>setWallMode("paint");
const _btnWallErase=$("btnWallErase"); if(_btnWallErase)_btnWallErase.onclick=()=>setWallMode("erase");
const _btnWallRect=$("btnWallRect"); if(_btnWallRect)_btnWallRect.onclick=()=>setWallMode("rect");
const _btnWallRectErase=$("btnWallRectErase"); if(_btnWallRectErase)_btnWallRectErase.onclick=()=>setWallMode("recterase");
function wallRectsMerged(){
  const rows=new Map();
  for(const k of wallCells){ const p=k.split(","); const cx=+p[0],cy=+p[1];
    if(!rows.has(cy))rows.set(cy,[]); rows.get(cy).push(cx); }
  const out=[];
  for(const [cy,xs] of rows){ xs.sort((a,b)=>a-b);
    let s=xs[0],prev=xs[0];
    for(let i=1;i<=xs.length;i++){ const x=xs[i];
      if(x!==prev+1){ out.push({x:s*8,y:cy*8,largeur:(prev-s+1)*8,hauteur:8}); s=x; }
      prev=x; } }
  return out;
}'''
    rep('function loadLS(){', WALL_JS + '\nfunction loadLS(){', label="wall paint mode")
    rep('items.push(it); selectedUid=it.uid; renderItems(); saveLS();',
        'items.push(it); addLightFor(it); selectedUid=it.uid; renderItems(); saveLS();', 2, label="pose brasero -> lumiere (clic+drop)")
    rep('items.push(n); selectedUid=n.uid;',
        'items.push(n); addLightFor(n); selectedUid=n.uid;', label="dup brasero -> lumiere")
    rep('renderPalette(); applyStage(); saveLS();',
        'migrateLights(); renderPalette(); applyStage(); saveLS();', label="init migrateLights")
    html = html.replace("400+ pièces plaçables", f"{len(catalogue)} pièces plaçables")
    return html


# ------------------------------------------------------------------------- main
def copy_existing_assets():
    for sub in ("maps", "mobilier/marche-noir", "mobilier/reverie"):
        src = VALIDE_ED / "assets" / sub
        dst = ASSETS / sub
        dst.mkdir(parents=True, exist_ok=True)
        for f in src.iterdir():
            if f.is_file():
                shutil.copy2(f, dst / f.name)
    # Les maps copiées gardent leur eau d'origine : generer_eau_bassins()
    # écrit ensuite les fonds sans eau + les calques eau Kingambit.


def generer_eau_bassins():
    """Eau des bassins : l'ancienne eau statique est d'abord retirée du fond
    de map via un MASQUE (bleu franc dilaté de 3 px, pour emporter aussi le
    contour sombre/reflets de l'eau d'origine), puis l'animation des bassins
    est récupérée telle quelle sur le calque Eau NATIF de l'ancienne map du
    Marché noir (ground reverie_marche_noir, banque
    Destiny_reverie_marche_noir — frames vérifiées identiques au pixel près
    entre les tags v0.9.6, v0.9.7 et HEAD). Ses cellules 8x8 tombent
    exactement sur nos deux bassins (x27-34 et x52-59, 5 frames x 150 ms) :
    aucun échantillonnage ni rééchantillonnage, le calque est rendu cellule
    par cellule comme le moteur.

    - Fond sans eau : assets/maps/reverie_marche_noir_<amb>_sans-eau.png
      (masque dilaté comblé par diffusion des pixels de roche voisins).
    - Calque eau : assets/maps/calque_eau_<amb>.png (APNG transparent pleine
      map = le calque Eau de l'ancienne map, teinté par ambiance avec les
      gains canoniques appliqués au calque seul), et sa version cuite dans
      le fond sans eau (reverie_marche_noir_<amb>_eau-animee.png) : c'est le
      fond de map affiché par l'aperçu de l'éditeur.
    Retourne les boîtes px des deux bassins (pour le JSON de l'éditeur)."""
    amb_src = HERE.parent.parent / "version-validee-ambiances-vides" / "ambiances"
    jour = Image.open(amb_src / "reverie_marche_noir_jour.png").convert("RGBA")
    W, H = jour.size
    a = np.asarray(jour).astype(int)
    R, G, B, AL = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
    win = np.zeros((H, W), bool)
    win[: int(0.24 * H), int(0.43 * W): int(0.57 * W)] = True
    mask = (B > R + 22) & (B >= G - 8) & (R < 165) & (AL > 127) & ~win
    mask[int(0.45 * H):, :] = False

    bassins = []
    for x0, x1 in ((0, W // 2), (W // 2, W)):
        ys, xs = np.where(mask[:, x0:x1])
        bassins.append((int(xs.min()) + x0, int(ys.min()),
                        int(xs.max()) + x0, int(ys.max())))
    assert bassins == [(216, 25, 272, 130), (417, 24, 473, 130)], bassins

    def dilate(m, it):
        for _ in range(it):
            m = (m | np.roll(m, 1, 0) | np.roll(m, -1, 0)
                 | np.roll(m, 1, 1) | np.roll(m, -1, 1))
        return m

    mask_remove = dilate(mask, 3)

    # --- Calque Eau natif de l'ancienne map (rendu cellule par cellule) ---
    batch = Batch(ROOT)
    try:
        ground = json.loads(read_repo(
            batch, "game/Data/Ground/reverie_marche_noir.rsground").decode("utf-8-sig"))["Object"]
        raw = read_repo(batch, "game/Content/Tile/Destiny_reverie_marche_noir.tile")
    finally:
        batch.close()
    tsize, nb = struct.unpack_from("<ii", raw, 0)
    bank = {}
    for i in range(nb):
        tx, ty, off = struct.unpack_from("<iiq", raw, 8 + 16 * i)
        ln = struct.unpack_from("<q", raw, off)[0]
        bank.setdefault((tx, ty), Image.open(io.BytesIO(raw[off + 8:off + 8 + ln])).convert("RGBA"))
    cell = int(ground.get("TexSize") or 1) * 8
    eau_layer = next(l for l in ground["Layers"] if l.get("Name") == "Eau")
    tiles = eau_layer["Tiles"]
    assert (len(tiles) * cell, len(tiles[0]) * cell) == (W, H), (len(tiles), len(tiles[0]), cell)
    n_frames, frame_length = 1, 9
    for col in tiles:
        for c in col:
            for sub in c.get("Layers") or []:
                frs = sub.get("Frames") or []
                n_frames = max(n_frames, len(frs))
                if frs:
                    frame_length = int(sub.get("FrameLength", frame_length))
    dur_ms = max(1, round(frame_length * 1000 / 60))
    layers = []
    for f in range(n_frames):
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for x, col in enumerate(tiles):
            for y, c in enumerate(col):
                for sub in c.get("Layers") or []:
                    frs = sub.get("Frames") or []
                    if not frs:
                        continue
                    fr = frs[f % len(frs)]
                    t = bank.get((int(fr["TexLoc"]["X"]), int(fr["TexLoc"]["Y"])))
                    if t is not None:
                        canvas.paste(t, (x * cell, y * cell), t)
        layers.append(np.asarray(canvas))

    def combler(arr, fill_mask):
        """Fond sans eau : diffusion des pixels connus dans le masque donné."""
        work = np.where((~fill_mask)[..., None], arr.astype(np.float32), 0.0)
        kn = ~fill_mask
        for _ in range(90):
            if kn.all():
                break
            acc = np.zeros_like(work)
            cnt = np.zeros((H, W, 1), np.float32)
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                sh = np.roll(kn, (dy, dx), axis=(0, 1))
                shp = np.roll(work, (dy, dx), axis=(0, 1))
                acc += np.where(sh[..., None], shp, 0.0)
                cnt += sh[..., None]
            new = (cnt[:, :, 0] > 0) & ~kn
            work[new] = (acc / np.maximum(cnt, 1.0))[new]
            kn |= new
        return Image.fromarray(np.clip(np.rint(work), 0, 255).astype(np.uint8), "RGBA")

    # Nettoyage des générations précédentes (échantillonnage Kingambit,
    # APNG fond complet, banques procédurales, essais produits).
    for stale in (ASSETS / "maps").glob("*_eau-animee.png"):
        stale.unlink()
    for stale in (ASSETS / "maps").glob("calque_eau_kingambit_*.png"):
        stale.unlink()
    for stale in HERE.parent.glob("tilesheet_eau_bassins*.tile"):
        stale.unlink()
    for stale_name in ("tilesheet_eau_bassins.png", "apercu_bassin_tilesheet.png"):
        (HERE.parent / stale_name).unlink(missing_ok=True)
    shutil.rmtree(ASSETS / "eau-du_pack", ignore_errors=True)

    for amb, g in AMBIANCE_GAINS.items():
        base = Image.open(amb_src / f"reverie_marche_noir_{amb}.png").convert("RGBA")
        sans_im = combler(np.asarray(base), mask_remove)
        sans_im.save(ASSETS / "maps" / f"reverie_marche_noir_{amb}_sans-eau.png", optimize=True)
        base.close()
        frames = [Image.fromarray(_teinte_array(lay.astype(np.float32), g).astype(np.uint8), "RGBA")
                  for lay in layers]
        frames[0].save(ASSETS / "maps" / f"calque_eau_{amb}.png", format="PNG",
                       save_all=True, append_images=frames[1:], duration=dur_ms, loop=0,
                       optimize=True)
        # Même calque en GIF animé (transparence 1 bit réservée, palette eau
        # 255 couleurs) : l'APNG ne s'anime pas dans tous les navigateurs de
        # l'aperçu serveur, le GIF si. C'est ce calque que l'éditeur affiche.
        gif_frames = []
        for fr in frames:
            fa = np.asarray(fr)
            pal = Image.fromarray(fa[:, :, :3].copy()).quantize(
                colors=255, method=Image.MEDIANCUT)
            pa = np.asarray(pal).copy()
            pa[fa[:, :, 3] <= 127] = 255
            gf = Image.fromarray(pa, mode="P")
            gf.putpalette(pal.getpalette())
            gf.info["transparency"] = 255
            gif_frames.append(gf)
        gif_frames[0].save(ASSETS / "maps" / f"calque_eau_{amb}.gif", format="GIF",
                           save_all=True, append_images=gif_frames[1:],
                           duration=dur_ms, loop=0, transparency=255, optimize=False)
        # Fond de map animé cuit (aperçu fichier) : le calque Eau natif dans le fond
        # sans eau (l'animation est appliquée à la map elle-même).
        sans_f = np.asarray(sans_im).astype(np.float32)
        baked = []
        for fr in frames:
            fa = np.asarray(fr).astype(np.float32)
            al = fa[:, :, 3:4] / 255.0
            baked.append(Image.fromarray(
                np.clip(np.rint(sans_f * (1 - al) + fa * al), 0, 255).astype(np.uint8), "RGBA"))
        baked[0].save(ASSETS / "maps" / f"reverie_marche_noir_{amb}_eau-animee.png",
                      format="PNG", save_all=True, append_images=baked[1:],
                      duration=dur_ms, loop=0, optimize=True)
    return [{"x": bx0, "y": by0, "largeur": bx1 - bx0 + 1, "hauteur": by1 - by0 + 1}
            for (bx0, by0, bx1, by1) in bassins]


AMBIANCE_GAINS = {"jour": (1.05, 1.02, 0.98), "aube": (1.07, 0.89, 0.96),
                  "crepuscule": (1.10, 0.85, 0.69), "nuit": (0.52, 0.62, 0.94)}


def _teinte_array(arr, g):
    m = arr[:, :, 3] > 0
    out = arr.copy()
    for c in range(3):
        out[m, c] = np.clip(np.rint(arr[m, c] * g[c]), 0, 255)
    return out


def ecrire_variantes_ambiance(catalogue):
    """Teintes canoniques d'ambiance (multiplicateurs RVB de
    appliquer_ambiances_eau.py, pixels alpha>0 uniquement) écrites en
    variantes par ambiance : assets/amb/<ambiance>/<src sans assets/>.
    L'éditeur affiche/exporte la variante de l'ambiance courante pour chaque
    objet — aucun filtre CSS approximatif. Les pièces APNG animées sont
    teintées frame par frame et ré-écrites en APNG (animation conservée)."""
    for e in catalogue:
        if e["id"].endswith("_skytemple") or e["id"] == "lumiere_brasero_skytemple":
            continue  # variantes écrites par braseros_skytemple_entries : sprite teinté, flamme/lumière émissives non teintées (référence EoS)
        rel = e["src"][len("assets/"):]
        src_im = Image.open(HERE / e["src"])
        n = getattr(src_im, "n_frames", 1)
        if n > 1:
            frames, durs = [], []
            for i in range(n):
                src_im.seek(i)
                frames.append(np.asarray(src_im.convert("RGBA")).astype(np.float32))
                durs.append(src_im.info.get("duration", 100))
            src_im.close()
            for amb, g in AMBIANCE_GAINS.items():
                tinted = [Image.fromarray(_teinte_array(fr, g).astype(np.uint8), "RGBA")
                          for fr in frames]
                dest = ASSETS / "amb" / amb / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                if e["src"].endswith(".gif"):
                    gifs = _gif_p_frames(tinted)
                    gifs[0].save(dest, format="GIF", save_all=True, append_images=gifs[1:],
                                 duration=durs, loop=0, transparency=255, optimize=False)
                else:
                    tinted[0].save(dest, format="PNG", save_all=True, append_images=tinted[1:],
                                   duration=durs, loop=0, optimize=True)
            continue
        arr = np.asarray(src_im.convert("RGBA")).astype(np.float32)
        src_im.close()
        for amb, g in AMBIANCE_GAINS.items():
            dest = ASSETS / "amb" / amb / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(_teinte_array(arr, g).astype(np.uint8), "RGBA").save(dest, optimize=True)


def build_layout(poke_layout, brasero_layout=(), dalle_layout=(), light_layout=()):
    # Layout restauré depuis la capture du 2026-12-30 (placement utilisateur
    # perdu au rechargement : il ne vivait qu'en localStorage navigateur).
    # S'il existe, il prime sur le layout assemblé ci-dessous.
    restaure = HERE / "disposition_restauree_2026-12-30.json"
    if restaure.is_file():
        return json.loads(restaure.read_text(encoding="utf-8"))
    # layout d'origine (12 meubles) + Pokémon : marchands insérés avant leur
    # comptoir (z inférieur -> le comptoir passe devant), autres PNJ à la fin.
    html_old = (VALIDE_ED / "index.html").read_text(encoding="utf-8")
    m = re.search(r"const DEFAULT_LAYOUT=\[(.*?)\];", html_old, re.S)
    furn = [[pid, int(x), int(y)] for pid, x, y in re.findall(r'\["([^"]+)",(\d+),(\d+)\]', m.group(1))]
    merchants = {npc: (pid, x, y, dirv) for npc, slug, pid, x, y, dirv, is_m in poke_layout if is_m}
    shop_of = {"ectoplasma_comptoir": "Ectoplasma", "corboss_comptoir": "Corboss", "mimiqui_comptoir": "Mimiqui"}
    layout = []
    for entry in furn:
        if entry[0] in shop_of:
            npc = shop_of[entry[0]]
            pid, x, y, dirv = merchants[npc]
            layout.append([pid, x, y, {"npc": npc, "dir": dirv}])
        layout.append(entry)
    for npc, slug, pid, x, y, dirv, is_m in poke_layout:
        if not is_m:
            layout.append([pid, x, y, {"npc": npc, "dir": dirv}])
    for entry in dalle_layout:
        layout.append(entry)
    for entry in brasero_layout:
        layout.append(entry)
    for entry in light_layout:
        layout.append(entry)
    return layout


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    PMU_DIR.mkdir(parents=True, exist_ok=True)
    ANCIEN_DIR.mkdir(parents=True, exist_ok=True)
    REVERIE_DIR.mkdir(parents=True, exist_ok=True)
    AUTRES_DIR.mkdir(parents=True, exist_ok=True)
    POKE_DIR.mkdir(parents=True, exist_ok=True)
    copy_existing_assets()

    batch = Batch(ROOT)
    try:
        tree_set = set(git_tree_paths("game/Content/Chara/")) | set(git_tree_paths("base/Content/Chara/"))
        manifest, imm_names, modeles = load_manifests(batch)
        pmu, skipped = pmu_entries(batch, manifest, imm_names, modeles)
        tapis_variants = tapis_assortis_entries(batch)
        dojo_entries = ledian_dojo_entries(batch)
        kingambit_entries = kingambit_dojo_entries(batch)
        town_reverie = reverie_town_entries(batch)
        cafe_uf = reverie_cafe_under_fringe_entries()
        town, town_stems, town_missing = reverie_town_entries(batch)
        autres, autres_skipped = destiny_autres_entries(batch, town_stems)
        poke, poke_layout = pokemon_entries(batch, tree_set)
    finally:
        batch.close()

    braseros_complets, _brasero_positions = braseros_complets_entries()
    braseros_sky, brasero_layout, lumiere_entry, light_layout = braseros_skytemple_entries()
    dalle_jaune = dalle_pierre_jaune_entry()
    # Anneaux de dalles assorties au sol pré-placés sous les 4 braseros
    # (centrés sur le pied central, devant les pieds latéraux).
    dalle_layout = [["town_objects_under_25", int(cx - 23), int(foot - 22)]
                    for cx, foot in BRAZIERS_098.values()]
    catalogue = existing_entries()
    ancien = ancien_tapis()
    if ancien:
        catalogue.append(ancien)
    catalogue += tapis_variants
    catalogue += dojo_entries
    catalogue += kingambit_entries
    catalogue += braseros_complets
    catalogue += braseros_sky
    catalogue += [lumiere_entry]
    catalogue += [dalle_jaune]
    catalogue += town_reverie
    catalogue += cafe_uf
    catalogue += pmu
    catalogue += town
    catalogue += autres
    catalogue += poke

    # Eau : fond sans eau (masque dilaté) + calque Eau natif de l'ancienne map
    # du Marché noir, rendu cellule par cellule, par ambiance.
    eau_bassins = generer_eau_bassins()

    ids = [e["id"] for e in catalogue]
    assert len(ids) == len(set(ids)), "id en double dans le catalogue"
    for e in catalogue:
        p = HERE / e["src"]
        assert p.is_file(), f"source manquante: {e['src']}"
        with Image.open(p) as im:
            assert (im.width, im.height) == (e["w"], e["h"]), f"taille incohérente {e['id']}: {im.size} vs {(e['w'], e['h'])}"

    layout = build_layout(poke_layout, brasero_layout, dalle_layout, light_layout)
    ecrire_variantes_ambiance(catalogue)
    (HERE / "catalogue.json").write_text(json.dumps(catalogue, ensure_ascii=False, indent=1), encoding="utf-8")
    (HERE / "index.html").write_text(build_html(catalogue, layout, eau_bassins), encoding="utf-8")

    from collections import Counter
    counts = Counter(e["section"] for e in catalogue)
    print(f"catalogue: {len(catalogue)} pièces")
    for sec, n in counts.items():
        print(f"  {n:4d}  {sec}")
    print(f"PMU ignorés: {len(skipped)} {skipped[:5]}")
    print(f"Reverie Town décorations: {len(town)} (introuvables: {town_missing})")
    print(f"Autres objets Destiny: {len(autres)} (ignorés: {len(autres_skipped)} {autres_skipped[:3]})")
    print(f"Pièces .dir réduites (coherence d'echelle): {len(SCALED)}")
    for stem, ow, oh, nw, nh in SCALED:
        print(f"  {stem}: {ow}x{oh} -> {nw}x{nh}")
    print(f"layout pré-chargé: {len(layout)} objets ({len(poke_layout)} Pokémon PNJ, {len(brasero_layout)} braseros Sky Temple, {len(dalle_layout)} anneaux de dalles, {len(light_layout)} lumières)")
    print("OK : éditeur complet construit dans", HERE)


if __name__ == "__main__":
    main()

