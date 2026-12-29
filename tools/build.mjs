import {readFileSync as read, writeFileSync as write} from 'node:fs';
import {build} from 'esbuild';
import {createHash} from 'node:crypto';
import {symbols} from './symbols.mjs';
import {PAPERS,QUOTES,MODELS,MINTS,COLORS,START,QTY,paperSize,money,whole,cost,CONTACT} from '../src/choices.js';
import {paperArt,xml} from '../src/paper.js';

const summary=JSON.parse(read('models_summary.json'));
const icons={
  zoom:'<svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5M7.5 10.5h6M10.5 7.5v6"/></svg>'
};
const q=QUOTES[START.quote], model=MODELS[START.model];
const totals=cost(START);
const attr=(key,value)=>`type="button" aria-pressed="${START[key]===value}" data-${key}="${value}"`;
const mapping={
  CSS:read('src/page.css','utf8'),
  SYMBOLS:symbols, CONTACT,
  COLORS:Object.entries(COLORS).map(([id,name])=>`<button ${attr('color',id)}><span class="swatch"></span>${name}</button>`).join(''),
  MODELS:MODELS.map((m,i)=>{
    const info=summary[m.id];
    const {turns,shortest_steps,dead_ends}=info.maze;
    return `<button ${attr('model',i)} class="pick">
      <span class="info"><b>${m.name} · Ø ${info.outer_diam_mm} mm</b>
      <span class="small">${shortest_steps} stappen · ${turns} bochten</span>
      <span class="small">${dead_ends} doodlopende gangen</span></span>
      <span class="price"><strong>${money(m.low)} – ${money(m.high)}</strong>per stuk</span>
    </button>`;
  }).join(''),
  CHAMBER:'Binnenruimte Ø 25,4 × 43,7 mm',
  PAPERS:PAPERS.map((p,i)=>`<article class="paper${i===START.paper?' selected':''}">
    <button ${attr('paper',i)} class="paper-choice">
      <span class="art">${paperArt(p,q.en)}</span>
      <span class="info"><span class="name-row"><b>${p.name}</b><span class="price">${money(p.cost)} / stuk</span></span>
      <span class="desc">${p.desc}</span><span class="size">${paperSize(p,model)}</span></span>
    </button>
    <button type="button" class="zoom" data-zoom="${i}" aria-label="${p.name} vergroten" aria-haspopup="dialog">${icons.zoom}</button>
  </article>`).join(''),
  ART:paperArt(PAPERS[START.paper],q.en),
  QUOTE:xml(q.en),NL:xml(q.nl),
  QUOTES:QUOTES.map((s,i)=>`<button ${attr('quote',i)} class="quote"><span class="index">${String(i+1).padStart(2,'0')}</span>
    <span><b lang="en">${xml(s.en)}</b><span class="small">${xml(s.nl)}</span></span>
    </button>`).join(''),
  MINTS:MINTS.map((m,i)=>`<button ${attr('mint',i)} class="pick"><span class="info"><b>${m.name}</b><span class="small">${m.label}</span></span></button>`).join(''),
  QTY:QTY.map(n=>`<button ${attr('qty',n)}>${n} stuks</button>`).join(''),
  TOTAL:whole(totals.min)+' – '+whole(totals.max)
};
const options={bundle:true,target:'es2020',platform:'browser',charset:'utf8',minify:true,write:false};
const hash=s=>createHash('sha256').update(s).digest('hex').slice(0,10);
const view=await build({...options,entryPoints:['src/viewer.js'],format:'esm',legalComments:'inline'});
const code=view.outputFiles[0].text;
write('assets/viewer.js',code);
const viewer='./assets/viewer.js?v='+hash(code);
const data=MODELS.map(m=>{
  const {id}=m;
  const md=summary[id];
  const file='assets/'+id+'.bin';
  return {...md,file:'./'+file+'?v='+hash(read(file))};
});
const app=await build({...options,entryPoints:['src/main.js'],format:'iife',external:['./assets/*'],define:{
  VIEWER_PATH:JSON.stringify(viewer), SPECS:JSON.stringify(data)
}});
mapping.INTERACTION=app.outputFiles[0].text.replaceAll('</script','<\\/script');
const html=read('src/page.html','utf8').replace(/%%([A-Z]+)%%/g,(_,name)=>{
  if(!(name in mapping)) throw new Error('Missing template field '+name);
  return mapping[name];
});
write('index.html',html);
