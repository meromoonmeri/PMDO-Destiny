"""Contrats statiques des plans procéduraux ; ne remplace pas un test en jeu."""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[2]
z = json.loads((R / 'game/Data/Zone/lost_wood.json').read_text(encoding='utf-8-sig'))['Object']
assert len(z['Segments']) == 2
# Le retour suit les mêmes profils dans l'ordre inverse, pas les mêmes tirages.
expected = [
    ('GridPathBranch', 4, 3, 3, 10),
    ('GridPathCircle', 4, 4, 3, 15),
    ('GridPathBranch', 4, 3, 4, 15),
    ('GridPathGrid', 4, 4, 3, 20),
]

def one(steps, typ):
    found = [s for s in steps if f'.{typ}`' in s['Value']['$type']]
    assert len(found) == 1, (typ, len(found))
    return found[0]

for segment_index, segment in enumerate(z['Segments']):
    assert len(segment['Floors']) == 4
    for floor_index, floor in enumerate(segment['Floors']):
        stage = floor_index if segment_index == 0 else 3 - floor_index
        path_type, x, y, wall, chance = expected[stage]
        steps = floor['GenSteps']
        grid = one(steps, 'InitGridPlanStep')['Value']
        path = one(steps, path_type)['Value']
        connections = one(steps, 'ConnectGridBranchStep')['Value']
        stairs = one(steps, 'FloorStairsStep')['Value']
        guard = one(steps, 'DetectIsolatedStairsStep')
        assert (grid['CellX'], grid['CellY'], grid['CellWall'], connections['ConnectPercent']) == (x, y, wall, chance)
        assert (grid['CellWidth'], grid['CellHeight'], grid['Wrap']) == (10, 8, False)
        assert sum('.GridPath' in s['Value']['$type'] for s in steps) == 1
        assert len(path['GenericRooms']['$values']) == 3 and path['RoomComponents'] and path['HallComponents']
        assert stairs['MinDistance'] == 3 and len(stairs['Entrances']) == len(stairs['Exits']) == 1
        assert stairs['Exits'][0]['Tile']['ID'] == ('stairs_go_up' if segment_index == 0 else 'stairs_go_down')
        script = one(steps, 'ScriptGenStep')
        assert script['Value']['Script'] == 'DestinyLostWoodRiviereEtLucioles'
        # L'ordre est donné par la priorité, pas par la position dans le JSON.
        assert tuple(script['Key']['str']) < tuple(guard['Key']['str'])
        for step in steps:
            typ = step['Value']['$type']
            if any(x in typ for x in ('BlobWaterStep`', 'PerlinWaterStep`', 'EraseIsolatedStep`', 'DropDiagonalBlockStep`')):
                assert tuple(step['Key']['str']) < tuple(guard['Key']['str'])
        if stage == 2:
            assert any('GuardSealStep`' in x['Value']['$type'] for x in steps)
            assert any('DetectTileStep`' in x['Value']['$type'] for x in steps)
terrain = json.loads((R / 'game/Data/Terrain/lost_wood_grass.json').read_text(encoding='utf-8-sig'))['Object']
assert terrain['BlockType'] == 0
print('PASS : 8 profils, retour inversé, escaliers, priorités et herbes passables (contrôle statique).')
