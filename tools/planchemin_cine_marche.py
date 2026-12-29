#!/usr/bin/env python3
"""Chemins de visite du marche : BFS cellules 8px + lissage segments libres (Lua)."""
import json
from collections import deque

ROOT = '/home/user/PMDO-Destiny/'
raw = open(ROOT + 'game/Data/Ground/reverie_marche_noir.rsground', encoding='utf-8-sig').read()
o = json.loads(raw)['Object']
print('Music marche:', repr(o.get('Music')))
raw_d = open(ROOT + 'game/Data/Ground/reverie_defile.rsground', encoding='utf-8-sig').read()
print('Music defile:', repr(json.loads(raw_d)['Object'].get('Music')))
print('Masca ascii brut?', ('Mascaïman' in raw_d), ('Masca\\u' in raw_d))

obs = o['obstacles']; NX = len(obs); NY = len(obs[0])
blocked = {(x, y) for x in range(NX) for y in range(NY) if obs[x][y]['Tags'] != 0}

def free_px(x, y):
    return all((gx, gy) not in blocked for gx in range(x//8, (x+15)//8+1) for gy in range(y//8, (y+15)//8+1))

def seg_free(a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    n = max(1, int(max(abs(dx), abs(dy)) // 4))
    return all(free_px(a[0]+dx*i//n, a[1]+dy*i//n) for i in range(n+1))

def bfs(a, b):
    A = (a[0]//8, a[1]//8); B = (b[0]//8, b[1]//8)
    def free(c):
        x, y = c
        return 0 <= x < NX-1 and 0 <= y < NY-1 and all((x+dx, y+dy) not in blocked for dx in (0,1) for dy in (0,1))
    q = deque([A]); prev = {A: None}
    while q:
        c = q.popleft()
        if c == B: break
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            n = (c[0]+dx, c[1]+dy)
            if n not in prev and free(n):
                prev[n] = c; q.append(n)
    if B not in prev: return None
    path = []; c = B
    while c is not None:
        path.append((c[0]*8, c[1]*8)); c = prev[c]
    return path[::-1]

def smooth(path):
    out = [path[0]]; i = 0
    while i < len(path) - 1:
        j = len(path) - 1
        while j > i+1 and not seg_free(path[i], path[j]):
            j -= 1
        out.append(path[j]); i = j
    return out

legs = [
    ('spawn->mimi_aud', (328,384), (488,216)),
    ('mimi_aud->ecto_aud', (488,216), (160,216)),
    ('ecto_aud->corboss_aud', (160,216), (320,208)),
]
for name, a, b in legs:
    p = bfs(a, b)
    s = smooth(p)
    print(f'\n{name}: BFS {len(p)} pts -> lisse {len(s)} segments')
    print('  {', ', '.join('{%d,%d}' % pt for pt in s), '}')
    ok = all(seg_free(s[i], s[i+1]) for i in range(len(s)-1))
    print('  segments tous libres:', ok)
