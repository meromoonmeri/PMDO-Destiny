#!/usr/bin/env python3
"""Recuit moteur des PNJ Marché noir — réimplémentation de référence
(d'après docs/POLISH_MARCHE_102.md §8/§9/§10).

Lit la disposition exportée par l'éditeur 8124 et :
- associe chaque Pokémon PNJ à un MapChar de reverie_marche_noir.rsground
  (priorité : nom extra.npc > espèce unique > position la plus proche) ;
- écrit Direction / serializationDir quand l'éditeur a fixé extra.pdir
  (sinon la direction du ground est conservée) ;
- crée les MapChars manquants pour les items entité (extra.entite) en
  clonant un MapChar existant — seules EntName, Data.BaseForm.Species,
  serializationLoc et Direction/serializationDir sont modifiés ;
- régénère game/Data/Script/destiny/marche_pnj_data.lua (une entrée par
  MapChar : animation Idle par défaut, surchargeée par les choix de
  l'éditeur via panim/pemote ; lue par souterrain_scene.lua, carte k==2).

Déclenché automatiquement par le serveur 8124 après chaque
POST /api/disposition. Sauvegarde horodatée du .rsground avant écriture.
Usage CLI : python3 appliquer_pnj_marche.py [--dry-run] [disposition.json]
"""
import copy
import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
GROUND = ROOT / "game" / "Data" / "Ground" / "reverie_marche_noir.rsground"
LUA_OUT = ROOT / "game" / "Data" / "Script" / "destiny" / "marche_pnj_data.lua"
DISPO = HERE / "disposition_validee_8124.json"


def _species(item):
    if item.get("espece"):
        return item["espece"]
    ex = item.get("extra") or {}
    if ex.get("espece"):
        return ex["espece"]
    return (item.get("id") or "").replace("pokemon_", "").replace("_sleep", "")


def _anim_engine(panim):
    return {"Idle": "Idle", "Sleep": "Sleep", "Pose fixe": ""}.get(panim, "Idle")


def _lua_str(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def recuire(payload, dry_run=False):
    items = payload.get("items") or []
    pnj_items = []
    for it in items:
        if str(it.get("id") or "").startswith("pokemon_") or it.get("fichier_sprite"):
            ex = it.get("extra") or {}
            pnj_items.append({
                "raw": it,
                "id": it.get("id"),
                "espece": _species(it),
                "npc": it.get("npc") or ex.get("npc"),
                "entite": bool(it.get("entite") or ex.get("entite")),
                "panim": ex.get("panim") or it.get("animation"),
                "pemote": ex.get("pemote") or it.get("emote") or "",
                "pdir": next((v for v in (ex.get("pdir"), it.get("pdir"),
                                          it.get("dir"), it.get("direction"))
                             if isinstance(v, int)), None),
                "x": it.get("x"), "y": it.get("y"),
                "w": it.get("w") or 32, "h": it.get("h") or 32,
            })

    ground = json.loads(GROUND.read_text(encoding="utf-8"))
    chars = ground["Object"]["Entities"][0]["MapChars"]
    par_nom: dict[str, list] = {}
    for c in chars:
        par_nom.setdefault(c.get("EntName"), []).append(c)
    assoc = {}   # id(MapChar) -> choix éditeur
    used = set()
    crees = []

    def center(it):
        return ((it["x"] or 0) + (it["w"] or 32) / 2, (it["y"] or 0) + (it["h"] or 32) / 2)

    for it in pnj_items:
        cible = None
        if it["npc"] and it["npc"] in par_nom:
            # Homonymes possibles (ex. deux gastly) : le plus proche de
            # l'item éditeur, jamais un choix arbitraire du dict.
            libres = [c for c in par_nom[it["npc"]] if id(c) not in used]
            if len(libres) == 1:
                cible = libres[0]
            elif len(libres) > 1 and it["x"] is not None:
                cx, cy = center(it)
                cible = min(libres, key=lambda c: (c["serializationLoc"]["X"] - cx) ** 2
                            + (c["serializationLoc"]["Y"] - cy) ** 2)
        if cible is None:
            cands = [c for c in chars if id(c) not in used
                     and (c.get("Data") or {}).get("BaseForm", {}).get("Species") == it["espece"]]
            if len(cands) == 1:
                cible = cands[0]
            elif len(cands) > 1 and it["x"] is not None:
                cx, cy = center(it)
                cible = min(cands, key=lambda c: (c["serializationLoc"]["X"] - cx) ** 2
                            + (c["serializationLoc"]["Y"] - cy) ** 2)
        if cible is None and it["entite"] and it["npc"]:
            modele = copy.deepcopy(chars[0])
            cx, cy = center(it)
            modele["EntName"] = it["npc"]
            modele["Data"]["BaseForm"]["Species"] = it["espece"]
            modele["serializationLoc"] = {"X": int(round(cx)), "Y": int(round(cy))}
            pdir = it["pdir"] if it["pdir"] is not None else 0
            modele["Direction"] = pdir
            modele["serializationDir"] = pdir
            chars.append(modele)
            par_nom.setdefault(it["npc"], []).append(modele)
            cible = modele
            crees.append(it["npc"])
        if cible is not None:
            used.add(id(cible))
            assoc[id(cible)] = it
            if it["pdir"] is not None:
                cible["Direction"] = it["pdir"]
                cible["serializationDir"] = it["pdir"]

    lignes = [
        "-- Produit par appliquer_pnj_marche.py — NE PAS ÉDITER À LA MAIN",
        "-- Animation / emote / direction des PNJ choisies dans l'éditeur Marché noir.",
        "-- Appliqué par souterrain_scene.lua (m.Init, carte k==2).",
        "return {",
    ]
    for c in chars:
        it = assoc.get(id(c))
        anim = _anim_engine(it["panim"]) if it and it.get("panim") else "Idle"
        emote = (it or {}).get("pemote") or ""
        lignes.append(f'  {{ ent = {_lua_str(c["EntName"])}, anim = {_lua_str(anim)}, '
                      f'emote = {_lua_str(emote)}, dir = {int(c.get("Direction") or 0)} }},')
    lignes.append("}")
    lua_txt = "\n".join(lignes) + "\n"

    res = {
        "pnj": True,
        "associes": [c["EntName"] for c in chars if id(c) in assoc],
        "crees": crees,
        "lua_entrees": len(chars),
        "dry_run": dry_run,
    }
    if dry_run:
        res["lua_apercu"] = lua_txt
        return res

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    bak = HERE / "runtime" / f"reverie_marche_noir.rsground.bak-avant-recuit-pnj-{ts}"
    bak.parent.mkdir(parents=True, exist_ok=True)
    shutil_copy = GROUND.read_bytes()
    bak.write_bytes(shutil_copy)
    GROUND.write_text(json.dumps(ground, ensure_ascii=False, separators=(",", ":")),
                      encoding="utf-8")
    LUA_OUT.write_text(lua_txt, encoding="utf-8")
    res["sauvegarde_ground"] = str(bak)
    return res


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    path = Path(args[0]) if args else DISPO
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    res = recuire(payload, dry_run=dry)
    print(json.dumps(res, ensure_ascii=False, indent=1)[:3000])


if __name__ == "__main__":
    main()
