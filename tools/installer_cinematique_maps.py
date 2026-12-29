#!/usr/bin/env python3
"""Installe la cinematique Marche Noir dans les .rsground du runtime :
defile : grille bakee retiree du calque 1 (remplacee par l'objet anime Destiny_GrilleMarche),
         obstacles de grille (bloques par defaut), ZoneGrille de declenchement.
marche : entree ouest supprimee, Passage0 au sud + marqueur entrance au sud,
         couloir sud libere/peint au sol, ancien couloir ouest bloque/peint en roche.
Ecriture JSON compacte (meme format que les fichiers existants)."""
import copy, json
from collections import deque

ROOT = '/home/user/PMDO-Destiny/'

def load(name):
    p = ROOT + f'game/Data/Ground/{name}.rsground'
    return p, json.loads(open(p, encoding='utf-8-sig').read())

def dump(p, doc):
    with open(p, 'w', encoding='utf-8') as fh:
        json.dump(doc, fh, ensure_ascii=False, separators=(',', ':'))
    print('ecrit', p)

def tile(o, li, gx, gy):
    return o['Layers'][li]['Tiles'][gx][gy]

# ---------------- DEFILE ----------------
p, doc = load('reverie_defile')
o = doc['Object']
# 1) calque 1 vide sur le rectangle de la grille bakee (sprite ancre 148,16, 88x80)
n = 0
for gx in range(18, 30):
    for gy in range(2, 12):
        t = tile(o, 1, gx, gy)
        if t.get('Layers'):
            t['Layers'] = []; n += 1
print(f'defile: {n} tuiles calque1 videes (grille bakee)')
# 2) obstacles grille bloques par defaut (gx19-28, gy4-10)
for gx in range(19, 29):
    for gy in range(4, 11):
        o['obstacles'][gx][gy]['Tags'] = 1
# 3) objets grille animee + zone de declenchement
gos = o['Entities'][0]['GroundObjects']
by_name = {g['EntName']: g for g in gos}
grille = copy.deepcopy(by_name['Passage0'])
grille['EntName'] = 'GrilleMarche'
grille['Collider'] = {'X': 152, 'Y': 32, 'Width': 80, 'Height': 56}
grille['triggerType'] = 0
grille['Passable'] = False
grille['ObjectAnim'] = {
    '$type': 'RogueEssence.Content.ObjAnimData, RogueEssence',
    'AnimIndex': 'Destiny_GrilleMarche', 'FrameTime': 60,
    'StartFrame': 0, 'EndFrame': 0, 'AnimDir': 0, 'Alpha': 255, 'AnimFlip': 0}
zone = copy.deepcopy(by_name['Passage1'])
zone['EntName'] = 'ZoneGrille'
zone['Collider'] = {'X': 160, 'Y': 120, 'Width': 80, 'Height': 40}
zone['triggerType'] = 2
zone['Passable'] = True
gos.append(grille); gos.append(zone)
print('defile: objets grille + zone ajoutes ->', [g['EntName'] for g in gos])
dump(p, doc)

# ---------------- MARCHE ----------------
p, doc = load('reverie_marche_noir')
o = doc['Object']
nlayers = len(o['Layers'])
# 1) couloir sud : tuiles du sol (gy48) prolongees vers le bord bas (gy50-55, gx40-43)
for li in range(nlayers):
    for gx in range(40, 44):
        src = tile(o, li, gx, 48)
        for gy in range(50, 56):
            tile(o, li, gx, gy).clear()
            tile(o, li, gx, gy).update(copy.deepcopy(src))
for gx in range(40, 44):
    for gy in range(50, 56):
        o['obstacles'][gx][gy]['Tags'] = 0
print('marche: couloir sud libere gx40-43 gy50-55')
# 2) ancien couloir ouest : roche (gy26) + obstacles bloques
west = [(gx, gy) for gy in (27, 28) for gx in range(1, 11)] + [(gx, 29) for gx in range(4, 11)]
for li in range(nlayers):
    for gx, gy in west:
        src = tile(o, li, gx, 26)
        tile(o, li, gx, gy).clear()
        tile(o, li, gx, gy).update(copy.deepcopy(src))
for gx, gy in west:
    o['obstacles'][gx][gy]['Tags'] = 1
print(f'marche: ouest scelle ({len(west)} cellules)')
# 3) Passage0 : suppression ouest, ajout sud
gos = o['Entities'][0]['GroundObjects']
old = next(g for g in gos if g['EntName'] == 'Passage0')
gos.remove(old)
sud = copy.deepcopy(old)
sud['Collider'] = {'X': 320, 'Y': 416, 'Width': 32, 'Height': 32}
gos.append(sud)
print('marche: Passage0 deplace au sud', sud['Collider'])
# 4) marqueur entrance au sud
for mk in o['Entities'][0]['Markers']:
    if mk['EntName'] == 'entrance':
        mk['Collider'] = {'X': 328, 'Y': 384, 'Width': 16, 'Height': 16}
print('marche: entrance -> (328,384)')
dump(p, doc)

# ---------------- VERIFICATIONS ----------------
def grid(o):
    obs = o['obstacles']; NX = len(obs); NY = len(obs[0])
    return NX, NY, {(x, y) for x in range(NX) for y in range(NY) if obs[x][y]['Tags'] != 0}

def bfs(blocked, NX, NY, a, b):
    A = (a[0]//8, a[1]//8); B = (b[0]//8, b[1]//8)
    def free(c):
        x, y = c
        return 0 <= x < NX-1 and 0 <= y < NY-1 and all((x+dx, y+dy) not in blocked for dx in (0,1) for dy in (0,1))
    if not free(A) or not free(B): return -1
    q = deque([A]); seen = {A}
    while q:
        c = q.popleft()
        if c == B: return len(seen)
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            n = (c[0]+dx, c[1]+dy)
            if n not in seen and free(n):
                seen.add(n); q.append(n)
    return 0

def seg_free(blocked, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    n = max(1, int(max(abs(dx), abs(dy)) // 4))
    for i in range(n+1):
        x, y = a[0]+dx*i//n, a[1]+dy*i//n
        if any((gx, gy) in blocked for gx in range(x//8, (x+15)//8+1) for gy in range(y//8, (y+15)//8+1)):
            return False
    return True

_, docd = load('reverie_defile'); od = docd['Object']
NX, NY, blocked = grid(od)
print('DEFILE entree->avant grille:', bfs(blocked, NX, NY, (176,544), (184,136)))
print('DEFILE avant->derriere grille fermee (attendu 0):', bfs(blocked, NX, NY, (184,136), (184,40)))
opened = blocked - {(gx, gy) for gx in range(19,29) for gy in range(4,11)}
print('DEFILE avant->derriere grille ouverte (attendu >0):', bfs(opened, NX, NY, (184,136), (184,40)))
print('DEFILE seg croco ecartement:', seg_free(blocked, (184,104), (144,104)))
print('DEFILE seg heros traverse:', seg_free(opened, (184,136), (184,40)))

_, docm = load('reverie_marche_noir'); om = docm['Object']
NX, NY, blocked = grid(om)
for name, t in {'corboss_aud': (320,208), 'ecto_aud': (160,216), 'mimi_aud': (488,216), 'sud_trigger': (328,424)}.items():
    print(f'MARCHE spawn->{name}:', bfs(blocked, NX, NY, (328,384), t))
print('MARCHE spawn->ouest scelle (attendu 0):', bfs(blocked, NX, NY, (328,384), (8,216)))
routes = {
 'guide1': [(336,360),(488,336),(488,216),(472,216)],
 'hero1': [(328,384),(488,336),(488,216)],
 'part1': [(352,384),(488,336),(488,216),(504,216)],
 'guide2': [(472,216),(144,216)],
 'hero2': [(488,216),(160,216)],
 'part2': [(504,216),(176,216)],
 'guide3': [(144,216),(320,208),(336,208)],
 'hero3': [(160,216),(320,208)],
 'part3': [(176,216),(304,208)],
}
for name, r in routes.items():
    ok = all(seg_free(blocked, r[i], r[i+1]) for i in range(len(r)-1))
    print(f'MARCHE route {name} segments libres:', ok)
