#!/usr/bin/env python3
"""Contrôles structurels de l'animation Méga et de sa distribution."""
from pathlib import Path
import struct
R = Path(__file__).resolve().parents[2]
script = (R/'game/Data/Script/destiny/mega_animation_080.lua').read_text(encoding='utf-8')
menu = (R/'game/Data/Script/destiny/source_menu.lua').read_text(encoding='utf-8')
for path in ('destiny_clairiere_source_lumineuse', 'destiny_source_irisee'):
    s=(R/f'game/Data/Script/destiny/ground/{path}/init.lua').read_text(encoding='utf-8-sig')
    assert "require 'destiny.source_menu'" in s and 'source_menu.action(' in s
assert "require 'destiny.mega_animation_080'" in menu
assert 'animation.evoluer(pokemon, option.forme)' in menu
assert 'GAME:WaitFrames(124)' in script and 'GAME:WaitFrames(164)' in script
assert 'GROUND:RemoveCharacter(NOM_ACTEUR)' in script and 'joueur.EntEnabled = visible' in script
raw=(R/'game/Content/Particle/Destiny080_Mega_Eclipse.dir').read_bytes()
n=struct.unpack_from('<q',raw)[0]
assert raw[8:16] == b'\x89PNG\r\n\x1a\n'
assert n+24==len(raw) and struct.unpack_from('<iiii',raw,n+8)==(128,128,0,144)
assert (R/'game/Content/Sound/Battle/Destiny080_Mega_Evolution.ogg').read_bytes().startswith(b'OggS')
lic=(R/'docs/LICENCE_MEGA_STONES.txt').read_text(encoding='utf-8')
assert 'MIT License' in lic and 'Deeshura' in lic
build=(R/'tools/build_windows.py').read_text(encoding='utf-8')
assert "'LICENCE_MEGA_STONES.txt', publish_dir / 'LICENCE_MEGA_STONES.txt'" in build
print('OK : Source, animation Méga 144 images, son et licence.')
