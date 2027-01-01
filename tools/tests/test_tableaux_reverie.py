#!/usr/bin/env python3
"""Tableaux et cycle de mission : contrôles et tests Lua quand disponibles."""
from pathlib import Path
import shutil,subprocess,sys
R=Path(__file__).resolve().parents[2];root=R/'game/Data/Script/destiny';city=(root/'ground/WaterfallVillageCapital/init.lua').read_text(encoding='utf8');dev=(root/'ground/WaterfallVillageCapital_Dev/init.lua').read_text(encoding='utf8');assert city==dev
for s in ["installer_une_porte(map, 'TableauReverieNord', 144, 400, 56, 48)","installer_une_porte(map, 'TableauReverieCentre', 400, 1512, 48, 56)","function ville.TableauReverieNord_Action",'missions_reverie.OuvrirTableau()',"mission.Etat == 'en_cours' then dests[mission.Zone] = true"]:assert s in city,s
m=(root/'missions_reverie.lua').read_text(encoding='utf8');z=(root/'zone/lost_wood/init.lua').read_text(encoding='utf8');c=(root/'missions_quotidiennes.lua').read_text(encoding='utf8')
for s in ['function missions.Jour()', 'function missions.Accepter(slot)', 'function missions.Completer(zone, reussi)', 'function missions.NotifierRetour()', 'function missions.Verifier()', 'function missions.Reclamer()', 'function missions.LireRegles()', 'm.Zone = m.Donjon']:assert s in m,s
for s in ['function M.Verifier(board_id)', 'function M.Reclamer(board_id)', 'GAME:AddToPlayerMoney(poke)', 'd.Missions[cle]', "cle = 'Reverie'"]:assert s in c,s
assert "GAME:DungeonUnlocked('lost_wood')" in city
assert "missions_reverie.Completer('lost_wood', result == RogueEssence.Data.GameProgress.ResultType.Cleared)" in z
from executer_lua import run
for test in ['test_tableaux_reverie.lua','test_e2_reverie.lua','test_tableau_et_maison.lua','test_porte_falaise.lua']:
 run(R/'tools/tests'/test,R)
subprocess.run([sys.executable,str(R/'tools/tests/test_maison_structure.py')],check=True)
print('Tableaux et mission quotidienne : vérifications structurelles OK ; test en jeu nécessaire.')
