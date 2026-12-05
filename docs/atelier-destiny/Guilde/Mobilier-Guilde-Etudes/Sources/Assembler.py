#!/usr/bin/env python3
"Ajoute le rayon études dans une copie autonome de l'atelier de mobilier, sans écraser l'original."
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'Mobilier-Guilde/Sources'))
from Fragments import remplacer_fragment
import hashlib,base64,json
S=Path(__file__).resolve().parent;O=S.parent;G=O.parent
BASE=G/'Guilde-Destiny-Mobilier.html';OUT=G/'Guilde-Destiny-Mobilier-Etudes.html'
SHA='415ecb852624dfe25e0b4833ca952bac53b543f60d3df849c5877d0dd87fc5cd'
OPEN='<script id="donnees" type="application/json">'

def check(b):return hashlib.sha256(b).hexdigest()
def inject(s,old,new):
    return remplacer_fragment(s,old,new)

def pack(p,expected):
    raw=p.read_bytes();assert check(raw)==expected
    return base64.b64encode(raw).decode('ascii')

def main():
    raw=BASE.read_bytes();assert check(raw)==SHA
    html,b=raw.decode().split(OPEN,1);dat,js=b.split('</script>',1);d=json.loads(dat)
    index=json.loads((O/'Index.json').read_text());byid={m['id']:m for m in index['modeles']}
    source={m['id']:m for m in d['mobilier']['modele']}
    assert len(index['variantes'])==30 and len(byid)==3
    d['mobilier']['modele'] += [dict(id=m['id'],nom=m['titre'],famille='Meubles',origine='etude',salle=m['salle'],png=source[m['souche']]['png'],choix=m['palette'],detail=m['note'],source_taille=m['rect_source'][2:4]) for m in index['modeles']]
    d['mobilier']['demo']['pose']=[['banniere',143,50],['nappe-sol',196,194],['etude-banquet',203,197],['etude-bureau',394,142],['etude-coffre',132,218],['tonneau',385,240],['plante-fleurie',410,245]]
    k=max(a.get('n',0) for a in d['catalog']);d['catalog']+= [dict(n=k+i,id=v['id'],label=v['nom']+' · '+v['nom_palette'],category='meubles',wall=False,w=v['w'],h=v['h'],palette=v['palette'],collection='mobilier-etudes',previewOnly=True,mobilier=v['modele'],traitement=v['traitement'],m=[pack(O/v['png'],v['sha256'])]) for i,v in enumerate(index['variantes'],1)]
    assert len({a['id'] for a in d['catalog']})==len(d['catalog'])==677
    h=[
     ('<title>Destiny · Mobilier de guilde</title>','<title>Destiny · Mobilier de guilde — Études</title>'),
     ('ATELIER MOBILIER <i></i> TEINTES DESTINY','ÉTUDES DE MOBILIER <i></i> MOBILIER DE GUILDE'),
     ('Le mobilier de Destiny<span>.</span>','Mobilier de guilde · Études<span>.</span>'),
     ('490 variantes pixel art : 420 de la guilde de Halcyon et 70 de l’auberge de Metano. Essaie-les dans les quinze salles de Destiny, de jour comme de nuit.',
      'Trois meubles passés au générateur d’image à partir des sprites de Halcyon. Les versions choisies sont détourées, adaptées en pixel art et déclinées dans les teintes de Destiny.'),
     ('<div><strong>49</strong><span>MODÈLES</span></div><div><strong>10</strong><span>PALETTES</span></div><div><strong>490</strong><span>VARIANTES</span></div>',
      '<div><strong>3</strong><span>MODÈLES D’ÉTUDE</span></div><div><strong>10</strong><span>PALETTES</span></div><div><strong>30</strong><span>VARIANTES ET TEINTES</span></div>'),
     ('<span>Mobilier de guilde</span></button>','<span>Catalogue de mobilier</span></button>'),
     ('Collection 01 · Guilde','Études de mobilier · trois sélections'),
     ('Des meubles pour les salles de Destiny','Les trois meubles générés'),
     ('Les silhouettes originales de la guilde de Halcyon, recolorées pour le parquet, les ronces et les nuits bleues de Destiny. L’auberge de Metano a son propre rayon.',
      'La table de banquet en Lierre, le grand coffre en Minuit et le bureau aux parchemins en Ronce. Trois dessins générés, puis neuf autres teintes par dessin.'),
     ('Réfectoire · exemple, rien n’est posé','Réfectoire · essai visuel, aucun placement ajouté'),
     ('Pixels natifs 1×','Sprites à l’échelle 1×'),
     ('<p id="mobilier-note-tone" aria-live="polite"></p>','<div class="mobilier-selected-note"><p id="mobilier-note-tone" aria-live="polite"></p><button id="mobilier-chosen" type="button" class="mobilier-outline" aria-pressed="true">Teintes choisies</button></div>'),
     ('MOBILIER SOURCE · TEINTES DESTINY','ÉTUDES DISTINCTES DES SPRITES SOURCES'),
     ('          <a id="mobilier-source"','          <p id="mobilier-etude-note" class="mobilier-etude-note" hidden></p>\n          <a id="mobilier-source"'),
     ('Les meubles de cette collection sont distincts de la banque PMU.','Les trois modèles d’étude sont des interprétations guidées par ces sprites, pas des découpes d’origine. Les autres rayons gardent les 490 variantes précédentes.'),
     ('<h2 id="editor-bank-name">Mobilier de guilde</h2></div><span class="pill" id="catalog-count">42</span>',
      '<h2 id="editor-bank-name">Études de mobilier</h2></div><span class="pill" id="catalog-count">30</span>'),
     ('<option value="mobilier" selected>Mobilier de guilde · 420</option>', '<option value="mobilier-etudes" selected>Études de mobilier · 30</option><option value="mobilier">Mobilier de guilde · 420</option>'),
    ]
    for a,b in h:html=inject(html,a,b)
    css='\n.mobilier-selected-note{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.mobilier-selected-note .mobilier-outline{min-height:30px;font-size:11px}.mobilier-selected-note [aria-pressed=true]{border-color:#e4c68e;background:#4d4230;color:#ffebc4}\n.mobilier-etude-note{font:11px/1.45 var(--sans);color:#c6bda9;margin:7px 0 0}.mobilier-card-copy small.variante-etude{color:#dfceaf}.mobilier-shelf:has(.mobilier-card[data-etude=true]) .mobilier-grid{grid-template-columns:repeat(3,minmax(0,1fr))}\n@media(max-width:770px){.mobilier-shelf:has(.mobilier-card[data-etude=true]) .mobilier-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}\n'
    html=inject(html,'</style>',css+'\n</style>')
    t=[
      ('pmd-destiny:guilde:mobilier:077:v2','pmd-destiny:guilde:mobilier-etudes:077:v2'),
      ("const mobilierState={palette:'lierre',origine:'guilde',family:'',q:'',page:0,model:'banquet',", "mobilierTones.set('selection',{nom:'Teintes choisies',accord:'Table Lierre · coffre Minuit · bureau Ronce'});\nconst mobilierState={palette:'selection',origine:'etude',family:'',q:'',page:0,model:'etude-banquet',"),
      ("const mobilierOrigins=[['guilde','Guilde']", "const mobilierOrigins=[['etude','Études de mobilier'],['guilde','Guilde']"),
      ("const mobilierAsset=(m,p=mobilierState.palette)=>assets.get('mobilier-'+m.id+'-'+p);", "const mobilierAsset=(m,p=mobilierState.palette)=>assets.get('mobilier-'+m.id+'-'+(p==='selection'?(m.choix??'lierre'):p));"),
      ("const mobilier=['mobilier','metano'].includes(collection);", "const mobilier=['mobilier-etudes','mobilier','metano'].includes(collection);"),
      ('const source=mobilier?[...mobilierTones.values()].map(p=>[p.id,p.nom]):oldTones;', 'const source=mobilier?mobilierData.palettes.map(p=>[p.id,p.nom]):oldTones;'),
      ("(collection==='mobilier'?'Mobilier de guilde':'Auberge de Metano')", "(collection==='mobilier-etudes'?'Études de mobilier':collection==='mobilier'?'Mobilier de guilde':'Auberge de Metano')"),
      ("  $('mobilier-scene-tone').textContent=tone.nom;", "  $('mobilier-scene-tone').textContent=tone.nom;$('mobilier-chosen').setAttribute('aria-pressed',String(mobilierState.palette==='selection'));"),
      ("  $('mobilier-count').textContent=`${found.length} modèle${found.length===1?'':'s'} · palette ${tone.nom}`;", "  $('mobilier-count').textContent=`${found.length} modèle${found.length===1?'':'s'} · ${tone.nom}`;"),
      ("    c.setAttribute('aria-label',m.nom+' · '+tone.nom);\n    const body=make('span','mobilier-card-copy');body.append(make('b','',m.nom),make('small','',m.origine==='metano'?'Auberge · '+m.famille:m.famille));",
       "    c.setAttribute('aria-label',m.nom+' · '+mobilierTones.get(a.palette).nom);c.dataset.etude=String(m.origine==='etude');\n    const body=make('span','mobilier-card-copy'),caption=m.origine==='etude'?mobilierTones.get(a.palette).nom+' · '+(a.traitement==='reference-detouree'?'Version retenue':'Teinte dérivée'):m.origine==='metano'?'Auberge · '+m.famille:m.famille;\n    body.append(make('b','',m.nom),make('small',m.origine==='etude'?'variante-etude':'',caption));"),
      ("  $('mobilier-size').textContent=a.w+' × '+a.h+' px';$('mobilier-detail-name').textContent=m.nom;",
       "  const taille=mobilierState.original&&m.source_taille?m.source_taille:[a.w,a.h];$('mobilier-size').textContent=taille.join(' × ')+' px';$('mobilier-detail-name').textContent=m.nom;"),
      ("(m.origine==='metano'?'Auberge':'Guilde');", "(m.origine==='etude'?'Étude de mobilier':m.origine==='metano'?'Auberge':'Guilde');\n  const note=$('mobilier-etude-note');note.hidden=m.origine!=='etude';note.textContent=m.origine==='etude'?(a.traitement==='reference-detouree'?'Version retenue, détourée. ':'Teinte dérivée du dessin source. ')+m.detail:'';"),
      ("mobilierState.original?'Revenir à la variante':'Voir l’original'", "mobilierState.original?'Revenir à la variante':m.origine==='etude'?'Voir le sprite source':'Voir l’original'"),
      ('!mobilierState.original&&p.id===mobilierState.palette', '!mobilierState.original&&p.id===a.palette'),
      ("  editorBank('mobilier','lierre');mobilierRender();", "  $('mobilier-chosen').onclick=()=>mobilierPick('selection');editorBank('mobilier-etudes','tout');mobilierRender();"),
    ]
    for a,b in t:js=inject(js,a,b)
    js=inject(js, 'const ANCIENNES_CLES=["pmd-destiny:guilde:mobilier-halcyon:077:v1"];', 'const ANCIENNES_CLES=["pmd-destiny:guilde:mobilier-halcyon-ia:077:v1"];')
    data=json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    OUT.write_text(html+OPEN+data+'</script>'+js,encoding='utf-8');assert BASE.read_bytes()==raw
    print('PASS · 30 entrées d’étude séparées · 490 sprites précédents conservés ·',OUT.stat().st_size,'octets')

if __name__=='__main__':main()
