import {readFileSync} from 'node:fs';
import qrcode from 'qrcode-generator';
import {CONTACT} from '../src/choices.js';

const qr=qrcode(0,'M');
qr.addData(CONTACT);
qr.make();
const n=qr.getModuleCount(), size=n+8;
let boxes='';
for(let row=0;row<n;row++) {
  for(let col=0;col<n;col++) {
    if(!qr.isDark(row,col)) continue;
    let len=1;
    while(col+len<n && qr.isDark(row,col+len))len++;
    boxes+='M'+(col+4)+' '+(row+4)+'h'+len+'v1h-'+len+'z';
    col+=len-1;
  }
}
const paths=JSON.parse(readFileSync(new URL('../design/logo.json',import.meta.url)));
const brand=(name,markOnly=false,main='#171813',accent='#f38222')=>
  `<symbol id="${name}" viewBox="629 170 ${markOnly?219:648} 269">`+
  paths.filter(p=>!markOnly||p.r[2]<860).map(p=>`<path fill="${p.fill==='#030407'?main:accent}" d="${p.d}"/>`).join('')+
  '</symbol>';
const gradient=(id,stops,diagonal=false)=>
  `<linearGradient id="${id}" x1="0" x2="1" y1="0" y2="${diagonal?1:0}">`+
  stops.map(([o,c,a=1])=>`<stop offset="${o}%" stop-color="#${c}" stop-opacity="${a}"/>`).join('')+'</linearGradient>';

export const defs=`<defs>
  ${brand('wisse-logo')}
  ${brand('light-logo',false,'#fffdf7','#ff9e4d')}
  ${brand('light-mark',true,'#fffef9','#fffef9')}
  ${brand('ink-mark',true,'#402610','#402610')}
  <symbol id="contact-qr" viewBox="0 0 ${size} ${size}">
    <rect width="${size}" height="${size}" fill="#fff"/><path d="${boxes}" fill="#141619"/>
  </symbol>
  <filter id="shadow-paper" x="-35%" y="-40%" width="180%" height="205%" color-interpolation-filters="sRGB">
    <feDropShadow dx="3" dy="11" stdDeviation="9" flood-color="#4f391e" flood-opacity=".20"/>
    <feDropShadow dx="0" dy="2" stdDeviation="1.8" flood-color="#3d240a" flood-opacity=".17"/>
  </filter>
  ${gradient('sheet',[[0,'f5ecde'],[40,'fffefc'],[100,'f9f4e9']],true)}
  ${gradient('curl',[[0,'8d7150',.29],[14,'f9f5ee',.06],[56,'ffffff',.12],[84,'ffffff',.02],[100,'b89e79',.08]])}
  ${gradient('rolled',[[0,'baa88c'],[9,'e4d8c6'],[40,'fffffd'],[71,'f5efe6'],[97,'cabaa0'],[100,'ad9571']])}
  ${gradient('tunnel',[[0,'aa916d'],[31,'6f5334'],[67,'9f8054'],[100,'e7d4be']])}
  ${gradient('sleeve',[[0,'aa400f'],[16,'dd6015'],[46,'ff9537'],[77,'f27a1b'],[100,'b54208']])}
  <linearGradient id="roll-body" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#d9cfbf"/><stop offset=".22" stop-color="#fffefb"/><stop offset=".6" stop-color="#fbf6ec"/><stop offset="1" stop-color="#bfae94"/></linearGradient>
  <linearGradient id="roll-band" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#c04f10"/><stop offset=".24" stop-color="#ff9a40"/><stop offset=".6" stop-color="#f07a1c"/><stop offset="1" stop-color="#a8410a"/></linearGradient>
  <linearGradient id="roll-end" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#bdb5a8"/><stop offset=".3" stop-color="#fbfaf7"/><stop offset="1" stop-color="#9e958a"/></linearGradient>
  ${gradient('foil',[[0,'b87922'],[12,'e3b457'],[28,'fff3be'],[42,'edc673'],[65,'ebc36a'],[76,'ffe8a0'],[90,'d6a245'],[100,'b0842e']],true)}
</defs>`;
export const symbols=`<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false" width="0" height="0" style="position:absolute;overflow:hidden">${defs}</svg>`;
