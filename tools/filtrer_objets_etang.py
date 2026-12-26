#!/usr/bin/env python3
"""Filtre d'ambiance sur les objets de l'Étang (tentes, panneau).

Le moteur teinte les GroundObjects avec WorldAmbianceTint, qui vaut Jour (blanc)
sur l'Étang (etangdudoyen_scene appelle SetDestinyAmbiance(amb, false)) : les
objets restaient donc aux couleurs du jour dans les ambiances aube/crépuscule/nuit.
On suit le patron des tuiles : sheets pré-filtrées par LUT exacte (paires
Reverie_Town_Animation_Tileset -> *_FILTRE) et AnimIndex par variante.

Génère game/Content/Object/{Tent,Sign}_{AUBE,CREP,NUIT}_FILTRE.dir et met à
jour les GroundObjects des .rsground aube/crépuscule/nuit (Jour inchangé).
"""
from __future__ import annotations

import copy
import io
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
TILE_DIR = ROOT / 'game/Content/Tile'
OBJ_DIR = ROOT / 'game/Content/Object'
GROUND_DIR = ROOT / 'game/Data/Ground'
SUFFIX = {'aube': '_AUBE_FILTRE', 'crepuscule': '_CREP_FILTRE', 'nuit': '_NUIT_FILTRE'}
BASES = ('Tent', 'Sign')


def load_raw_tiles(name: str):
    raw = (TILE_DIR / f'{name}.tile').read_bytes()
    ts, count = struct.unpack_from('<ii', raw, 0)
    tiles = {}
    for i in range(count):
        tx, ty, off = struct.unpack_from('<iiq', raw, 8 + 16 * i)
        ln = struct.unpack_from('<q', raw, off)[0]
        tiles[(tx, ty)] = np.array(Image.open(io.BytesIO(raw[off + 8:off + 8 + ln])).convert('RGBA'), dtype=np.uint8)
    return tiles


def unprem(arr):
    out = arr.copy()
    a = arr[:, :, 3]
    m = (a > 0) & (a < 255)
    if m.any():
        af = a[m].astype(np.float32) / 255.0
        for ch in range(3):
            out[:, :, ch][m] = np.clip(np.round(out[:, :, ch][m].astype(np.float32) / af), 0, 255)
    out[a == 0] = 0
    return out


def build_luts(anim):
    luts = {}
    for amb, sfx in SUFFIX.items():
        dst = {k: unprem(v) for k, v in load_raw_tiles('Reverie_Town_Animation_Tileset' + sfx).items()}
        pairs = [{} for _ in range(3)]
        for k, sim in anim.items():
            if k not in dst:
                continue
            sa, da = sim, dst[k]
            m = (sa[:, :, 3] == 255) & (da[:, :, 3] == 255)
            for ch in range(3):
                for sv, dv in zip(sa[:, :, ch][m].tolist(), da[:, :, ch][m].tolist()):
                    assert pairs[ch].get(sv, dv) == dv, 'conflit LUT'
                    pairs[ch][sv] = dv
        ch_luts = []
        for ch in range(3):
            xs = np.array(sorted(pairs[ch]), dtype=np.float64)
            ys = np.array([pairs[ch][int(k)] for k in xs], dtype=np.float64)
            slope, intercept = np.polyfit(xs, ys, 1)
            ch_luts.append(np.array(
                [pairs[ch].get(v, int(np.clip(round(slope * v + intercept), 0, 255))) for v in range(256)],
                dtype=np.uint8))
        luts[amb] = ch_luts
    return luts


def apply_luts(arr, luts):
    out = arr.copy()
    m = out[:, :, 3] > 0
    for ch in range(3):
        out[:, :, ch][m] = luts[ch][out[:, :, ch][m]]
    return out


def load_dirsheet(name: str):
    raw = (OBJ_DIR / f'{name}.dir').read_bytes()
    (ln,) = struct.unpack_from('<q', raw, 0)
    tex = np.array(Image.open(io.BytesIO(raw[8:8 + ln])).convert('RGBA'), dtype=np.uint8)
    tw, th, dirs, tf = struct.unpack_from('<iiii', raw, 8 + ln)
    return tex, tw, th, dirs, tf


def save_dirsheet(name: str, arr, tw, th, dirs, tf):
    buf = io.BytesIO()
    Image.fromarray(arr, 'RGBA').save(buf, format='PNG')
    png = buf.getvalue()
    out = struct.pack('<q', len(png)) + png + struct.pack('<iiii', tw, th, dirs, tf)
    (OBJ_DIR / f'{name}.dir').write_bytes(out)


def main() -> None:
    anim = {k: unprem(v) for k, v in load_raw_tiles('Reverie_Town_Animation_Tileset').items()}
    luts = build_luts(anim)
    for base in BASES:
        tex, tw, th, dirs, tf = load_dirsheet(base)
        for amb, sfx in SUFFIX.items():
            save_dirsheet(base + sfx, apply_luts(tex, luts[amb]), tw, th, dirs, tf)
            print(f'[genere] {base}{sfx}.dir ({tex.shape[1]}x{tex.shape[0]}, tile {tw}x{th}, dirs={dirs}, frames={tf})')
    for amb, sfx in SUFFIX.items():
        p = GROUND_DIR / f'etangdudoyen_{amb}.rsground'
        doc = json.loads(p.read_text(encoding='utf-8'))
        obj = doc['Object']
        avant = copy.deepcopy(obj['Entities'][0].get('GroundObjects') or [])
        assert len(avant) == 3, amb
        for g in obj['Entities'][0]['GroundObjects']:
            idx = (g.get('ObjectAnim') or {}).get('AnimIndex')
            assert idx in BASES, (amb, idx)
            g['ObjectAnim']['AnimIndex'] = idx + sfx
        apres = obj['Entities'][0]['GroundObjects']
        for g0, g1 in zip(avant, apres):
            g0['ObjectAnim']['AnimIndex'] = g1['ObjectAnim']['AnimIndex']
            assert g0 == g1, amb  # seul AnimIndex a change
        p.write_text(json.dumps(doc, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        print(f'[rsground] {amb}: GO AnimIndex -> {[g["ObjectAnim"]["AnimIndex"] for g in apres]}')
    print('TERMINE')


if __name__ == '__main__':
    main()
