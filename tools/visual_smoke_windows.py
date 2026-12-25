#!/usr/bin/env python3
"""Capture réelle de la fenêtre du jeu et courte vidéo de démarrage.
Diagnostic de démarrage, pas une partie complète ni une validation des cartes de Réverie.
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import shutil
import subprocess
import threading
import time
from ctypes import wintypes
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--package', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    package, out = args.package.resolve(), args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    report = {
        'status': 'NOT_RUN',
        'limitations': 'Vidéo réelle de la fenêtre pendant un démarrage court et quelques touches; pas une partie complète ni une validation des cartes visées.',
        'captures': [],
        'video': None,
        'input_sent_only_to_verified_foreground_window': True,
    }
    if os.name != 'nt':
        report.update(status='UNSUPPORTED_HOST')
        (out / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
        return 1

    from PIL import ImageGrab
    import imageio.v2 as imageio
    import numpy as np

    user32 = ctypes.WinDLL('user32', use_last_error=True)

    class MOUSEINPUT(ctypes.Structure):
        _fields_ = [('dx', wintypes.LONG), ('dy', wintypes.LONG), ('mouseData', wintypes.DWORD),
                    ('dwFlags', wintypes.DWORD), ('time', wintypes.DWORD), ('dwExtraInfo', wintypes.WPARAM)]

    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [('wVk', wintypes.WORD), ('wScan', wintypes.WORD), ('dwFlags', wintypes.DWORD),
                    ('time', wintypes.DWORD), ('dwExtraInfo', wintypes.WPARAM)]

    class HARDWAREINPUT(ctypes.Structure):
        _fields_ = [('uMsg', wintypes.DWORD), ('wParamL', wintypes.WORD), ('wParamH', wintypes.WORD)]

    class INPUTUNION(ctypes.Union):
        _fields_ = [('mi', MOUSEINPUT), ('ki', KEYBDINPUT), ('hi', HARDWAREINPUT)]

    class INPUT(ctypes.Structure):
        _anonymous_ = ('u',)
        _fields_ = [('type', wintypes.DWORD), ('u', INPUTUNION)]

    user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
    user32.SendInput.restype = wintypes.UINT
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]

    def scan_key(scan: int) -> None:
        event = INPUT()
        event.type = 1
        event.ki = KEYBDINPUT(0, scan, 8, 0, 0)
        if user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(INPUT)) != 1:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            time.sleep(0.9)
        finally:
            event.ki.dwFlags = 8 | 2
            if user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(INPUT)) != 1:
                raise ctypes.WinError(ctypes.get_last_error())

    callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def windows(pid: int):
        found = []

        @callback_type
        def visit(hwnd, _lparam):
            owner = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
            if owner.value == pid and user32.IsWindowVisible(hwnd):
                rect = wintypes.RECT()
                user32.GetWindowRect(hwnd, ctypes.byref(rect))
                if rect.right - rect.left >= 320 and rect.bottom - rect.top >= 240:
                    found.append((hwnd, rect))
            return True

        user32.EnumWindows(visit, 0)
        return found

    env = os.environ.copy()
    env['SDL_AUDIODRIVER'] = 'dummy'  # Le runner CI n'a pas de sortie audio.
    appdata = out / 'appdata'
    appdata.mkdir(exist_ok=True)
    started = time.monotonic()
    process = None
    stop_video = threading.Event()
    video_thread = None
    video_errors = []
    video_meta = {'file': 'runtime-game.mp4', 'fps': 8, 'frames': 0}
    video_path = out / video_meta['file']

    try:
        with (out / 'stdout.txt').open('wb') as log:
            process = subprocess.Popen(
                [str(package / 'Destiny.exe'), '-appdata', str(appdata) + os.sep, '-lang', 'fr'],
                cwd=package, env=env, stdout=log, stderr=subprocess.STDOUT,
            )
            while time.monotonic() - started < 45 and process.poll() is None and not windows(process.pid):
                time.sleep(0.5)
            found = windows(process.pid)
            if not found:
                raise RuntimeError('Aucune fenêtre de jeu visible en 45 s ; exit=' + str(process.poll()))

            hwnd, _ = found[0]
            user32.ShowWindow(hwnd, 5)
            user32.SetForegroundWindow(hwnd)

            def record_game_window() -> None:
                writer = None
                frame_size = None
                try:
                    writer = imageio.get_writer(
                        str(video_path), format='FFMPEG', mode='I', fps=video_meta['fps'],
                        codec='libx264', quality=7, pixelformat='yuv420p', macro_block_size=2,
                    )
                    while not stop_video.is_set() and process.poll() is None:
                        frame_start = time.monotonic()
                        visible = windows(process.pid)
                        if not visible:
                            break
                        _, rect = visible[0]
                        frame = ImageGrab.grab(
                            bbox=(rect.left, rect.top, rect.right, rect.bottom), all_screens=True
                        ).convert('RGB')
                        if frame_size is None:
                            frame_size = frame.size
                            video_meta['dimensions'] = list(frame_size)
                        elif frame.size != frame_size:
                            frame = frame.resize(frame_size)
                        writer.append_data(np.asarray(frame))
                        video_meta['frames'] += 1
                        stop_video.wait(max(0.0, 1 / video_meta['fps'] - (time.monotonic() - frame_start)))
                except Exception as exc:
                    video_errors.append(type(exc).__name__ + ': ' + str(exc))
                finally:
                    if writer is not None:
                        writer.close()

            video_thread = threading.Thread(target=record_game_window, name='capture-game-window', daemon=True)
            video_thread.start()
            time.sleep(12)

            def capture(name: str) -> None:
                if process.poll() is not None:
                    raise RuntimeError('Processus terminé pendant le contrôle : ' + str(process.returncode))
                visible = windows(process.pid)
                if not visible:
                    raise RuntimeError('Fenêtre de jeu disparue')
                _, rect = visible[0]
                image = ImageGrab.grab(bbox=(rect.left, rect.top, rect.right, rect.bottom), all_screens=True)
                dest = out / (name + '.png')
                image.save(dest)
                report['captures'].append({
                    'file': dest.name,
                    'dimensions': list(image.size),
                    'sha256': hashlib.sha256(dest.read_bytes()).hexdigest(),
                })

            capture('00-demarrage')
            for i, scan in enumerate([0x1C, 0x39, 0x2C, 0x1C]):
                user32.SetForegroundWindow(hwnd)
                time.sleep(0.5)
                if user32.GetForegroundWindow() != hwnd:
                    raise RuntimeError('Focus non confirmé : aucune touche envoyée')
                scan_key(scan)
                time.sleep(6)
                capture(f'0{i + 1}-validation')
            time.sleep(12)
            capture('05-apres-attente')
            report.update(status='CAPTURES_PRODUITES_A_EXAMINER', exit_before_cleanup=process.poll())
    except Exception as exc:
        report.update(status='NON_VALIDE', error=type(exc).__name__ + ': ' + str(exc),
                      exit_before_cleanup=process.poll() if process else None)
    finally:
        stop_video.set()
        if video_thread is not None:
            video_thread.join(timeout=15)
            if video_thread.is_alive():
                video_errors.append('Arrêt du captureur vidéo dépassant 15 secondes')
        if process and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        report['seconds'] = round(time.monotonic() - started, 2)
        if video_path.is_file() and video_path.stat().st_size > 0:
            video_meta['bytes'] = video_path.stat().st_size
            video_meta['sha256'] = hashlib.sha256(video_path.read_bytes()).hexdigest()
            report['video'] = video_meta
        if video_errors:
            report['video_errors'] = video_errors
        logs = list((appdata / 'LOG').glob('*.txt')) + list(out.glob('appdataLOG/*.txt'))
        if (package / 'LOG').exists():
            logs += list((package / 'LOG').glob('*.txt'))
        errors = []
        for i, log_path in enumerate(logs):
            shutil.copy2(log_path, out / (f'engine-{i}-' + log_path.name))
            errors += [line for line in log_path.read_text(errors='replace').splitlines()
                       if 'Exception' in line or 'Unhandled' in line]
        report['engine_error_lines'] = errors[:40]
        report['distinct_capture_hashes'] = len({item['sha256'] for item in report['captures']})
        if report['status'] == 'CAPTURES_PRODUITES_A_EXAMINER' and report['distinct_capture_hashes'] < 2:
            report.update(status='NON_VALIDE', error='Aucune progression visuelle démontrée : captures identiques')
        if report['status'] == 'CAPTURES_PRODUITES_A_EXAMINER' and not report['video']:
            report.update(status='NON_VALIDE', error='Vidéo de la fenêtre de jeu absente')
        if errors or video_errors:
            report['status'] = 'NON_VALIDE'
        (out / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
        print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)
    return int(report['status'] != 'CAPTURES_PRODUITES_A_EXAMINER')


if __name__ == '__main__':
    raise SystemExit(main())
