#!/usr/bin/env python3
"""L’exception de taille des deux sorties générées reste exacte et portable."""
from pathlib import Path,PurePosixPath,PureWindowsPath
import importlib.util
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('destiny_validate_paths',ROOT/'tools/validate.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
def main():
    expected={'game/Data/Ground/WaterfallVillageCapital.rsground','game/Content/Tile/index.idx'}
    assert v.GENERATED_LARGE==expected and v.GITHUB_LIMIT==100*1024*1024
    for rel in expected:
        assert v.is_generated_large(PurePosixPath(rel))
        assert v.is_generated_large(PureWindowsPath(rel.replace('/','\\')))
    for rel in ['base/Content/Tile/index.idx','game/Content/Tile/other.idx','archive/game/Content/Tile/index.idx','game/Data/Ground/other.rsground','game/Content/Chara/index.idx']:
        assert not v.is_generated_large(PurePosixPath(rel))
        assert not v.is_generated_large(PureWindowsPath(rel.replace('/','\\')))
    print('PASS : mêmes deux exemptions précises sur Windows et POSIX, limite GitHub inchangée.')
if __name__=='__main__':main()
