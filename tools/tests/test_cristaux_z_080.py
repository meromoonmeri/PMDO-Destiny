#!/usr/bin/env python3
"""Contrôle les cristaux Z, sans confondre ressources et mécanique jouable."""
from pathlib import Path
import json, struct
R=Path(__file__).resolve().parents[2]
def obj(path):return json.loads((R/path).read_text(encoding='utf-8-sig'))['Object']
rows=json.loads((R/'docs/regles-capacites-z-080.json').read_text(encoding='utf8'));idx=obj('base/Data/Item/index.idx')
assert len(rows)==35 and len({r['crystal'] for r in rows})==35
for r in rows:
    item=obj('base/Data/Item/'+r['crystal']+'.json');summary=idx[r['crystal']]
    assert not item['Released'] and not summary['Released']
    assert item['Name']==summary['Name'] and item['Name']['LocalTexts']['fr']==r['crystal_name_fr']
    assert item['Icon']==summary['Icon'] and item['UsageType']==summary['UsageType']==0
    assert item['MaxStack']==summary['MaxStack'] and item['SortCategory']==summary['SortOrder']
    assert item['CannotDrop']==summary['CannotDrop'] and item['BagEffect']==summary['BagEffect']
    assert {v['$type'].split(', ')[0] for v in item['ItemStates']}=={v['type'] for v in summary['States']}=={'PMDC.Dungeon.EquipState','PMDC.Dungeon.HeldState'}
    assert not any(item[k] for k in ('OnEquips','OnRefresh','BeforeActions','OnActions','BeforeBeingHits','AfterBeingHits'))
    assert (R/'base/Content/Item'/(item['Sprite']+'.dir')).is_file(),item['Sprite']
print('OK : 35 cristaux Z équipables, fiches et index synchronisés ; activation et acquisition absentes.')
