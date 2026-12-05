#!/usr/bin/env python3
"""Valide les contrats Python, fixtures Lua et auditeurs, sans fabriquer de release.
Exécution séquentielle pour limiter la pression mémoire. Journaux sous build/.
Les trois fixtures dépendantes de données Python sont exécutées par leurs wrappers.
"""
from pathlib import Path
import argparse,hashlib,json,os,re,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1]
FIXTURES={'test_regle_ko.lua':'test_regle_ko.py','test_reverie_foyers.lua':'test_reverie_foyers.py','test_reverie_recit.lua':'test_reverie_recit.py'}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--timeout',type=int,default=300);args=ap.parse_args()
    out=ROOT/'build/validation-integrale';out.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
    tests=ROOT/'tools/tests'
    for fixture,wrapper in FIXTURES.items():
        if not (tests/fixture).is_file() or not (tests/wrapper).is_file():raise SystemExit('Fixture ou wrapper manquant : '+fixture)
    jobs=[('tools/unpack_payload.py',[sys.executable,str(ROOT/'tools/unpack_payload.py')])]
    for p in sorted(tests.glob('test_*.py'))+sorted((ROOT/'tools').glob('test_*.py')):jobs.append((p.relative_to(ROOT).as_posix(),[sys.executable,str(p)]))
    run_lua="import sys;from pathlib import Path;sys.path.insert(0,sys.argv[1]);from executer_lua import run;run(Path(sys.argv[2]),Path(sys.argv[3]))"
    for p in sorted(tests.glob('test_*.lua')):
        if p.name in FIXTURES:continue
        if p.name=='test_dojo_kingambit_prebatailles.lua':
            code="from pathlib import Path;from lupa.lua54 import LuaRuntime;r=LuaRuntime(unpack_returned_tuples=True);r.globals().arg=r.table();r.execute(Path('tools/tests/test_dojo_kingambit_prebatailles.lua').read_text(encoding='utf-8'))"
            cmd=[sys.executable,'-c',code]
        else:cmd=[sys.executable,'-c',run_lua,str(tests),str(p),str(ROOT)]
        jobs.append((p.relative_to(ROOT).as_posix(),cmd))
    for name in ['validate.py','audit_cinematiques.py','audit_cadrage_acteurs.py','audit_donjons.py']:
        p=ROOT/'tools'/name
        if not p.is_file():raise SystemExit('Auditeur manquant : '+name)
        jobs.append((p.relative_to(ROOT).as_posix(),[sys.executable,str(p)]))
    result=[]
    for i,(name,cmd) in enumerate(jobs,1):
        start=time.monotonic();log=out/(f'{i:03d}-'+Path(name).stem+'.txt')
        try:p=subprocess.run(cmd,cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=args.timeout);code=p.returncode;data=p.stdout
        except subprocess.TimeoutExpired as e:code=None;data=(e.stdout or b'')+b'\nTIMEOUT\n'
        log.write_bytes(data);status='PASS' if code==0 else ('TIMEOUT' if code is None else 'FAIL')
        signals=[l for l in data.decode('utf-8',errors='replace').splitlines() if re.search(r'(^FAIL\b|\bFAILED\b|Traceback|AssertionError)',l)]
        item={'control':name,'status':status,'exit_code':code,'seconds':round(time.monotonic()-start,3),'log':log.name,'sha256_log':hashlib.sha256(data).hexdigest(),'error_signals':signals[:15]};result.append(item)
        (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        print(f'{i}/{len(jobs)} {status} {name}',flush=True)
        if code!=0:print(data.decode('utf-8',errors='replace')[-3000:],flush=True)
    summary={'controls':len(jobs),'passed':sum(r['status']=='PASS' for r in result),'failed':sum(r['status']=='FAIL' for r in result),'timeouts':sum(r['status']=='TIMEOUT' for r in result),'exit_zero_with_error_signals':[r['control'] for r in result if r['exit_code']==0 and r['error_signals']],'fixtures_via_python':FIXTURES,'limitations':'Automated contracts and static checks, not a complete graphical playthrough or authorship certification.'}
    (out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(summary,ensure_ascii=False,indent=2),flush=True)
    return int(bool(summary['failed'] or summary['timeouts'] or summary['exit_zero_with_error_signals']))
if __name__=='__main__':raise SystemExit(main())
