// Vector artwork is rendered into the document at build time, then reused for
// all ten lines. No external fonts, images, canvas or remote scripts required.
const ink='#201d18', cream='#fffcf5', orange='#ed741a';
export const xml = value => String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'}[c]));
const use=(id,x,y,w,h=w)=>`<use href="#${id}" xlink:href="#${id}" x="${x}" y="${y}" width="${w}" height="${h}"/>`;
const logo=(x,y,w,white=false)=>use(white?'light-logo':'wisse-logo',x,y,w,w*269/648);
const qr=(x,y,w)=>use('contact-qr',x,y,w);
const label=(s,x,y,sz,fill=ink,anchor='start',space=0,weight=650)=>`<text font-family="Arial, Helvetica, sans-serif" font-weight="${weight}" letter-spacing="${space}" font-size="${sz}" fill="${fill}" text-anchor="${anchor}" x="${x}" y="${y}">${xml(s)}</text>`;
const line=(x,y,X,Y,c,w=1)=>`<path d="M${x} ${y} L${X} ${Y}" fill="none" stroke="${c}" stroke-width="${w}"/>`;

// Break only on word boundaries. Fit the full line on even the smallest shape.
function widthOf(s) {
  return [...s].reduce((w,c)=>w+(/[ilIjt ,.:'’]/.test(c)?.30 : /[mwMW@—]/.test(c)?.91 : /[A-ZQO&]/.test(c)?.76 : .565),0);
}
function copy(s,x,cy,w,h,topSize,fill=ink,center=false) {
  const words=s.split(' '), count=words.length;
  let best=Infinity, lines, size;
  // Among readable sizes prefer balanced lines and breaks at punctuation.
  // Keep the brand together and avoid an orphaned word on the last line.
  for(let px=topSize;px>=12;px-=.5) {
    const maxRows=Math.floor(h/(px*1.14));
    let choices=new Map([[0,{cost:0,lines:[]}]]);
    for(let n=1;n<=maxRows;n++) {
      const row=new Map();
      for(const [start,previous] of choices) {
        for(let i=start+1;i<=count;i++) {
          const line=words.slice(start,i).join(' ');
          const width=widthOf(line)*px/w;
          if(width>1) break;
          const orphan=i===count && start===count-1;
          const penalty=(1-width)**2 + (orphan?.55:0) +
            (words[i-1]==='Wisse'?1:0) + (/[.,:]$/.test(line)?0:.075);
          const cost=previous.cost+penalty;
          if(!row.has(i)||row.get(i).cost>cost)row.set(i,{cost,lines:[...previous.lines,line]});
        }
      }
      if(row.has(count)) {
        const c=row.get(count);
        const score=(topSize-px)/topSize*2.35+c.cost/n+.08*n;
        if(score<best){best=score;lines=c.lines;size=px}
      }
      choices=row;
    }
  }
  if(!lines) {lines=[s];size=Math.min(12,w/widthOf(s))}
  const pitch=size*1.14;
  const start=cy-pitch*(lines.length-1)/2+size*.33;
  return `<text class="paper-copy" font-family="Georgia, 'Times New Roman', serif" font-weight="bold" font-size="${size}" fill="${fill}" text-anchor="${center?'middle':'start'}">${lines.map((l,i)=>`<tspan x="${x}" y="${(start+i*pitch).toFixed(2)}">${xml(l)}</tspan>`).join(' ')}</text>`;
}

function scroll(s) {
  return `
    <g transform="rotate(-5 340 177)">
      <g filter="url(#shadow-paper)">
        <path d="M120 59 Q146 69 242 68 H597 L597 273 H199 Q144 272 120 265Z" fill="url(#sheet)"/>
        <path d="M120 59 Q146 69 242 68 H597" fill="none" stroke="#fff" stroke-width="2.5"/>
        <path d="M120 59 Q146 69 242 68 H597 L597 273 H199 Q144 272 120 265Z" fill="url(#curl)"/>
        <path d="M588 68h9v205h-9z" fill="${orange}"/>
      </g>
      ${logo(172,88,124)}
      ${label('DUTCH ONIONS',563,105,12,'#946036','end',1.8)}
      ${copy(s,173,186,266,92,25)}
      ${line(174,240,240,240,orange,3)}
      ${label('rinus@wiscomex.com',255,245,14,'#635646','start',.1,500)}
      ${qr(458,122,109)}
      ${label('CONTACT',512,249,12,ink,'middle',2)}
    </g>
    <g filter="url(#shadow-paper)" transform="rotate(10 100 171)">
      <path d="M54 68 Q54 45 97 45 Q140 45 140 68 V272 C139 293 55 293 54 272Z" fill="url(#rolled)"/>
      <ellipse cx="97" cy="65" rx="43" ry="17" fill="#fffdf7"/>
      <ellipse cx="97" cy="66" rx="38.5" ry="14.4" fill="url(#tunnel)"/>
      <path d="M135 65 C136 82 54 84 60 64 Q63 53 99 53 C145 53 144 77 94 77 C54 77 53 54 101 55 C142 56 135 75 93 75" stroke="#e9ddc9" stroke-width="1.7" fill="none"/>
      <path d="M54 136 C55 155 139 155 140 136 V203 C139 222 55 222 54 203Z" fill="url(#sleeve)"/>
      ${use('light-mark',80,157,34,41)}
    </g>`;
}

function golden(s) {
  return `
   <g transform="translate(68 68) rotate(-8 205 96)" filter="url(#shadow-paper)">
     <rect x="0" y="0" width="460" height="197" fill="#f3ede1"/>
     <rect x="0" y="0" width="460" height="197" fill="#fffefa" transform="rotate(5 81 200)"/>
     ${logo(14,20,115)}
     <path d="M451 0h9v197h-9z" fill="${orange}"/>
   </g>
   <g transform="rotate(5 323 166)" filter="url(#shadow-paper)">
     <rect x="87" y="65" width="480" height="203" rx="3" fill="url(#foil)"/>
     <rect x="97" y="75" width="460" height="183" rx="1" fill="none" stroke="#845013" stroke-width="1.6"/>
     <rect x="101" y="79" width="452" height="175" fill="none" stroke="#fffae5" stroke-width=".8"/>
     ${use('ink-mark',117,92,32,39)}
     ${label('GOLDEN ONION',158,120,26,'#482b13','start',.75,900)}
     ${copy(s,119,166,251,68,20,'#472b18')}
     ${line(119,208,382,208,'#95612c',1)}
     ${label('YOU WIN   /   HALL 3.2',119,235,14,'#472b18','start',1.9,800)}
     <path d="M406 82v171" stroke="#88521f" stroke-width="1.3" stroke-dasharray="4 5"/>
     ${qr(423,111,114)}
     ${label('WISSE ONIONS',480,101,10,'#472b18','middle',1.2)}
     ${label('CONTACT',480,241,11,'#472b18','middle',1.2)}
   </g>`;
}

// Mock-up of the wrapped mini roll, and the flat wrapper next to it.
export function wrapperArt() {
  return `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" role="img" aria-label="Pepermuntrolletje met een wikkel in de stijl van Wisse Onions" class="paper-art" viewBox="0 0 640 350" width="640" height="350">
    <g filter="url(#shadow-paper)" transform="rotate(-7 320 175)">
      <path d="M84 121 L62 112 Q50 175 62 238 L84 229Z M556 121 L578 112 Q590 175 578 238 L556 229Z" fill="url(#roll-end)"/>
      <rect x="80" y="112" width="480" height="126" rx="9" fill="url(#roll-body)"/>
      <rect x="80" y="112" width="58" height="126" rx="9" fill="url(#roll-band)"/>
      <rect x="502" y="112" width="58" height="126" rx="9" fill="url(#roll-band)"/>
      ${use('light-mark',93,155,32,39)}
      ${use('light-mark',515,155,32,39)}
      ${logo(205,127,196)}
      ${label('SORTED & PACKED IN ZEELAND',320,225,11,'#7b4b22','middle',2)}
    </g>
  </svg>`;
}

const arts={rolletje:scroll,golden};
export function paperArt(paper, quote) {
  return `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" role="img" aria-label="${xml(paper.alt+' '+quote)}" class="paper-art" viewBox="0 0 640 350" width="640" height="350">${arts[paper.id](quote)}</svg>`;
}
