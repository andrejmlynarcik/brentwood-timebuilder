# Theatres in every city (started December 2026)

Andrej asked for **every theatre in every city to have its own model**, with the **top five**
given enterable interiors (a `*Interior` cutaway like the Sky Garden and Reduta, listed in
`INTERIOR_VIEWS` in `src/components/game/glbLayer.ts`, compressed with `gltf-transform meshopt`
only). This file is the inventory and the plan; the models themselves follow on this branch.

## Inventory

Sources: OpenStreetMap Overpass (`amenity=theatre`, `amenity=concert_hall`, `theatre:genre`,
`railway`/`amenity` on nodes, ways and relations) over each city's box, read on 31 December
2026, matched to the game's tile plots by nearest plot centre (cKDTree) and a point-in-polygon
test (a venue is on a plot when its point is inside the outline, or within about 30-45 m of the
plot centre). Raw extracts: `theatres_osm.json` and `theatres_matched.json` in the working notes.

| City | OSM theatre features (named) | With a plot | Distinct plots | Venues without a plot |
| --- | --- | --- | --- | --- |
| Brentwood (incl. Romford, Hornchurch, Chelmsford, Basildon) | 13 | 3 | 3 | 10 (mostly outside the grid box: Kenneth More Ilford, Broadway Barking, Punchdrunk; inside: Civic Theatre, Cramphorn Studio, Old Court Theatre, Towngate, Corbett Theatre, Raphael Park open-air) |
| Bratislava | 42 | 38 | 37 | 4 (Amfiteáter v Knižkovej doline, CirKusKus, LOĎ, veľké javisko) |
| London | 188 | 177 | 170 | 11 (Opera Holland Park, The Scoop, Lyric Hammersmith Theatre, Brixton House, Dorfman Theatre, British Airways Theatre, Apple Music Hall, etc.) |

Many OSM entries are companies or rooms inside a larger building (e.g. the National Theatre's
Olivier, Lyttelton and Dorfman are one building; Bratislava's Štúdio L+S lives in Hotel Tatra;
several West End venues share a plot with a shop or hotel name). So the models are **one per
theatre building** (distinct plot), not one per company.

### Brentwood
- Named theatre plots: **Brentwood Theatre** (landmark, plot 30425), **Brookside Theatre**
  (67764, Romford), **Queen's Theatre** (91477, Hornchurch, landmark with a GLB already).
- To add/confirm in the tiles or as extra plots: Civic Theatre & Cramphorn Studio (Chelmsford),
  Old Court Theatre, Towngate Theatre (Basildon), Corbett Theatre (Loughton), Raphael Park Open
  Air Theatre (Romford).

### Bratislava
- Landmarks with theatres: Historical National Theatre (1010887), New National Theatre
  (1014374), Reduta (1010794, Slovak Philharmonic, already has an interior).
- Own plots: Nová scéna (1011165), Divadlo Aréna (1010770), Bratislavské bábkové divadlo
  (1012766), Divadlo K (1010943), Divadlo v stodole (1065123), Dom kultúry Ružinov (1033912,
  Ívery), Dom kultúry Ovsište (1015272, Slovenský umelecký dvor), Ateliér Babylon, BlackBox,
  Castle Art House, Javisko, Malá scéna STU, Meteorit, Štúdio 12, Ticho, Ifjú Szivek, Janart,
  Funnylicious, Gašparko (two puppet stages), Apollo Klub (Bralen), etc.
- Shared buildings (theatre rooms inside hotels, ministries, clubs): Astorka (Ministerstvo
  kultúry), GUnaGU (Múzeum A. Fleischmanna), Štúdio L+S (Hotel Tatra), LUDUS (Tower 115),
  RND (Záhradnícka), P. O. Hviezdoslava (City Gate), LAB (VŠMU), Arteatro (Dom u čierneho
  havrana), LA KOMIKA (Enigma klub), Teatro Colorato (Františkánsky kláštor), Štúdio A2,
  Bralen — these stay with their host building unless they get an entrance of their own.

### London
- Landmark theatres: Royal Opera House (2126346), National Theatre (2134123), Shakespeare's
  Globe (2151768), Royal Albert Hall (variety, 2069903), Royal Festival Hall (2125996), Barbican
  (2128236 with Barbican Theatre / Hall / Cinema).
- West End houses on their own plots: Adelphi, Aldwych, Ambassadors, Apollo, Apollo Victoria,
  Arts Theatre, Cambridge, Criterion, Dominion, Duchess, Fortune, Garrick, Gielgud, Gillian Lynne,
  Harold Pinter, His Majesty's, Jermyn Street, Leicester Square Theatre (on the Notre-Dame de
  France plot), London Coliseum, London Hippodrome, London Palladium, Lyceum, Lyric, Noël Coward,
  Novello, Palace, Peacock (on the Sadler's Wells plot?), Phoenix, Piccadilly, Playhouse, Prince
  Edward, Prince of Wales, Royal Court, Sadler's Wells (2143968), Savoy, Shaftesbury, Sondheim,
  St Martin's, Trafalgar Theatre (formerly Whitehall), Theatre Royal Drury Lane (2126479),
  Vaudeville, Victoria Palace, Wyndham's, Harold Pinter, Bridge Theatre, Almeida, Hampstead,
  Kiln, Bush, Arcola, Hackney Empire, Hoxton Hall, Ovalhouse, Omnibus Clapham, Menier Chocolate
  Factory, Southwark Playhouse, Battersea Arts Centre, Half Moon, Greenwich, Hackney showroom,
  Pleasance, Roundhouse, O2 Academy Brixton, O2 Empire, Eventim Apollo, EartH, Bush Hall, LSO
  St Luke's, Cadogan Hall, Kings Place, Canary Wharf Theatre, Sadler's Wells East, etc.
- No plot (open-air or outside the built tiles): Opera Holland Park, The Scoop, Regent's Park
  Open Air Theatre (matched to a nearby plot), Victoria Embankment open-air theatre, Puppet
  Theatre Barge, Brixton House, Lyric Hammersmith Theatre (to re-match).

## Plan

1. **Exterior models for every theatre building**, batch-drawn on the real tile plots:
   - London: `tools/blender/london/theatres.py` (styles: West End playhouse with stone
     portico, arched grand windows, marquee and glowing sign; brick/terracotta Victorian
     theatre; modern glass-and-concrete producing theatre; converted hall/church/warehouse;
     concert hall; open-air stage), registered as `lo_th_<plot>.glb` for plots that are not
     landmarks and `"#<plot>"` in `models.ts`; the handful without plots get
     `tools/osm/london/extra_plots.json` entries first (re-running the London pipeline).
   - Bratislava: `tools/blender/bratislava/theatres.py` (`ba_<plot>.glb`), styles: historic
     theatre (Fellner & Helmer look), socialist-era culture house (Dom kultúry), modern glass
     black box, converted building entrance with marquee.
   - Brentwood: `tools/blender/bratislava`-independent batch (Brentwood lives in `public/models`
     as `glbModels.ts` entries, see how Brentwood landmarks are keyed), styles: 1970s civic
     theatre, brick community theatre, Victorian town hall theatre, open-air stage.
2. **Top five interiors** (chosen for fame and architectural interest):
   1. **Royal Opera House, London** (2126346) — horseshoe auditorium with red-and-gold tiers,
      stage with proscenium arch, orchestra pit, chandelier, foyer.
   2. **National Theatre, London** (2134123) — Olivier auditorium (amphitheatre seating round
      a thrust stage), fly tower, foyers.
   3. **Shakespeare's Globe, London** (2151768) — open-air yard with the three-level timber
      galleries, stage with painted heavens and pillars, groundlings.
   4. **Theatre Royal Drury Lane, London** (2126479, new landmark with card and photo) — grand
      Georgian/Victorian auditorium, tiers, chandelier, foyer.
   5. **Slovak National Theatre — New Building, Bratislava** (1014374) — opera auditorium,
      stage and foyer (the historic SND and Reduta keep their existing models; Reduta's
      interior is already enterable).
   Each gets `*Interior` geometry, `*_EnterGlass`/`*_EnterGlow` entrance materials and an
   `*_ExitGlass`/`*_ExitGlow` exit door, `gltf-transform meshopt`-only compression, an
   `INTERIOR_VIEWS[plot]` camera entry and a test like Sky Garden's.
3. Tests, photos for the new landmarks (Theatre Royal Drury Lane), docs and a PR from
   `feat/theatres`.
