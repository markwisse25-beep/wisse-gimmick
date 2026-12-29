import {readFileSync as file,existsSync,readdirSync} from 'node:fs';
import assert from 'node:assert/strict';
import {JSDOM,VirtualConsole} from 'jsdom';
import {Resvg} from '@resvg/resvg-js';
import jpeg from 'jpeg-js';
import jsQR from 'jsqr';
import {defs} from './symbols.mjs';
import {decode,raster,paintSurface,pose} from '../src/raster.js';
import {paperArt,wrapperArt} from '../src/paper.js';
import {PAPERS,QUOTES,COLORS,MODEL,MIX,TOTAL,WINNERS,SETS,CONTACT,setTotal,total,range} from '../src/choices.js';

const page=file('index.html','utf8');
const errors=[];
const consoleProxy=new VirtualConsole().on('jsdomError',e=>errors.push(e.message));
const create=(js=false)=>new JSDOM(page,{url:'https://markwisse25-beep.github.io/wisse-gimmick/',
  runScripts:js?'dangerously':undefined,virtualConsole:consoleProxy,
  beforeParse(w) {
    w.HTMLDialogElement.prototype.showModal=function(){this.open=true};
    w.HTMLDialogElement.prototype.close=function(){this.open=false};
  }});
const still=create().window.document;
assert.equal(still.querySelectorAll('#cards-grid .paper-art').length,3);
assert.equal(still.querySelectorAll('script[src]').length,0);
assert(!page.includes('%%') && !/undefined|NaN/.test(still.querySelector('main').textContent));
for(const el of still.querySelectorAll('use'))assert(still.querySelector(el.getAttribute('href')),el.getAttribute('href'));
for(const a of still.querySelectorAll('a[href^="#"]'))assert(still.querySelector(a.getAttribute('href')));
for(const a of still.querySelectorAll('a[download]'))assert(existsSync(a.getAttribute('href')));
const ids=[...still.querySelectorAll('[id]')].map(x=>x.id);
assert.equal(ids.length,new Set(ids).size,'duplicate id');
assert(MIX.geel>MIX.rood && MIX.geel+MIX.rood===TOTAL && TOTAL===100);
for(const s of SETS) {
  assert.equal(setTotal(s),1500,s.name);
  assert.equal(s.items.reduce((n,x)=>n+(parseInt(x[0])||0),0),WINNERS,s.name);
}
const app=create(true), doc=app.window.document;
const $=q=>{const el=doc.querySelector(q);assert(el,q);return el};
const select=(key,val)=>$('[data-'+key+'="'+val+'"]').click();
const msg=()=>new URL($('#wa-btn').href).searchParams.get('text');
const read=q=>$(q).textContent.trim().replace(/\s+/g,' ');
assert.deepEqual(errors,[]);
assert.equal(read('#c-total'),range(...total()).replace(/\s+/g,' '));
for(const [i,s] of SETS.entries()) {
  select('set',i);
  assert(msg().includes(s.items[0][1]) && !msg().includes('undefined'));
  assert.equal(doc.querySelectorAll('.set[aria-pressed=true]').length,1);
}
for(const [j,q] of QUOTES.entries()) {
  select('quote',j);
  assert(msg().includes(q.en));
  for(const el of doc.querySelectorAll('#cards-grid .paper-copy'))
    assert.equal(el.textContent.trim().replace(/\s+/g,' '),q.en);
}
for(const key of [0,1,'wikkel']) {
  select('zoom',key);
  assert($('#detail').open && doc.querySelector('#detail-art svg'));
  $('#magnify').click();
  assert($('#pan-area').classList.contains('magnified'));
  $('#detail .close').click();
  assert(!$('#detail').open);
}
for(const p of PAPERS)for(const q of QUOTES) {
  // Decode the QR after all rotations, colours and shadows are applied.
  const svg=paperArt(p,q.en).replace('height="350">','height="350">'+defs);
  const img=new Resvg(svg,{background:'#eee9e2',fitTo:{mode:'width',value:900}}).render();
  assert.equal(jsQR(new Uint8ClampedArray(img.pixels),img.width,img.height)?.data,CONTACT,p.name);
}
assert(wrapperArt().includes('light-mark'));
console.log('Page, prize sets, lines, dialog and',PAPERS.length*QUOTES.length,'QR renderings verified.');

const info=JSON.parse(file('models_summary.json','utf8'))[MODEL];
assert(Math.max(...info.size_mm)<=60 && info.axial_space_mm>50 && info.seat_diam_mm>15);
assert.deepEqual(readdirSync('stl').sort(),[info.cap_stl,info.base_stl].sort());
const original=jpeg.decode(file('assets/skin.jpg'),{useTArray:true});
const w=368,h=340,pixels=new Uint8ClampedArray(w*h*4), draw=raster(w,h,pixels);
const bin=file('assets/'+MODEL+'.bin');
const model=decode(bin.buffer.slice(bin.byteOffset,bin.byteOffset+bin.length),info);
for(let j=0;j<model.route.length;j++) {
  const {yaw,z}=pose(model,j/(model.route.length-1));
  assert(Math.abs(yaw-model.route[j][0])<.0001 && Math.abs(z-model.route[j][1])<.0001);
}
let frames=0;
for(const color of Object.keys(COLORS)) {
  select('color',color);
  const tex=paintSurface(original,color);
  for(const mode of ['print','skin']) {
    select('mode',mode);
    for(const opened of [true,false]) {
      $('#open').click();
      const src=$('#product-image').getAttribute('src');
      assert.equal(src,'assets/views/'+color+'-'+mode+(opened?'-open':'')+'.webp');
      assert(existsSync(src),src);
      for(const yaw of [0,90,180,244,270]) {
        draw(model,mode==='skin'?tex:null,{zoom:1,tilt:12.5,yaw,color,progress:+opened});
        let count=0;
        for(let k=3;k<pixels.length;k+=4) if (pixels[k])count++;
        assert(count>11500 && count<97000,'unexpected rendered area: '+count);
        for (let x=0;x<w;x++)assert(!pixels[x*4+3] && !pixels[((h-1)*w+x)*4+3],'clipping');
        frames++;
      }
    }
  }
}
assert.deepEqual(errors,[]);
console.log(frames,'3D views verified in both colours and finishes.');
app.window.close();
still.defaultView.close();
