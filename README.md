# Wisse Onions · Golden Onion

[Keuzepagina](https://markwisse25-beep.github.io/wisse-gimmick/) · Fruit Logistica, 3–5 februari 2027, hal 3.2

100 puzzeluien (60 geel, 40 rood) voor prospects. In 5 uien zit een gouden kaartje. Eén ontwerp van maximaal 60 mm.

## Printbestanden

| Deel | Bestand |
|---|---|
| Onderkant met doolhof | `stl/golden_onion_onderkant.stl` |
| Bovenkap met pin | `stl/golden_onion_bovenkap.stl` |

- Buitenmaat 59,3 × 56,5 × 59,5 mm. Volume van het materiaal 73,5 cm³ bij 100% vulling.
- Doolhof: 84 stappen, 30 bochten, 7 doodlopende gangen. Speling 0,40 mm.
- Binnenruimte: cilinder Ø 26 × 37,2 mm. In het midden past een rolletje van maximaal Ø 15 × 50 mm.
- Dunste wand bovenin circa 1,4 mm.
- Print op 100%, elk deel in één kleur, met de vlakke kant op het printbed. De printer moet de noodzaak van support in de kap beoordelen.
- De oplossing staat in `models_summary.json` als draaihoek (graden) en hoogte (mm) vanaf de gesloten stand.

De controles zijn digitaal. Een proefprint moet pasvorm, soepel draaien en oplostijd bevestigen.

## Onderhoud

| Taak | Werkwijze |
|---|---|
| Teksten, prijzen en bedragen | `src/choices.js` |
| Kaartjes en wikkel | `src/paper.js` |
| Bouwen en testen | `npm ci`, `npm run build`, `npm test` |
| Vorm of doolhof | `python generate_onions.py` en `python tools/verify.py` (zie `requirements.txt`) |
| Productbeelden | Python 3.11 met `bpy==4.3.0` en `numpy<2`: `SIZE=880 SAMPLES=22 python tools/render.py` |

De schil is bewerkt van [Yellow Onion van Kuutti Siitonen, Poly Haven](https://polyhaven.com/a/yellow_onion) onder [CC0](https://polyhaven.com/license). Het logo in `design/` valt daarbuiten.
