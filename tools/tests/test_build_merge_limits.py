#!/usr/bin/env python3
"""Le budget mémoire du constructeur est limité au helper, sans toucher au jeu."""
from pathlib import Path
import ast,importlib.util,os,sys,tempfile
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('destiny_build_windows_limits',ROOT/'tools/build_windows.py');build=importlib.util.module_from_spec(spec);spec.loader.exec_module(build)
def main():
    with patch.object(build.subprocess,'run') as run:
        build.run(['executable','-build'],ROOT,env={'SAFE':'value'},timeout=123)
        assert run.call_args.kwargs['env']=={'SAFE':'value'} and run.call_args.kwargs['timeout']==123
    with patch.object(build.subprocess,'run') as run:
        build.run(['executable'],ROOT)
        assert run.call_args.kwargs['env'] is None and run.call_args.kwargs['timeout'] is None
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);helper=root/'helper';helper.mkdir();(helper/'PMDC.exe').write_bytes(b'fixture, jamais executee');merged=helper/'BUILD/Destiny';(merged/'Data').mkdir(parents=True);(merged/'Data/StartParams.xml').write_text('<root/>');(root/'game').mkdir();(root/'base').mkdir()
        before=dict(os.environ)
        with patch.object(build,'ROOT',root),patch.object(build.os,'name','nt'),patch.object(build,'install_quest'),patch.object(build,'run') as runner,patch.dict(os.environ,{'DOTNET_GCHEAPHARDLIMIT':'user-selected-budget'},clear=True):
            result=build.merge_quest(helper,None,False)
            assert result==merged
            env=runner.call_args.kwargs['env']
            normalized={k.upper():v for k,v in env.items()}
            assert normalized['DOTNET_GCHEAPHARDLIMIT']=='user-selected-budget' and normalized['DOTNET_GCCONSERVEMEMORY']=='9'
            assert sum(k.upper()=='DOTNET_GCHEAPHARDLIMIT' for k in env)==1
            assert runner.call_args.kwargs['timeout']==1800
            assert 'DOTNET_GCConserveMemory' not in os.environ
        assert dict(os.environ)==before
    tree=ast.parse((ROOT/'tools/build_windows.py').read_text());launcher=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='create_launcher');assert 'DOTNET_GC' not in ast.get_source_segment((ROOT/'tools/build_windows.py').read_text(),launcher)
    print('PASS : environnement transmis, budget helper isolé, préférence utilisateur préservée, lanceur du jeu inchangé.')
if __name__=='__main__':main()
