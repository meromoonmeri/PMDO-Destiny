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
    """Recoloration simple du tapis vert 96×40 (Halcyon, halcyon_metano_06)
    aux couleurs dominantes des 3 stands du Marché noir (Ectoplasma violet,
    Corboss bleu, Mimikyu doré) : même image à taille native 96×40, seule la
    teinte est tournée vers la couleur du stand (aucun élargissement)."""
    valide_cat = {e["id"]: e for e in json.loads((VALIDE_ED / "catalogue.json").read_text(encoding="utf-8"))}
    stands = [("ectoplasma", "Ectoplasma", "violet"), ("corboss", "Corboss", "bleu"),
              ("mimiqui", "Mimikyu", "doré")]
    stand_hue = {slug: _dominant_hue(Image.open(VALIDE_ED / valide_cat[f"{slug}_stand"]["src"]).convert("RGBA"))
                 for slug, _, _ in stands}
    hsrc = valide_cat["halcyon_metano_06"]["src"]
    source_dir = f"version-validee-ambiances-vides/editeur/{hsrc}"
    base_im = Image.open(VALIDE_ED / hsrc).convert("RGBA")
    base_hue = _dominant_hue(base_im)
    entries = []
    for slug, stand_nom, couleur in stands:
        delta = (stand_hue[slug] - base_hue) % 360
        im = _hue_rotate(base_im, delta)
        im.save(ASSETS / "mobilier" / "marche-noir" / f"tapis_assorti_{slug}_halcyonvert.png", optimize=True)
        entries.append({
            "id": f"tapis_assorti_{slug}_halcyonvert",
            "name": f"Tapis vert 96×40 du stand {stand_nom} ({couleur})",
            "section": "Marché noir — tapis assortis aux stands",
            "src": f"assets/mobilier/marche-noir/tapis_assorti_{slug}_halcyonvert.png",
            "w": im.width, "h": im.height, "type": "meuble", "col": None, "mode": "sol",
            "source_dir": source_dir,
            "note": (f"Recoloration simple du tapis vert 96×40 (Halcyon "
                     f"halcyon_metano_06, taille native, sans élargissement) teintée "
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
    rep("Nouvelle map isolée 672 × 448 (grille 8 px) · mobilier récupéré de la dernière version PMDO Destiny 0.9.9 (Marché noir) et d’Halcyon (Café Métano). Cliquez un meuble dans la palette, puis cliquez la map pour le poser. Glissez les meubles pour les déplacer.",
        "Map validée 672 × 448 (grille 8 px) · <b>400+ pièces plaçables</b> : Marché noir Destiny 0.9.9, Halcyon Café Métano, banques PMU Destiny (objets .dir) et sprites Pokémon des PNJ avec leur collision. Cliquez une pièce dans la palette (recherche disponible), puis cliquez la map pour la poser.", label="header p")
    rep("  footer{padding:8px 16px;",
        "  #paletteSearch{width:100%;padding:8px 10px;margin:2px 0 10px;background:#171310;color:var(--txt);border:1px solid var(--line);border-radius:8px;font-size:13px}\n"
        "  .coll{position:absolute;border:2px solid rgba(255,59,48,.95);background:rgba(255,59,48,.18);pointer-events:none;z-index:5000}\n"
        "  .coll.poke{border-color:#00e5ff;background:rgba(0,229,255,.15)}\n"
        "  footer{padding:8px 16px;", label="css")
    rep('<p class="hint">Le layout d’origine du Marché noir est pré-chargé : déplacez ou supprimez librement, puis ajoutez les pièces Halcyon. <b>Échap</b> annule la pose en cours.</p>',
        '<p class="hint">Layout d’origine + Pokémon PNJ pré-chargés : déplacez-les librement. Cherchez dans la palette (« tapis », « comptoir », « mob 012 », un nom Pokémon…). Rectangle <b>rouge</b> = collision du meuble, <b>cyan</b> = collision du Pokémon. Les objets suivent des <b>calques logiques</b> (tapis sous les meubles, lumières au-dessus ; tri par profondeur) — boutons <b>Calque ↑/↓</b> pour forcer. <b>Échap</b> annule la pose en cours.</p>', label="hint")
    rep('<div id="paletteBody"></div>',
        '<input id="paletteSearch" type="search" placeholder="Rechercher : tapis, comptoir, caisse, table, mob 012, gengar…"><div id="paletteBody"></div>', label="search input")
    rep('<label class="chk"><input type="checkbox" id="gridChk" checked> Grille</label>',
        '<label class="chk"><input type="checkbox" id="gridChk" checked> Grille</label>\n      <label class="chk"><input type="checkbox" id="collChk" checked> Collisions</label>', label="collChk")
    rep("<span>Meubles posés : <b id=\"count\">0</b></span>", "<span>Objets posés : <b id=\"count\">0</b></span>", label="count label")
    html = re.sub(r"<footer>.*?</footer>",
                  "<footer><b>Éditeur complet (construit par construire_editeur_complet.py)</b> — Marché noir : éléments Destiny 0.9.9 du dépôt ; "
                  "Halcyon : Café Métano ; <b>PMU : objets indépendants <code>game/Content/Object/Guilde_PMU_*.dir</code> et "
                  "<code>Guilde_Imm_pmu_*.dir</code> de Destiny (banques PMU converties), décodés et recadrés au contenu</b> ; "
                  "ancien tapis central extrait du calque Sol de l’ancien ground ; Pokémon : poses de face des sprites des PNJ "
                  "(<code>Content/Chara</code>), pré-placés à leur position v1 avec leur collider réel (16×16, marchands 16×48). "
                  "Les collisions des meubles PMU sont proposées automatiquement (bande basse ; aucune pour tapis/décors muraux) : "
                  "indicatives, à ajuster à l’intégration. L’export JSON donne, par objet : coordonnées natives, collision monde en px "
                  "(<code>collision</code>), et pour les Pokémon l’espèce, le n° Pokédex, le <code>collider</code> et le nom de PNJ si pré-placé. "
                  "Objets de Réverie Town (décorations des grounds de la capitale et des falaises) et autres .dir Destiny (Guilde hors PMU, Quiz, effets) inclus au catalogue. <b>Calques logiques</b> : sol (tapis, décors de sol, ciels) toujours sous les meubles, premier plan (bandeaux « over », lumières/effets) au-dessus, objets et Pokémon triés par profondeur (bas de l'objet devant) ; boutons <b>Calque ↑/↓</b> pour forcer le calque d'un objet (exporté en <code>layer</code>). L'eau de la salle est un <b>calque séparé</b> (« eau », entre le sol et les objets) : le fond de map est <b>sans eau</b> et l'animation est celle de la <b>source du dojo Kingambit</b> (tuiles 8×8 natives, 5 frames × 150 ms), calée sur les deux bassins de la salle. Les objets sont teintés par ambiance avec les <b>gains canoniques</b> du générateur de maps validé (variantes pré-teintées `assets/amb/`, aucun filtre CSS approximatif). Cliquer un objet déjà posé avec une pièce armée pose la nouvelle pièce <b>par-dessus</b> (premier plan). <b>Non testé en jeu.</b> Aucun token n’est utilisé ni stocké.</footer>",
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
        "function defLayout(){ return DEFAULT_LAYOUT.map(([id,x,y,extra])=>({id,x,y,flip:false,extra:extra||null})); }", label="defLayout")
    rep("function mkItem(id,x,y,flip){ const d=DEFS[id]; return {uid:uidSeq++,id,x,y,flip:!!flip,z:++maxZ,w:d.w,h:d.h}; }",
        "function mkItem(id,x,y,flip,extra){ const d=DEFS[id]; const it={uid:uidSeq++,id,x,y,flip:!!flip,z:++maxZ,w:d.w,h:d.h}; if(extra)it.extra=extra; return it; }", label="mkItem")
    rep('function saveLS(){ try{ localStorage.setItem("marcheNoirEditorV1",JSON.stringify({ambiance,items:items.map(({id,x,y,flip,z})=>({id,x,y,flip,z}))})); }catch(e){} }',
        'function saveLS(){ try{ const payload=JSON.stringify({ambiance,items:items.map(({id,x,y,flip,z,extra})=>({id,x,y,flip,z,...(extra?{extra}:{})}))}); localStorage.setItem("marcheNoirEditorV2Complet",payload); localStorage.setItem("marcheNoirEditorV1",payload); }catch(e){} }', label="saveLS")
    rep('function loadLS(){ try{ const s=JSON.parse(localStorage.getItem("marcheNoirEditorV1")); if(s&&Array.isArray(s.items)){ ambiance=s.ambiance||"jour"; maxZ=0; uidSeq=1; items=s.items.filter(i=>DEFS[i.id]).map(i=>{const it=mkItem(i.id,i.x,i.y,i.flip); it.z=i.z||++maxZ; maxZ=Math.max(maxZ,it.z); return it;}); return true; } }catch(e){} return false; }',
        'function loadLS(){ try{ const raw=localStorage.getItem("marcheNoirEditorV2Complet")||localStorage.getItem("marcheNoirEditorV1"); const s=JSON.parse(raw); if(s&&Array.isArray(s.items)){ ambiance=s.ambiance||"jour"; maxZ=0; uidSeq=1; items=s.items.filter(i=>DEFS[i.id]).map(i=>{const it=mkItem(i.id,i.x,i.y,i.flip,i.extra||null); it.z=i.z||++maxZ; maxZ=Math.max(maxZ,it.z); return it;}); return true; } }catch(e){} return false; }', label="loadLS")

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
function collRect(it,d){
  let r=null;
  if(d.type==="pokemon"&&d.poke){ r={x:Math.round((it.w-d.poke.w)/2),y:it.h-d.poke.h,w:d.poke.w,h:d.poke.h}; }
  else if(d.col){ r={x:d.col.x,y:d.col.y,w:d.col.w,h:d.col.h}; }
  if(r&&it.flip){ r={x:it.w-(r.x+r.w),y:r.y,w:r.w,h:r.h}; }
  return r;
}
function collWorld(it,d){ const r=collRect(it,d); return r?{x:it.x+r.x,y:it.y+r.y,w:r.w,h:r.h}:null; }
function srcAmb(d){ return d.src.replace("assets/","assets/amb/"+ambiance+"/"); }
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

    new_json = '''$("btnJSON").onclick=()=>{
  const out={source:"Editeur complet Marche noir — Marche noir Destiny 0.9.9 + Halcyon Cafe Metano + banques PMU Destiny (objets .dir) + sprites Pokemon des PNJ",map:{largeur:W,hauteur:H,grille:8,ambiance,fond_sans_eau:`assets/maps/reverie_marche_noir_${ambiance}_sans-eau.png`,eau:{calque:"eau",fichier:`assets/maps/calque_eau_kingambit_${ambiance}.png`,animation:"native source dojo Kingambit (tuiles 8x8, 5 frames x 150 ms)",bassins:EAU_BASSINS}},items:drawOrder().map(i=>{ const d=DEFS[i.id]; const cw=collWorld(i,d); const o={nom:d.name,id:d.id,type:d.type||"meuble",fichier:d.src.replace("assets/mobilier/",""),fichier_complet:d.src,section:d.section,x:i.x,y:i.y,largeur:i.w,hauteur:i.h,retourne:i.flip,z:i.z,layer:LAYERS[layerOf(i)],collision:cw?{x:cw.x,y:cw.y,largeur:cw.w,hauteur:cw.h}:null}; if(d.type==="pokemon"){ o.espece=d.espece||null; o.dex=d.dex||null; o.collider=cw; o.npc=(i.extra&&i.extra.npc)||null; } else if(i.extra&&i.extra.npc){ o.npc=i.extra.npc; } return o; })};
  const a=document.createElement("a"); a.href=URL.createObjectURL(new Blob([JSON.stringify(out,null,1)],{type:"application/json"})); a.download="placements_marche_noir.json"; a.click(); URL.revokeObjectURL(a.href);
  setMsg(`JSON exporté : ${out.items.length} objets (coordonnées natives + collisions monde en px).`);
};'''
    html, n = re.subn(r'\$\("btnJSON"\)\.onclick=\(\)=>\{.*?\n\};', lambda m: new_json, html, count=1, flags=re.S)
    assert n == 1, "patch btnJSON"

    rep('  cx.filter="none";',
        '  if(!_eauDone){ cx.drawImage(await loadImg(`assets/maps/calque_eau_kingambit_${ambiance}.png`),0,0); _eauDone=true; } // aucun objet au-dessus du sol : calque eau en dernier\n'
        '  cx.filter="none";\n'
        '  if($("collChk")&&$("collChk").checked){ for(const it of items){ const cw=collWorld(it,DEFS[it.id]); if(cw){ cx.strokeStyle=DEFS[it.id].type==="pokemon"?"#00e5ff":"#ff3b30"; cx.lineWidth=2; cx.strokeRect(cw.x,cw.y,cw.w,cw.h); } } }',
        label="png collisions")

    # Calques logiques : sol (tapis, décors de sol, ciels) toujours sous les
    # objets ; premier plan (bandeaux over, overlays/lumières) au-dessus ;
    # entre les deux, tri par profondeur (bas de l'objet). Boutons Calque
    # ↑/↓ = forcer le calque d'un objet (extra.layer, sinon auto).
    rep("const sorted=[...items].sort((a,b)=>a.z-b.z);", "const sorted=drawOrder();", label="drawOrder renderItems")
    rep("for(const it of sorted){", "for(let _oi=0;_oi<sorted.length;_oi++){ const it=sorted[_oi];", label="renderItems index")
    rep("el.style.zIndex=it.z;", "el.style.zIndex=_oi;", label="renderItems zIndex")
    rep("for(const it of [...items].sort((a,b)=>a.z-b.z)){", "for(const it of drawOrder()){", label="drawOrder PNG")
    rep('<button id="btnFront">Devant</button>', '<button id="btnFront">Calque ↑</button>', label="btnFront label")
    rep('<button id="btnBack">Derrière</button>', '<button id="btnBack">Calque ↓</button>', label="btnBack label")
    rep('$("btnFront").onclick=()=>act(s=>{s.z=++maxZ;});',
        '$("btnFront").onclick=()=>act(s=>{ setLayer(s,Math.min(2,layerOf(s)+1)); });', label="btnFront handler")
    rep('$("btnBack").onclick=()=>act(s=>{ const min=Math.min(...items.map(i=>i.z)); s.z=min-1; });',
        '$("btnBack").onclick=()=>act(s=>{ setLayer(s,Math.max(0,layerOf(s)-1)); });', label="btnBack handler")

    # Eau : fond SANS eau + calque eau séparé (animation native de la source
    # du dojo Kingambit, tuiles 8x8, 5 frames x 150 ms), calé entre le sol
    # et les objets. Teintes canoniques par variantes pré-teintées
    # (assets/amb/), pose par-dessus les objets.
    rep('const FILTERS={jour:"none",aube:"sepia(0.22) saturate(1.08) brightness(1.02)",crepuscule:"sepia(0.5) saturate(1.3) hue-rotate(-14deg) brightness(0.97)",nuit:"brightness(0.6) saturate(0.8) sepia(0.3) hue-rotate(168deg)"};',
        'const FILTERS={jour:"none",aube:"none",crepuscule:"none",nuit:"none"}; // teinte canonique via variantes pré-teintées assets/amb/ (gains de appliquer_ambiances_eau.py)', label="FILTERS neutres")
    rep('  #mapImg{position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated;user-select:none;-webkit-user-drag:none}',
        '  #mapImg{position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated;user-select:none;-webkit-user-drag:none}\n'
        '  #waterImg{position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated;pointer-events:none;user-select:none;-webkit-user-drag:none}', label="CSS waterImg")
    rep('<div id="stage"><img id="mapImg" alt="Map du Marché noir">',
        '<div id="stage"><img id="mapImg" alt="Map du Marché noir"><img id="waterImg" alt="Calque eau animée (source du dojo Kingambit)">', label="stage waterImg")
    rep('const stage=$("stage"),mapImg=$("mapImg"),',
        'const stage=$("stage"),mapImg=$("mapImg"),waterImg=$("waterImg"),', label="const waterImg")
    rep('mapImg.src=`assets/maps/reverie_marche_noir_${ambiance}.png`;',
        'mapImg.src=`assets/maps/reverie_marche_noir_${ambiance}_sans-eau.png`; // fond sans eau\n'
        '  waterImg.src=`assets/maps/calque_eau_kingambit_${ambiance}.png`; // calque eau séparé : animation native Kingambit (5x150 ms)', label="map sans eau + calque eau")
    rep('  $("count").textContent=items.length;',
        '  if(waterImg) waterImg.style.zIndex=sorted.filter(i=>layerOf(i)===0).length; // calque eau : au-dessus du sol, sous les objets\n'
        '  $("count").textContent=items.length;', label="waterImg zIndex")
    rep('cx.drawImage(await loadImg(`assets/maps/reverie_marche_noir_${ambiance}.png`),0,0);',
        'cx.drawImage(await loadImg(`assets/maps/reverie_marche_noir_${ambiance}_sans-eau.png`),0,0);', label="PNG fond sans eau")
    rep('  for(const it of drawOrder()){\n    const im=await loadImg(DEFS[it.id].src);',
        '  let _eauDone=false;\n'
        '  for(const it of drawOrder()){\n'
        '    if(!_eauDone&&layerOf(it)>0){ cx.drawImage(await loadImg(`assets/maps/calque_eau_kingambit_${ambiance}.png`),0,0); _eauDone=true; } // calque eau entre sol et objets\n'
        '    const im=await loadImg(DEFS[it.id].src);', label="PNG calque eau")
    rep('el.innerHTML=`<img src="${d.src}"',
        'el.innerHTML=`<img src="${srcAmb(d)}"', label="renderItems srcAmb")
    rep('ghostImg.src=def.src;', 'ghostImg.src=srcAmb(def);', label="ghost srcAmb")
    rep('if(armedDef){ ghostImg.style.width=(armedDef.w*scale)+"px"; }',
        'if(armedDef){ ghostImg.style.width=(armedDef.w*scale)+"px"; ghostImg.src=srcAmb(armedDef); }', label="ghost refresh ambiance")
    rep('const im=await loadImg(DEFS[it.id].src);', 'const im=await loadImg(srcAmb(DEFS[it.id]));', label="PNG export srcAmb")
    rep('function startDrag(ev,it,el){',
        'function startDrag(ev,it,el){\n  if(armedDef) return; // pose en cours : laisser le clic atteindre la map (poser par-dessus)', label="startDrag guard")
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

    html = html.replace("400+ pièces plaçables", f"{len(catalogue)} pièces plaçables")
    return html


# ------------------------------------------------------------------------- main
def copy_existing_assets():
    for sub in ("maps", "mobilier/marche-noir", "mobilier/halcyon"):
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
    contour sombre/reflets de l'eau d'origine), puis la texture et le design
    de la source du dojo Kingambit sont récupérés par ÉCHANTILLONNAGE de ses
    tuiles natives 8x8 (aucun rééchantillonnage, aucun pixel interpolé) et
    replacés sur le layout des deux bassins sur un calque séparé.

    - Fond sans eau : assets/maps/reverie_marche_noir_<amb>_sans-eau.png
      (masque dilaté comblé par diffusion des pixels de roche voisins).
    - Calque eau : assets/maps/calque_eau_kingambit_<amb>.png (APNG
      transparent pleine map, silhouette = masque dilaté de 1 px). Chaque
      cellule 8x8 échantillonne la tuile Kingambit de la même région
      (filet pour la chute, bassin tourbillonnant pour le pool ;
      kingambit_dojo_source_eau.png, 5 frames x 150 ms du ground
      dojo_kingambit_sanctuaire), frames synchronisées comme dans le dojo.
      Teinte par ambiance = gains canoniques appliqués au calque seul.
    Retourne les boîtes px des deux bassins (pour le JSON de l'éditeur)."""
    amb_src = HERE.parent.parent / "version-validee-ambiances-vides" / "ambiances"
    src_path = ASSETS / "mobilier" / "dojo-kingambit" / "kingambit_dojo_source_eau.png"
    assert src_path.is_file(), f"source Kingambit absente: {src_path} (lancer kingambit_dojo_entries avant)"
    sim = Image.open(src_path)
    n_src = getattr(sim, "n_frames", 1)
    assert n_src == 5 and sim.size == (48, 88), f"source inattendue: {sim.size}, {n_src} frames"
    S = []
    for i in range(n_src):
        sim.seek(i)
        S.append(np.asarray(sim.convert("RGBA")).astype(int))
    S = np.stack(S)
    dur_ms = int(sim.info.get("duration", 150))
    sim.close()

    jour = Image.open(amb_src / "reverie_marche_noir_jour.png").convert("RGBA")
    W, H = jour.size
    a = np.asarray(jour).astype(int)
    R, G, B, AL = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
    win = np.zeros((H, W), bool)
    win[: int(0.24 * H), int(0.43 * W): int(0.57 * W)] = True
    mask = (B > R + 22) & (B >= G - 8) & (R < 165) & (AL > 127) & ~win
    mask[int(0.45 * H):, :] = False

    # Deux bassins = composantes des moitiés gauche/droite de la map.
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

    # Retrait de l'ancienne eau : masque dilaté de 3 px (bleu + contour).
    # Calque échantillonné : silhouette dilatée de 1 px seulement, pour
    # recouvrir le contour sombre sans déborder sur le rebord de roche.
    mask_remove = dilate(mask, 3)
    mask_water = dilate(mask, 1)
    bassins_water = []
    for x0, x1 in ((0, W // 2), (W // 2, W)):
        ys, xs = np.where(mask_water[:, x0:x1])
        bassins_water.append((int(xs.min()) + x0, int(ys.min()),
                              int(xs.max()) + x0, int(ys.max())))
    assert bassins_water == [(215, 24, 273, 131), (416, 23, 474, 131)], bassins_water

    def blue_cell(arr):
        return (arr[:, :, 2] > arr[:, :, 0] + 15) & (arr[:, :, 2] >= arr[:, :, 1] - 20) & (arr[:, :, 3] > 127)

    def filled_tile(f, sx, sy):
        """Tuile native 8x8 : seuls les pixels d'eau (B>=R-12) sont gardés,
        les autres (roche de la source) sont comblés par le pixel d'eau le
        plus proche dans la tuile — aucun pixel n'est interpolé ni déplacé
        hors de sa tuile (décalage horizontal local seulement, voir plus bas)."""
        t = S[f, sy * 8:(sy + 1) * 8, sx * 8:(sx + 1) * 8].copy()
        keep = (t[:, :, 3] > 127) & (t[:, :, 2] >= t[:, :, 0] - 12)
        if not keep.any():
            keep = t[:, :, 3] > 127
        out, known = t.copy(), keep.copy()
        for _ in range(8):
            if known.all():
                break
            nxt, nk = out.copy(), known.copy()
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                sh = np.roll(known, (dy, dx), axis=(0, 1))
                shp = np.roll(out, (dy, dx), axis=(0, 1))
                take = sh & ~known
                nxt[take] = shp[take]
                nk |= take
            out, known = nxt, nk
        out[:, :, 3] = 255
        return out

    tiles = {(f, sx, sy): filled_tile(f, sx, sy)
             for f in range(n_src) for sy in range(11) for sx in range(6)}
    cents = {}
    for sy in range(11):
        for sx in range(6):
            bm = blue_cell(S[0, sy * 8:(sy + 1) * 8, sx * 8:(sx + 1) * 8])
            ys, xs = np.where(bm)
            cents[(sx, sy)] = (float(xs.mean()), int(len(xs))) if len(xs) else (3.5, 0)

    def shifted(tile, dx):
        if dx == 0:
            return tile
        out = np.zeros_like(tile)
        if dx > 0:
            out[:, dx:] = tile[:, :8 - dx]
            out[:, :dx] = out[:, dx:dx + 1]
        else:
            out[:, :8 + dx] = tile[:, -dx:]
            out[:, 8 + dx:] = out[:, 7 + dx:8 + dx]
        return out

    yy = np.arange(H)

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

    layers = []
    for f in range(n_src):
        layer = np.zeros((H, W, 4), np.uint8)
        for (bx0, by0, bx1, by1) in bassins_water:
            cx0, cy0 = bx0 // 8, by0 // 8
            cx1, cy1 = bx1 // 8, by1 // 8
            widths = mask_water[by0:by1 + 1, bx0:bx1 + 1].sum(axis=1)
            pool_rows = np.where(widths >= 24)[0]
            pool_top_cell = cy0 + (int(pool_rows.min()) // 8 if len(pool_rows) else (by1 - by0) - 24)
            for cy in range(cy0, cy1 + 1):
                for cx in range(cx0, cx1 + 1):
                    cm = mask_water[cy * 8:(cy + 1) * 8, cx * 8:(cx + 1) * 8]
                    if not cm.any():
                        continue
                    tys, txs = np.where(cm)
                    tcx = float(txs.mean())
                    if cy < pool_top_cell:
                        rel = (cy - cy0) / max(1, pool_top_cell - cy0)
                        sy = int(min(7, rel * 8))
                        best = None
                        for sx in range(3):
                            scx, cnt = cents[(sx, sy)]
                            if not cnt:
                                continue
                            dx = max(-4, min(4, int(round(tcx - scx))))
                            score = abs(scx + dx - tcx) + (0 if cnt >= 16 else 2)
                            if best is None or score < best[0]:
                                best = (score, sx, dx)
                        sx, dx = (best[1], best[2]) if best else (1, 0)
                    else:
                        rx = (cx - cx0) / max(1, cx1 - cx0)
                        ry = (cy - pool_top_cell) / max(1, cy1 - pool_top_cell)
                        sx, sy = 2 + min(3, int(rx * 4)), 7 + min(3, int(ry * 4))
                        scx, cnt = cents[(sx, sy)]
                        dx = max(-3, min(3, int(round(tcx - scx)))) if cnt else 0
                    tile = shifted(tiles[(f, sx, sy)], dx)
                    sub = layer[cy * 8:(cy + 1) * 8, cx * 8:(cx + 1) * 8]
                    sub[cm] = tile[cm]
                    layer[cy * 8:(cy + 1) * 8, cx * 8:(cx + 1) * 8] = sub
        layers.append(layer)

    # Nettoyage des anciennes générations (APNG fond complet + banques
    # procédurales) pour ne pas servir un mélange de deux systèmes d'eau.
    for stale in (ASSETS / "maps").glob("*_eau-animee.png"):
        stale.unlink()
    for stale in HERE.parent.glob("tilesheet_eau_bassins*.tile"):
        stale.unlink()
    for stale_name in ("tilesheet_eau_bassins.png", "apercu_bassin_tilesheet.png"):
        (HERE.parent / stale_name).unlink(missing_ok=True)
    shutil.rmtree(ASSETS / "eau-generee", ignore_errors=True)  # essais générés abandonnés : texture Kingambit échantillonnée

    for amb, g in AMBIANCE_GAINS.items():
        base = Image.open(amb_src / f"reverie_marche_noir_{amb}.png").convert("RGBA")
        combler(np.asarray(base), mask_remove).save(ASSETS / "maps" / f"reverie_marche_noir_{amb}_sans-eau.png", optimize=True)
        base.close()
        frames = [Image.fromarray(_teinte_array(lay.astype(np.float32), g).astype(np.uint8), "RGBA")
                  for lay in layers]
        frames[0].save(ASSETS / "maps" / f"calque_eau_kingambit_{amb}.png", format="PNG",
                       save_all=True, append_images=frames[1:], duration=dur_ms, loop=0,
                       optimize=True)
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
                tinted[0].save(dest, format="PNG", save_all=True, append_images=tinted[1:],
                               duration=durs, loop=0, optimize=True)
            continue
        arr = np.asarray(src_im.convert("RGBA")).astype(np.float32)
        src_im.close()
        for amb, g in AMBIANCE_GAINS.items():
            dest = ASSETS / "amb" / amb / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(_teinte_array(arr, g).astype(np.uint8), "RGBA").save(dest, optimize=True)


def build_layout(poke_layout):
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
        town, town_stems, town_missing = reverie_town_entries(batch)
        autres, autres_skipped = destiny_autres_entries(batch, town_stems)
        poke, poke_layout = pokemon_entries(batch, tree_set)
    finally:
        batch.close()

    catalogue = existing_entries()
    ancien = ancien_tapis()
    if ancien:
        catalogue.append(ancien)
    catalogue += tapis_variants
    catalogue += dojo_entries
    catalogue += kingambit_entries
    catalogue += pmu
    catalogue += town
    catalogue += autres
    catalogue += poke

    # Eau : générée APRÈS kingambit_dojo_entries (elle compose ses tuiles
    # natives) — fond sans eau + calque eau Kingambit séparé par ambiance.
    eau_bassins = generer_eau_bassins()

    ids = [e["id"] for e in catalogue]
    assert len(ids) == len(set(ids)), "id en double dans le catalogue"
    for e in catalogue:
        p = HERE / e["src"]
        assert p.is_file(), f"source manquante: {e['src']}"
        with Image.open(p) as im:
            assert (im.width, im.height) == (e["w"], e["h"]), f"taille incohérente {e['id']}: {im.size} vs {(e['w'], e['h'])}"

    layout = build_layout(poke_layout)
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
    print(f"layout pré-chargé: {len(layout)} objets ({len(layout) - 12} Pokémon PNJ)")
    print("OK : éditeur complet construit dans", HERE)


if __name__ == "__main__":
    main()

