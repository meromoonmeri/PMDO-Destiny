#!/usr/bin/env python3
"""Contrat des dialogues courts et du lancement direct des 18 duels."""
import hashlib
import io
import json
import re
import struct
from PIL import Image
from pathlib import Path
from executer_lua import run

ROOT = Path(__file__).resolve().parents[2]


def main():
    plans = json.loads((ROOT / 'tools/cinematiques_kingambit/Plans.json').read_text(encoding='utf-8'))
    generated = (ROOT / 'game/Data/Script/destiny/dojo_kingambit_plans.lua').read_text(encoding='utf-8')
    assert len(plans) == 18
    for plan in plans.values():
        assert re.fullmatch(r'#[0-9a-fA-F]{6}', plan['teinte'])
        assert 'couleur=' + json.dumps(plan['teinte']) in generated
        for field in ('accueil', 'replique'):
            text = plan[field]
            assert len(text) < 200
            assert json.dumps(text, ensure_ascii=False) in generated
            assert 'quand vous êtes prêts' not in text.lower()
        assert plan['replique'].endswith('!')
    # Critère indépendant du générateur : aucun voile presque opaque.
    banks = json.loads((ROOT / 'tools/cinematiques_kingambit/Banques.json').read_text())
    for bank in banks[::3]:
        raw = (ROOT / 'game/Content/BG' / bank['path']).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == bank['sha256']
        size = struct.unpack_from('<q', raw)[0]
        atlas = Image.open(io.BytesIO(raw[8:8+size])).convert('RGBA')
        for index in range(16):
            x, y = index % 4 * 384, index // 4 * 288
            frame = atlas.crop((x, y, x+384, y+288))
            alpha = frame.getchannel('A')
            if index in (0, 15):
                assert alpha.getbbox() is None
            assert alpha.getpixel((192, 230)) <= 36, bank['path']
            assert sum(count for level, count in enumerate(alpha.histogram()) if level > 64) < 384*288*.08
    # Les autres interlocuteurs du dojo utilisent la surcharge acteur de PMDO,
    # qui colore nativement le nom (GroundChar.GetDisplayName).
    for rel in ('dojo_kingambit_entrainement.lua', 'ground/dojo_ossatueur/init.lua', 'ground/ledian_dojo/init.lua'):
        source = (ROOT / 'game/Data/Script/destiny' / rel).read_text(encoding='utf-8')
        for name in re.findall(r'UI:SetSpeaker\(([^)]+)\)', source):
            assert name in ('maitre', 'chara'), (rel, name)
    music = ROOT / 'game/Content/Music/Boss Battle!.ogg'
    data = music.read_bytes()
    assert data.startswith(b'OggS')
    assert b'TITLE=Boss Battle!' in data
    assert b'Explorers of Sky' in data
    run(Path(__file__).with_suffix('.lua'), ROOT)
    print('PASS 18 dialogues source/Lua cohérents, 18 nappes translucides sans noir, piste EoS existante et duel direct.')


if __name__ == '__main__':
    main()
