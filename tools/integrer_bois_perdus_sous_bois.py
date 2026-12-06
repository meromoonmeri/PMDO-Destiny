"""Conversion reproductible du pack DTEF valide. Aucun ancien asset supprime."""
from pathlib import Path
import json, tempfile, shutil
import exporter_bois_perdus_fleurs as exporter
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'art/source/bois_perdus_sous_bois'

def main():
    for variant,bank in [('SousBois','BoisPerdusSousBois'),('Sentiers','BoisPerdusSentiers')]:
        exporter.BANK=bank
        with tempfile.TemporaryDirectory() as tmp:
            exporter.export(SOURCE/f'DTEF/MystifyingForest_{variant}',tmp,SOURCE/'avant/AutoTile')
            shutil.copyfile(Path(tmp)/f'game/Content/Tile/{bank}.tile',ROOT/f'game/Content/Tile/{bank}.tile')
            for kind in (('floor','wall','secondary') if variant=='SousBois' else ('floor',)):
                doc=json.loads((Path(tmp)/f'game/Data/AutoTile/lost_wood_{kind}.json').read_text())
                doc['Object']['Name']={'DefaultText':f'Bois Perdus — {variant} ({kind})','LocalTexts':{}}
                doc['Object']['Comment']='Pack SousBois/Sentiers valide par Kaori. Sol adapte par code ; eau, parois et animations canoniques MystifyingForest conservees. Sources et provenance : art/source/bois_perdus_sous_bois/. Ancienne version florale conservee.'
                name=f'lost_wood_{kind}' if variant=='SousBois' else 'lost_wood_sentiers'
                (ROOT/f'game/Data/AutoTile/{name}.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
    idx=ROOT/'game/Data/AutoTile/index.idx';doc=json.loads(idx.read_text())
    for name in ('lost_wood_floor','lost_wood_wall','lost_wood_secondary','lost_wood_sentiers'):
        obj=json.loads((ROOT/f'game/Data/AutoTile/{name}.json').read_text())['Object']
        doc['Object'][name]={'Name':obj['Name'],'Released':True,'Comment':obj['Comment'],'SortOrder':0}
    idx.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
    print('PASS : pack approuve converti en deux banques natives, quatre autotiles et index ; anciens assets conserves.')
if __name__=='__main__':main()
