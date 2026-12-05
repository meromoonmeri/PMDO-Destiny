#!/usr/bin/env python3
"""Capture un démarrage réel sur le bureau du runner Windows, sans modifier le jeu.
Diagnostic limité : les captures doivent être examinées ; ce n’est pas une partie complète.
"""
from pathlib import Path
import argparse,ctypes,json,os,subprocess,time,hashlib,shutil
from ctypes import wintypes

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--package',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();package=args.package.resolve();out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
    report={'status':'NOT_RUN','limitations':'Diagnostic court par touches scancode, captures et logs réels ; pas une campagne complète.','captures':[],'input_sent_only_to_verified_foreground_window':True}
    if os.name!='nt':report.update(status='UNSUPPORTED_HOST');(out/'report.json').write_text(json.dumps(report));return 1
    from PIL import ImageGrab
    user32=ctypes.WinDLL('user32',use_last_error=True)
    class MOUSEINPUT(ctypes.Structure):
        _fields_=[('dx',wintypes.LONG),('dy',wintypes.LONG),('mouseData',wintypes.DWORD),('dwFlags',wintypes.DWORD),('time',wintypes.DWORD),('dwExtraInfo',wintypes.WPARAM)]
    class KEYBDINPUT(ctypes.Structure):
        _fields_=[('wVk',wintypes.WORD),('wScan',wintypes.WORD),('dwFlags',wintypes.DWORD),('time',wintypes.DWORD),('dwExtraInfo',wintypes.WPARAM)]
    class HARDWAREINPUT(ctypes.Structure):
        _fields_=[('uMsg',wintypes.DWORD),('wParamL',wintypes.WORD),('wParamH',wintypes.WORD)]
    class INPUTUNION(ctypes.Union):
        _fields_=[('mi',MOUSEINPUT),('ki',KEYBDINPUT),('hi',HARDWAREINPUT)]
    class INPUT(ctypes.Structure):
        _anonymous_=('u',);_fields_=[('type',wintypes.DWORD),('u',INPUTUNION)]
    user32.SendInput.argtypes=[wintypes.UINT,ctypes.POINTER(INPUT),ctypes.c_int];user32.SendInput.restype=wintypes.UINT
    def scan_key(scan):
        event=INPUT();event.type=1;event.ki=KEYBDINPUT(0,scan,8,0,0)
        if user32.SendInput(1,ctypes.byref(event),ctypes.sizeof(INPUT))!=1:raise ctypes.WinError(ctypes.get_last_error())
        try:time.sleep(0.9)  # Laisse plusieurs images au rendu logiciel du runner.
        finally:
            event.ki.dwFlags=8|2
            if user32.SendInput(1,ctypes.byref(event),ctypes.sizeof(INPUT))!=1:raise ctypes.WinError(ctypes.get_last_error())
    user32.GetForegroundWindow.restype=wintypes.HWND;user32.SetForegroundWindow.argtypes=[wintypes.HWND];user32.GetWindowRect.argtypes=[wintypes.HWND,ctypes.POINTER(wintypes.RECT)];user32.GetWindowThreadProcessId.argtypes=[wintypes.HWND,ctypes.POINTER(wintypes.DWORD)];user32.IsWindowVisible.argtypes=[wintypes.HWND];user32.ShowWindow.argtypes=[wintypes.HWND,ctypes.c_int]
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
            process=subprocess.Popen([str(package/'Destiny.exe'),'-appdata',str(appdata)+os.sep,'-lang','fr'],cwd=package,env=env,stdout=log,stderr=subprocess.STDOUT)
            while time.monotonic()-started<45 and process.poll() is None and not windows(process.pid):time.sleep(0.5)
            found=windows(process.pid)
            if not found:raise RuntimeError('Aucune fenêtre de jeu visible en 45 s ; exit='+str(process.poll()))
            hwnd,_=found[0];user32.ShowWindow(hwnd,5);user32.SetForegroundWindow(hwnd);time.sleep(12)
            def capture(name):
                if process.poll() is not None:raise RuntimeError('Processus terminé pendant le contrôle : '+str(process.returncode))
                found=windows(process.pid)
                if not found:raise RuntimeError('Fenêtre de jeu disparue')
                win,rect=found[0];image=ImageGrab.grab(bbox=(rect.left,rect.top,rect.right,rect.bottom),all_screens=True);dest=out/(name+'.png');image.save(dest);report['captures'].append({'file':dest.name,'dimensions':list(image.size),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
            capture('00-demarrage')
            for i,scan in enumerate([0x1C,0x39,0x2C,0x1C]):
                user32.SetForegroundWindow(hwnd);time.sleep(0.5)
                if user32.GetForegroundWindow()!=hwnd:raise RuntimeError('Focus non confirmé : aucune touche envoyée')
                scan_key(scan);time.sleep(6);capture(f'0{i+1}-validation')
            time.sleep(12);capture('05-apres-attente');report.update(status='CAPTURES_PRODUITES_A_EXAMINER',exit_before_cleanup=process.poll())
    except Exception as e:report.update(status='NON_VALIDE',error=type(e).__name__+': '+str(e),exit_before_cleanup=process.poll() if process else None)
    finally:
        if process and process.poll() is None:
            process.terminate()
            try:process.wait(timeout=5)
            except subprocess.TimeoutExpired:process.kill();process.wait()
        report['seconds']=round(time.monotonic()-started,2)
        logs=list((appdata/'LOG').glob('*.txt'))+list(out.glob('appdataLOG/*.txt'))
        if (package/'LOG').exists():logs+=list((package/'LOG').glob('*.txt'))
        errors=[]
        for i,p in enumerate(logs):
            shutil.copy2(p,out/(f'engine-{i}-'+p.name))
            errors += [line for line in p.read_text(errors='replace').splitlines() if 'Exception' in line or 'Unhandled' in line]
        report['engine_error_lines']=errors[:40]
        report['distinct_capture_hashes']=len({x['sha256'] for x in report['captures']})
        if report['status']=='CAPTURES_PRODUITES_A_EXAMINER' and report['distinct_capture_hashes']<2:report.update(status='NON_VALIDE',error='Aucune progression visuelle démontrée : captures identiques')
        if errors:report['status']='NON_VALIDE'
        (out/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)
    return int(report['status']!='CAPTURES_PRODUITES_A_EXAMINER')
if __name__=='__main__':raise SystemExit(main())
