import {readFileSync as read, writeFileSync as write} from 'node:fs';
import {build} from 'esbuild';
import {createHash} from 'node:crypto';
import {symbols} from './symbols.mjs';
import {PAPERS,QUOTES,SETS,COSTS,COLORS,MIX,WINNERS,START,MODEL,PAPER_SIZE,whole,range,setTotal,total,CONTACT} from '../src/choices.js';
import {paperArt,wrapperArt,xml} from '../src/paper.js';

const summary=JSON.parse(read('models_summary.json'));
const icons={
  zoom:'<svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5M7.5 10.5h6M10.5 7.5v6"/></svg>'
};
const q=QUOTES[START.quote], info=summary[MODEL];
const nl=n=>n.toLocaleString('nl-NL',{maximumFractionDigits:1});
const attr=(key,value)=>`type="button" aria-pressed="${START[key]===value}" data-${key}="${value}"`;
const {turns,shortest_steps,dead_ends}=info.maze;
const card=(key,art,name,meta,desc)=>`<article class="paper">
    <button type="button" class="paper-choice" data-zoom="${key}" aria-haspopup="dialog" aria-label="${name} vergroten">
      <span class="art" data-art="${key}">${art}</span>
      <span class="info"><span class="name-row"><b>${name}</b><span class="price">${meta}</span></span><span class="desc">${desc}</span></span>
      <span class="zoom">${icons.zoom}</span>
    </button></article>`;
const mapping={
  CSS:read('src/page.css','utf8'),
  SYMBOLS:symbols, CONTACT,
  COLORS:Object.entries(COLORS).map(([id,name])=>`<button ${attr('color',id)}><span class="swatch"></span>${name}</button>`).join(''),
  MIXLABEL:`${MIX.geel} gele en ${MIX.rood} rode uien`,
  MIX:Object.entries(MIX).map(([id,n])=>`<span class="${id}" style="flex:${n}">${n} ${id}</span>`).join(''),
  SPECS:[
    ['Formaat',info.size_mm.map(nl).join(' × ')+' mm'],
    ['Doolhof',`${shortest_steps} stappen, ${turns} bochten, ${dead_ends} doodlopende gangen`],
    ['Binnenin',`Pepermuntrolletje tot Ø 15 × 50 mm, met het kaartje eromheen`]
  ].map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join(''),
  BASE:info.base_stl, CAP:info.cap_stl,
  SETS:SETS.map((s,i)=>`<button ${attr('set',i)} class="set"><span class="tag">${s.tag}</span><b>${s.name}</b><span class="small">${s.why}</span>
    <span class="items">${s.items.map(([n,t,c])=>`<span><i>${n}</i><span>${t}</span><em>${whole(c)}</em></span>`).join('')}</span>
    <span class="sum"><span>Samen</span><strong>${whole(setTotal(s))}</strong></span></button>`).join(''),
  PAPERS:PAPERS.map((p,i)=>card(i,paperArt(p,q.en),p.name,p.count+' stuks',p.desc+' '+PAPER_SIZE+'.')).join('')+
    card('wikkel',wrapperArt(),'Pepermunt','eigen wikkel','Mini-rolletje KING met het logo van Wisse Onions. Offerteteksten staan klaar.'),
  QUOTES:QUOTES.map((s,i)=>`<button ${attr('quote',i)} class="quote"><span class="index">${String(i+1).padStart(2,'0')}</span>
    <span><b lang="en">${xml(s.en)}</b><span class="small">${xml(s.nl)}</span></span>
    </button>`).join(''),
  COSTS:COSTS.map(c=>`<div><span>${c.name}<small>${c.note}</small></span><strong>${range(c.low,c.high)}</strong></div>`).join(''),
  TOTAL:range(...total()),
  PLAN:[
    ['4–8 jan','Proefprint laten maken en testen. Prijzen en teksten kiezen.'],
    ['12 jan','Akkoord op de drukproef van de pepermuntwikkel.'],
    ['15 jan','Serie van 100 uien en de kaartjes bestellen.'],
    ['29 jan','Alles binnen. Uien vullen en 5 gouden kaartjes verdelen.'],
    ['3–5 feb','Fruit Logistica, hal 3.2.']
  ].map(([d,t])=>`<li><b>${d}</b><span>${t}</span></li>`).join('')
};
const options={bundle:true,target:'es2020',platform:'browser',charset:'utf8',minify:true,write:false};
const hash=s=>createHash('sha256').update(s).digest('hex').slice(0,10);
const view=await build({...options,entryPoints:['src/viewer.js'],format:'esm',legalComments:'inline'});
const code=view.outputFiles[0].text;
write('assets/viewer.js',code);
const viewer='./assets/viewer.js?v='+hash(code);
const file='assets/'+MODEL+'.bin';
const data={...info,file:'./'+file+'?v='+hash(read(file))};
const app=await build({...options,entryPoints:['src/main.js'],format:'iife',external:['./assets/*'],define:{
  VIEWER_PATH:JSON.stringify(viewer), SPEC:JSON.stringify(data)
}});
mapping.INTERACTION=app.outputFiles[0].text.replaceAll('</script','<\\/script');
const html=read('src/page.html','utf8').replace(/%%([A-Z]+)%%/g,(_,name)=>{
  if(!(name in mapping)) throw new Error('Missing template field '+name);
  return mapping[name];
});
write('index.html',html);
