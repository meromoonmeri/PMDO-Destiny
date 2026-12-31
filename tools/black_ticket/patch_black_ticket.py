#!/usr/bin/env python3
"""Patch Black Ticket — monnaie du Marché Noir (implémentation du pack).

Sur le modèle de tools/objets_mega_z/generer.py (Cristaux Z) :
- fiche d'objet base/Data/Item/black_ticket.json (sac, empilable, prix 0)
  dérivée de food_apple (UseEvent vidé : aucun effet de nourriture) ;
- sprite au sol : banque .dir 14x14 Destiny_Black_Ticket (base + add-on),
  dessin pixel par pixel d'après le design produit du pack (ticket noir,
  bordure or, perforation, tronçon or, étoile blanche) ;
- glyphe de menu 11x11 dans text.font / text.zh-hans.font (base + add-on)
  au premier code PUA libre >= U+E380 (après les Cristaux Z U+E380-E3A2) ;
- index Data/Item/index.idx synchronisés (base + add-on).

Usage : python3 patch_black_ticket.py [--root RACINE] [--dry-run]
RACINE défaut : la racine du dépôt (parents[2] de ce script).
Sauvegardes .avant-black-ticket.bak à côté des fichiers modifiés.
"""
import argparse
import json
import sys
from copy import deepcopy
from pathlib import Path

from PIL import Image

BASE_ICON = 0xE0A0
OR = (217, 164, 65, 255)
NOIR = (12, 12, 18, 255)
BLANC = (255, 255, 240, 255)


def draw_bt(w, h):
    """Ticket noir pixel-art : bordure or, perforation, tronçon or, étoile."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    x0, x1 = 1, w - 2
    y0, y1 = (h - 8) // 2, (h - 8) // 2 + 7
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = NOIR
    for x in range(x0, x1 + 1):
        px[x, y0] = OR; px[x, y1] = OR
    for y in range(y0, y1 + 1):
        px[x0, y] = OR; px[x1, y] = OR
    perf = x1 - 3
    for x in range(perf + 1, x1):
        for y in range(y0 + 1, y1):
            px[x, y] = OR
    for y in range(y0 + 1, y1):
        if (y - y0) % 2 == 0:
            px[perf, y] = (0, 0, 0, 0)
    cy = (y0 + y1) // 2
    cx = (x0 + 1 + perf - 1) // 2
    r = min(cx - (x0 + 1), (perf - 1) - cx)
    if r >= 2:
        etoile = [(dx, dy) for dy in range(-2, 3) for dx in range(-(2 - abs(dy)), 3 - abs(dy))]
    elif r == 1:
        etoile = [(0, -2), (-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1), (0, 2)]
    else:
        etoile = [(0, 0)]
    for dx, dy in etoile:
        if x0 < cx + dx < perf and y0 < cy + dy < y1:
            px[cx + dx, cy + dy] = BLANC
    px[x0, cy] = (0, 0, 0, 0); px[x1, cy] = (0, 0, 0, 0)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    root = Path(args.root)
    sys.path.insert(0, str(root / "tools" / "icones_mega"))
    from generer_icones_mega import dirsheet, extend_font, parts_font, json_text

    bt14, bt11 = draw_bt(14, 14), draw_bt(11, 11)
    bank = dirsheet(bt14)

    base_font = (root / "base/Content/Font/text.font").read_bytes()
    addon_font_p = root / "addons/Mega_Stones_Reverie/Content/Font/text.font"
    addon_font = addon_font_p.read_bytes() if addon_font_p.exists() else None
    used = set(parts_font(base_font)[5])
    if addon_font:
        used |= set(parts_font(addon_font)[5])
    code = 0xE380
    while code in used:
        code += 1
    slot = code - BASE_ICON
    print(f"glyphe Black Ticket : U+{code:04X} (slot Icon {slot})")

    tpl = json.loads((root / "base/Data/Item/food_apple.json").read_text(encoding="utf-8-sig"))
    obj = tpl["Object"]
    obj["Name"] = {"DefaultText": "Black Ticket", "LocalTexts": {"fr": "Black Ticket"}}
    obj["Desc"] = {
        "DefaultText": "Currency of the Black Market. It pays for the goods and services of the shadow merchants.",
        "LocalTexts": {"fr": "Monnaie du Marché Noir. Elle paie les objets et les services des marchands de l'ombre."},
    }
    obj["Sprite"] = "Destiny_Black_Ticket"
    obj["Icon"] = slot
    obj["SortCategory"] = 1
    obj["Price"] = 0
    obj["Rarity"] = 0
    obj["MaxStack"] = 0
    obj["CannotDrop"] = True
    obj["BagEffect"] = False
    obj["ItemStates"] = []
    obj["GroundUseActions"] = []
    ua = deepcopy(obj.get("UseAction") or {})
    if isinstance(ua.get("UseEvent"), dict):
        ua["UseEvent"]["OnHits"] = []
        ua["UseEvent"]["OnActions"] = []
    obj["UseAction"] = ua
    item_raw = json_text(tpl, bom=True)

    summary = {"$type": "RogueEssence.Data.ItemEntrySummary, RogueEssence",
               "Icon": slot, "UsageType": 0, "States": []}

    def write(path, raw):
        if args.dry_run:
            print(f"[dry-run] écrirait {path} ({len(raw)} o)")
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists() and path.suffix in (".font", ".idx"):
            bak = path.with_name(path.name + ".avant-black-ticket.bak")
            if not bak.exists():
                bak.write_bytes(path.read_bytes())
        path.write_bytes(raw)
        print(f"écrit {path.relative_to(root)} ({len(raw)} o)")

    folders = [root / "base"]
    if (root / "addons/Mega_Stones_Reverie").exists():
        folders.append(root / "addons/Mega_Stones_Reverie")
    for folder in folders:
        write(folder / "Content/Item/Destiny_Black_Ticket.dir", bank)
        write(folder / "Data/Item/black_ticket.json", item_raw)
        idx_p = folder / "Data/Item/index.idx"
        idx = json.loads(idx_p.read_text(encoding="utf-8-sig"))
        idx["Object"]["black_ticket"] = summary
        write(idx_p, (json.dumps(idx, ensure_ascii=False, indent=2) + "\n").encode())
        for name in ("text.font", "text.zh-hans.font"):
            fp = folder / "Content/Font" / name
            if not fp.exists():
                print(f"police absente, sautée : {fp}")
                continue
            native, info = extend_font(fp.read_bytes(), {code: bt11})
            write(fp, native)
            print(f"  {fp.relative_to(root)} : glyphes {info['avant']} -> {info['apres']}")
    _prev = root / "artwork/icones/black_ticket_14x14_transparent.png"
    _prev.parent.mkdir(parents=True, exist_ok=True)
    bt14.resize((14 * 12, 14 * 12), Image.NEAREST).save(_prev)
    print("aperçu 14x14 réproduit dans artwork/icones/")


if __name__ == "__main__":
    main()
