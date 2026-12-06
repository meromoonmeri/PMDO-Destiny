#!/usr/bin/env python3
"""Contrat des dialogues courts et du lancement direct des 18 duels."""
import json
from pathlib import Path
from executer_lua import run

ROOT = Path(__file__).resolve().parents[2]


def main():
    plans = json.loads((ROOT / 'tools/cinematiques_kingambit/Plans.json').read_text(encoding='utf-8'))
    generated = (ROOT / 'game/Data/Script/destiny/dojo_kingambit_plans.lua').read_text(encoding='utf-8')
    assert len(plans) == 18
    for plan in plans.values():
        for field in ('noir', 'replique'):
            text = plan[field]
            assert len(text) < 200
            assert json.dumps(text, ensure_ascii=False) in generated
            assert 'quand vous êtes prêts' not in text.lower()
        assert plan['replique'].endswith('!')
    music = ROOT / 'game/Content/Music/Boss Battle!.ogg'
    data = music.read_bytes()
    assert data.startswith(b'OggS')
    assert b'TITLE=Boss Battle!' in data
    assert b'Explorers of Sky' in data
    run(Path(__file__).with_suffix('.lua'), ROOT)
    print('PASS 18 dialogues source/Lua cohérents, piste EoS existante et duel direct.')


if __name__ == '__main__':
    main()
