#!/usr/bin/env python3
"""Patch PNJ de référence pour l'éditeur complet Marché noir (8124).

Réimplémente, d'après docs/POLISH_MARCHE_102.md (§8, §9, §10), le mode PNJ
de la workspace de référence :
- §8 : barre « PNJ » visible quand un Pokémon placé est sélectionné
  (Animation Idle/Sleep/Pose fixe, Direction 0-7, Emote ; stocké dans
  extra.panim / extra.pdir / extra.pemote ; export animation, direction,
  direction_nom, emote, fichier_sprite, entite).
- §9 : bouton « + PNJ (entité) » + panneau #pnjNewBar (Espèce, Animation,
  Direction, Emote, Nom d'entité) ; ajouterPnj() crée une vraie entité
  (extra.entite = true) ensuite reprise par appliquer_pnj_marche.py.
- §10 : les 9 espèces encore en pose PNG statique reçoivent leurs 8 GIF
  Idle déjà présents dans assets/pokemon (anim + dirs + pose au catalogue,
  variantes d'ambiance produites) ; les 13 PNJ moteur sont ajoutés au
  DEFAULT_LAYOUT (positions/directions lues dans le .rsground).
- Ajout libre d'espèces PMDO : panneau branché sur /api/pokemon_fichiers et
  /api/pokemon_ajouter du serveur 8124 (servir_editeur_8124.py).

Usage : python3 patch_pnj_reference.py [--check]
Le patch est idempotent : si la barre PNJ est déjà là, il s'arrête.
Sauvegarde horodatée de index.html / catalogue.json dans runtime/.
"""
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
INDEX = HERE / "index.html"
CATJ = HERE / "catalogue.json"
ASSETS = HERE / "assets"
AMB_GAINS = {
    "jour": (1.05, 1.02, 0.98),
    "aube": (1.07, 0.89, 0.96),
    "crepuscule": (1.10, 0.85, 0.69),
    "nuit": (0.52, 0.62, 0.94),
}
STATIC_9 = ["murkrow", "gulpin", "sneasel", "thievul", "gliscor",
            "sableye", "furret", "croagunk", "meowth"]


def gif_size(p: Path):
    with Image.open(p) as im:
        return im.size


def amb_variant(src_rel: str, amb: str, gains) -> int:
    """Génère assets/amb/<amb>/<src sans 'assets/'> si absente. 1 si créée."""
    rel = src_rel[len("assets/"):] if src_rel.startswith("assets/") else src_rel
    src = HERE / src_rel
    dst = ASSETS / "amb" / amb / rel
    if dst.exists() or not src.exists():
        return 0
    dst.parent.mkdir(parents=True, exist_ok=True)
    gr, gg, gb = gains
    frames, durs = [], []
    with Image.open(src) as im:
        for fr in range(getattr(im, "n_frames", 1)):
            im.seek(fr)
            f = im.convert("RGBA")
            r, g, b, a = f.split()
            r = r.point(lambda v: min(255, int(v * gr)))
            g = g.point(lambda v: min(255, int(v * gg)))
            b = b.point(lambda v: min(255, int(v * gb)))
            frames.append(Image.merge("RGBA", (r, g, b, a)))
            durs.append(im.info.get("duration", 100))
        loop = im.info.get("loop", 0)
    frames[0].save(dst, save_all=True, append_images=frames[1:],
                   duration=durs, loop=loop, disposal=2)
    return 1


def fix_catalog_entries(entries):
    """Ajoute anim/dirs/pose aux espèces statiques dont les GIF existent,
    et pose/posew/poseh partout où le PNG d'origine existe."""
    changed = 0
    for e in entries:
        if e.get("type") != "pokemon":
            continue
        sp = e.get("espece") or e["id"].replace("pokemon_", "").replace("_sleep", "")
        pose_path = ASSETS / "pokemon" / f"{sp}.png"
        if pose_path.exists():
            pw, ph = gif_size(pose_path)
            if e.get("pose") != f"assets/pokemon/{sp}.png":
                e["pose"] = f"assets/pokemon/{sp}.png"
                e["posew"], e["poseh"] = pw, ph
                changed += 1
        if e.get("anim"):
            continue
        dirs = {}
        for k in range(8):
            f = ASSETS / "pokemon" / f"{sp}_idle_{k}.gif"
            if f.exists():
                w, h = gif_size(f)
                dirs[str(k)] = {"src": f"assets/pokemon/{sp}_idle_{k}.gif", "w": w, "h": h}
        if len(dirs) == 8:
            e["anim"] = "idle"
            e["dirs"] = dirs
            e["src"] = dirs["0"]["src"]
            e["w"], e["h"] = dirs["0"]["w"], dirs["0"]["h"]
            changed += 1
    return changed


def catalog_inline_span(h: str):
    """Retourne (start, end) du tableau const CATALOG = [...]; (ligne unique)."""
    lines = h.split("\n")
    for i, ln in enumerate(lines):
        if ln.lstrip().startswith("const CATALOG = ["):
            return lines, i
    raise SystemExit("CATALOG inline introuvable")


def patch_catalog(h: str):
    # catalogue.json
    cat = json.loads(CATJ.read_text(encoding="utf-8"))
    n1 = fix_catalog_entries(cat)
    CATJ.write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")
    # CATALOG inline
    lines, li = catalog_inline_span(h)
    line = lines[li]
    m = re.match(r"^(.*const CATALOG = )(\[.*\]);\s*$", line)
    assert m, "ligne CATALOG inattendue"
    entries = json.loads(m.group(2))
    n2 = fix_catalog_entries(entries)
    lines[li] = m.group(1) + json.dumps(entries, ensure_ascii=False, separators=(",", ":")) + ";"
    h = "\n".join(lines)
    # variantes d'ambiance manquantes pour les nouveaux dirs
    created = 0
    for e in entries:
        if e.get("type") == "pokemon" and isinstance(e.get("dirs"), dict):
            for dv in e["dirs"].values():
                for amb, gains in AMB_GAINS.items():
                    created += amb_variant(dv["src"], amb, gains)
    print(f"catalogue: {n1} entrées corrigées (fichier), {n2} (inline), "
          f"{created} variantes d'ambiance créées")
    return h


PNJ_BAR_HTML = (
    '<div id="pnjBar" style="display:none;margin-top:6px;border:1px solid #666;padding:6px">'
    '<b>PNJ</b> <label>Animation <select id="pnjAnimSel"></select></label> '
    '<label>Direction <select id="pnjDirSel"></select></label> '
    '<label>Emote <select id="pnjEmoteSel"></select></label> '
    '<span id="pnjBarInfo"></span></div>'
)
PNJ_NEW_HTML = (
    '<div id="pnjNewBar" style="display:none;margin-top:6px;border:1px solid #666;padding:6px">'
    '<b>+ PNJ (entité)</b> — crée un vrai PNJ du moteur (animation, direction, emote) ; '
    'l’espèce choisie est aussi armée pour un clic sur la carte.<br>'
    '<label>Espèce <select id="pnjNewSpecies"></select></label> '
    '<label>Animation <select id="pnjNewAnim"></select></label> '
    '<label>Direction <select id="pnjNewDir"></select></label> '
    '<label>Emote <select id="pnjNewEmote"></select></label> '
    '<label>Nom d’entité <input id="pnjNewName" type="text" placeholder="Nom unique (ex. EscrocoTest)"></label> '
    '<button id="btnAjouterPnj">Placer le PNJ au centre</button> <span id="pnjNewInfo"></span><br>'
    '<b>Ajouter un Pokémon PMDO au catalogue</b> (sprites déposés dans <code>assets/pokemon/</code> : '
    '<code>espece_idle_0.gif … espece_idle_7.gif</code>) : '
    '<label>Espèce <select id="pmdoSpecies"></select></label> '
    '<label>ou tapée <input id="pmdoEspeceTxt" type="text" placeholder="ex. absol"></label> '
    '<label>Nom affiché <input id="pmdoNom" type="text" placeholder="optionnel"></label> '
    '<label>Animation <input id="pmdoAnim" type="text" value="idle" size="6"></label> '
    '<button id="btnPmdoAjouter">Ajouter au catalogue</button> <span id="pmdoInfo"></span></div>'
)

PNJ_HELPERS = r'''
const DIR_LABELS=["Bas","Bas-gauche","Gauche","Haut-gauche","Haut","Haut-droit","Droite","Bas-droit"];
const PNJ_EMOTES=[["","(aucune)"],["happy","Content (happy)"],["question","Question"],["exclaim","Exclamation"],["angry","En colère"],["sad","Triste"],["love","Amour"]];
function speciesOf(d){ if(!d)return""; if(d.espece)return d.espece; const m=/\(([^)]+)\)\s*$/.exec(d.name||""); if(m)return m[1]; return (d.id||"").replace(/^pokemon_/,"").replace(/_sleep$/,""); }
function pnjHasIdle(d){ return !!(d&&d.dirs&&Object.keys(d.dirs).length>1); }
function pnjAnimsFor(d){ const out=[]; if(pnjHasIdle(d))out.push(["Idle","Idle"]); if(d&&d.anim==="sleep")out.push(["Sleep","Sleep"]); out.push(["Pose fixe","Pose fixe"]); return out; }
function pnjChoice(it,d){ const dd=d||DEFS[it.id]; const ex=(it&&it.extra)||{}; let anim=ex.panim; if(!anim)anim=(dd&&dd.anim==="sleep")?"Sleep":(pnjHasIdle(dd)?"Idle":"Pose fixe"); const pdir=(typeof ex.pdir==="number")?ex.pdir:((typeof ex.dir==="number")?ex.dir:0); return {anim:anim,pdir:pdir,pemote:ex.pemote||""}; }
function pnjRaw(it,d){ const ch=pnjChoice(it,d); const ep={src:(d.pose||d.src),w:d.posew||d.w,h:d.poseh||d.h,flip:false}; if(ch.anim==="Sleep"){ let sd=null; if(d.anim==="sleep")sd=d; else { const sp=speciesOf(d); sd=CATALOG.find(x=>x.type==="pokemon"&&x.anim==="sleep"&&speciesOf(x)===sp)||null; } if(sd){ if(sd.dirs&&Object.keys(sd.dirs).length>1&&sd.dirs[ch.pdir]){ const x=sd.dirs[ch.pdir]; return {src:x.src,w:x.w,h:x.h,flip:false}; } const x=(sd.dirs&&sd.dirs[0])||sd; return {src:x.src,w:x.w,h:x.h,flip:[5,6,7].indexOf(ch.pdir)>=0}; } return ep; } if(ch.anim==="Idle"&&pnjHasIdle(d)){ const x=d.dirs[ch.pdir]||d.dirs[0]; return {src:x.src,w:x.w,h:x.h,flip:false}; } return ep; }
function pnjFlip(it,d){ try{ return !!pnjRaw(it,d).flip; }catch(e){ return false; } }
function fillDirSelect(sel,val){ if(!sel)return; sel.innerHTML=""; for(let k=0;k<8;k++){ const o=document.createElement("option"); o.value=k; o.textContent=k+" — "+DIR_LABELS[k]; sel.appendChild(o); } sel.value=String(val); }
function fillEmoteSelect(sel,val){ if(!sel)return; sel.innerHTML=""; for(const pr of PNJ_EMOTES){ const o=document.createElement("option"); o.value=pr[0]; o.textContent=pr[1]; sel.appendChild(o); } sel.value=val||""; }
function fillAnimSelect(sel,d,val){ if(!sel)return; sel.innerHTML=""; for(const pr of pnjAnimsFor(d)){ const o=document.createElement("option"); o.value=pr[0]; o.textContent=pr[1]; sel.appendChild(o); } if(val)sel.value=val; }
function updatePnjBar(){ const bar=document.getElementById("pnjBar"); if(!bar)return; const it=selected(); const d=it?DEFS[it.id]:null; if(!it||!d||d.type!=="pokemon"){ bar.style.display="none"; return; } const ch=pnjChoice(it,d); fillAnimSelect(document.getElementById("pnjAnimSel"),d,ch.anim); const ds=document.getElementById("pnjDirSel"); fillDirSelect(ds,ch.pdir); if(ds)ds.disabled=(ch.anim==="Pose fixe"); fillEmoteSelect(document.getElementById("pnjEmoteSel"),ch.pemote); const inf=document.getElementById("pnjBarInfo"); if(inf)inf.textContent="« "+(it.extra&&it.extra.npc?it.extra.npc:speciesOf(d))+" » — "+pnjRaw(it,d).src; bar.style.display="block"; }
function applyPnjBar(){ const it=selected(); if(!it)return; const d=DEFS[it.id]; if(!d||d.type!=="pokemon")return; it.extra=it.extra||{}; it.extra.panim=document.getElementById("pnjAnimSel").value; it.extra.pdir=+document.getElementById("pnjDirSel").value||0; it.extra.dir=it.extra.pdir; it.extra.pemote=document.getElementById("pnjEmoteSel").value||""; const r=pnjRaw(it,d); it.w=r.w; it.h=r.h; pokeDir=it.extra.pdir; renderItems(); saveLS(); setMsg("PNJ « "+(it.extra.npc||d.name)+" » : "+it.extra.panim+", direction "+it.extra.pdir+" ("+DIR_LABELS[it.extra.pdir]+")"+(it.extra.pemote?", emote "+it.extra.pemote:"")+"."); }
function pnjDefsRef(){ return CATALOG.filter(x=>x.type==="pokemon"); }
function refreshPnjNewSpecies(){ const sel=document.getElementById("pnjNewSpecies"); if(!sel)return; const cur=sel.value; sel.innerHTML=""; for(const d of pnjDefsRef()){ const o=document.createElement("option"); o.value=d.id; o.textContent=d.name+(pnjHasIdle(d)?" — animé Idle":(d.anim==="sleep"?" — Sleep":" — pose fixe")); sel.appendChild(o); } if(cur&&DEFS[cur])sel.value=cur; }
function updatePnjNewControls(){ const sel=document.getElementById("pnjNewSpecies"); const d=sel?DEFS[sel.value]:null; if(!d)return; const an=document.getElementById("pnjNewAnim"); const cur=an?an.value:""; fillAnimSelect(an,d,cur); const anim=an?an.value:"Idle"; const ds=document.getElementById("pnjNewDir"); fillDirSelect(ds,ds?+ds.value||0:0); if(ds)ds.disabled=(anim==="Pose fixe"); const inf=document.getElementById("pnjNewInfo"); if(inf){ const tmp={id:d.id,extra:{panim:anim,pdir:ds?+ds.value||0:0}}; inf.textContent="Sprite : "+pnjRaw(tmp,d).src; } }
function ajouterPnj(){ const sel=document.getElementById("pnjNewSpecies"); const d=sel?DEFS[sel.value]:null; if(!d)return; const nmEl=document.getElementById("pnjNewName"); const name=(nmEl&&nmEl.value.trim())||speciesOf(d); if(items.some(i=>i.extra&&i.extra.npc===name)){ setMsg("Nom d’entité « "+name+" » déjà utilisé dans la disposition — choisis un nom unique."); return; } const an=document.getElementById("pnjNewAnim").value; const pdir=+document.getElementById("pnjNewDir").value||0; const pemote=document.getElementById("pnjNewEmote").value||""; const extra={entite:true,npc:name,panim:an,pdir:pdir,dir:pdir,pemote:pemote,anim:String(an).toLowerCase()}; const it=mkItem(d.id,Math.round(W/2-d.w/2),Math.round(H/2-d.h/2),false,extra); const r=pnjRaw(it,d); it.w=r.w; it.h=r.h; items.push(it); selectedUid=it.uid; renderItems(); saveLS(); setMsg("PNJ « "+name+" » ("+d.name+") placé au centre : déplace-le, puis règle-le dans la barre PNJ."); }
function chargerPmdoSpecies(){ const sel=document.getElementById("pmdoSpecies"); const inf=document.getElementById("pmdoInfo"); if(!sel)return; const deja=new Set(pnjDefsRef().map(d=>speciesOf(d))); fetch("/api/pokemon_fichiers").then(r=>r.json()).then(J=>{ sel.innerHTML=""; let n=0; for(const e of (J.especes||[])){ if(deja.has(e.espece))continue; const o=document.createElement("option"); o.value=e.espece; o.textContent=e.espece+" ("+Object.keys(e.anims||{}).join(", ")+(e.pose?", pose":"")+")"; sel.appendChild(o); n++; } if(!n){ const o=document.createElement("option"); o.value=""; o.textContent="(aucune espèce hors catalogue — tape-la ci-dessous)"; sel.appendChild(o); } if(inf)inf.textContent=""; }).catch(err=>{ if(inf)inf.textContent="Serveur 8124 ancien ? Relance-le pour l’ajout PMDO."; }); }
function ajouterPokemonPmdo(){ const inf=document.getElementById("pmdoInfo"); const txt=document.getElementById("pmdoEspeceTxt"); const sel=document.getElementById("pmdoSpecies"); const espece=((txt&&txt.value.trim())||(sel&&sel.value)||"").toLowerCase(); const nom=document.getElementById("pmdoNom").value.trim(); const anim=(document.getElementById("pmdoAnim").value.trim()||"idle").toLowerCase(); if(!espece){ if(inf)inf.textContent="Donne une espèce (selecteur ou champ tapé)."; return; } if(inf)inf.textContent="Ajout…"; fetch("/api/pokemon_ajouter",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({espece:espece,nom:nom,anim:anim})}).then(r=>r.json().then(J=>({ok:r.ok,J:J}))).then(R=>{ if(R.ok&&R.J.ok){ if(inf)inf.textContent="« "+espece+" » ajouté au catalogue — rechargement…"; setTimeout(()=>location.reload(),700); } else if(inf)inf.textContent="Erreur : "+((R.J&&R.J.error)||"réponse serveur inattendue"); }).catch(err=>{ if(inf)inf.textContent="Erreur réseau : "+err; }); }
function initPnjReference(){ const ds=document.getElementById("pnjDirSel"); fillDirSelect(ds,0); const dm=document.getElementById("pnjNewDir"); fillDirSelect(dm,0); fillEmoteSelect(document.getElementById("pnjEmoteSel"),""); fillEmoteSelect(document.getElementById("pnjNewEmote"),""); const aS=document.getElementById("pnjAnimSel"), eS=document.getElementById("pnjEmoteSel"); if(aS)aS.onchange=applyPnjBar; if(ds)ds.onchange=applyPnjBar; if(eS)eS.onchange=applyPnjBar; refreshPnjNewSpecies(); updatePnjNewControls(); const sp=document.getElementById("pnjNewSpecies"); if(sp)sp.onchange=()=>{ updatePnjNewControls(); const d=DEFS[sp.value]; if(d)arm(d); }; const an=document.getElementById("pnjNewAnim"); if(an)an.onchange=updatePnjNewControls; const dn=document.getElementById("pnjNewDir"); if(dn)dn.onchange=updatePnjNewControls; const bp=document.getElementById("btnAjouterPnj"); if(bp)bp.onclick=ajouterPnj; const bm=document.getElementById("btnPmdoAjouter"); if(bm)bm.onclick=ajouterPokemonPmdo; const btn=document.getElementById("btnPnjNew"); if(btn)btn.onclick=()=>{ pnjNewMode=!pnjNewMode; const p=document.getElementById("pnjNewBar"); if(p)p.style.display=pnjNewMode?"block":"none"; btn.classList.toggle("on",pnjNewMode); if(pnjNewMode){ refreshPnjNewSpecies(); updatePnjNewControls(); chargerPmdoSpecies(); const d2=DEFS[(document.getElementById("pnjNewSpecies")||{}).value]; if(d2)arm(d2); } else arm(null); }; }
'''


def patch_editor(h: str) -> str:
    def rep(old, new, n=1):
        nonlocal h
        assert h.count(old) == n, (old[:80], h.count(old))
        h = h.replace(old, new)

    rep('<button id="btnWallRectErase">Effacer un rectangle</button>',
        '<button id="btnWallRectErase">Effacer un rectangle</button> <button id="btnPnjNew">+ PNJ (entité)</button>')
    rep('<span id="dirPadBtns"></span></div>',
        '<span id="dirPadBtns"></span></div>' + PNJ_BAR_HTML + PNJ_NEW_HTML)
    rep("armedDef=null, pokeDir=0,", "armedDef=null, pokeDir=0, pnjNewMode=false,")
    rep('function pokeExtraFor(d){ return (d&&d.type==="pokemon"&&d.dirs)?{dir:pokeDir}:null; }',
        PNJ_HELPERS +
        'function pokeExtraFor(d){ if(!d||d.type!=="pokemon")return null; const ex={dir:pokeDir,pdir:pokeDir,panim:(pnjHasIdle(d)?"Idle":(d.anim==="sleep"?"Sleep":"Pose fixe"))}; if(d.anim)ex.anim=d.anim; if(pnjNewMode){ ex.entite=true; const nm=document.getElementById("pnjNewName"); ex.npc=((nm&&nm.value.trim())||speciesOf(d)); const em=document.getElementById("pnjNewEmote"); ex.pemote=em?em.value:""; const an=document.getElementById("pnjNewAnim"); if(an&&an.value)ex.panim=an.value; ex.pdir=pokeDir; ex.dir=pokeDir; } return ex; }')
    rep('function srcAmbFor(it,d){ const dd=(it.extra&&it.extra.dir!=null&&d.dirs)?d.dirs[it.extra.dir]:null; return dd?srcAmb({src:dd.src,id:d.id}):srcAmb(d); }',
        'function srcAmbFor(it,d){ if(d&&d.type==="pokemon"){ return srcAmb({src:pnjRaw(it,d).src,id:d.id}); } const dd=(it.extra&&it.extra.dir!=null&&d.dirs)?d.dirs[it.extra.dir]:null; return dd?srcAmb({src:dd.src,id:d.id}):srcAmb(d); }')
    rep('transform:scaleX(${it.flip?-1:1})',
        'transform:scaleX(${((it.flip?1:0)^(pnjFlip(it,d)?1:0))?-1:1})')
    rep('$("count").textContent=items.length;',
        '$("count").textContent=items.length; updatePnjBar();')
    rep('b.onclick=()=>{ pokeDir=k; updateDirPad();',
        'b.onclick=()=>{ pokeDir=k; updateDirPad(); const _itS=selected(); if(_itS&&DEFS[_itS.id]&&DEFS[_itS.id].type==="pokemon"){ _itS.extra=_itS.extra||{}; _itS.extra.dir=k; _itS.extra.pdir=k; if(!_itS.extra.panim)_itS.extra.panim=pnjHasIdle(DEFS[_itS.id])?"Idle":"Pose fixe"; const _rS=pnjRaw(_itS,DEFS[_itS.id]); _itS.w=_rS.w; _itS.h=_rS.h; renderItems(); saveLS(); }')
    rep('o.dir=(i.extra&&typeof i.extra.dir==="number")?i.extra.dir:0; o.anim=d.anim||null; o.npc=(i.extra&&i.extra.npc)||null;',
        'o.dir=(i.extra&&typeof i.extra.dir==="number")?i.extra.dir:0; o.anim=(i.extra&&i.extra.anim)||d.anim||null; o.npc=(i.extra&&i.extra.npc)||null; { const _ch=pnjChoice(i,d); const _r=pnjRaw(i,d); o.espece=o.espece||speciesOf(d); o.animation=_ch.anim; o.direction=_ch.pdir; o.direction_nom=DIR_LABELS[_ch.pdir]||null; o.emote=_ch.pemote||""; o.fichier_sprite=_r.src; o.entite=!!(i.extra&&i.extra.entite); o.dir=_ch.pdir; }')
    rep('$("paletteSearch").addEventListener("input",()=>renderPalette());',
        'initPnjReference(); $("paletteSearch").addEventListener("input",()=>renderPalette());')
    return h


def patch_default_layout(h: str) -> str:
    """Ajoute les 10 PNJ moteur non marchands au DEFAULT_LAYOUT (§10)."""
    ground = HERE.parents[3] / "game" / "Data" / "Ground" / "reverie_marche_noir.rsground"
    if not ground.exists():
        print("DEFAULT_LAYOUT: .rsground absent, sauté")
        return h
    g = json.loads(ground.read_text(encoding="utf-8"))
    chars = g["Object"]["Entities"][0]["MapChars"]
    cat = json.loads(CATJ.read_text(encoding="utf-8"))
    by_sp = {}
    for e in cat:
        if e.get("type") == "pokemon":
            by_sp[e.get("espece") or e["id"].replace("pokemon_", "")] = e
    adds = []
    for c in chars:
        sp = c["Data"]["BaseForm"]["Species"]
        if sp in ("gengar", "honchkrow", "mimikyu"):
            continue
        d = by_sp.get(sp)
        if not d:
            continue
        w = (d.get("dirs") or {}).get("0", d).get("w", d.get("w", 32)) if isinstance(d.get("dirs"), dict) else d.get("w", 32)
        hh = (d.get("dirs") or {}).get("0", d).get("h", d.get("h", 32)) if isinstance(d.get("dirs"), dict) else d.get("h", 32)
        loc = c["serializationLoc"]
        x = int(round(loc["X"] - w / 2))
        y = int(round(loc["Y"] - hh))
        pdir = int(c.get("Direction") or 0)
        extra = {"npc": c["EntName"], "dir": pdir, "panim": "Idle", "pdir": pdir}
        adds.append(f'["{d["id"]}",{x},{y},{json.dumps(extra, ensure_ascii=False, separators=(",", ":"))}]')
    anchor = '["pokemon_mimikyu",529,114,{"npc":"Mimiqui","dir":0}],'
    assert h.count(anchor) == 1, "ancre DEFAULT_LAYOUT mimikyu introuvable"
    if f'"{chars[0]["EntName"]}"' in h.split("DEFAULT_LAYOUT")[1].split("];")[0]:
        print("DEFAULT_LAYOUT: PNJ moteur déjà présents, sauté")
        return h
    h = h.replace(anchor, anchor + ",".join(adds) + ",")
    print(f"DEFAULT_LAYOUT: {len(adds)} PNJ moteur ajoutés")
    return h


def main():
    check_only = "--check" in sys.argv
    h = INDEX.read_text(encoding="utf-8")
    if 'id="pnjBar"' in h or "function ajouterPnj" in h:
        print("Patch déjà appliqué (barre PNJ présente) — rien à faire.")
        return
    if check_only:
        print("État: patch PNJ ABSENT (prêt à appliquer).")
        return
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    bdir = HERE / "runtime"
    bdir.mkdir(exist_ok=True)
    shutil.copy2(INDEX, bdir / f"index.html.avant-pnj-reference-{ts}.bak")
    shutil.copy2(CATJ, bdir / f"catalogue.json.avant-pnj-reference-{ts}.bak")
    h = patch_catalog(h)
    h = patch_editor(h)
    h = patch_default_layout(h)
    INDEX.write_text(h, encoding="utf-8")
    print("Patch PNJ de référence appliqué à index.html")


if __name__ == "__main__":
    main()
