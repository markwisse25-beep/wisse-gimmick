export const QUOTES = [
  { en: "You solved the puzzle. With us, you never have to.", nl: "Jij loste de puzzel op. Bij ons hoeft dat nooit." },
  { en: "The hardest part of buying onions should be opening this one.", nl: "Het moeilijkste aan uien kopen zou deze openmaken moeten zijn." },
  { en: "Sorting onions shouldn’t be a maze — we now do it in-house.", nl: "Uien sorteren hoort geen doolhof te zijn — wij doen het nu zelf." },
  { en: "We love a good puzzle. Just not in your supply chain.", nl: "We houden van een goede puzzel. Alleen niet in jouw keten." },
  { en: "Layers of quality. Zero layers of hassle.", nl: "Lagen van kwaliteit. Nul lagen gedoe." },
  { en: "No more puzzling over supply. Sorted, packed & exported by Wisse Onions.", nl: "Geen gepuzzel meer over levering. Gesorteerd, verpakt & geëxporteerd." },
  { en: "Took you 30 seconds to crack. Our sorting & packing takes zero guesswork.", nl: "Kostte je 30 sec. Ons sorteren & verpakken kent nul giswerk." },
  { en: "You found the core. Meet ours: in-house sorting & packing in the Netherlands.", nl: "Je vond de kern. Maak kennis met de onze: zelf sorteren & verpakken." },
  { en: "Twist, slide, done. That’s how easy ordering Dutch onions should be.", nl: "Draaien, schuiven, klaar. Zo makkelijk hoort uien bestellen te zijn." },
  { en: "Every layer counts. Now sorted and packed under our own roof.", nl: "Elke laag telt. Nu gesorteerd en verpakt onder ons eigen dak." }
];

export const MODELS = [
  {id:'optie1_compact', name:'Compact', low:2.10, high:2.90, seconds:'30–45 sec', height:27, panel:19, disk:19},
  {id:'optie2_standaard', name:'Standaard', low:2.60, high:3.50, seconds:'45–75 sec', height:34, panel:22, disk:23},
  {id:'optie3_deluxe', name:'Deluxe', low:3.40, high:4.60, seconds:'1½–2½ min', height:40, panel:26, disk:27}
];
export const PAPERS = [
  {id:'rolletje', name:'Rolletje', cost:.14, desc:'Dun papier met een oranje bandje. Rol het open om de tekst te lezen.', alt:'Een rol met oranje wikkel naast het uitgerolde kaartje.'},
  {id:'harmonica', name:'Harmonica', cost:.24, desc:'Drie luikjes met de uitspraak, de paklijn in Kapelle en de QR-code.', alt:'Drie panelen in een Z-vouw met oranje middenvlak.'},
  {id:'golden', name:'Golden Onion', cost:.19, desc:'Tien gouden winkaartjes tussen de gewone rolletjes. De prijs bepaal je zelf.', alt:'Een goudkleurig winkaartje boven op gewone kaartjes.'},
  {id:'gevouwen', name:'Vouwkaartje', cost:.16, desc:'Steviger papier met één vouw. Links de tekst, rechts de contactgegevens.', alt:'Een opengevouwen kaart met een donkere linkerhelft en een witte rechterhelft.'},
  {id:'medaillon', name:'Rond kaartje', cost:.20, desc:'Ligt plat op de bodem. De tekst staat voorop, de QR-code achterop.', alt:'Voor- en achterkant van één rond kaartje.'}
];
export const MINTS = [
  {id:'geen', name:'Geen pepermunt', cost:0, label:'Alleen het kaartje'},
  {id:'king', name:'King', cost:27, label:'Los verpakt · ca. € 27 per doos van 500'},
  {id:'bedrukt', name:'Eigen wikkel', cost:.22, label:'Wisse Onions · ca. € 0,22 per stuk'}
];
export const COLORS = {geel:'Geel',rood:'Rood',wit:'Wit'};
export const QTY = [200,300,400,500];
export const CONTACT = 'https://www.wiscomex.com/contact';
export const START = {model:1,paper:0,quote:0,color:'geel',mint:1,qty:300};

export function paperSize(paper, model) {
  const {panel, height, disk} = model;
  if (paper.id === 'medaillon') return 'Ø ' + disk + ' mm';
  if (paper.id === 'harmonica' || paper.id === 'gevouwen') return panel+' × '+height+' mm gevouwen';
  return '85 × '+height+' mm';
}
export const money = n => '€ '+n.toFixed(2).replace('.',',');
export const whole = n => '€ '+Math.round(n).toLocaleString('nl-NL');
export function cost(s) {
  const m=MODELS[s.model], p=PAPERS[s.paper], mt=MINTS[s.mint];
  const factor=s.qty>=500 ? .9 : s.qty>=400 ? .95 : 1;
  const paper=Math.max(35, p.cost*s.qty);
  const mint=mt.id==='king' ? mt.cost : mt.cost*s.qty;
  const printMin=s.qty*factor*m.low, printMax=s.qty*factor*m.high;
  return {printMin, printMax, paper, mint, min:printMin+paper+mint, max:printMax+paper+mint};
}
