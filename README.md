# Wisse Onions · Puzzelui

[Keuzepagina](https://markwisse25-beep.github.io/wisse-gimmick/) · [Direct naar de vijf kaartjes](https://markwisse25-beep.github.io/wisse-gimmick/#kaartjes)

De productweergave en de vijf kaartjes staan al in de eerste HTML. De 3D-weergave laadt pas na interactie en gebruikt een 2D-canvas met een dieptebuffer. De knop **Uienschil** toont een kleurstudie. **3D-print** toont een benadering met één kleur kunststof. De STL-bestanden bevatten de vorm en geen kleurinformatie.

## Proefprint

Elk formaat bestaat uit een onderkant en een bovenkap met dezelfde naam in `stl/`. De maten zijn in mm. Beide delen liggen met de vlakke kant op het printbed. Gebruik voor de proef twee onderdelen van dezelfde maat op 100% schaal.

| Uitvoering | Breedte × diepte × hoogte | Kamer Ø × diepte | Bochten | Doodlopende gangen |
|---|---|---|---:|---:|
| Compact | 58 × 55,3 × 57,8 | 21,4 × 35,65 | 8 | 2 |
| Standaard | 68 × 64,8 × 67,8 | 25,4 × 43,7 | 16 | 4 |
| Deluxe | 78 × 74,4 × 77,8 | 29,6 × 51,65 | 16 | 7 |

De pin zit in de bovenkap. Zet hem bij de opening in de bovenrand van de doolhofcilinder en volg het spoor tot de kap aansluit. De geteste oplossing staat in `models_summary.json` als een reeks van draaihoeken in graden en hoogtes in mm vanaf de gesloten stand. De nominale radiale speling is 0,40 mm. Bij de simulatie raken de vlakke draagvlakken elkaar in gesloten stand.

De controle betreft digitale modellen. Test het schuiven, draaien, de afwerking van de bovenkant, de uitsteeksels, de leesbaarheid van het papier en de beschikbare ruimte met de werkelijke wikkel voordat je een serie bestelt. De prijs en de oplostijd zijn ramingen. De vijf illustraties zijn ontwerpvoorbeelden. De QR-code verwijst naar [Wiscomex](https://www.wiscomex.com/contact).

## Onderhoud

| Taak | Werkwijze |
|---|---|
| Keuzepagina aanpassen | Bewerk `src/`. De kaartjes staan in `src/paper.js`, de teksten en bedragen in `src/choices.js`. |
| HTML en viewer bouwen | Voer `npm ci`, `npm run build` en `npm test` uit met Node 22 of 24. Publiceer de gegenereerde `index.html`, `assets/` en `stl/` samen. |
| Geometrie maken | Installeer `requirements.txt` in een aparte Python-omgeving. Voer `python generate_onions.py` en `python tools/verify.py` uit. De tweede opdracht controleert onder meer de route en vergelijkt alle driehoeken van de viewer met de STL. |
| Snijpunten en renders | Gebruik een aparte Python 3.11-omgeving met `bpy==4.3.0` en `numpy<2`. Voer `python tools/verify.py` uit voor een tweede controle op snijpunten. Daarna maakt `MODEL=optie2_standaard SIZE=880 SAMPLES=22 python tools/render.py` de productbeelden. Herhaal voor `optie1_compact` en `optie3_deluxe`. |
| Nieuwe modellen publiceren | Bouw na wijzigingen in de geometrie ook de productbeelden en de keuzepagina opnieuw. |

De buitenkant en de schil zijn bewerkingen van [Yellow Onion van Kuutti Siitonen, Poly Haven](https://polyhaven.com/a/yellow_onion) onder [CC0](https://polyhaven.com/license). De gebruikte scan zit in `design/scan/`. De tekst die op de kaartjes staat en het logo van Wisse Onions vallen buiten die bronvermelding.
