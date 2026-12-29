export const QUOTES = [
  { en: "You solved the puzzle. With us, you never have to.", nl: "Jij loste de puzzel op. Bij ons hoeft dat nooit." },
  { en: "The hardest part of buying onions should be opening this one.", nl: "Het moeilijkste aan uien kopen zou deze openmaken moeten zijn." },
  { en: "Sorting onions shouldn’t be a maze. We now do it in-house.", nl: "Uien sorteren hoort geen doolhof te zijn. Wij doen het nu zelf." },
  { en: "We love a good puzzle. Just not in your supply chain.", nl: "We houden van een goede puzzel. Alleen niet in jouw keten." },
  { en: "Layers of quality. Zero layers of hassle.", nl: "Lagen van kwaliteit. Nul lagen gedoe." },
  { en: "No more puzzling over supply. Sorted, packed & exported by Wisse Onions.", nl: "Geen gepuzzel meer over levering. Gesorteerd, verpakt en geëxporteerd door Wisse Onions." },
  { en: "Tough to crack. Our sorting & packing takes zero guesswork.", nl: "Lastig te kraken. Ons sorteren en verpakken kent nul giswerk." },
  { en: "You found the core. Meet ours: in-house sorting & packing in the Netherlands.", nl: "Je vond de kern. Dit is de onze: zelf sorteren en verpakken in Nederland." },
  { en: "Twist, slide, done. That’s how easy ordering Dutch onions should be.", nl: "Draaien, schuiven, klaar. Zo makkelijk hoort uien bestellen te zijn." },
  { en: "Every layer counts. Now sorted and packed under our own roof.", nl: "Elke laag telt. Nu gesorteerd en verpakt onder ons eigen dak." }
];

export const MODEL = 'golden_onion';
export const COLORS = {geel:'Geel',rood:'Rood'};
export const MIX = {geel:60,rood:40};
export const TOTAL = MIX.geel+MIX.rood;
export const WINNERS = 5;
export const PAPERS = [
  {id:'rolletje', name:'Gewoon kaartje', count:TOTAL-WINNERS, desc:'Zit om het pepermuntrolletje. Met de uitspraak en de QR-code.', alt:'Een rol met oranje bandje naast het uitgerolde kaartje.'},
  {id:'golden', name:'Gouden kaartje', count:WINNERS, desc:'Zit in 5 van de 100 uien. Inleveren op de stand is prijs.', alt:'Een goudkleurig winkaartje boven op een gewoon kaartje.'}
];
export const PAPER_SIZE = '85 × 34 mm';

// Prize sets for five winners. All amounts are estimates incl. VAT, shipping included.
export const SETS = [
  {id:'mix', name:'Gemengd', tag:'Ons voorstel', why:'De hoofdprijs haalt een prospect naar Kapelle.', items:[
    ['1×','Weekend Zeeland voor twee, met bezoek aan de paklijn in Kapelle',500],
    ['1×','Gietijzeren pan met recept voor uiensoep',250],
    ['1×','Koksmes met naam gegraveerd',200],
    ['2×','Diner voor twee in eigen stad, € 150 per stuk',300],
    ['','Verzenden en inpakken',250]]},
  {id:'gelijk', name:'Vijf gelijke prijzen', tag:'Simpelst', why:'Iedere winnaar krijgt hetzelfde. Eén bestelling, geen discussie.', items:[
    ['5×','Koksmes met naam gegraveerd en snijplank, € 250 per set',1250],
    ['','Verzenden en inpakken',250]]},
  {id:'hoofd', name:'Eén grote prijs', tag:'Meeste aandacht', why:'Een hoofdprijs die je groot op de stand kunt zetten.', items:[
    ['1×','Pizzaoven voor buiten',600],
    ['2×','Koptelefoon met ruisonderdrukking, € 225 per stuk',450],
    ['2×','Diner voor twee in eigen stad, € 100 per stuk',200],
    ['','Verzenden en inpakken',250]]}
];
export const COSTS = [
  {name:'100 uien printen', low:600, high:1200, note:'Eigen raming: € 6 tot € 12 per stuk'},
  {name:'Kaartjes', low:50, high:80, note:'95 gewone en 5 gouden'},
  {name:'Pepermunt met eigen wikkel', low:150, high:250, note:'Meestal vanaf 250 rolletjes'},
  {name:'Vijf prijzen', low:1500, high:1500, note:'Budget inclusief verzenden'}
];
export const CONTACT = 'https://www.wiscomex.com/contact';
export const START = {quote:0,color:'geel',mode:'skin',set:0};

export const whole = n => '€\u00a0'+Math.round(n).toLocaleString('nl-NL');
export const range = (a,b) => a===b ? whole(a) : whole(a)+' – '+whole(b);
export const setTotal = s => s.items.reduce((sum,x)=>sum+x[2],0);
export const total = () => COSTS.reduce(([a,b],c)=>[a+c.low,b+c.high],[0,0]);
