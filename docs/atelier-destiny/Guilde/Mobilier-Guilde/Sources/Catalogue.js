// Tables d'atelier et pose : jamais de mutation des cartes Destiny.
const mobilierData=data.mobilier;
const mobilierById=new Map(mobilierData.modele.map(m=>[m.id,m]));
const mobilierTones=new Map(mobilierData.palettes.map(p=>[p.id,p]));
const mobilierState={palette:'lierre',origine:'guilde',family:'',q:'',page:0,model:'banquet',original:false,room:mobilierData.demo.salle};
const mobilierOrigins=[['guilde',"Guilde"],['metano','Auberge de Metano'],['toutes','Tout voir']];
const mobilierRoomNames=mobilierData.cartes;
const MOBILIER_LIMIT=12;
const mobilierAsset=(m,p=mobilierState.palette)=>assets.get("mobilier-"+m.id+'-'+p);
const isMobilier=a=>!!a?.mobilier;

const oldTones=[['miel','Chêne & miel'],['grenat','Noyer & grenat'],['sauge','Châtaigne & sauge'],['ardoise','Bois fumé & ardoise']];
function editorBank(collection,palette){
  const el=$('palette-pmu');
  const mobilier=["mobilier",'metano'].includes(collection);
  const source=mobilier?[...mobilierTones.values()].map(p=>[p.id,p.nom]):oldTones;
  s.collection=collection;s.palette=palette??(mobilier?'lierre':'tout');$('collection').value=collection;
  el.replaceChildren(new Option('Toutes les palettes','tout'),...source.map(([id,n])=>new Option(n,id)));
  el.value=s.palette;el.disabled=collection==='origine';
  $('editor-bank-name').textContent=mobilier?(collection==="mobilier"?"Mobilier de guilde":'Auberge de Metano'):'Mobilier PMU';
}
function mobilierRecolor(panel,o){
  const a=assets.get(o.meuble);if(!isMobilier(a))return;
  const wrap=make('label',"mobilier-recolor",'Changer la teinte sans déplacer');
  const select=make('select');select.id="mobilier-recolor";select.setAttribute('aria-label','Teinte du meuble sélectionné');
  select.append(...mobilierData.palettes.map(p=>new Option(p.nom,p.id)));select.value=a.palette;
  select.onchange=()=>{const next=mobilierAsset(mobilierById.get(a.mobilier),select.value);if(next.id===o.meuble)return;
    setRoomItems(dataFor().map(i=>i.id===o.id?{...i,meuble:next.id}:i));$("mobilier-recolor")?.focus({preventScroll:true});};
  wrap.append(select);panel.append(wrap);
}
function mobilierImg(a,src=a.m[0],scl=2){
  const im=make('img');im.alt='';im.src=uri(src);im.width=a.w*scl;im.height=a.h*scl;return im;
}
function mobilierThumb(a,name){
  const cover=make('span',name);cover.append(mobilierImg(a));return cover;
}
function mobilierPick(p){
  mobilierState.palette=p;mobilierState.original=false;mobilierRender();
}
function mobilierSelect(model){
  mobilierState.model=model;mobilierState.original=false;mobilierMarkCards();mobilierDetail();
  if(matchMedia('(max-width:640px)').matches){$("mobilier-detail-name").focus({preventScroll:true});$("mobilier-detail").scrollIntoView({block:'start',behavior:'auto'});}
}
function mobilierMarkCards(){
  for(const b of $("mobilier-grid").querySelectorAll('[data-model]'))b.setAttribute('aria-pressed',String(b.dataset.model===mobilierState.model));
}
function mobilierFilter(){
  const term=normalized(mobilierState.q);
  return mobilierData.modele.filter(m=>(mobilierState.origine==='toutes'||m.origine===mobilierState.origine)
    &&(!mobilierState.family||mobilierState.family===m.famille)
    &&(!term||term.split(/\s+/).every(t=>normalized(m.nom+' '+m.famille+' '+mobilierRoomNames[m.salle]).includes(t))));
}
function mobilierReset(){
  mobilierState.family='';mobilierState.page=0;mobilierState.q='';mobilierState.origine='toutes';$("mobilier-family").value='';$("mobilier-search").value='';mobilierRender();
}
function mobilierRender(){
  const found=mobilierFilter();const pages=Math.max(1,Math.ceil(found.length/MOBILIER_LIMIT));mobilierState.page=Math.min(mobilierState.page,pages-1);
  const list=found.slice(mobilierState.page*MOBILIER_LIMIT,(mobilierState.page+1)*MOBILIER_LIMIT);
  if(!list.some(m=>m.id===mobilierState.model)){mobilierState.model=list[0]?.id;mobilierState.original=false;}
  const tone=mobilierTones.get(mobilierState.palette);$("mobilier-note-tone").textContent=tone.accord;
  $("mobilier-scene-tone").textContent=tone.nom;
  $("mobilier-count").textContent=`${found.length} modèle${found.length===1?'':'s'} · palette ${tone.nom}`;
  $("mobilier-paging-top").textContent=found.length?`${mobilierState.page*MOBILIER_LIMIT+1}–${mobilierState.page*MOBILIER_LIMIT+list.length} / ${found.length}`:'';
  $("mobilier-page-number").textContent='Page '+(mobilierState.page+1)+' / '+pages;
  $("mobilier-prev").disabled=!mobilierState.page;$("mobilier-next").disabled=mobilierState.page+1>=pages;
  $("mobilier-paging").hidden=pages<2;
  for(const b of $("mobilier-swatches").children)b.setAttribute('aria-pressed',String(b.dataset.tone===mobilierState.palette));
  for(const b of $("mobilier-origins").children)b.setAttribute('aria-pressed',String(b.dataset.origin===mobilierState.origine));
  const grid=$("mobilier-grid");grid.replaceChildren();
  for(const m of list){
    const a=mobilierAsset(m),c=button("mobilier-card",null,()=>mobilierSelect(m.id));c.dataset.model=m.id;
    c.setAttribute('aria-label',m.nom+' · '+tone.nom);
    const body=make('span',"mobilier-card-copy");body.append(make('b','',m.nom),make('small','',m.origine==='metano'?'Auberge · '+m.famille:m.famille));
    c.append(mobilierThumb(a,"mobilier-thumb"),body);grid.append(c);
  }
  if(!list.length){const empty=make('div',"mobilier-empty");empty.append(make('p','','Aucun objet ne correspond à ces filtres.'),button("mobilier-outline",'Effacer les filtres',mobilierReset));grid.append(empty);}
  mobilierMarkCards();mobilierDetail();invalidate();
}
function mobilierDetail(){
  const m=mobilierById.get(mobilierState.model);$("mobilier-detail").hidden=!m;if(!m)return;
  const a=mobilierAsset(m);const image=$("mobilier-detail-image");image.src=uri(mobilierState.original?m.png:a.m[0]);image.width=a.w*2;image.height=a.h*2;image.alt=m.nom+' · '+(mobilierState.original?"référence source":mobilierTones.get(a.palette).nom);
  $("mobilier-size").textContent=a.w+' × '+a.h+' px';$("mobilier-detail-name").textContent=m.nom;
  $("mobilier-detail-provenance").textContent=mobilierRoomNames[m.salle]+' · '+(m.origine==='metano'?'Auberge':'Guilde');
  $("mobilier-detail-palette").textContent=mobilierState.original?'Couleurs originales':mobilierTones.get(a.palette).nom;
  $("mobilier-original").setAttribute('aria-pressed',String(mobilierState.original));$("mobilier-original").textContent=mobilierState.original?'Revenir à la variante':'Voir l’original';
  const element=$("mobilier-choices"),focused=document.activeElement?.dataset?.mini;element.replaceChildren();
  for(const p of mobilierData.palettes){const v=mobilierAsset(m,p.id);
    const b=button("mobilier-mini",null,()=>mobilierPick(p.id));b.dataset.mini=p.id;b.title=p.nom;b.setAttribute('aria-label','Voir la teinte '+p.nom);
    b.setAttribute('aria-pressed',String(!mobilierState.original&&p.id===mobilierState.palette));b.append(mobilierImg(v,v.m[0],1));element.append(b);
  }
  if(focused)element.querySelector(`[data-mini="${focused}"]`)?.focus({preventScroll:true});
  $("mobilier-source").href=mobilierData.repo+'/blob/'+mobilierData.commit+'/Data/Ground/'+m.salle+'.rsground';
}
function mobilierDemoItems(){
  return mobilierData.demo.pose.map(([id,x,y])=>({id:'etude-'+id,meuble:mobilierAsset(mobilierById.get(id)).id,x,y}));
}
function mobilierPaint(){
  const r=gameMap.get(mobilierData.demo.salle),cv=$("mobilier-scene"),v=mobilierData.demo.zone;
  drawScene(cv.getContext('2d'),r,s.phase,v,{items:mobilierDemoItems(),lianes:s.lianes,ms:clock.ms});
}
function mobilierPhaseButtons(){
  $("mobilier-day").setAttribute('aria-pressed',String(s.phase!==3));$("mobilier-night").setAttribute('aria-pressed',String(s.phase===3));
}
async function mobilierPNG(){
  const m=mobilierById.get(mobilierState.model);if(!m)return;const a=mobilierAsset(m);
  const bytes=Uint8Array.from(atob(a.m[0].split(',').at(-1)),c=>c.charCodeAt(0));download(new Blob([bytes],{type:'image/png'}),a.id+'.png');
}
function mobilierStartPlacing(){
  const m=mobilierById.get(mobilierState.model);if(!m)return;const a=mobilierAsset(m);
  editorBank(a.collection,a.palette);s.category='tout';$('query').value='';$('catalog').scrollTop=0;updatePalette();
  openDepuisAtlas(gameMap.get(mobilierState.room));activateTool(a);
}
function setupMobilier(){
  const panel=$("mobilier-page");panel.style.setProperty("--mobilier-wood",`url("${uri(mobilierData.bois)}")`);
  for(const p of mobilierData.palettes){const b=button("mobilier-tone",null,()=>mobilierPick(p.id));b.dataset.tone=p.id;b.title=p.usage;
    const sw=make('span',"mobilier-sw");sw.setAttribute('aria-hidden','true');for(const c of [p.bois[2],p.tissu[3],p.metal[3]]){const i=make('i');i.style.setProperty('--sw','#'+c);sw.append(i);}
    b.append(sw,make('b','',p.nom));$("mobilier-swatches").append(b);}
  for(const [id,nom] of mobilierOrigins){const len=mobilierData.modele.filter(m=>id==='toutes'||m.origine===id).length;
    const b=button("mobilier-origin",nom+' · '+len,()=>{mobilierState.origine=id;mobilierState.page=0;mobilierRender();});b.dataset.origin=id;$("mobilier-origins").append(b);}
  $("mobilier-family").append(new Option('Toutes les familles',''),...[...new Set(mobilierData.modele.map(m=>m.famille))].map(n=>new Option(n,n)));
  $("mobilier-family").onchange=e=>{mobilierState.family=e.target.value;mobilierState.page=0;mobilierRender();};
  $("mobilier-search").oninput=e=>{mobilierState.q=e.target.value;mobilierState.page=0;mobilierRender();};
  $("mobilier-room").append(...data.rooms.map(r=>new Option(r.label,r.id)));$("mobilier-room").value=mobilierState.room;$("mobilier-room").onchange=e=>{mobilierState.room=e.target.value;};
  const list=(focus=false)=>{$("mobilier-rayons").scrollIntoView({behavior:'auto',block:'start'});if(focus)$("mobilier-browse-title").focus({preventScroll:true});};
  $("mobilier-prev").onclick=()=>{mobilierState.page--;mobilierRender();list();};$("mobilier-next").onclick=()=>{mobilierState.page++;mobilierRender();list();};
  $("mobilier-browse").onclick=() => list(true);$("mobilier-to-list").onclick=()=>{list();$("mobilier-grid").querySelector('[aria-pressed=true]')?.focus({preventScroll:true});};
  $("mobilier-original").onclick=()=>{mobilierState.original=!mobilierState.original;mobilierDetail();};
  $("mobilier-day").onclick=()=>setPhase(0);$("mobilier-night").onclick=()=>{s.lianes=true;setPhase(3);};
  $("mobilier-visit").onclick=()=>{s.phase=3;s.lianes=true;openDepuisAtlas(gameMap.get(visite.depart));};
  $("mobilier-place").onclick=mobilierStartPlacing;$("mobilier-png").onclick=mobilierPNG;
  editorBank("mobilier",'lierre');mobilierRender();
}
