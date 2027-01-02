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


## What was built (December 2026)

### Exterior models

**London - `tools/blender/london/theatres.py` + `theatres_list.py` (140 models, `lo_th_<plot>.glb`).**
One model for each distinct theatre plot that has its own building, keyed `"#<plot>"` by
`register.py` (661 `#`-keyed models now: 143 public buildings, 10 Moorgate pubs, 1 Moorgate and
140 theatres, 5 parks and 362 City main-road buildings). The 24 venues that are only a room inside a host building (theatres in hotels, pubs,
churches, stations, shops and department stores) stay with their host, and the landmark plots
(Royal Albert Hall, Royal Festival Hall, Royal Opera House, National Theatre, Globe, Theatre
Royal Drury Lane) have their own landmark models. Styles, assigned from the venue's name, area and
tile height after the latest Mapillary/Street View pictures (viewed December 2026, reference only):

- **westend** (30): Portland-stone playhouses with rusticated ground floors, giant arched
  first-floor windows and iron balconettes, pilasters, sash windows above, deep cornice,
  balustraded parapet, projecting lit marquee with bulbs and name, roof plant - Aldwych,
  Ambassadors, Apollo, Cambridge, Criterion, Duchess, Fortune, Garrick, Gielgud, Gillian Lynne,
  Harold Pinter, His Majesty's, Lyceum, Lyric, Noel Coward, Novello, Piccadilly, Playhouse,
  Prince of Wales, Shaftesbury, Sondheim, St Martin's, Trafalgar, Vaudeville, Victoria Palace,
  Wyndham's, London Palladium, London Coliseum, London Hippodrome, Theatre Royal Haymarket and
  The Other Palace.
- **deco** (7): streamlined 1920s-30s West End picture houses / theatres with cream stone or
  brick-clad blocks, horizontal speed lines, vertical fins, ribbon windows between bands, stepped
  parapets, bronze-framed glazed entrances and lit marquees - Adelphi, Apollo Victoria, Dominion,
  Eventim Apollo, Phoenix, Prince Edward and Savoy. Added in the Street View review: the first draft had
  these six in the classical Portland-stone style, which did not match their Art Deco fronts.
- **brick** (22): Victorian/Edwardian brick-and-terracotta theatres and halls: stucco ground floor
  with arched openings, terracotta bands, round-arched and sash windows, shaped gable, lit marquee,
  hipped slate roof - Palace Theatre (reclassified from westend in the review: its front is red
  brick, not Portland stone), Hackney Empire, Hoxton Hall, Wilton's Music Hall, O2 Academy Brixton,
  Roundhouse, Coronet, Bush Hall, O2 Empire, EartH, Old Vic, Royal Court, Almeida, Marylebone,
  Sam Wanamaker Playhouse and others.
- **modern** (44): post-war/contemporary producing theatres and arts centres with glazed foyers,
  concrete upper floors with ribbon windows, cantilevered canopies and lit name boards - @sohoplace,
  Young Vic, Bush, Canary Wharf Theatre, Hampstead, Kiln, Menier Chocolate Factory, Omnibus, Riverside
  Studios, Sadler's Wells, Sadler's Wells East, Bridge Theatre, Southwark Playhouse, Unicorn, The
  Place, Barbican Hall and Theatre, Kings Place, Queen Elizabeth Hall, Bloomsbury Theatre, etc.
- **hall** (12): concert halls and converted churches/town halls with stone pilasters, tall arched
  windows, classical portico with pediment and oculus, hipped slate roof and copper fleche - Cadogan
  Hall, Wigmore Hall, LSO St Luke's, Amaryllis Fleming Concert Hall, Duke's Hall, Sainsbury Theatre,
  Battersea Arts Centre and others.
- **small** (22): studio/fringe/community theatres with rendered or brick fronts, glazed entrance,
  lit marquee, upper windows and a small fly tower.
- **openair** (3): open-air stages with timber stage, canopy on posts, name board and stepped seating
  - Regent's Park Open Air Theatre, Victoria Embankment Open Air Theatre, the Amphitheatre.

**Bratislava - `tools/blender/bratislava/theatres.py` (12 models, `ba_<plot>.glb`, keyed `"#<plot>"`).**
Styles from the street-level pictures: **historic** (Divadlo Arena - cream classical block with
arched windows, pilasters, hipped tile roof and lit name board), **culture** (Dom kultury Ruzinov -
socialist-era culture house with tall glazed foyer, columns, flat roof, fly tower and big lettering),
**modern** (Nova scena, Bratislavske babkove divadlo, Janart), **small** (Gasparko, Funnylicious,
Studio 12, Meteorit, Ticho), **barn** (Divadlo v stodole - whitewashed timber-framed barn with red
tile roof and bell turret) and **openair** (Amfiterater Zelezna studnicka). The historic Slovak
National Theatre (1010887) and Reduta (1010794) keep their existing models; the new SND is below.

**Brentwood.** Brentwood Theatre (`theatre.glb`) and Queen's Theatre (`hc_207895261.glb`) already
had models; **Brookside Theatre**, Romford (plot 67764) is added as `public/models/brookside_theatre.glb`
(`tools/blender/brentwood/brookside.py`), keyed `"#67764"` in `src/game/glbModels.ts`: red-brick hall
with stucco arched ground floor, sash windows, shaped gable, hipped slate roof, chimney and lit
"BROOKSIDE THEATRE" marquee.

### Top five interiors

All five are GLBs with the exterior and a `*Interior` cutaway node, `*_EnterGlass`/`*_EnterGlow`
entrance materials and `*_ExitGlass`/`*_ExitGlow` exit doors, compressed with **`gltf-transform
meshopt` only** (never `optimize`), with camera entries in `INTERIOR_VIEWS` in
`src/components/game/glbLayer.ts`:

1. **Royal Opera House** (`lo_royaloperahouse.glb`, plot 2126346, `RoyalOperaHouseInterior`,
   `INTERIOR_VIEWS[2126346]`): the horseshoe auditorium with stalls, orchestra pit, gilded
   proscenium with red velvet curtain, stage, four crimson-and-gold tiers with seats and mirrors, a
   painted sky ceiling and a four-tier crystal chandelier, foyer strip with Exit at lower left.
   Exterior (from the Covent Garden street views): the long Portland-stone terrace with its arcaded
   ground floor, carved friezes, balustraded parapet, the tall glass-and-iron Paul Hamlyn Hall
   (Floral Hall) rising behind the roof, brick chimney stacks, banners and a bronze-and-glass
   glowing entrance.
2. **National Theatre** (`lo_nationaltheatre.glb`, plot 2134123, `OlivierInterior`,
   `INTERIOR_VIEWS[2134123]`): the Olivier auditorium cutaway - timber thrust stage with drum
   revolve, banks of blue seats on stepped concrete terraces wrapping round it, the rear bank with
   central stair, concrete fly-tower walls with steel lighting bars and lamps, a coloured onstage
   set and the Exit on a concrete landing. Exterior (from the South Bank street views): stepped
   board-marked concrete terraces with solid parapets and steel rails, glazed foyer bands, two fly
   towers with vertical fins, the round glass drum with red banners, dark "NATIONAL THEATRE"
   lettering, exhibition banners, flagpoles and roof plant.
3. **Shakespeare's Globe** (`lo_globe.glb`, plot 2151768, `GlobeInterior`,
   `INTERIOR_VIEWS[2151768]`): the open yard with three timbered galleries (white plaster, red
   painted panels, oak posts, rails and braces), the stage with two great pillars and the painted
   blue-and-gold heavens, the tiring-house wall with doors and balcony, groundlings and players, and
   the Exit gate. Exterior: brick plinth, three jettied plaster-and-oak storeys, the ring of thatch
   open over the yard, the little lantern with its flag, the gabled timber entrance porch with
   glowing doors and "SHAKESPEARE'S GLOBE" lettering, red banners and notice boards.
4. **Theatre Royal Drury Lane** (`lo_theatreroyaldrurylane.glb`, plot 2126479, `DruryLaneInterior`,
   `INTERIOR_VIEWS[2126479]`): the Victorian/Georgian auditorium with four crimson-and-gold tiers,
   the gilded royal box with its occupants, stalls, orchestra pit, arched proscenium and red curtain,
   painted sky ceiling with a large crystal chandelier, and the marble foyer with columns and Exit.
   Exterior (from the Catherine Street street views and 2007 photo): cream Portland-stone block,
   giant hexastyle portico, pale-blue frieze with gold "THEATRE ROYAL DRURY LANE" lettering, black
   balustraded parapet with a marble Shakespeare on the corner pier, arched ground-floor openings,
   the giant arched window over the glowing entrance, poster boards, lit "DRURY LANE" marquee,
   slate roof with lantern and chimneys. **New landmark** (`theatreroyaldrurylane`, plot 2126479):
   card photo `src/assets/places/london/theatreroyaldrurylane.jpg` by Andy Roberts, CC BY 2.0
   (Wikimedia Commons, 2007), checked story (opened 10 October 1812, Benjamin Dean Wyatt; theatre
   site since 1663; ?60m Haworth Tompkins restoration reopened 2021). London now has **100 landmarks**.
5. **Slovak National Theatre - new building** (`ba_newtheatre.glb`, plot 1014374, keyed
   `"newtheatre"`, `NewTheatreInterior`, `INTERIOR_VIEWS[1014374]`): the modern opera auditorium with
   light oak walls and stage frame, dark red seats on stalls and two white balconies with oak panel
   insets and gold trim, orchestra pit, red drapes, pale sheet curtain and red-and-gold proscenium,
   timber ceiling with glowing modern light rings, and the red-carpeted marble foyer with white
   columns, steps and the Exit doorway. Exterior: light stone and glass block, tall glazed foyer
   under a deep overhanging canopy with warm red-brown soffit and "SLOVENSKE NARODNE DIVADLO"
   lettering, two stone pylons, stone auditorium cube with slit windows, glazed barrel roof light,
   glass stair tower, rooftop plant, Slovak flags and pavement trees.

### Data, tests, docs

- London `index.ts` (580 tiles, 233,034 plots, 100 landmarks), `search.ts`, `lamps.ts`, `hidden.ts`,
  `forecourts.ts` and `carparks.ts` rerun; Bratislava `register.py` run (2,012 models after merging main's PR #115).
- `london.test.ts` (100 landmarks, 661 `#` models, 140 theatre models, four great playhouse
  interiors, URL pattern); `bratislava.test.ts` (12 theatre models, new SND inside and door
  materials, camera view).
- Street View note: designs follow the latest Mapillary street-level pictures (viewed December
  2026, reference only) and open photographs (Wikimedia Commons/Geograph, used with credit for cards
  and reference); no Street View imagery is saved or shipped.

## Street View review (December 2026)

Rechecking the theatre batch against the latest Street View / reference pictures found one big
exterior mismatch:

- **New Slovak National Theatre** (`ba_newtheatre.glb`): the first exterior wrapped the whole
  138-vertex plot outline in three rows of classical windows, which read as an old apartment
  block and buried the entrance. The exterior is now the modern stone-and-glass opera house seen
  in the reference photo and Street View: mostly blank light-stone wings with a few square
  windows, the set-back curved glass curtain-wall foyer on the south front toward Pribinova, a
  deep pale cantilevered canopy with its warm red-brown soffit and the `SLOVENSKE NARODNE
  DIVADLO` name, the stone fly tower and glazed barrel roof light above, flags and pavement
  trees. The interior (`NewTheatreInterior`), the enter/exit materials and the meshopt-only
  compression are unchanged.
- **London theatre shells**: the Art Deco venues (Adelphi, Apollo Victoria, Dominion, Eventim Apollo,
  Phoenix, Prince Edward, Savoy) moved from the Portland-stone `westend` style to a new `deco`
  style, and the red-brick Palace Theatre moved to `brick`; their seven GLBs were rebuilt.
- The London great playhouses, the 140 London theatre shells, the 12 Bratislava theatre models
  and Brookside Theatre were checked against their card photos and street-level references; their
  placement follows the real plot outlines (no placement changes were needed).
- The 21 London Thames bridges were corrected separately (centres, lengths and the arch ribs
  above the parapets); see `docs/build/london.md`.
