import {decode,paintSurface,raster} from './raster.js';

const clamp=(v,lo,hi)=>Math.max(lo,Math.min(v,hi));
const meshCache=new Map();
async function loadMesh(info) {
  if(!meshCache.has(info.file)) {
    const pending=fetch(info.file).then(response=>{
      if(!response.ok)throw new Error('Model unavailable');
      return response.arrayBuffer();
    }).then(data=>decode(data,info)).catch(e=>{meshCache.delete(info.file);throw e});
    meshCache.set(info.file,pending);
  }
  return meshCache.get(info.file);
}

let original;
async function loadTexture(color) {
  if(!original) {
    original=(async()=>{
      const img=new Image();
      // The texture is also readable from an embedded preview on another origin.
      img.crossOrigin='anonymous';
      img.src='./assets/skin.jpg';
      await img.decode();
      const c=document.createElement('canvas');
      c.width=img.naturalWidth;c.height=img.naturalHeight;
      const ctx=c.getContext('2d',{willReadFrequently:true});
      ctx.drawImage(img,0,0);
      return ctx.getImageData(0,0,c.width,c.height);
    })().catch(e=>{original=null;throw e});
  }
  return paintSurface(await original,color);
}

export function viewer(canvas,fail) {
  const ctx=canvas.getContext('2d',{alpha:true});
  if(!ctx)throw new Error('Canvas unavailable');
  const modelState={tilt:12.5,yaw:244,zoom:1,progress:0,color:'geel',model:1};
  const points=new Map();
  const reduce=matchMedia('(prefers-reduced-motion: reduce)');
  let model,texture,frame,image,requested=0,generation=0,spin,travel;

  function redraw(now) {
    requested=0;
    if(!model||canvas.hidden||!image)return;
    try {
      if(spin) {
        const f=clamp((now-spin.start)/5000,0,1);
        modelState.yaw=spin.yaw+360*(f*f*(3-2*f));
        if(f>=1)spin=null;
      }
      if(travel) {
        const f=clamp((now-travel.start)/travel.time,0,1);
        modelState.progress=travel.a+(travel.b-travel.a)*f;
        if(f>=1)travel=null;
      }
      frame(model,texture,modelState);
      ctx.putImageData(image,0,0);
      if(spin||travel)schedule();
    } catch { fail(); }
  }
  function schedule() {
    if(!requested)requested=requestAnimationFrame(redraw);
  }
  function resize() {
    if(canvas.hidden)return;
    const rect=canvas.getBoundingClientRect();
    if(!(rect.width && rect.height))return;
    const dpr=Math.min(2,Math.max(1.4,devicePixelRatio||1),1000/Math.max(rect.width,rect.height));
    const w=Math.round(rect.width*dpr), h=Math.round(rect.height*dpr);
    if(!image || canvas.width!==w || canvas.height!==h) {
      canvas.width=w;canvas.height=h;
      image=ctx.createImageData(w,h);
      frame=raster(w,h,image.data);
    }
    cancelAnimationFrame(requested);
    redraw(performance.now());
  }
  if(window.ResizeObserver)new ResizeObserver(resize).observe(canvas.parentElement);
  else window.addEventListener('resize',resize);

  function drag(dx,dy) {
    spin=null;
    modelState.yaw+=dx*.62;
    modelState.tilt=clamp(modelState.tilt+dy*.40,-50,78);
    schedule();
  }
  function zoom(factor) {
    modelState.zoom=clamp(modelState.zoom*factor,.72,2.65);
    schedule();
  }
  const span=()=>{
    const [a,b]=points.values();
    return Math.hypot(a[0]-b[0],a[1]-b[1]);
  };
  canvas.addEventListener('pointerdown',e=>{
    points.set(e.pointerId,[e.clientX,e.clientY]);
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener('pointermove',e=>{
    const old=points.get(e.pointerId);
    if(!old)return;
    const d=points.size===2?span():0;
    points.set(e.pointerId,[e.clientX,e.clientY]);
    if(d>0)zoom(span()/d);
    else drag(e.clientX-old[0],e.clientY-old[1]);
  });
  for (const evt of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(evt,e=>points.delete(e.pointerId));
  canvas.addEventListener('wheel',e=>{
    e.preventDefault();
    zoom(Math.exp(-clamp(e.deltaY,-80,80)*.003));
  },{passive:false});
  function home() {
    spin=null;
    Object.assign(modelState,{zoom:1,yaw:244,tilt:12.5});
    schedule();
  }
  canvas.addEventListener('dblclick',home);
  canvas.addEventListener('keydown',e=>{
    const act={ArrowLeft:()=>drag(-19,0),ArrowRight:()=>drag(19,0),
      ArrowUp:()=>drag(0,18),ArrowDown:()=>drag(0,-18),
      '+':()=>zoom(1.15),'-':()=>zoom(.87),Home:home}[e.key];
    if(act) {e.preventDefault();act()}
  });
  async function draw(info,s,intro) {
    const seq=++generation;
    const [next,map]=await Promise.all([loadMesh(info),s.mode==='skin'?
      (texture && modelState.color===s.color?texture:loadTexture(s.color)):null]);
    if(generation!==seq)return;
    const fresh=model!==next || canvas.hidden;
    model=next;texture=map;
    const end=s.open?1:0;
    Object.assign(modelState,{model:s.model,color:s.color});
    if(fresh || reduce.matches) {
      home();
      travel=null;
      modelState.progress=end;
    } else if((travel?.b??modelState.progress)!==end) {
      // Walk exactly the tested path, in either direction. Never lift through a wall.
      spin=null;
      const duration=clamp(model.route.length*75,1900,4000);
      travel={a:modelState.progress,b:end,time:Math.max(100,Math.abs(modelState.progress-end)*duration),start:performance.now()};
      modelState.zoom=1;
    }
    if(intro && !reduce.matches)spin={start:performance.now(),yaw:244};
    schedule();
  }
  return {draw,resize};
}
