#!/usr/bin/env python3
"""Validation ciblée du quiz de personnalité Destiny.

Contrôle, sans lancer PMDO :
  * 20 questions synchronisées en JSON, réponses de 2 à 5 choix ;
  * aucun compteur de progression dans les textes visibles ;
  * les 16 natures gagnent leur test ciblé ;
  * chaque starter conclu possède son ruban V4/aura V3 et le fond EoS temporaire ;
  * format binaire des DirSheet et alpha prémultiplié des sprites ;
  * présence du maintien/relâchement, du clic droit, du portrait et de la
    phrase finale dans le Lua.
"""
from __future__ import annotations

import io
import json
import re
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "game"
CONFIG = GAME / "Data/quiz_personnalite_config.json"
NATURES = GAME / "Data/quiz_personnalite_natures.json"
INIT = GAME / "Data/Script/destiny/ground/personality_test/init.lua"
DATA_LUA = GAME / "Data/Script/destiny/ground/personality_test/quiz_data.lua"
PARTICLE_DIR = GAME / "Content/Particle"
OBJECT_DIR = GAME / "Content/Object"

sys.path.insert(0, str(ROOT / "tools"))
import generer_quiz_destiny as gen  # noqa: E402

failures: list[str] = []


def check(condition: bool, message: str) -> None:
    print(("PASS " if condition else "FAIL ") + message)
    if not condition:
        failures.append(message)


def read_dirsheet(path: Path):
    data = path.read_bytes()
    (png_len,) = struct.unpack_from("<q", data, 0)
    if len(data) != 8 + png_len + 16:
        raise ValueError(f"{path.name}: longueur DirSheet incohérente")
    png = data[8:8 + png_len]
    trailer = struct.unpack_from("<iiii", data, 8 + png_len)
    with Image.open(io.BytesIO(png)) as im:
        atlas = im.copy()
    return atlas, trailer


def frame_alpha_sum(atlas: Image.Image, frame: int, tile_w: int, tile_h: int) -> int:
    cols = atlas.width // tile_w
    x = (frame % cols) * tile_w
    y = (frame // cols) * tile_h
    tile = atlas.crop((x, y, x + tile_w, y + tile_h)).convert("RGBA")
    return int(np.asarray(tile)[..., 3].sum())


def premultiplied_ok(atlas: Image.Image) -> bool:
    arr = np.asarray(atlas.convert("RGBA")).astype(np.int16)
    alpha = arr[..., 3]
    # Tolérance +1 pour les arrondis d'écriture PNG.
    return bool(np.all(arr[..., :3] <= alpha[..., None] + 1))


def visible_lua_without_comments(path: Path) -> str:
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("--"):
            continue
        out.append(line)
    return "\n".join(out)


def main() -> int:
    config = json.loads(CONFIG.read_text(encoding="utf-8-sig"))["Object"]
    natures_doc = json.loads(NATURES.read_text(encoding="utf-8-sig"))["Object"]
    questions = config.get("Questions", [])
    starters = {s["Id"]: s for s in config.get("Starters", [])}
    natures = [n for n in natures_doc.get("Natures", []) if n.get("Index") != -1]
    order = [n["NomEN"].lower() for n in natures]

    check(len(questions) == 20, f"20 questions ({len(questions)})")
    counts = [len(q.get("Choix", [])) for q in questions]
    check(all(2 <= c <= 5 for c in counts), f"réponses entre 2 et 5 choix : {counts}")
    check(2 in counts and 5 in counts, "au moins une question à 2 choix et une à 5 choix")

    question_texts = [q.get("Texte", "") for q in questions]
    choice_texts = [c.get("Texte", "") for q in questions for c in q.get("Choix", [])]
    check(max(map(len, question_texts), default=0) <= 65, "questions assez courtes pour la boîte PMDO")
    check(max(map(len, choice_texts), default=0) <= 55, "réponses assez courtes pour un menu à 5 choix")

    visible = "\n".join(question_texts + choice_texts)
    counter_re = re.compile(r"(?<!\d)(?:\(?\s*\d+\s*/\s*(?:15|20)\s*\)?)(?!\d)")
    check(counter_re.search(visible) is None, "aucun compteur dans les questions/réponses")

    check(len(natures) == 16, f"16 natures ({len(natures)})")
    check(all(n.get("DescriptionFR") for n in natures), "description FR pour chaque nature")

    report = gen.audit(order, random_runs=5000)
    check(report["questions"] == 20, "le générateur contient aussi 20 questions")
    check(all(report["test_cible_reussi"].values()), "chaque nature gagne son test ciblé")
    theoretical = report["score_max_theorique"]
    check(max(theoretical.values()) - min(theoretical.values()) <= 4,
          f"scores théoriques resserrés ({min(theoretical.values())}–{max(theoretical.values())})")

    json_texts = [(q["texte"], [(t, p) for t, p in q["choix"]]) for q in gen.QUESTIONS]
    config_texts = [
        (q["Texte"], [(c["Texte"], c["Points"]) for c in q["Choix"]])
        for q in questions
    ]
    check(json_texts == config_texts, "généateur et JSON synchronisés")

    mapping = {m["Nature"]: m["Starter"] for m in config.get("Mapping", [])}
    check(set(mapping) == set(order), "mapping complet des 16 natures")
    missing_assets = []
    needed_types = set()
    for starter_id in mapping.values():
        starter = starters.get(starter_id)
        if starter is None:
            missing_assets.append(f"starter absent: {starter_id}")
            continue
        asset_type = starter.get("EtoileType")
        needed_types.add(asset_type)
    check(not missing_assets, f"starters conclus et types d'étoile présents ({len(needed_types)} types)")

    specs = [(OBJECT_DIR / 'Quiz_Ruban_Fond_Aura_V5.dir', (320,240,0,97))]
    for asset_type in sorted(needed_types | {'Normal'}):
        specs += [(OBJECT_DIR / f'Quiz_Ruban_Forme_{asset_type}_V4.dir',(192,216,0,97)),
                  (OBJECT_DIR / f'Quiz_Etoile_Aura_{asset_type}_V3.dir',(320,240,0,96))]
    for path, expected in specs:
        try:
            im,trailer=read_dirsheet(path)
            w,h,_,count=expected
            check(trailer==expected and im.size==(w*8,h*((count+7)//8)), f'format V3 : {path.name}')
            check(premultiplied_ok(im), f'alpha prémultiplié : {path.name}')
            if 'Fond' in path.name:
                # Chaque pose du fond doit couvrir intégralement le canevas.
                check(all(frame_alpha_sum(im,i,w,h)==w*h*255 for i in range(count)), 'fond V3 opaque à toutes les poses')
            elif 'Forme' in path.name:
                check(frame_alpha_sum(im,0,w,h)==0 and all(frame_alpha_sum(im,i,w,h)>0 for i in range(1,count)), f'aucune pose vide intermédiaire : {path.name}')
        except Exception as exc:
            check(False,f'{path.name}: {exc}')
    for sound in ('Toucher','Souffle','Pret','Revelation'):
        check((GAME / f'Content/Sound/Battle/Destiny_Quiz_Etoile_{sound}_V3.ogg').is_file(), f'son V3 {sound}')

    init = INIT.read_text(encoding="utf-8")
    init_visible = visible_lua_without_comments(INIT)
    data_lua = DATA_LUA.read_text(encoding="utf-8")
    check("INPUT_RIGHT_MOUSE = 30" in init, "clic droit natif RightMouse (id 30)")
    check("GAME:IsInputDown" in init, "lecture du maintien frame par frame")
    check("MetaInputManager.MouseLoc" in init and "GraphicsManager.WindowZoom" in init,
          "point d'ancrage lu à la souris et converti en 320×240")
    check("RogueEssence.Menu.ScriptableMenu" in init and "UI:SetCustomMenu(hote)" in init,
          "menu scriptable mis à jour à chaque frame")
    check('Quiz_Ruban_Fond_Aura_V5' in init and 'Quiz_Etoile_Aura_' in init and 'Quiz_Ruban_Forme_' in init,
          'fond EoS, ruban V4 et aura V3')
    check('etat.charge>=420' in init and "etat.etape='attente';etat.charge=0;souffle(false)" in init,
          'maintien continu de sept secondes et reprise si relâchement anticipé')
    check('not brut or etat.secours' in init and 'etat.delai>=45' in init,
          'relâchement obligatoire après la lecture, avec respiration')
    check('SOUND:LoopBattleSE' in init and 'SOUND:FadeOutBattleSE' in init,
          'boucle sonore arrêtée avec fondu')
    check("UI:WaitShowBG" not in init and "UI:WaitHideBG" not in init,
          "la carte de base reste intacte ; fond temporaire contenu dans le menu")
    check("UI:TextPopUp" not in init,
          "aucune consigne ni symbole de souris en surimpression en bas")
    check("Relâche quand il scintille" in init,
          "la consigne maintien/relâchement est donnée dans le dialogue")
    check("Quelqu’un comme toi serait " in init, "phrase finale demandée")
    check("UI:SetSpeaker('', false, starter.espece, starter.forme" in init,
          "portrait du starter avant sa création")
    check("nom_colore_type(starter)" in init, "nom coloré selon le/les type(s)")
    check("UI:BeginChoiceMenu('('" not in init and 'UI:BeginChoiceMenu("("' not in init,
          "aucun préfixe compteur devant les questions")
    check(counter_re.search(init_visible) is None, "aucun compteur visible dans le Lua exécutable")
    check("calculer_nature(scores, historique)" in init, "départage par réponses récentes")
    check(data_lua.count("\n  { texte = ") == 20, "20 questions dans quiz_data.lua")

    combined = (init + data_lua + CONFIG.read_text(encoding="utf-8") +
                NATURES.read_text(encoding="utf-8"))
    check(('Hal'+'cyon') not in combined and "Remixed" not in combined,
          "aucune mention interdite dans les fichiers du quiz")

    if failures:
        print(f"\nÉCHEC : {len(failures)} contrôle(s)")
        return 1
    print("\nQuiz Destiny : validation complète réussie.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
