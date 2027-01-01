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
        prom_out = {"ent": prom_ent, "dir": pdir_prom, "points": [list(q) for q in pts]}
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
function nuitEntItem(ent){ return items.find(i=>entOfItem(i)===ent)||null; }
function entOfItem(i){ var d=DEFS[i.id]; if(!d)return null; var sp=speciesOf(d); var npc=(i.extra&&i.extra.npc)||null; return (npc===null||npc===sp)?(PLAN_ESPECES[sp]||sp):npc; }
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
  var ghostAll=(typeof editMode!=="undefined"&&editMode);
  (plan.absents||[]).forEach(ent=>{ const it=nuitEntItem(ent); if(!it)return;
    [itemsLayer,dayItemsMirror].forEach(L=>{ if(!L)return; const el=L.querySelector('[data-uid="'+it.uid+'"]'); if(el){ el.style.display=ghostAll?"block":"none"; el.style.opacity=ghostAll?"0.25":""; el.style.filter=ghostAll?"grayscale(1)":""; } });
  });
  // Échanges de places + direction de la nouvelle place
  for(const ent in plan.deplacements){ const it=nuitEntItem(ent); if(!it)continue; const d=plan.deplacements[ent];
    [itemsLayer,dayItemsMirror].forEach(L=>{ if(!L)return; const el=L.querySelector('[data-uid="'+it.uid+'"]'); if(el){ el.style.left=(d[0]*scale)+"px"; el.style.top=(d[1]*scale)+"px"; } });
    if(plan.depl_dirs&&ent in plan.depl_dirs)nuitSetDir(it,plan.depl_dirs[ent]);
  }
  // Paires en scène : face à face selon leurs positions (après échanges)
  (typeof CONNEXIONS!=="undefined"&&CONNEXIONS&&CONNEXIONS.length?CONNEXIONS:(plan.scenes||[])).forEach(pr=>{ if((plan.absents||[]).indexOf(pr[0])>=0||(plan.absents||[]).indexOf(pr[1])>=0)return;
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
  if(plan.promeneur&&plan.promeneur.ent){ const it=nuitEntItem(plan.promeneur.ent); if(it){ var pd=plan.promeneur.dir; if(plan.promeneur.points&&plan.promeneur.points.length){ var pp0=plan.promeneur.points[0]; var dp0=plan.deplacements[plan.promeneur.ent]||[it.x,it.y]; pd=nuitDir8(pp0[0]-dp0[0],pp0[1]-dp0[1]); } nuitSetDir(it,pd||0); } }
}
const _renderItemsNuit=renderItems;
renderItems=function(){ _renderItemsNuit.apply(this,arguments); appliquerNuit(); };
document.querySelectorAll(".nuitBtn").forEach(b=>{ b.onclick=()=>{ nuitSel=+b.dataset.nuit;
  document.querySelectorAll(".nuitBtn").forEach(x=>x.classList.toggle("on",x===b));
  renderItems();
}; });

/* === Édition custom des nuits par l'utilisateur (éditeur) === */
const PLAN_NUITS_DEF = JSON.parse(JSON.stringify(PLAN_NUITS));
var CONNEXIONS = [];
(function(){ var seen={}; for(var n0=1;n0<=7;n0++){ ((PLAN_NUITS[n0]&&PLAN_NUITS[n0].scenes)||[]).forEach(function(pr){ var k=[pr[0],pr[1]].sort().join("|"); if(!seen[k]){seen[k]=1; CONNEXIONS.push([pr[0],pr[1]]);} }); } })();
var editMode=false, editTool="absent", editPending=null;
var MARCHANDS_NUIT=["Ectoplasma","Corboss","Mimiqui"];
const editBtn=document.createElement("button"); editBtn.className="ambBtn"; editBtn.textContent="✎ Éditer la nuit"; editBtn.id="btnEditNuit";
const nuitGrp=document.querySelectorAll(".nuitBtn")[0].closest(".grp"); if(nuitGrp)nuitGrp.appendChild(editBtn);
const editPanel=document.createElement("div"); editPanel.id="editNuitPanel";
editPanel.style.cssText="display:none;margin:6px 0 2px;padding:8px 10px;border:1px solid #584b7d;border-radius:10px;background:#1d1730;font-size:13px";
editPanel.innerHTML="<b style='color:#ffd873'>Édition nuit <span id=editNuitNo></span></b> : "+
 "<button class=ambBtn data-tool=absent>👻 Absent</button> "+
 "<button class=ambBtn data-tool=echange>🔀 Échange</button> "+
 "<button class=ambBtn data-tool=visiteur>🎟️ Visiteur</button> "+
 "<button class=ambBtn data-tool=connexion>💬 Connexion</button> "+
 "<button class=ambBtn data-tool=promeneur>🚶 Promeneur</button> "+
 "<button class=ambBtn data-tool=trajet>📍 Trajet</button> "+
 "<select id=editEspece style='margin-left:6px'></select> "+
 "<button class=ambBtn id=btnResetNuit>↺ Réinitialiser la nuit</button> "+
 "<button class=ambBtn id=btnSaveNuits style='border-color:#ffd873;color:#ffd873'>💾 Sauvegarder (éditeur + jeu)</button> "+
 "<div id=editInfo style='margin-top:5px;color:#cfc4f5'>Clique un Pokémon selon l'outil choisi. La disposition « Base » ne change jamais.</div>";
if(nuitGrp&&nuitGrp.parentElement)nuitGrp.parentElement.appendChild(editPanel);
(function(){ var sel=document.getElementById("editEspece"); if(!sel)return; var vu={};
 CATALOG.filter(function(x){return x.type==="pokemon";}).forEach(function(x){ var sp=speciesOf(x); if(vu[sp])return; vu[sp]=1; var o=document.createElement("option"); o.value=sp; o.textContent=(x.name||sp); sel.appendChild(o); });
 var b0=editPanel.querySelector('[data-tool="absent"]'); if(b0)b0.classList.add("on");
})();
const editSvg=document.createElementNS("http://www.w3.org/2000/svg","svg");
editSvg.setAttribute("viewBox","0 0 "+W+" "+H); editSvg.setAttribute("preserveAspectRatio","none");
editSvg.style.cssText="position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;z-index:8700;display:none";
stage.appendChild(editSvg);
const editCapture=document.createElement("div");
editCapture.style.cssText="position:absolute;left:0;top:0;width:100%;height:100%;z-index:8800;display:none;cursor:crosshair";
stage.appendChild(editCapture);
function editSvgEl(tag,attrs){ var e=document.createElementNS("http://www.w3.org/2000/svg",tag); for(var k in attrs)e.setAttribute(k,attrs[k]); return e; }
function editInfo(txt){ var el=document.getElementById("editInfo"); if(el)el.textContent=txt; }
function entVisPos(ent){ var it=nuitEntItem(ent); if(!it)return null; var plan=PLAN_NUITS[nuitSel]; var d=plan&&plan.deplacements[ent]; var X=d?d[0]:it.x, Y=d?d[1]:it.y; return [X+it.w/2, Y+it.h-8, it]; }
function editRenderOverlay(){
  while(editSvg.firstChild)editSvg.removeChild(editSvg.firstChild);
  if(!editMode)return;
  var plan=PLAN_NUITS[nuitSel]; if(!plan)return;
  CONNEXIONS.forEach(function(pr){
    var pa=entVisPos(pr[0]), pb=entVisPos(pr[1]); if(!pa||!pb)return;
    var abs=(plan.absents||[]).indexOf(pr[0])>=0||(plan.absents||[]).indexOf(pr[1])>=0;
    editSvg.appendChild(editSvgEl("line",{x1:pa[0],y1:pa[1],x2:pb[0],y2:pb[1],stroke:abs?"#ff4d5e":"#e8e2ff","stroke-width":2.5,opacity:abs?0.35:0.55,"stroke-dasharray":"7 5"}));
  });
  if(editPending){ var pp=entVisPos(editPending); if(pp)editSvg.appendChild(editSvgEl("circle",{cx:pp[0],cy:pp[1],r:26,fill:"none",stroke:"#ffd873","stroke-width":3})); }
  if(plan.promeneur&&plan.promeneur.points&&plan.promeneur.points.length){
    var pts=plan.promeneur.points.map(function(q){return q[0]+","+q[1];}).join(" ");
    editSvg.appendChild(editSvgEl("polyline",{points:pts,fill:"none",stroke:"#4d9fff","stroke-width":3,"stroke-dasharray":"10 7",opacity:.8}));
    plan.promeneur.points.forEach(function(q,i){ editSvg.appendChild(editSvgEl("circle",{cx:q[0],cy:q[1],r:11,fill:"#1d3f7d",stroke:"#bcd6ff","stroke-width":2})); var tx=editSvgEl("text",{x:q[0],y:q[1]+4,"text-anchor":"middle",fill:"#fff","font-size":"13","font-weight":"bold"}); tx.textContent=String(i+1); editSvg.appendChild(tx); });
  }
}
function pairOf(plan,ent){
  var it=nuitEntItem(ent); if(!it||!plan.deplacements[ent])return null;
  for(var e2 in plan.deplacements){ var it2=nuitEntItem(e2); if(it2&&plan.deplacements[e2][0]===it.x&&plan.deplacements[e2][1]===it.y&&plan.deplacements[ent][0]===it2.x&&plan.deplacements[ent][1]===it2.y)return e2; }
  return null;
}
function retirerEchange(plan,ent){
  var autre=pairOf(plan,ent);
  delete plan.deplacements[ent];
  if(autre)delete plan.deplacements[autre];
  var it=nuitEntItem(ent);
  if(it){ for(var e3 in plan.deplacements){ if(plan.deplacements[e3][0]===it.x&&plan.deplacements[e3][1]===it.y)delete plan.deplacements[e3]; } }
}
function nettoyerEntNuit(plan,ent){
  retirerEchange(plan,ent);
  if(plan.promeneur&&plan.promeneur.ent===ent)plan.promeneur=null;
  (plan.visiteurs||[]).forEach(function(v){ if(v.spot===ent)v.spot=null; });
}
function connIndex(a,b){ return CONNEXIONS.findIndex(function(pr){ return (pr[0]===a&&pr[1]===b)||(pr[0]===b&&pr[1]===a); }); }
editCapture.addEventListener("pointerdown",function(ev){
  ev.preventDefault(); ev.stopPropagation();
  var plan=PLAN_NUITS[nuitSel]; if(!plan)return;
  var p=nativePos(ev);
  var it=null,bd=1e18; items.forEach(function(i){ var d=DEFS[i.id]; if(!d||d.type!=="pokemon")return; var dp0=plan.deplacements[entOfItem(i)]; var X0=dp0?dp0[0]:i.x, Y0=dp0?dp0[1]:i.y; var cx=X0+i.w/2, cy=Y0+i.h-8; var dd=(cx-p.x)*(cx-p.x)+(cy-p.y)*(cy-p.y); if(dd<bd){bd=dd;it=i;} });
  if(bd>44*44)it=null;
  var ent=it?entOfItem(it):null;
  var estAbsent=ent&&(plan.absents||[]).indexOf(ent)>=0;
  if(editTool==="absent"){
    if(!ent){ editInfo("Clique un Pokémon pour le rendre absent ou présent cette nuit."); }
    else if(MARCHANDS_NUIT.indexOf(ent)>=0){ editInfo(ent+" est un marchand : il est toujours là."); }
    else{
      var ix=plan.absents.indexOf(ent);
      if(ix>=0){ plan.absents.splice(ix,1); editInfo(ent+" est de retour cette nuit."); }
      else{ plan.absents.push(ent); nettoyerEntNuit(plan,ent); editInfo(ent+" absent cette nuit (il reviendra les nuits suivantes)."); }
    }
  } else if(editTool==="echange"){
    if(!ent){ editInfo("Clique un premier Pokémon, puis un deuxième : ils échangeront leurs places en arrivant."); }
    else if(estAbsent){ editInfo(ent+" est absent cette nuit : remets-le d'abord avec l'outil 👻 Absent."); }
    else if(editPending===ent){ editPending=null; editInfo("Échange annulé."); }
    else if(!editPending){
      if(plan.deplacements[ent]){ retirerEchange(plan,ent); editInfo("Échange de "+ent+" retiré."); }
      else{ editPending=ent; editInfo(ent+" sélectionné — clique le deuxième Pokémon."); }
    } else {
      var A=nuitEntItem(editPending);
      if(A&&it&&A!==it){
        retirerEchange(plan,editPending); retirerEchange(plan,ent);
        plan.deplacements[editPending]=[it.x,it.y];
        plan.deplacements[ent]=[A.x,A.y];
        editInfo(editPending+" ↔ "+ent+" : ils échangeront leurs places cette nuit.");
      }
      editPending=null;
    }
  } else if(editTool==="visiteur"){
    var sel=document.getElementById("editEspece"); var esp=sel?sel.value:"garbodor";
    var vi=-1,vd=34*34;
    (plan.visiteurs||[]).forEach(function(v,k){ var dd2=(v.x+16-p.x)*(v.x+16-p.x)+(v.y+24-p.y)*(v.y+24-p.y); if(dd2<vd){vd=dd2;vi=k;} });
    if(vi>=0){
      if(ev.shiftKey){ var rv=plan.visiteurs.splice(vi,1)[0]; editInfo("Visiteur "+rv.espece+" retiré."); }
      else{ plan.visiteurs[vi].dir=((plan.visiteurs[vi].dir||0)+1)%8; editInfo(plan.visiteurs[vi].espece+" tourne : direction "+plan.visiteurs[vi].dir+" (clic = tourner d'un cran, Maj+clic = retirer)."); }
    } else {
      var spot=null,bds=1e18; (plan.absents||[]).forEach(function(a){ var ai=nuitEntItem(a); if(!ai)return; var dd2=(ai.x-p.x)*(ai.x-p.x)+(ai.y-p.y)*(ai.y-p.y); if(dd2<bds){bds=dd2;spot=a;} });
      var useSpot=spot&&bds<=64*64; var sit=useSpot?nuitEntItem(spot):null;
      var sdir=4;
      if(sit){ sdir=(sit.extra&&typeof sit.extra.pdir==="number")?sit.extra.pdir:((sit.extra&&typeof sit.extra.dir==="number")?sit.extra.dir:0); }
      plan.visiteurs.push({espece:esp, x:useSpot?sit.x:Math.round(p.x), y:useSpot?sit.y:Math.round(p.y), dir:sdir, spot:useSpot?spot:null});
      editInfo(esp+" visiteur "+(useSpot?("chez "+spot+" (sa direction)"):"à l'endroit cliqué, face au marché")+". Clique-le pour tourner, Maj+clic pour retirer.");
    }
  } else if(editTool==="connexion"){
    if(!ent){ editInfo("Clique un Pokémon, puis son interlocuteur : ils seront reliés (scène surprise entre eux quand ils sont là)."); }
    else if(editPending===ent){ editPending=null; editInfo("Connexion annulée."); }
    else if(!editPending){ editPending=ent; editInfo(ent+" sélectionné — clique son interlocuteur."); }
    else{
      var ci=connIndex(editPending,ent);
      if(ci>=0){ CONNEXIONS.splice(ci,1); editInfo("Connexion "+editPending+" — "+ent+" retirée."); }
      else{ CONNEXIONS.push([editPending,ent]); editInfo("Connexion créée : "+editPending+" — "+ent+" (scène surprise quand ils sont présents tous les deux)."); }
      editPending=null;
    }
  } else if(editTool==="promeneur"){
    if(!ent){ editInfo("Clique le Pokémon qui marchera cette nuit."); }
    else if(estAbsent){ editInfo(ent+" est absent cette nuit : remets-le d'abord avec l'outil 👻 Absent."); }
    else{
      plan.promeneur={ent:ent, points:(plan.promeneur&&plan.promeneur.points&&plan.promeneur.points.length)?plan.promeneur.points:[[264,376],[340,340],[440,352],[340,384]]};
      editInfo(ent+" devient le promeneur de cette nuit. Outil 📍 Trajet pour ajuster son chemin.");
    }
  } else if(editTool==="trajet"){
    if(!plan.promeneur){ editInfo("Choisis d'abord un promeneur avec l'outil 🚶 Promeneur."); }
    else{
      var pts=plan.promeneur.points||(plan.promeneur.points=[]);
      var pidx=-1; pts.forEach(function(q,k){ if(Math.hypot(q[0]-p.x,q[1]-p.y)<18)pidx=k; });
      if(pidx>=0){ pts.splice(pidx,1); editInfo("Point retiré — il reste "+pts.length+" point(s)."); }
      else{ pts.push([Math.round(p.x/8)*8, Math.round(p.y/8)*8]); editInfo("Point ajouté — "+pts.length+" point(s) sur le trajet."); }
    }
  }
  renderItems(); editRenderOverlay();
});
editBtn.onclick=function(){
  if(!nuitSel){ setMsg("Choisis d'abord une nuit (1 à 7) dans « Disposition nuit » pour l'éditer."); return; }
  editMode=!editMode;
  editBtn.classList.toggle("on",editMode);
  editPanel.style.display=editMode?"block":"none";
  editCapture.style.display=editMode?"block":"none";
  editSvg.style.display=editMode?"block":"none";
  var nn=document.getElementById("editNuitNo"); if(nn)nn.textContent=" "+nuitSel;
  if(editMode){ editPending=null; editInfo("Nuit "+nuitSel+" : clique un Pokémon selon l'outil choisi. 👻=absent · 🔀=échange · 🎟️=visiteur (liste d'espèces) · 💬=connexion · 🚶=promeneur · 📍=trajet."); editRenderOverlay(); }
  renderItems();
};
editPanel.querySelectorAll("[data-tool]").forEach(function(b){ b.onclick=function(){ editTool=b.dataset.tool; editPending=null; editPanel.querySelectorAll("[data-tool]").forEach(function(x){x.classList.toggle("on",x===b);}); editInfo("Outil « "+b.textContent.trim()+" » actif."); editRenderOverlay(); }; });
document.querySelectorAll(".nuitBtn").forEach(function(b){ b.addEventListener("click",function(){ if(editMode){ var nn2=document.getElementById("editNuitNo"); if(nn2)nn2.textContent=" "+nuitSel; editPending=null; editRenderOverlay(); } }); });
document.getElementById("btnResetNuit").onclick=function(){
  if(!nuitSel)return;
  PLAN_NUITS[nuitSel]=JSON.parse(JSON.stringify(PLAN_NUITS_DEF[nuitSel]));
  editPending=null; renderItems(); editRenderOverlay();
  editInfo("Nuit "+nuitSel+" réinitialisée au plan d'origine du jeu. Clique 💾 Sauvegarder pour appliquer au jeu.");
};
document.getElementById("btnSaveNuits").onclick=function(){
  var payload={nuits:{},connexions:CONNEXIONS};
  for(var n=1;n<=7;n++){ var pp=PLAN_NUITS[n]; payload.nuits[String(n)]={absents:pp.absents||[], visiteurs:(pp.visiteurs||[]).map(function(v){return {espece:v.espece,x:v.x,y:v.y,dir:v.dir||0,spot:v.spot||null};}), deplacements:pp.deplacements||{}, promeneur:pp.promeneur?{ent:pp.promeneur.ent,points:pp.promeneur.points||[]}:null}; }
  editInfo("Sauvegarde en cours + régénération du plan du jeu…");
  fetch("/api/plan_nuits",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)}).then(function(r){return r.json();}).then(function(J){
    if(J&&J.ok){ editInfo("✅ Sauvegardé ! "+CONNEXIONS.length+" connexions, plan régénéré pour le jeu : "+J.regen+(J.regen?"":" (voir le log du serveur)")+". Teste en PMDO Dev."); }
    else editInfo("Erreur serveur : "+((J&&J.error)||"réponse inattendue"));
  }).catch(function(e){ editInfo("Erreur réseau : "+e); });
};
fetch("/api/plan_nuits").then(function(r){ return r.ok?r.json():null; }).then(function(J){
  if(J&&J.ok&&J.plan&&J.plan.nuits){ for(var n=1;n<=7;n++){ var src=J.plan.nuits[String(n)]; if(src)PLAN_NUITS[n]=Object.assign({},PLAN_NUITS[n],src); } if(Array.isArray(J.plan.connexions))CONNEXIONS=J.plan.connexions; renderItems(); if(editMode)editRenderOverlay(); }
}).catch(function(){});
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
