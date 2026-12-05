#!/usr/bin/env python3
"""Vérifie le paquet Windows et lance réellement son exécutable avec -help.
Contrôle limité : chargeur natif et structure, pas un parcours graphique.
"""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,time,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
def sha256(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
def inspect(package):
    required=['Destiny.exe','Base/PathParams.xml','Data/StartParams.xml','Data/Universal.json','Data/Misc/Index.json','Data/Misc/MonsterFeature.json','Data/Misc/Rarity.json','Content/Chara/index.idx','Content/Portrait/index.idx','CREDITS.md','SOURCE_LOCK.json','PREUVES_ORIGINE_HUMAINE.md','VALIDATION_PMDO_0813.md']
    missing=[rel for rel in required if not (package/rel).is_file() or (package/rel).stat().st_size==0]
    grounds=sorted(p.name for p in (ROOT/'game/Data/Ground').glob('*.rsground'))
    missing+=['Data/Ground/'+name for name in grounds if not (package/'Data/Ground'/name).is_file()]
    errors=[]
    if not missing:
        lock=json.loads((package/'SOURCE_LOCK.json').read_text(encoding='utf-8-sig'))
        if lock.get('game_version')!='0.8.13':errors.append('Version moteur attendue 0.8.13')
        if sha256(package/'CREDITS.md')!=sha256(ROOT/'CREDITS.md'):errors.append('Crédits différents du dépôt validé')
        with (package/'Destiny.exe').open('rb') as executable:
            if executable.read(2)!=b'MZ':errors.append('Signature PE absente')
        start=ET.parse(package/'Data/StartParams.xml').getroot();original=ET.parse(ROOT/'game/Data/StartParams.xml').getroot()
        if ET.tostring(start)!=ET.tostring(original):errors.append('Départ de la Quest différent')
    return {'missing':missing,'errors':errors,'quest_grounds_expected':len(grounds)}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--package',type=Path,required=True);ap.add_argument('--timeout',type=int,default=45);args=ap.parse_args();package=args.package.resolve();report=inspect(package);report.update(status='FAIL',runtime='NOT_RUN',limitation='Structure et chargement natif -help seulement ; pas une partie jouée ni une vérification de droits.')
    logdir=ROOT/'build/validation-integrale';logdir.mkdir(parents=True,exist_ok=True)
    if not report['missing'] and not report['errors']:
        if os.name!='nt':report['runtime']='UNSUPPORTED_HOST';report['errors'].append('L’exécution PE réelle exige Windows pour ce contrôle.')
        else:
            started=time.monotonic()
            try:
                result=subprocess.run([str(package/'Destiny.exe'),'-help'],cwd=package,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=args.timeout)
                data=result.stdout;report.update(runtime='EXECUTED',exit_code=result.returncode,seconds=round(time.monotonic()-started,2));report['help_marker_present']=b'PMDO OPTIONS:' in data
                if result.returncode!=0 or not report['help_marker_present']:report['errors'].append('L’exécutable ne termine pas correctement son bootstrap -help')
            except subprocess.TimeoutExpired as exc:data=exc.stdout or b'';report.update(runtime='TIMEOUT');report['errors'].append('Expiration du bootstrap')
            (logdir/'standalone-help.txt').write_bytes(data)
    if report['runtime']=='EXECUTED' and not report['errors'] and not report['missing']:report['status']='PASS'
    (logdir/'standalone-smoke.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False,indent=2));return int(report['status']!='PASS')
if __name__=='__main__':raise SystemExit(main())
