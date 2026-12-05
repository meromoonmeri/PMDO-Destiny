#!/usr/bin/env python3
"""Capture un démarrage réel sur le bureau du runner Windows, sans modifier le jeu.
Diagnostic limité : les captures doivent être examinées ; ce n’est pas une partie complète.
"""
from pathlib import Path
import argparse,ctypes,json,os,subprocess,time,hashlib,shutil
from ctypes import wintypes

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--package',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();package=args.package.resolve();out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
    report={'status':'NOT_RUN','limitations':'Démarrage visuel et deux validations Entrée seulement ; captures à examiner, pas une campagne complète.','captures':[],'input_sent_only_to_verified_foreground_window':True}
    if os.name!='nt':report.update(status='UNSUPPORTED_HOST');(out/'report.json').write_text(json.dumps(report));return 1
    from PIL import ImageGrab
    user32=ctypes.WinDLL('user32',use_last_error=True);user32.GetForegroundWindow.restype=wintypes.HWND;user32.SetForegroundWindow.argtypes=[wintypes.HWND];user32.GetWindowRect.argtypes=[wintypes.HWND,ctypes.POINTER(wintypes.RECT)];user32.GetWindowThreadProcessId.argtypes=[wintypes.HWND,ctypes.POINTER(wintypes.DWORD)];user32.IsWindowVisible.argtypes=[wintypes.HWND];user32.ShowWindow.argtypes=[wintypes.HWND,ctypes.c_int]
    CALLBACK=ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)
    def windows(pid):
        found=[]
        @CALLBACK
        def visit(hwnd,lparam):
            owner=wintypes.DWORD();user32.GetWindowThreadProcessId(hwnd,ctypes.byref(owner))
            if owner.value==pid and user32.IsWindowVisible(hwnd):
                rect=wintypes.RECT();user32.GetWindowRect(hwnd,ctypes.byref(rect))
                if rect.right-rect.left>=320 and rect.bottom-rect.top>=240:found.append((hwnd,rect))
            return True
        user32.EnumWindows(visit,0);return found
    env=os.environ.copy();env['SDL_AUDIODRIVER']='dummy'  # Seulement sur le runner sans sortie audio.
    appdata=out/'appdata';appdata.mkdir(exist_ok=True);started=time.monotonic();process=None
    try:
        with (out/'stdout.txt').open('wb') as log:
            process=subprocess.Popen([str(package/'Destiny.exe'),'-appdata',str(appdata),'-lang','fr'],cwd=package,env=env,stdout=log,stderr=subprocess.STDOUT)
            while time.monotonic()-started<45 and process.poll() is None and not windows(process.pid):time.sleep(0.5)
            found=windows(process.pid)
            if not found:raise RuntimeError('Aucune fenêtre de jeu visible en 45 s ; exit='+str(process.poll()))
            hwnd,_=found[0];user32.ShowWindow(hwnd,5);user32.SetForegroundWindow(hwnd);time.sleep(8)
            def capture(name):
                if process.poll() is not None:raise RuntimeError('Processus terminé pendant le contrôle : '+str(process.returncode))
                found=windows(process.pid)
                if not found:raise RuntimeError('Fenêtre de jeu disparue')
                win,rect=found[0];image=ImageGrab.grab(bbox=(rect.left,rect.top,rect.right,rect.bottom),all_screens=True);dest=out/(name+'.png');image.save(dest);report['captures'].append({'file':dest.name,'dimensions':list(image.size),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
            capture('00-demarrage')
            for i in range(2):
                user32.SetForegroundWindow(hwnd);time.sleep(0.5)
                if user32.GetForegroundWindow()!=hwnd:raise RuntimeError('Focus non confirmé : aucune touche envoyée')
                user32.keybd_event(0x0D,0,0,0);time.sleep(0.15);user32.keybd_event(0x0D,0,2,0);time.sleep(6);capture(f'0{i+1}-validation')
            time.sleep(12);capture('03-apres-attente');report.update(status='CAPTURES_PRODUITES_A_EXAMINER',exit_before_cleanup=process.poll())
    except Exception as e:report.update(status='NON_VALIDE',error=type(e).__name__+': '+str(e),exit_before_cleanup=process.poll() if process else None)
    finally:
        if process and process.poll() is None:
            process.terminate()
            try:process.wait(timeout=5)
            except subprocess.TimeoutExpired:process.kill();process.wait()
        report['seconds']=round(time.monotonic()-started,2)
        logs=list((appdata/'LOG').glob('*.txt'))
        if (package/'LOG').exists():logs+=list((package/'LOG').glob('*.txt'))
        errors=[]
        for i,p in enumerate(logs):
            shutil.copy2(p,out/(f'engine-{i}-'+p.name))
            errors += [line for line in p.read_text(errors='replace').splitlines() if 'Exception' in line or 'Unhandled' in line]
        report['engine_error_lines']=errors[:40]
        if errors:report['status']='NON_VALIDE'
        (out/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)
    return int(report['status']!='CAPTURES_PRODUITES_A_EXAMINER')
if __name__=='__main__':raise SystemExit(main())
