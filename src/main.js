import {QUOTES,COLORS,PAPERS,SETS,MIX,TOTAL,WINNERS,START,range,total} from './choices.js';
import {paperArt,wrapperArt} from './paper.js';

const state={...START,open:false};
const spec=SPEC;
const id=x=>document.getElementById(x);
const text=(x,t)=>{id(x).textContent=t};
const detail=id('detail');
let message='';

function mark(key) {
  document.querySelectorAll('[data-'+key+']').forEach(b=>
    b.setAttribute('aria-pressed',String(b.dataset[key]===String(state[key]))));
}
function choice() {
  const quote=QUOTES[state.quote].en, set=SETS[state.set];
  const lines=[TOTAL+' uien: '+MIX.geel+' geel, '+MIX.rood+' rood',WINNERS+' gouden kaartjes','Prijzen: '+set.name.toLowerCase()];
  text('selection',lines.join('\n'));
  text('s-quote','“'+quote+'”');
  message=['Golden Onion · Wisse Onions',...lines,
    ...set.items.filter(x=>x[0]).map(x=>'- '+x[0]+' '+x[1]),
    'Uitspraak '+(state.quote+1)+': “'+quote+'”','Raming '+range(...total())].join('\n');
  id('wa-btn').href='https://wa.me/?text='+encodeURIComponent(message);
  text('toast','');
}
function words() {
  document.querySelectorAll('[data-art]').forEach(el=>{
    if(el.dataset.art!=='wikkel')el.innerHTML=paperArt(PAPERS[+el.dataset.art],QUOTES[state.quote].en);
  });
}
function zoomProof(on) {
  const panel=id('pan-area');
  panel.classList.toggle('magnified',on);
  id('magnify').setAttribute('aria-pressed',String(on));
  text('magnify',on?'Verkleinen':'2× vergroten');
  panel.scrollLeft=(panel.scrollWidth-panel.clientWidth)/2;
  panel.scrollTop=(panel.scrollHeight-panel.clientHeight)/2;
}
id('magnify').onclick=()=>zoomProof(!id('pan-area').classList.contains('magnified'));
document.querySelectorAll('[data-zoom]').forEach(b=>b.onclick=()=>{
  const paper=PAPERS[+b.dataset.zoom];
  text('detail-title',paper?paper.name:'Wikkel om het pepermunt');
  id('detail-art').innerHTML=paper?paperArt(paper,QUOTES[state.quote].en):wrapperArt();
  detail.showModal();
  zoomProof(false);
});
detail.querySelector('.close').onclick=()=>detail.close();
detail.onclick=e=>{if(e.target===detail) detail.close()};

const poster=id('product-image'), canvas=id('model'), viewport=id('viewport');
let viewer, loading, active=false, updateNo=0;
function resetView(status='') {
  ++updateNo;
  active=false;
  poster.hidden=false;
  canvas.hidden=true;
  id('turn').setAttribute('aria-pressed','false');
  id('turn').querySelector('span').textContent='Draai 360°';
  text('viewer-status',status);
}
const failed=()=>resetView('Draaien is hier niet beschikbaar. Je kunt de ui wel openen en alle ontwerpen bekijken.');
function picture() {
  const src='assets/views/'+state.color+'-'+state.mode+(state.open?'-open':'')+'.webp';
  if(poster.dataset.source!==src) { poster.setAttribute('src',src); poster.dataset.source=src; }
  poster.alt=(state.open?'Geopende':'Gesloten')+' puzzelui · '+COLORS[state.color]+(state.mode==='skin'?' met schil':' in effen kunststof');
  text('open',state.open?'Sluit de ui':'Open de ui');
  id('open').setAttribute('aria-pressed',String(state.open));
  text('material-note',state.mode==='skin'?'De schil is een kleurvoorbeeld. Kies 3D-print voor het effect van effen kunststof.':'Effen kunststof in één kleur. De laagjes en de glans hangen af van de printer en het materiaal.');
  if(active) display3D();
}

async function display3D(spin=false) {
  const request=++updateNo;
  active=true;
  if(!viewer)text('viewer-status','3D-model laden…');
  try {
    const moduleURL=VIEWER_PATH;
    loading??=import(moduleURL).then(m=>m.viewer(canvas,failed));
    viewer=await loading;
    if(request!==updateNo)return;
    await viewer.draw(spec,{...state},spin);
    if(request!==updateNo)return;
    canvas.hidden=false;
    viewer.resize();
    poster.hidden=true;
    id('turn').setAttribute('aria-pressed','true');
    id('turn').querySelector('span').textContent='Terug naar beeld';
    text('viewer-status','Sleep om te draaien. Gebruik twee vingers of het muiswiel om in te zoomen.');
  } catch(e) {
    if(request!==updateNo)return;
    loading=null;
    failed();
  }
}
id('turn').onclick=()=>{
  if(active)resetView();
  else display3D(true);
};
let startPoint;
viewport.addEventListener('pointerdown',e=>{if(!active)startPoint=[e.clientX,e.clientY]});
viewport.addEventListener('pointermove',e=>{
  if(!startPoint || active)return;
  const dx=e.clientX-startPoint[0],dy=e.clientY-startPoint[1];
  if(Math.abs(dx)>10 && Math.abs(dx)>Math.abs(dy)) {
    startPoint=null;
    display3D(true);
  }
});
for(const evt of ['pointerup','pointercancel','pointerleave'])viewport.addEventListener(evt,()=>{startPoint=null});
id('open').onclick=()=>{state.open=!state.open;picture()};

for (const key of ['color','mode','quote','set']) {
  document.querySelectorAll('[data-'+key+']').forEach(b=>b.onclick=()=>{
    state[key]=typeof state[key]==='number'?Number(b.dataset[key]):b.dataset[key];
    mark(key);
    if(key==='color'||key==='mode')picture();
    if(key==='quote')words();
    choice();
  });
}

id('copy-btn').onclick=async()=>{
  try {
    await navigator.clipboard.writeText(message);
    text('toast','Keuze gekopieerd.');
  } catch {
    const area=document.createElement('textarea');
    area.value=message;
    area.setAttribute('aria-label','Kopieer deze keuze');
    id('toast').replaceChildren(area);
    area.select();
    if(document.execCommand?.('copy'))text('toast','Keuze gekopieerd.');
  }
};
picture();
choice();
