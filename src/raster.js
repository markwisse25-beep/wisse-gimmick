// Orthogonal axes in millimetres. Use a small CPU depth buffer so the model
// still rotates in in-app browsers and preview panes that disable WebGL.
const rad = Math.PI / 180;
const palette={geel:[190,120,51],rood:[124,43,61],wit:[225,213,187]};
const stride=8;
export function decode(buffer, info) {
  const view=new DataView(buffer);
  if(view.getUint32(0)!==0x57554931) throw new Error('Unknown geometry');
  let offset=4;
  function read(lid) {
    const n=view.getUint32(offset,true), count=view.getUint32(offset+4,true);
    const skin=view.getUint32(offset+8,true);
    offset+=12;
    const source=new Float32Array(buffer,offset,n*stride);
    offset+=source.byteLength;
    const faces=new Uint16Array(buffer,offset,count*3);
    offset+=faces.byteLength;
    // Ambient darkening in the chamber and at the bottom of the tracks.
    const shade=new Float32Array(n);
    const r=info.cavity_diam_mm*.5;
    for(let i=0;i<n;i++) {
      const o=i*stride, radius=Math.hypot(source[o],source[o+1]), z=source[o+2];
      if(lid) shade[i]=radius<r+4.9 && z<info.H_core+10.1 ? .69 : 1;
      else if(radius<=r+.5)shade[i]=.22+.43*(z/(info.H_seam+info.H_core))**3;
      else if(z>info.H_seam+.01) shade[i]=radius<r+2.55?.76:.96;
      else shade[i]=1;
    }
    for(let i=0;i<skin*3;i++) {
      const j=faces[i], z=source[j*stride+2];
      shade[j]=(lid ? z : info.H_seam-z) <.025 ? .88 : 1;
    }
    return {source,faces,skin:skin*3,shade,transformed:new Float32Array(source.length)};
  }
  const parts=[read(false),read(true)];
  if(offset!==buffer.byteLength)throw new Error('Truncated geometry');
  const route=info.route.map(x=>x.slice());
  route.push([route[route.length-1][0],info.H_core+.163*info.outer_diam_mm]);
  return {parts,route,info};
}

export function paintSurface(diffuse,color) {
  if(color==='geel')return diffuse;
  const {width,height,data}=diffuse;
  const out=new Uint8ClampedArray(data.length);
  for(let i=0;i<data.length;i+=4) {
    const y=data[i]*.28+data[i+1]*.6+data[i+2]*.12;
    if(color==='rood') {
      const k=Math.max(0,y-140);
      out[i]=.89*y+4;out[i+1]=.23*y+.95*k;out[i+2]=.44*y+.74*k;
    } else {
      out[i]=120+y*.79;out[i+1]=98+y*.88;out[i+2]=58+y*1.04;
    }
  }
  return {width,height,data:out};
}

export function pose(model,progress) {
  const route=model.route, time=progress*(route.length-1);
  const a=Math.min(route.length-2,Math.floor(time)), t=time-a;
  const [yaw,z]=route[a], [nextYaw,nextZ]=route[a+1];
  return {yaw:yaw+t*(nextYaw-yaw),z:z+t*(nextZ-z)};
}

export function raster(width,height,rgba) {
  const depth=new Float32Array(width*height);
  const pixels=new Uint32Array(rgba.buffer,rgba.byteOffset,width*height);
  function frame(model,texture,state) {
    depth.fill(0);pixels.fill(0);
    const {info,parts}=model, move=pose(model,state.progress);
    const h=info.outer_diam_mm+move.z;
    const fraction=move.z/(info.H_core+info.outer_diam_mm*.163);
    const scale=state.zoom*[.87,1,1.055][state.model];
    const elevation=(state.tilt+5.5*fraction)*rad;
    const ce=Math.cos(elevation),se=Math.sin(elevation);
    const center=h*(.455+.02*fraction);
    const focal=Math.min(width,height)*2.0556*scale;
    const distance=h*2.675;
    const clr=palette[state.color], tex=texture?.data, tw=texture?.width||1, th=texture?.height||1;
    for(let lid=0;lid<2;lid++) {
      const {faces,source,transformed:v,shade,skin}=parts[lid];
      const az=(state.yaw+(lid?move.yaw:0))*rad;
      const ca=Math.cos(az),sa=Math.sin(az);
      const shift=(lid?info.H_seam+move.z:0)-center;
      for(let j=0;j<v.length;j+=stride) {
        const x=source[j], y=source[j+1], z=source[j+2]+shift;
        const across=ca*x-sa*y, away=sa*x+ca*y;
        const iz=1/(distance+ce*away-se*z);
        v[j]=width*.5+across*focal*iz;
        v[j+1]=height*.5-(se*away+ce*z)*focal*iz;
        v[j+2]=iz;
        const nx=source[j+3],ny=source[j+4],nz=source[j+5];
        const right=ca*nx-sa*ny, back=sa*nx+ca*ny;
        const up=se*back+ce*nz, front=se*nz-ce*back;
        const main=Math.max(0,-.55*right+.66*up+.515*front);
        const fill=Math.max(0,.82*right+.33*up+.46*front);
        const edge=Math.max(0,.51*right+.62*up-.59*front);
        const gloss=Math.max(0,-.34*right+.50*up+.796*front);
        const rim=Math.max(0,.557*right+.733*up+.389*front);
        const ao=shade[j/stride];
        const shine=gloss*gloss*gloss*gloss, fringe=rim*rim*rim*rim;
        v[j+3]=ao*(.72+.40*main+.19*fill+.34*edge+.045*up);
        v[j+4]=ao*(58*shine**5+87*fringe**3+11*edge+6);
        v[j+5]=source[j+6]*(tw-1);
        v[j+6]=source[j+7]*(th-1);
      }
      for(let tri=0;tri<faces.length;tri+=3) {
        const a=faces[tri]*stride,b=faces[tri+1]*stride,c=faces[tri+2]*stride;
        const ax=v[a],ay=v[a+1],bx=v[b],by=v[b+1],cx=v[c],cy=v[c+1];
        const x1=bx-ax,y1=by-ay,x2=cx-ax,y2=cy-ay;
        const cross=x1*y2-x2*y1;
        if(cross>=-.00001)continue;
        const x0=Math.max(0,Math.ceil(Math.min(ax,bx,cx)));
        const xmax=Math.min(width-1,Math.floor(Math.max(ax,bx,cx)));
        const y0=Math.max(0,Math.ceil(Math.min(ay,by,cy)));
        const ymax=Math.min(height-1,Math.floor(Math.max(ay,by,cy)));
        const uX=y2/cross,uY=-x2/cross,vX=-y1/cross,vY=x1/cross;
        const onSkin=tex && tri<skin;
        for(let y=y0;y<=ymax;y++) {
          let u=(x0-ax)*uX+(y-ay)*uY, t=(x0-ax)*vX+(y-ay)*vY;
          for(let x=x0,i=y*width+x;x<=xmax;x++,i++,u+=uX,t+=vX) {
            const w=1-u-t;
            if(u<-.00001||t<-.00001||w<-.00001)continue;
            const invZ=v[a+2]*w+v[b+2]*u+v[c+2]*t;
            if(invZ<=depth[i])continue;
            depth[i]=invZ;
            const light=v[a+3]*w+v[b+3]*u+v[c+3]*t;
            const shine=v[a+4]*w+v[b+4]*u+v[c+4]*t;
            let r=clr[0],g=clr[1],bl=clr[2];
            if(onSkin) {
              const xTex=(v[a+5]*w+v[b+5]*u+v[c+5]*t+.5)|0;
              const yTex=(v[a+6]*w+v[b+6]*u+v[c+6]*t+.5)|0;
              const j=(tw*yTex+xTex)*4;
              r=tex[j];g=tex[j+1];bl=tex[j+2];
            }
            const p=i*4;
            rgba[p]=r*light+shine;rgba[p+1]=g*light+shine*.95;
            rgba[p+2]=bl*light+shine*.87;rgba[p+3]=255;
          }
        }
      }
    }
  }
  return frame;
}
