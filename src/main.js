import {MODELS,QUOTES,COLORS,PAPERS,MINTS,START,paperSize,cost,money,whole} from './choices.js';
import {paperArt} from './paper.js';

const state={...START,mode:'skin',open:false};
const specs=SPECS;
const id=x=>document.getElementById(x);
const text=(x,t)=>{id(x).textContent=t};
const fmt=n=>n.toLocaleString('nl-NL',{maximumFractionDigits:2});
const range=(a,b)=>whole(a)+' – '+whole(b);
const detail=id('detail');
let inspecting=state.paper, previewQuote=0, message='';

function costs() {
  const c=cost(state), m=MODELS[state.model], info=specs[state.model];
  const paper=PAPERS[state.paper], mint=MINTS[state.mint];
  const quote=QUOTES[state.quote].en;
  const option=m.name+' · '+COLORS[state.color].toLowerCase()+' · Ø '+info.outer_diam_mm+' × '+fmt(info.total_height_mm)+' mm';
  const insert=paper.name+' · '+paperSize(paper,m);
  const title=state.qty+' stuks · '+mint.name;
  text('selection',option+'\n'+insert+'\n'+title);
  text('s-quote','“'+quote+'”');
  text('c-print',range(c.printMin,c.printMax));
  text('c-card',whole(c.paper));
  text('c-mint',whole(c.mint));
  text('c-total',range(c.min,c.max));
  text('c-unit',money(c.min/state.qty)+' – '+money(c.max/state.qty)+' per stuk');
  const volume=state.model===0 && state.mint!==0;
  text('fit-note',state.mint===0?'Het kaartje wordt aangepast aan het gekozen formaat.':
       volume?'Compact heeft weinig ruimte. Test de wikkel en het kaartje samen in de proefprint.':
       'Controleer bij de proefprint of de wikkel en het kaartje samen passen.');
  message=['Mijn keuze voor de Wisse Onions-puzzelui',option,insert,
    'Uitspraak '+(state.quote+1)+' · “'+quote+'”',title,
    'Raming '+range(c.min,c.max)+' excl. btw'].join('\n');
  id('wa-btn').href='https://wa.me/?text='+encodeURIComponent(message);
  text('toast','');
}

function mark(key) {
  document.querySelectorAll('[data-'+key+']').forEach(button=>{
    const yes=button.dataset[key]===String(state[key]);
    button.setAttribute('aria-pressed',String(yes));
    if(key==='paper') button.closest('article').classList.toggle('selected',yes);
  });
}

function proof() {
  const paper=PAPERS[state.paper], q=QUOTES[state.quote];
  text('chosen-title',paper.name);
  text('chosen-size',paperSize(paper,MODELS[state.model]));
  text('counter','Uitspraak '+(state.quote+1)+' van '+QUOTES.length);
  text('quote-en',q.en);
  text('quote-nl',q.nl);
  id('chosen-art').innerHTML=paperArt(paper,q.en);
}

function changeWords(i) {
  state.quote=i;
  mark('quote');
  document.querySelectorAll('[data-paper] .art').forEach((el,j)=>{
    el.innerHTML=paperArt(PAPERS[j],QUOTES[i].en);
  });
  proof();
  costs();
}

function showDetail() {
  const p=PAPERS[inspecting], q=QUOTES[previewQuote];
  text('detail-title',p.name);
  id('detail-art').innerHTML=paperArt(p,q.en);
  text('detail-count','Uitspraak '+(previewQuote+1)+' van '+QUOTES.length);
  text('detail-quote',q.en);
  text('detail-size',paperSize(p,MODELS[state.model])+' · '+money(p.cost)+' per stuk');
  text('choose-detail',inspecting===state.paper && previewQuote===state.quote?'Sluiten':'Kies dit kaartje met deze tekst');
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
function enlarge(i) {
  inspecting=i;
  previewQuote=state.quote;
  showDetail();
  detail.showModal();
  zoomProof(false);
}
id('chosen-art').onclick=()=>enlarge(state.paper);
detail.querySelector('.close').onclick=()=>detail.close();
detail.onclick=e=>{if(e.target===detail) detail.close()};
id('choose-detail').onclick=()=>{
  state.paper=inspecting;
  mark('paper');
  changeWords(previewQuote);
  detail.close();
};
document.querySelectorAll('[data-zoom]').forEach(b=>b.onclick=()=>enlarge(+b.dataset.zoom));
document.querySelectorAll('[data-cycle]').forEach(b=>b.onclick=()=>{
  const delta=+b.dataset.cycle, count=QUOTES.length;
  if (detail.open) {
    previewQuote=(previewQuote+delta+count)%count;
    showDetail();
  } else changeWords((state.quote+delta+count)%count);
});
id('all-quotes').onclick=()=>{
  const grid=id('quotes-grid');
  grid.hidden=!grid.hidden;
  id('all-quotes').setAttribute('aria-expanded',String(!grid.hidden));
  text('all-quotes',grid.hidden?'Toon alle 10 uitspraken ↓':'Verberg de uitspraken ↑');
};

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
  const info=specs[state.model];
  const src='assets/views/'+state.color+'-'+state.mode+(state.open?'-'+(state.model+1):'')+'.webp';
  if(poster.dataset.source!==src) { poster.setAttribute('src',src); poster.dataset.source=src; }
  poster.alt=(state.open?'Geopende':'Gesloten')+' puzzelui · '+MODELS[state.model].name+' · '+COLORS[state.color]+(state.mode==='skin'?' met schil':' in effen kunststof');
  viewport.style.setProperty('--scale',String([.87,1,1.055][state.model]));
  text('open',state.open?'Sluit de ui':'Open de ui');
  id('open').setAttribute('aria-pressed',String(state.open));
  text('material-note',state.mode==='skin'?'De schil is een kleurvoorbeeld. Kies 3D-print voor het effect van effen kunststof.':'Effen kunststof in één kleur. De laagjes en de glans hangen af van de printer en het materiaal.');
  text('chamber','Binnenruimte Ø '+fmt(info.cavity_diam_mm)+' × '+fmt(info.cavity_height_mm)+' mm');
  text('measurements','Hoogte '+fmt(info.total_height_mm)+' mm · geschatte puzzeltijd '+MODELS[state.model].seconds+'.');
  id('base').href='stl/'+info.base_stl;
  id('cap').href='stl/'+info.cap_stl;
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
    const info=specs[state.model];
    await viewer.draw(info,{...state},spin);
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

for (const key of ['color','mode','model','paper','quote','mint','qty']) {
  document.querySelectorAll('[data-'+key+']').forEach(b=>b.onclick=()=>{
    if(key==='quote') {
      changeWords(+b.dataset.quote);
      id('tekst').scrollIntoView?.({block:'start'});
      return;
    }
    state[key]=typeof state[key]==='number'?Number(b.dataset[key]):b.dataset[key];
    mark(key);
    if(['model','color','mode'].includes(key))picture();
    if(key==='model')document.querySelectorAll('[data-paper] .size').forEach((el,i)=>{
       el.textContent=paperSize(PAPERS[i],MODELS[state.model]);
    });
    if(key==='paper' || key==='model')proof();
    costs();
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
costs();
