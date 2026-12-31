#!/usr/bin/env python3
"""Ajoute à l'éditeur Marché noir (8124) un sélecteur « Disposition nuit »
(Base / Nuit 1..7) qui prévisualise la disposition nocturne générée par
generer_dialogues_pnj.py : absents grisés + croix rouge, visiteurs aux
stands libérés, échanges de places appliqués à l'affichage, trajet du
promeneur en pointillés bleus. APERÇU SEUL : les données de la
disposition (items) ne sont jamais modifiées ni sauvegardées.
Relancer ce script rafraîchit uniquement le JSON des plans (entre les
marqueurs PLAN_DEBUT / PLAN_FIN)."""
import sys, json, re
sys.path.insert(0, '/home/user/PMDO-Destiny/tools')
import generer_dialogues_pnj as G
from pathlib import Path

ED = Path('/home/user/PMDO-Destiny/artwork/reverie-marche-noir/version-integree-meublee-v1/editeur-complet')
INDEX = ED / 'index.html'

placed = G.places_depuis_disposition()
plans = G.plan_des_nuits(placed)

def nom(ent):
    if ent in G.ENTITES: return G.ENTITES[ent]["nom"]
    if ent in G.ESPECES: return G.ESPECES[ent]["nom"]
    return ent

PLAN = {}
for n in range(1, 8):
    pl = plans[n]
    deps = {}
    for d in pl['deplacements']:
        deps[d['ent']] = [d['x'], d['y']]
    PLAN[str(n)] = {
        "absents": pl['absents'],
        "absents_noms": [nom(a) for a in pl['absents']],
        "visiteurs": [{"espece": v['espece'], "x": v['x'], "y": v['y']} for v in pl['visiteurs']],
        "visiteurs_noms": [f"{v['nom']} chez {nom(v['spot_de'])}" if v.get('spot_de') else f"{v['nom']} (entrée sud)" for v in pl['visiteurs']],
        "deplacements": deps,
        "promeneur": {"ent": pl['promeneur']['ent'], "nom": nom(pl['promeneur']['ent']),
                      "points": pl['promeneur']['points']} if pl.get('promeneur') else None,
    }
PLAN_JSON = json.dumps(PLAN, ensure_ascii=False, separators=(',', ':'))
ESPECES_JSON = json.dumps(G.ENT_PAR_ESPECE, ensure_ascii=False, separators=(',', ':'))

t = INDEX.read_text(encoding='utf-8')
if '/*PLAN_DEBUT*/' in t:
    # déjà patché : rafraîchir le JSON uniquement
    t2 = re.sub(r'/\*PLAN_DEBUT\*/.*?/\*PLAN_FIN\*/',
                '/*PLAN_DEBUT*/' + PLAN_JSON + '/*PLAN_FIN*/', t, count=1, flags=re.S)
    t2 = re.sub(r'const PLAN_ESPECES = \{.*?\};',
                'const PLAN_ESPECES = ' + ESPECES_JSON + ';', t2, count=1, flags=re.S)
    t2 = re.sub(r'function nuitEntItem\(ent\)\{.*?\n',
                'function nuitEntItem(ent){ return items.find(i=>{ const d=DEFS[i.id]; if(!d||d.type!=="pokemon")return false; const sp=speciesOf(d); const npc=(i.extra&&i.extra.npc)||null; return npc===ent||sp===ent||(typeof PLAN_ESPECES!=="undefined"&&PLAN_ESPECES[sp]===ent); })||null; }\n',
                t2, count=1, flags=re.S)
    assert t2 != t
    INDEX.write_text(t2, encoding='utf-8')
    print("Plan des nuits rafraîchi dans index.html")
    sys.exit(0)

import shutil
shutil.copy(INDEX, ED / 'index.html.avant-nuits.bak')

def rep(a, b, label):
    global t
    n = t.count(a); assert n == 1, f"{label}: {n} occurrence(s)"
    print(label, "OK"); t = t.replace(a, b)

# 1) CSS
rep("#wallRectPreview{",
    ".nuitVis{pointer-events:none!important}#nuitInfo{color:#ffd873;font-size:12px;margin-left:6px}\n#wallRectPreview{",
    "1 CSS")

# 2) Boutons dans la barre d'outils (après Zoom, avant Magnétisme)
btns = '<span class="grp"><span class="lab">Disposition nuit :</span>'
btns += '<button data-nuit="0" class="ambBtn nuitBtn on">Base</button>'
for n in range(1, 8):
    btns += f'<button data-nuit="{n}" class="ambBtn nuitBtn">Nuit {n}</button>'
btns += '</span><span id="nuitInfo"></span>\n      '
rep('<label class="chk"><input type="checkbox" id="snapChk" checked>',
    btns + '<label class="chk"><input type="checkbox" id="snapChk" checked>',
    "2 boutons HTML")

# 3) Logique JS avant demarrer()
JS = r"""
/* === Disposition des nuits : aperçu seul (ne modifie jamais items) === */
const PLAN_ESPECES = __ESPECES__;
const PLAN_NUITS = /*PLAN_DEBUT*/__PLAN__/*PLAN_FIN*/;
let nuitSel=0;
const nuitSvg=document.createElementNS("http://www.w3.org/2000/svg","svg");
nuitSvg.setAttribute("viewBox","0 0 "+W+" "+H); nuitSvg.setAttribute("preserveAspectRatio","none");
nuitSvg.style.cssText="position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;z-index:8500";
stage.appendChild(nuitSvg);
function nuitEntItem(ent){ return items.find(i=>{ const d=DEFS[i.id]; if(!d||d.type!=="pokemon")return false; const sp=speciesOf(d); const npc=(i.extra&&i.extra.npc)||null; return npc===ent||sp===ent||(typeof PLAN_ESPECES!=="undefined"&&PLAN_ESPECES[sp]===ent); })||null; }
function nuitEls(it){ const out=[]; [itemsLayer,dayItemsMirror].forEach(L=>{ if(!L)return; const el=L.querySelector('[data-uid="'+it.uid+'"]'); if(el)out.push(el); }); return out; }
function nuitSVG(tag,attrs){ const e=document.createElementNS("http://www.w3.org/2000/svg",tag); for(const k in attrs)e.setAttribute(k,attrs[k]); return e; }
function appliquerNuit(){
  document.querySelectorAll(".nuitVis").forEach(e=>e.remove());
  while(nuitSvg.firstChild)nuitSvg.removeChild(nuitSvg.firstChild);
  const info=document.getElementById("nuitInfo");
  if(!nuitSel||!PLAN_NUITS[nuitSel]){ if(info)info.textContent=""; return; }
  const plan=PLAN_NUITS[nuitSel];
  for(const ent in plan.deplacements){ const it=nuitEntItem(ent); if(!it)continue; const d=plan.deplacements[ent];
    nuitEls(it).forEach(el=>{ el.style.left=(d[0]*scale)+"px"; el.style.top=(d[1]*scale)+"px"; }); }
  (plan.absents||[]).forEach(ent=>{ const it=nuitEntItem(ent); if(!it)return;
    nuitEls(it).forEach(el=>{ el.style.opacity="0.18"; el.style.filter="grayscale(1)"; });
    const cx=it.x+it.w/2, cy=it.y+it.h-8, r=11;
    nuitSvg.appendChild(nuitSVG("line",{x1:cx-r,y1:cy-r,x2:cx+r,y2:cy+r,stroke:"#ff4d5e","stroke-width":4,"stroke-linecap":"round"}));
    nuitSvg.appendChild(nuitSVG("line",{x1:cx-r,y1:cy+r,x2:cx+r,y2:cy-r,stroke:"#ff4d5e","stroke-width":4,"stroke-linecap":"round"}));
  });
  (plan.visiteurs||[]).forEach((v,idx)=>{
    const def=CATALOG.find(x=>x.type==="pokemon"&&speciesOf(x)===v.espece&&pnjHasIdle(x))||CATALOG.find(x=>x.type==="pokemon"&&speciesOf(x)===v.espece);
    if(!def)return; const r=pnjRaw({id:def.id,extra:{panim:"Idle",pdir:0}},def);
    [[itemsLayer,srcAmb({src:r.src,id:def.id})],[dayItemsMirror,srcJour({src:r.src,id:def.id})]].forEach(pair=>{
      const L=pair[0]; if(!L)return; const el=document.createElement("div"); el.className="placed nuitVis";
      el.style.cssText="position:absolute;left:"+(v.x*scale)+"px;top:"+(v.y*scale)+"px;z-index:"+(6000+idx)+";pointer-events:none";
      el.innerHTML='<img src="'+pair[1]+'" style="width:'+(r.w*scale)+'px;height:'+(r.h*scale)+'px">';
      L.appendChild(el);
    });
  });
  const prom=plan.promeneur;
  if(prom&&prom.points&&prom.points.length){
    const pts=prom.points.map(p=>p[0]+","+p[1]).join(" ");
    nuitSvg.appendChild(nuitSVG("polyline",{points:pts,fill:"none",stroke:"#4d9fff","stroke-width":3,"stroke-dasharray":"10 7",opacity:.95}));
    prom.points.forEach((p,i)=>{ nuitSvg.appendChild(nuitSVG("circle",{cx:p[0],cy:p[1],r:12,fill:"#1d3f7d",stroke:"#bcd6ff","stroke-width":2}));
      const tx=nuitSVG("text",{x:p[0],y:p[1]+5,"text-anchor":"middle",fill:"#fff","font-size":"15","font-weight":"bold"}); tx.textContent=String(i+1); nuitSvg.appendChild(tx); });
    const it=nuitEntItem(prom.ent);
    if(it){ const bx=it.x+it.w-4, by=it.y-8;
      nuitSvg.appendChild(nuitSVG("circle",{cx:bx,cy:by,r:13,fill:"#28498f",stroke:"#d3e4ff","stroke-width":2}));
      const tx=nuitSVG("text",{x:bx,y:by+6,"text-anchor":"middle",fill:"#fff","font-size":"16","font-weight":"bold"}); tx.textContent="P"; nuitSvg.appendChild(tx); }
  }
  if(info)info.textContent="Nuit "+nuitSel+" — absents : "+(plan.absents_noms||[]).join(", ")+" · visiteurs : "+(plan.visiteurs_noms||[]).join(", ")+" · promeneur : "+(plan.promeneur?plan.promeneur.nom:"—");
}
const _renderItemsNuit=renderItems;
renderItems=function(){ _renderItemsNuit.apply(this,arguments); appliquerNuit(); };
document.querySelectorAll(".nuitBtn").forEach(b=>{ b.onclick=()=>{ nuitSel=+b.dataset.nuit;
  document.querySelectorAll(".nuitBtn").forEach(x=>x.classList.toggle("on",x===b));
  renderItems();
}; });
"""
rep("demarrer();", JS.replace('__PLAN__', PLAN_JSON).replace('__ESPECES__', ESPECES_JSON) + "\ndemarrer();", "3 logique JS")

INDEX.write_text(t, encoding='utf-8')
print("index.html patché ; backup : index.html.avant-nuits.bak")
