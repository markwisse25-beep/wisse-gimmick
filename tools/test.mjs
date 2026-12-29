import {readFileSync as file,existsSync} from 'node:fs';
import assert from 'node:assert/strict';
import {JSDOM,VirtualConsole} from 'jsdom';
import {Resvg} from '@resvg/resvg-js';
import jpeg from 'jpeg-js';
import jsQR from 'jsqr';
import {defs} from './symbols.mjs';
import {decode,raster,paintSurface,pose} from '../src/raster.js';
import {paperArt} from '../src/paper.js';
import {PAPERS,QUOTES,COLORS,MODELS,MINTS,CONTACT,QTY,paperSize} from '../src/choices.js';

const page=file('index.html','utf8');
const errors=[];
const consoleProxy=new VirtualConsole().on('jsdomError',e=>errors.push(e.message));
const create=(js=false)=>new JSDOM(page,{url:'https://markwisse25-beep.github.io/wisse-gimmick/',
  runScripts:js?'dangerously':undefined,virtualConsole:consoleProxy,
  beforeParse(w) {
    // dialog layout & visual interaction are checked separately in a browser.
    w.HTMLDialogElement.prototype.showModal=function(){this.open=true};
    w.HTMLDialogElement.prototype.close=function(){this.open=false};
  }});
const still=create().window.document;
assert.equal(still.querySelectorAll('#cards-grid .paper-art').length,5);
assert.equal(still.querySelectorAll('#cards-grid .paper .paper-copy').length,5);
assert.equal(still.querySelectorAll('script[src]').length,0);
assert(!page.includes('%%'));
assert(!page.includes('cdn.jsdelivr'));
assert(existsSync(still.getElementById('product-image').getAttribute('src')));
for(const svg of still.querySelectorAll('use'))assert(still.querySelector(svg.getAttribute('href')));
console.log('Static HTML: 5 illustrations, brand, QR, default product image; no remote dependencies.');

const app=create(true), doc=app.window.document;
const $=q=>{const el=doc.querySelector(q);assert(el,q);return el};
const select=(key,val)=>$('[data-'+key+'="'+val+'"]').click();
const click=q=>$(q).click();
const msg=()=>new URL($('#wa-btn').href).searchParams.get('text');
const read=q=>$(q).textContent.trim().replace(/\s+/g,' ');
assert.equal(errors.length,0,errors.join(', '));
assert.equal(read('#c-total'),'€ 849 – € 1.119');
assert.equal($('#quotes-grid').hidden,true);
click('#all-quotes');
assert.equal($('#quotes-grid').hidden,false);
assert.equal(doc.querySelectorAll('.quote').length,10);

for(const [i,p] of PAPERS.entries()) {
  select('paper',i);
  assert.equal(read('#chosen-title'),p.name);
  assert(msg().includes(p.name));
  for(const [j,q] of QUOTES.entries()) {
    select('quote',j);
    assert.equal(read('#quote-en'),q.en);
    assert.equal(read('#quote-nl'),q.nl);
    assert.equal(read('#chosen-art .paper-copy'),q.en);
    assert(msg().includes(q.en));
    assert.equal(doc.querySelectorAll('.paper.selected').length,1);
    for(const text of doc.querySelectorAll('#cards-grid .paper-copy'))
      assert.equal(text.textContent.trim().replace(/\s+/g,' '),q.en);
  }
  select('zoom',i);
  assert($('#detail').open);
  click('#magnify');
  assert($('#pan-area').classList.contains('magnified'));
  click('#magnify');
  assert(!$('#pan-area').classList.contains('magnified'));
  click('#detail [data-cycle="1"]');
  assert.equal(read('#detail-quote'),QUOTES[0].en);
  click('#detail .close');
  assert.equal(read('#quote-en'),QUOTES[9].en);
  select('zoom',i);
  click('#detail [data-cycle="-1"]');
  click('#choose-detail');
  assert.equal(read('#quote-en'),QUOTES[8].en);
  assert.equal($('#detail').open,false);

  // Decode the QR after all folds, rotations, colours and shadows are applied.
  const svg=paperArt(p,QUOTES[7].en).replace('height="350">','height="350">'+defs);
  const img=new Resvg(svg,{background:'#eee9e2',fitTo:{mode:'width',value:900}}).render();
  const result=jsQR(new Uint8ClampedArray(img.pixels),img.width,img.height);
  assert.equal(result?.data,CONTACT,p.name);
}
console.log('All 50 card/line combinations, modal selection and cancellation, and 5 QR codes verified.');
const summary=JSON.parse(file('models_summary.json','utf8'));
const original=jpeg.decode(file('assets/skin.jpg'),{useTArray:true});
const textures=Object.fromEntries(Object.keys(COLORS).map(c=>[c,paintSurface(original,c)]));
const w=368,h=340,pixels=new Uint8ClampedArray(w*h*4);
const draw=raster(w,h,pixels);
let frames=0;
for(const [i,m] of MODELS.entries()) {
  select('model',i);
  const info=summary[m.id];
  assert.equal($('#base').getAttribute('href'),'stl/'+info.base_stl);
  assert.equal($('#cap').getAttribute('href'),'stl/'+info.cap_stl);
  assert(info.cavity_height_mm>m.height);
  assert(info.cavity_diam_mm>m.disk && info.cavity_diam_mm>m.panel);
  for (const [j,p] of PAPERS.entries())
    assert.equal(read('[data-paper="'+j+'"] .size'),paperSize(p,m));
  const fileData=file('assets/'+m.id+'.bin');
  const model=decode(fileData.buffer.slice(fileData.byteOffset,fileData.byteOffset+fileData.length),info);
  for(let j=0;j<model.route.length;j++) {
    const {yaw,z}=pose(model,j/(model.route.length-1));
    assert(Math.abs(yaw-model.route[j][0])<.0001 && Math.abs(z-model.route[j][1])<.0001);
  }
  for(const color of Object.keys(COLORS)) {
    select('color',color);
    for(const mode of ['print','skin']) {
      select('mode',mode);
      for(const opened of [true,false]) {
        click('#open');
        const src=$('#product-image').getAttribute('src');
        assert.equal(src,'assets/views/'+color+'-'+mode+(opened?'-'+(i+1):'')+'.webp');
        assert(existsSync(src),src);
        for(const yaw of [0,90,180,244,270]) {
          draw(model,mode==='skin'?textures[color]:null,{model:i,zoom:1,tilt:12.5,yaw,color,progress:+opened});
          let count=0;
          for(let k=3;k<pixels.length;k+=4) if (pixels[k])count++;
          assert(count>11500 && count<97000,'unexpected rendered area: '+count);
          for (let x=0;x<w;x++)assert(!pixels[x*4+3] && !pixels[((h-1)*w+x)*4+3],'clipping');
          frames++;
        }
      }
    }
  }
}
for(const [i,mint] of MINTS.entries()) {
  select('mint',i);
  for(const qty of QTY) {
    select('qty',qty);
    assert(read('#selection').includes(qty+' stuks'));
    assert(msg().includes(mint.name));
    assert(msg().includes(qty+' stuks'));
    assert(!msg().includes('undefined'));
  }
}
assert.deepEqual(errors,[]);
console.log(frames,'views verified for all sizes, colours and finishes. Price and share controls passed.');
app.window.close();
still.defaultView.close();
