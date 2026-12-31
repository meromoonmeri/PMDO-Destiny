#!/usr/bin/env python3
"""Ajoute à l'éditeur Marché noir (8124) un sélecteur « Disposition nuit »
(Base / Nuit 1..7) qui prévisualise la disposition nocturne DU JEU
(source de vérité : DISPOSITION_NUIT de dialogues_pnj_data.lua, généré par
generer_dialogues_pnj.py) : les absents sont masqués, les visiteurs
occupent les stands libérés, les échanges de places sont appliqués à
l'affichage. Aucun décor ajouté (ni croix, ni badge, ni trajet, ni
légende). Directions : un visiteur prend la direction de la place qu'il
occupe (entrée sud = face au marché), les paires en scène se font face,
les échangés prennent la direction de leur nouvelle place, le promeneur
regarde vers son premier point. APERÇU SEUL : la disposition sauvegardée
(items) n'est jamais modifiée.
Relancer ce script rafraîchit le bloc entre NUIT_JS_DEBUT / NUIT_JS_FIN."""
import sys, json, re, shutil
sys.path.insert(0, '/home/user/PMDO-Destiny/tools')
import generer_dialogues_pnj as G
from pathlib import Path
from lupa import LuaRuntime

ED = Path('/home/user/PMDO-Destiny/artwork/reverie-marche-noir/version-integree-meublee-v1/editeur-complet')
INDEX = ED / 'index.html'
LUA_JEU = Path('/home/user/PMDO-Destiny/game/Data/Script/destiny/dialogues_pnj_data.lua')

# --- Plan du JEU (source de vérité) via lupa ---
rt = LuaRuntime()
rt.execute("SV = {Destiny = {JourneeVille = 0, Dialogues = {}, Compteurs = {}, ScenesVues = {}}}")
rt.execute("GAME = { GetPlayerPartyCount = function() return 1 end }")
rt.execute(f"D = dofile({str(LUA_JEU)!r})")

def lua_list(path, n):
    out = []
    for i in range(1, n + 1):
        v = rt.eval(f"{path}[{i}]")
        if v is None: break
        out.append(v)
    return out

# --- Positions + directions des PNJ placés (disposition éditeur) ---
dispo = json.load(open(ED / 'disposition_validee_8124.json', encoding='utf-8'))
cat = {e['id']: e for e in json.load(open(ED / 'catalogue.json', encoding='utf-8'))}
INFOS = {}
for it in dispo['items']:
    d = cat.get(it['id'])
    if not d or d.get('type') != 'pokemon':
        continue
    esp = d.get('espece') or it['id'].replace('pokemon_', '')
    ex = it.get('extra') or {}
    npc = ex.get('npc')
    # ent canonique du jeu : nom scénaristique si le npc stocké n'est que le slug
    ent = G.ENT_PAR_ESPECE.get(esp) if (npc is None or npc == esp) else npc
    ent = ent or esp
    pdir = ex.get('pdir', ex.get('dir', it.get('dir', it.get('direction', 0))))
    INFOS.setdefault(ent, {"x": it['x'], "y": it['y'], "dir": int(pdir or 0)})

def dir8(dx, dy):
    if abs(dx) < 4 and abs(dy) < 4: return 0
    if abs(dx) >= abs(dy) * 2: return 6 if dx > 0 else 2
    if abs(dy) >= abs(dx) * 2: return 0 if dy > 0 else 4
    if dx > 0: return 7 if dy > 0 else 5
    return 1 if dy > 0 else 3

PLAN = {}
for n in range(1, 8):
    base = f"D.DISPOSITION_NUIT[{n}]"
    absents = lua_list(base + ".absents", 10)
    vits = []
    i = 1
    while True:
        esp = rt.eval(f"{base}.visiteurs[{i}] and {base}.visiteurs[{i}].espece")
        if not esp: break
        x = rt.eval(f"{base}.visiteurs[{i}].x"); y = rt.eval(f"{base}.visiteurs[{i}].y")
        spot = rt.eval(f"{base}.visiteurs[{i}].spot_de")
        vits.append({"espece": esp, "x": x, "y": y,
                     "dir": INFOS.get(spot, {}).get("dir", 4) if spot else 4})
        i += 1
    deps, depl_dirs, dd = {}, {}, []
    i = 1
    while True:
        ent = rt.eval(f"{base}.deplacements[{i}] and {base}.deplacements[{i}].ent")
        if not ent: break
        dd.append((ent, rt.eval(f"{base}.deplacements[{i}].x"), rt.eval(f"{base}.deplacements[{i}].y")))
        i += 1
    for ent, x, y in dd:
        deps[ent] = [x, y]
    for j in range(0, len(dd) - 1, 2):
        depl_dirs[dd[j][0]] = INFOS.get(dd[j+1][0], {}).get("dir", 0)
        depl_dirs[dd[j+1][0]] = INFOS.get(dd[j][0], {}).get("dir", 0)
    prom_ent = rt.eval(f"{base}.promeneur and {base}.promeneur.ent")
    prom_out = None
    if prom_ent:
        pts = []
        i = 1
        while True:
            px = rt.eval(f"{base}.promeneur.points[{i}] and {base}.promeneur.points[{i}][1]")
            if px is None: break
            py = rt.eval(f"{base}.promeneur.points[{i}][2]")
            pts.append((px, py)); i += 1
        inf = INFOS.get(prom_ent, {})
        pdir_prom = dir8(pts[0][0] - inf.get("x", 0), pts[0][1] - inf.get("y", 0)) if pts else 0
        prom_out = {"ent": prom_ent, "dir": pdir_prom}
    PLAN[str(n)] = {"absents": absents, "visiteurs": vits, "deplacements": deps,
                    "depl_dirs": depl_dirs, "promeneur": prom_out}

# Scènes actives par nuit (depuis SCENES du jeu)
scenes_jeu = []
i = 1
while True:
    a = rt.eval(f"D.SCENES[{i}] and D.SCENES[{i}].a")
    if not a: break
    scenes_jeu.append((a, rt.eval(f"D.SCENES[{i}].b"))); i += 1
for n in range(1, 8):
    absents = set(PLAN[str(n)]["absents"])
    PLAN[str(n)]["scenes"] = [[a, b] for a, b in scenes_jeu if a not in absents and b not in absents]

PLAN_JSON = json.dumps(PLAN, ensure_ascii=False, separators=(',', ':'))
ESPECES_JSON = json.dumps(G.ENT_PAR_ESPECE, ensure_ascii=False, separators=(',', ':'))

JS_TPL = r"""/*NUIT_JS_DEBUT*/
/* === Disposition des nuits (plan du jeu) : aperçu seul, ne modifie jamais items === */
const PLAN_ESPECES = __ESPECES__;
const PLAN_NUITS = /*PLAN_DEBUT*/__PLAN__/*PLAN_FIN*/;
let nuitSel=0;
function nuitEntItem(ent){ return items.find(i=>{ const d=DEFS[i.id]; if(!d||d.type!=="pokemon")return false; const sp=speciesOf(d); const npc=(i.extra&&i.extra.npc)||null; return npc===ent||sp===ent||(typeof PLAN_ESPECES!=="undefined"&&PLAN_ESPECES[sp]===ent); })||null; }
function nuitSetDir(it,dir){
  const d=DEFS[it.id]; if(!d||d.type!=="pokemon")return;
  const ex=Object.assign({}, it.extra||{}, {pdir:dir, dir:dir});
  if(!ex.panim) ex.panim=pnjHasIdle(d)?"Idle":"Pose fixe";
  const r=pnjRaw({id:it.id,extra:ex},d);
  [[itemsLayer,true],[dayItemsMirror,false]].forEach(pair=>{
    const L=pair[0]; if(!L)return; const el=L.querySelector('[data-uid="'+it.uid+'"]'); if(!el)return;
    const img=el.querySelector('img'); if(!img)return;
    img.src=pair[1]?srcAmb({src:r.src,id:d.id}):srcJour({src:r.src,id:d.id});
    img.style.width=(r.w*scale)+'px'; img.style.height=(r.h*scale)+'px';
    img.style.transform='scaleX('+(pnjFlip({id:it.id,extra:ex},d)?-1:1)+')';
  });
}
function nuitDir8(dx,dy){
  if(Math.abs(dx)<4&&Math.abs(dy)<4)return 0;
  if(Math.abs(dx)>=Math.abs(dy)*2)return dx>0?6:2;
  if(Math.abs(dy)>=Math.abs(dx)*2)return dy>0?0:4;
  if(dx>0)return dy>0?7:5;
  return dy>0?1:3;
}
const NUIT_BOARDS=[[544,224,64,13],[112,254,58,13]]; // tableaux des quetes/primes (sud-est emeraaude, sud-ouest lierre)
function nuitFaceBoard(x,y,w,h){ return NUIT_BOARDS.some(b=> x<b[0]+b[2]+40 && x+w>b[0]-40 && y<b[1]+b[3]+48 && y+h>b[1]-16); }
function appliquerNuit(){
  document.querySelectorAll(".nuitVis").forEach(e=>e.remove());
  if(!nuitSel||!PLAN_NUITS[nuitSel])return;
  const plan=PLAN_NUITS[nuitSel];
  // Absents : masqués (aucun marqueur, juste la disposition réelle de la nuit)
  (plan.absents||[]).forEach(ent=>{ const it=nuitEntItem(ent); if(!it)return;
    [itemsLayer,dayItemsMirror].forEach(L=>{ if(!L)return; const el=L.querySelector('[data-uid="'+it.uid+'"]'); if(el)el.style.display="none"; });
  });
  // Échanges de places + direction de la nouvelle place
  for(const ent in plan.deplacements){ const it=nuitEntItem(ent); if(!it)continue; const d=plan.deplacements[ent];
    [itemsLayer,dayItemsMirror].forEach(L=>{ if(!L)return; const el=L.querySelector('[data-uid="'+it.uid+'"]'); if(el){ el.style.left=(d[0]*scale)+"px"; el.style.top=(d[1]*scale)+"px"; } });
    if(plan.depl_dirs&&ent in plan.depl_dirs)nuitSetDir(it,plan.depl_dirs[ent]);
  }
  // Paires en scène : face à face selon leurs positions (après échanges)
  (plan.scenes||[]).forEach(pr=>{
    const ia=nuitEntItem(pr[0]), ib=nuitEntItem(pr[1]); if(!ia||!ib)return;
    const pa=plan.deplacements[pr[0]]||[ia.x,ia.y], pb=plan.deplacements[pr[1]]||[ib.x,ib.y];
    const ca=[pa[0]+ia.w/2,pa[1]+ia.h/2], cb=[pb[0]+ib.w/2,pb[1]+ib.h/2];
    if(!nuitFaceBoard(pa[0],pa[1],ia.w,ia.h))nuitSetDir(ia,nuitDir8(cb[0]-ca[0],cb[1]-ca[1]));
    if(!nuitFaceBoard(pb[0],pb[1],ib.w,ib.h))nuitSetDir(ib,nuitDir8(ca[0]-cb[0],ca[1]-cb[1]));
  });
  // Visiteurs : à la place libérée, direction de cette place (ou face au marché à l'entrée sud)
  (plan.visiteurs||[]).forEach((v,idx)=>{
    const def=CATALOG.find(x=>x.type==="pokemon"&&speciesOf(x)===v.espece&&pnjHasIdle(x))||CATALOG.find(x=>x.type==="pokemon"&&speciesOf(x)===v.espece);
    if(!def)return; const dir=(typeof v.dir==="number")?v.dir:0;
    const r=pnjRaw({id:def.id,extra:{panim:"Idle",pdir:dir,dir:dir}},def);
    [[itemsLayer,srcAmb({src:r.src,id:def.id})],[dayItemsMirror,srcJour({src:r.src,id:def.id})]].forEach(pair=>{
      const L=pair[0]; if(!L)return; const el=document.createElement("div"); el.className="placed nuitVis";
      el.style.cssText="position:absolute;left:"+(v.x*scale)+"px;top:"+(v.y*scale)+"px;z-index:"+(6000+idx)+";pointer-events:none";
      el.innerHTML='<img src="'+pair[1]+'" style="width:'+(r.w*scale)+'px;height:'+(r.h*scale)+'px">';
      L.appendChild(el);
    });
  });
  // Promeneur : regarde vers son premier point de passage
  if(plan.promeneur&&plan.promeneur.ent){ const it=nuitEntItem(plan.promeneur.ent); if(it)nuitSetDir(it,plan.promeneur.dir||0); }
}
const _renderItemsNuit=renderItems;
renderItems=function(){ _renderItemsNuit.apply(this,arguments); appliquerNuit(); };
document.querySelectorAll(".nuitBtn").forEach(b=>{ b.onclick=()=>{ nuitSel=+b.dataset.nuit;
  document.querySelectorAll(".nuitBtn").forEach(x=>x.classList.toggle("on",x===b));
  renderItems();
}; });
/*NUIT_JS_FIN*/"""
JS_BLOCK = JS_TPL.replace('__PLAN__', PLAN_JSON).replace('__ESPECES__', ESPECES_JSON)

t = INDEX.read_text(encoding='utf-8')
if '/*NUIT_JS_DEBUT*/' in t:
    t2 = re.sub(r'/\*NUIT_JS_DEBUT\*/.*?/\*NUIT_JS_FIN\*/', lambda m: JS_BLOCK, t, count=1, flags=re.S)
    assert t2 != t, "bloc nuit inchangé ?"
    INDEX.write_text(t2, encoding='utf-8')
    print("Bloc nuit rafraîchi (plan du jeu) dans index.html")
    sys.exit(0)

if 'nuitBtn' in t:
    print("ERREUR : index.html déjà patché mais sans marqueurs NUIT_JS_* — restaurer index.html.avant-nuits.bak puis relancer.", file=sys.stderr)
    sys.exit(2)
shutil.copy(INDEX, ED / 'index.html.avant-nuits.bak')

def rep(a, b, label):
    global t
    n = t.count(a); assert n == 1, f"{label}: {n} occurrence(s)"
    print(label, "OK"); t = t.replace(a, b)

rep("#wallRectPreview{",
    ".nuitVis{pointer-events:none!important}\n#wallRectPreview{",
    "1 CSS")

btns = '<span class="grp"><span class="lab">Disposition nuit :</span>'
btns += '<button data-nuit="0" class="ambBtn nuitBtn on">Base</button>'
for n in range(1, 8):
    btns += f'<button data-nuit="{n}" class="ambBtn nuitBtn">Nuit {n}</button>'
btns += '</span>\n      '
rep('<label class="chk"><input type="checkbox" id="snapChk" checked>',
    btns + '<label class="chk"><input type="checkbox" id="snapChk" checked>',
    "2 boutons HTML")

rep("demarrer();", JS_BLOCK + "\n\ndemarrer();", "3 logique JS")
INDEX.write_text(t, encoding='utf-8')
print("index.html patché ; backup : index.html.avant-nuits.bak")
