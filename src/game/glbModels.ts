// Hand-made 3D models (GLB) that replace a landmark's procedural model once it is built.
// Pure data: no React, no map imports.

import { BRATISLAVA_MODELS } from "./bratislava/models";
import { LONDON_MODELS } from "./london/models";
import { ofCity } from "./city";
export interface GlbModel {
  url: string; // served from public/
  at: [number, number]; // lng, lat of the model origin (footprint centre, ground level)
  rotation: number; // degrees clockwise from north; 0 when the file already faces north
  credit?: string; // reference photos the model was made from, listed on the Credits screen
}

const ONGAR_ROAD_CREDIT = `Ongar Road models based on Mapillary photos by essexboy (${[
  "204195448199516",
  "181413027070385",
  "3490734144484990",
  "748367015850921",
  "1138292186682229",
  "1099957537161270",
  "3871078299677021",
  "204067541331670",
  "768857153793860",
  "197373218745671",
  "508966687146824",
  "1212552745929772",
  "159106709548390",
  "948096352626681",
  "1021772518359216",
  "968853600577169",
]
  .map(
    (k, i) =>
      `<a href="https://www.mapillary.com/app/?pKey=${k}" target="_blank" rel="noreferrer">${i + 1}</a>`,
  )
  .join(", ")}), CC BY-SA 4.0`;
const ST_GEORGES_CREDIT =
  'St George\'s Church model based on <a href="https://www.geograph.org.uk/photo/6162843" target="_blank" rel="noreferrer">a photo by David Howard</a>, CC BY-SA 2.0';

// Keyed by landmark id, by plot name for other named buildings, or by "#<plot id>" for
// unnamed plots in brentwood.json.
const BRENTWOOD: Record<string, GlbModel> = {
  cathedral: {
    url: "/models/cathedral_int.glb",
    at: [0.3065106, 51.6196805],
    rotation: 0,
    // Mapillary images 767575897234820, 162019075757807, 169483515084606, 1900522843429216,
    // 1942241759267610, 958443694907223 (captured 2016-05-03). South and west sides,
    // including the Gothic tower, are estimated from Historic England's listing text.
    credit:
      'Cathedral model based on <a href="https://www.mapillary.com/app/?pKey=767575897234820" target="_blank" rel="noreferrer">Mapillary photos by essexboy</a>, CC BY-SA 4.0',
  },
  // The White Hart (now the Sugar Hut), High Street. OSM way 1396481727 outline; the
  // 2005 Geograph photo gives the High Street front, the rear wing is estimated
  // (see tools/blender/).
  whitehart: {
    url: "/models/whitehart.glb",
    at: [0.30031135, 51.62013735],
    rotation: 0,
    credit:
      'White Hart model based on <a href="https://commons.wikimedia.org/wiki/File:The_White_Hart,_Brentwood_High_Street_-_geograph.org.uk_-_54568.jpg" target="_blank" rel="noreferrer">a 2005 photo by John Winfield</a>, CC BY-SA 2.0',
  },
  // Ruins of the Chapel of St Thomas a Becket, High Street: tower stub, arches, broken walls,
  // lawn and altar, on its true outline (LIDAR and aerial view). See tools/blender/brentwood-priority/.
  chapel: {
    url: "/models/bp_chapel.glb",
    at: [0.302177, 51.62009],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Chapel_of_St_Thomas_a_Becket,_Brentwood_-_geograph.org.uk_-_4730062.jpg">Photo</a> by PAUL FARMER, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St_Thomas_%C3%A0_Becket_Chapel,_Brentwood_-_geograph.org.uk_-_7382447.jpg">Photo</a> by Stephen McKay, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // William Hunter Memorial, Shenfield Road. OSM plot outline; proportions and the
  // pink granite obelisk follow John Winfield's 2005 Geograph photo (see tools/blender/).
  hunter: {
    url: "/models/hunter.glb",
    at: [0.30611, 51.62138],
    rotation: 0,
    credit:
      'William Hunter Memorial model based on <a href="https://commons.wikimedia.org/wiki/File:The_William_Hunter_Memorial,_Brentwood,_Essex_-_geograph.org.uk_-_34065.jpg" target="_blank" rel="noreferrer">a 2005 photo by John Winfield</a>, CC BY-SA 2.0',
  },
  // The Swan, 123 High Street. OSM plot outline; the red brick pub, maroon fascia,
  // arched windows, hanging baskets and swan sign follow Martin Addison's Geograph
  // photo (see tools/blender/).
  swan: {
    url: "/models/swan.glb",
    at: [0.2987865, 51.6196815],
    rotation: 0,
    credit:
      'The Swan model based on <a href="https://commons.wikimedia.org/wiki/File:High_Street,_Brentwood_-_geograph.org.uk_-_957099.jpg" target="_blank" rel="noreferrer">a photo by Martin Addison</a>, CC BY-SA 2.0',
  },
  // Brentwood School. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  school: {
    url: "/models/br_school.glb",
    at: [0.3075035, 51.619966],
    rotation: 0,
  },
  // Brentwood Theatre, 15 Shenfield Road, set behind the Hermitage. OSM way 551333853
  // outline; the yellow walls, curved grey canopy roof, blue column, upper windows,
  // blue "BRENTWOOD THEATRE" lettering, doors and starry hatch follow John Winfield's
  // 2005 Geograph photo (see tools/blender/).
  theatre: {
    url: "/models/theatre.glb",
    at: [0.3064755, 51.6222195],
    rotation: 0,
    credit:
      'Brentwood Theatre model based on <a href="https://commons.wikimedia.org/wiki/File:Brentwood_Theatre,_Shenfield_Road,_Brentwood,_Essex_-_geograph.org.uk_-_34064.jpg" target="_blank" rel="noreferrer">a 2005 photo by John Winfield</a>, CC BY-SA 2.0',
  },
  // Brentwood Town Hall, Ingrave Road. OSM way 147246389 outline; the red-brick civic
  // block, green doors with balcony and coat of arms, glazed canopy entrance, clock
  // bay and pitched-roof south-east block follow Richard Kelly's 2023 photo plus older
  // Geograph/Wikipedia views (see tools/blender/).
  townhall: {
    url: "/models/townhall.glb",
    at: [0.30786, 51.6183565],
    rotation: 0,
    credit:
      'Brentwood Town Hall model based on <a href="https://commons.wikimedia.org/wiki/File:Brentwood_Town_Hall_2023.jpg" target="_blank" rel="noreferrer">a 2023 photo by Richard Kelly</a>, CC BY-SA 4.0',
  },
  // Brentwood station. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  station: {
    url: "/models/br_station.glb",
    at: [0.299465, 51.61381],
    rotation: 0,
  },
  // St Thomas of Canterbury church, with an enterable interior (tools/blender/interiors/). Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  stthomas: {
    url: "/models/stthomas_int.glb",
    at: [0.304627, 51.61967],
    rotation: 0,
  },
  // The Baytree Centre, off the High Street by Becket's Chapel. OSM way 156883797
  // outline; the Y-shaped covered mall, brick and rendered elevations, shopfronts,
  // arm roofs and glazed entrances with green "the baytree" signs follow Glyn
  // Baker's Geograph photo of the west entrance (see tools/blender/).
  baytree: {
    url: "/models/baytree.glb",
    at: [0.3023615, 51.6195235],
    rotation: 0,
    credit:
      'Baytree Centre model based on <a href="https://commons.wikimedia.org/wiki/File:Baytree_and_Becket%27s_Chapel_-_geograph.org.uk_-_3359817.jpg" target="_blank" rel="noreferrer">a photo by Glyn Baker</a>, CC BY-SA 2.0',
  },
  // Brentwood Community Hospital. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  "Brentwood Community Hospital": {
    url: "/models/br_hospital.glb",
    at: [0.316522, 51.623308],
    rotation: 0,
  },
  // Brentwood Fire Station, North Road. OSM plot outline; the grey concrete station,
  // three red appliance doors, window-strip tower, and projecting admin block with
  // glazed entrance canopy follow John Winfield's Geograph photo (see tools/blender/).
  "Brentwood Fire Station": {
    url: "/models/firestation.glb",
    at: [0.300623, 51.622993],
    rotation: 0,
    credit:
      'Fire station model based on <a href="https://commons.wikimedia.org/wiki/File:Fire_Station,_Brentwood,_Essex_-_geograph.org.uk_-_32618.jpg" target="_blank" rel="noreferrer">a photo by John Winfield</a>, CC BY-SA 2.0',
  },
  // Brentwood United Reformed Church, Library Hill. OSM plot outline; the stock-brick
  // hall with white-barged gable, polygonal glazed lantern, and single-storey
  // entrance wing with blue doors follow Stephen McKay's Geograph photo (see tools/blender/).
  "Brentwood United Reformed Church": {
    url: "/models/urc.glb",
    at: [0.302656, 51.618585],
    rotation: -48.8, // the file's hall runs NNE; the real one runs along New Road (NNW)
    credit:
      'URC model based on <a href="https://commons.wikimedia.org/wiki/File:Brentwood_United_Reformed_Church_-_geograph.org.uk_-_7381477.jpg" target="_blank" rel="noreferrer">a photo by Stephen McKay</a>, CC BY-SA 2.0',
  },
  // Royal Mail, High Street / St Thomas Road. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  "Royal Mail Brentwood HQ": {
    url: "/models/hs2_633.glb",
    at: [0.303583, 51.6204],
    rotation: 0,
  },
  // Marks & Spencer. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  "Marks & Spencer": {
    url: "/models/hs2_624.glb",
    at: [0.30336, 51.620972],
    rotation: 0,
  },
  // Boots. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  Boots: {
    url: "/models/hs2_625.glb",
    at: [0.302581, 51.620713],
    rotation: 0,
  },
  // Superdrug. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  Superdrug: {
    url: "/models/hs2_626.glb",
    at: [0.302799, 51.620773],
    rotation: 0,
  },
  // Lloyds Bank. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  "Lloyds Bank": {
    url: "/models/hs2_627.glb",
    at: [0.303121, 51.620839],
    rotation: 0,
  },
  // Schmidt and GAIL's (listed as Waterstones). Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  "GAIL's Bakery": {
    url: "/models/hs2_1006.glb",
    at: [0.301733, 51.620381],
    rotation: 0,
  },
  // Tesco Express. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  "Tesco Express": {
    url: "/models/hs2_1005.glb",
    at: [0.30197, 51.620448],
    rotation: 0,
  },
  // PureGym. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  PureGym: {
    url: "/models/hs2_854.glb",
    at: [0.300921, 51.620158],
    rotation: 0,
  },
  // Iceland. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  Iceland: {
    url: "/models/hs2_629.glb",
    at: [0.303323, 51.620255],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.geograph.org.uk/photo/5527863">High Street, Brentwood</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // The Gardeners Arms. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  "The Gardeners Arms": {
    url: "/models/br_gardenersarms.glb",
    at: [0.299203, 51.61917],
    rotation: 0,
  },
  // The Merchant. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  "The Merchant": {
    url: "/models/hs2_615.glb",
    at: [0.298599, 51.619644],
    rotation: 0,
  },
  // The Beeches care home (Signature at The Beeches), London Road. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  "The Beeches": {
    url: "/models/hs2_546.glb",
    at: [0.292767, 51.61755],
    rotation: 0,
  },
  // Nuffield Health Brentwood Hospital, Warley Hill. OSM way 170991726 outline; the
  // pale panel-clad hospital block and white entrance pavilion with glazed gable,
  // canopy and green lettering follow the hospital's own website photograph used as
  // reference (not redistributed; no photo credit is registered — see tools/blender/).
  "Nuffield Hospital": {
    url: "/models/nuffield.glb",
    at: [0.312881, 51.623282],
    rotation: 0,
  },
  // The Square. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  "The Square": {
    url: "/models/br_square.glb",
    at: [0.298303, 51.618929],
    rotation: 0,
  },
  // Brentwood Library. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  "Brentwood Library": {
    url: "/models/br_library.glb",
    at: [0.303172, 51.618945],
    rotation: 0,
  },
  // Brentwood Baptist Church. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  "Brentwood Baptist Church": {
    url: "/models/br_baptistchurch.glb",
    at: [0.302987, 51.618152],
    rotation: 0,
  },
  // Sawyers Church. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  "Sawyers Church": {
    url: "/models/br_sawyerschurch.glb",
    at: [0.307015, 51.622504],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1692466561388139">Photos</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Brentwood Ambulance Station, Merrymeade Chase. OSM way 891302809 outline; the
  // single-storey brick station with white fascia and roller-shutter vehicle bays
  // follows current Google Street View imagery used as reference (not
  // redistributed; no photo credit is registered — see tools/blender/).
  "Brentwood Ambulance Station": {
    url: "/models/ambulancestation.glb",
    at: [0.306623, 51.624247],
    rotation: 0,
  },
  // Brentwood Preparatory School. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  "Brentwood Preparatory School": {
    url: "/models/br_prepschool.glb",
    at: [0.311942, 51.62283],
    rotation: 0,
  },
  // Coptfold Road Multi-Storey Car Park. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  "Coptfold Road Multi-Storey Car Park": {
    url: "/models/br_coptfoldcarpark.glb",
    at: [0.301666, 51.618528],
    rotation: 0,
  },
  // Regent Way / Ongar Road buildings (40 plots). OSM plot outlines; the
  // red-brick semis, flats blocks, bungalows and surgeries follow current
  // Google Street View imagery used as reference (not redistributed; no
  // photo credit is registered; see tools/blender/regentway-sources.md).
  // Plot names were completed from OSM addresses in public/data/brentwood.json.
  "266 Ongar Road": {
    url: "/models/regentway_435.glb",
    at: [0.295461, 51.627779],
    rotation: 0,
  },
  "274 Ongar Road": {
    url: "/models/regentway_1603.glb",
    at: [0.295164, 51.627877],
    rotation: 0,
  },
  "276 Ongar Road": {
    url: "/models/regentway_1607.glb",
    at: [0.295093, 51.627896],
    rotation: 0,
  },
  "272 Ongar Road": {
    url: "/models/regentway_1608.glb",
    at: [0.295234, 51.627856],
    rotation: 0,
  },
  "270 Ongar Road": {
    url: "/models/regentway_1609.glb",
    at: [0.295314, 51.627833],
    rotation: 0,
  },
  "268 Ongar Road": {
    url: "/models/regentway_1610.glb",
    at: [0.295382, 51.627804],
    rotation: 0,
  },
  "256 Ongar Road": {
    url: "/models/regentway_1615.glb",
    at: [0.295811, 51.627682],
    rotation: 0,
  },
  "258 Ongar Road": {
    url: "/models/regentway_1616.glb",
    at: [0.295741, 51.627704],
    rotation: 0,
  },
  "260 Ongar Road": {
    url: "/models/regentway_1617.glb",
    at: [0.295671, 51.627722],
    rotation: 0,
  },
  "262 Ongar Road": {
    url: "/models/regentway_1618.glb",
    at: [0.295601, 51.627743],
    rotation: 0,
  },
  "264 Ongar Road": {
    url: "/models/regentway_1619.glb",
    at: [0.295531, 51.627767],
    rotation: 0,
  },
  "244 Ongar Road": {
    url: "/models/regentway_1633.glb",
    at: [0.296348, 51.627485],
    rotation: 0,
  },
  "246 Ongar Road": {
    url: "/models/regentway_1634.glb",
    at: [0.296275, 51.627514],
    rotation: 0,
  },
  "248 Ongar Road": {
    url: "/models/regentway_1635.glb",
    at: [0.296203, 51.62754],
    rotation: 0,
  },
  "250 Ongar Road": {
    url: "/models/regentway_1636.glb",
    at: [0.29613, 51.627568],
    rotation: 0,
  },
  "252 Ongar Road": {
    url: "/models/regentway_1637.glb",
    at: [0.296057, 51.627596],
    rotation: 0,
  },
  "254 Ongar Road": {
    url: "/models/regentway_1638.glb",
    at: [0.295984, 51.627622],
    rotation: 0,
  },
  "236 Ongar Road": {
    url: "/models/regentway_1639.glb",
    at: [0.296652, 51.627361],
    rotation: 0,
  },
  "234 Ongar Road": {
    url: "/models/regentway_1640.glb",
    at: [0.296716, 51.627327],
    rotation: 0,
  },
  "232 Ongar Road": {
    url: "/models/regentway_1641.glb",
    at: [0.296781, 51.627309],
    rotation: 0,
  },
  "228 Ongar Road": {
    url: "/models/regentway_1642.glb",
    at: [0.296937, 51.627246],
    rotation: 0,
  },
  "226 Ongar Road": {
    url: "/models/regentway_1643.glb",
    at: [0.297003, 51.627226],
    rotation: 0,
  },
  "224 Ongar Road": {
    url: "/models/regentway_1644.glb",
    at: [0.297068, 51.627195],
    rotation: 0,
  },
  "222 Ongar Road": {
    url: "/models/regentway_1650.glb",
    at: [0.297133, 51.627171],
    rotation: 0,
  },
  "230 Ongar Road": {
    url: "/models/regentway_1651.glb",
    at: [0.296846, 51.627284],
    rotation: 0,
  },
  "242 Ongar Road": {
    url: "/models/regentway_1652.glb",
    at: [0.296443, 51.627437],
    rotation: 0,
  },
  "240 Ongar Road": {
    url: "/models/regentway_1653.glb",
    at: [0.296505, 51.627421],
    rotation: 0,
  },
  "238 Ongar Road": {
    url: "/models/regentway_1654.glb",
    at: [0.296566, 51.627395],
    rotation: 0,
  },
  // St Helen's Catholic Junior School. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  "St Helen's Catholic Junior School": {
    url: "/models/br_sthelensjuniorschool.glb",
    at: [0.303309, 51.628612],
    rotation: 0,
  },
  // Anytime Fitness. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  "Anytime Fitness": {
    url: "/models/br_anytimefitness.glb",
    at: [0.297763, 51.619707],
    rotation: 0,
  },
  // Turkish Kitchen Brentwood (The Kor), High Street. OSM plot outline; the
  // restaurant with black fascia and glazed frontage in a three-storey brick
  // block with strip windows follows current Google Street View imagery used as
  // reference (not redistributed; no photo credit is registered — see tools/blender/).
  "Turkish Kitchen Brentwood": {
    url: "/models/turkishkitchen.glb",
    at: [0.298591, 51.61932],
    rotation: 0,
  },
  // Papa John's, High Street. OSM plot outline; the takeaway with grey fascia and
  // glazed corner shopfront in a three-storey red-brick block (long first-floor
  // window band, small second-floor windows) follows current Google Street View
  // imagery used as reference (not redistributed; no photo credit is registered
  // — see tools/blender/).
  "Papa John's": {
    url: "/models/papajohns.glb",
    at: [0.298707, 51.619342],
    rotation: 0,
  },
  // Figo Brentwood, High Street. OSM plot outline; the cream stucco restaurant
  // with awnings, glazed frontage and pedimented upper windows follows current
  // Google Street View imagery used as reference (not redistributed; no photo
  // credit is registered — see tools/blender/).
  "Figo Brentwood": {
    url: "/models/figobrentwood.glb",
    at: [0.299381, 51.619568],
    rotation: 0,
  },
  // Co-op Funeralcare. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  "The Co-operative Funeralcare": {
    url: "/models/hs2_766.glb",
    at: [0.299251, 51.619548],
    rotation: 0,
  },
  // YAYA. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  YAYA: {
    url: "/models/hs2_764.glb",
    at: [0.299514, 51.619602],
    rotation: 0,
  },
  // St Francis Hospice, High Street. OSM plot outline; the pale shopfront with
  // poster window and recessed entrance in a three-storey brick block follows
  // current Google Street View imagery used as reference (not redistributed; no
  // photo credit is registered — see tools/blender/).
  "St Francis Hospice": {
    url: "/models/stfrancishospice.glb",
    at: [0.299666, 51.619891],
    rotation: 0,
  },
  // Nando's. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  "Nando's": {
    url: "/models/hs2_850.glb",
    at: [0.299883, 51.619971],
    rotation: 0,
  },
  // Betfred, High Street. OSM plot outline; the betting shop with blue fascia
  // and glazed shopfront in a pale-rendered block with a strip-window band
  // follows current Google Street View imagery used as reference (not
  // redistributed; no photo credit is registered — see tools/blender/).
  Betfred: {
    url: "/models/betfred.glb",
    at: [0.299976, 51.619649],
    rotation: 0,
  },
  // Teriss Bar. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  "Teriss Bar": {
    url: "/models/br_terissbar.glb",
    at: [0.300073, 51.619404],
    rotation: 0,
  },
  // Robert Dyas. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  "Robert Dyas": {
    url: "/models/hs2_767.glb",
    at: [0.300158, 51.619958],
    rotation: 0,
  },
  // Coral. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  Coral: {
    url: "/models/br_coral.glb",
    at: [0.300171, 51.619556],
    rotation: 0,
  },
  // HQ Barbers Station. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  "HQ Barbers Station": {
    url: "/models/br_hqbarbers.glb",
    at: [0.300196, 51.61941],
    rotation: 0,
  },
  // Hey Joe. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  "Hey Joe": {
    url: "/models/br_heyjoe.glb",
    at: [0.300386, 51.619422],
    rotation: 0,
  },
  // William H Brown. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  "Willian H Brown": {
    url: "/models/br_willianhbrown.glb",
    at: [0.300479, 51.619462],
    rotation: 0,
  },
  // HSBC. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  "HSBC UK": {
    url: "/models/hs2_855.glb",
    at: [0.300577, 51.62015],
    rotation: 0,
  },
  // Santander and neighbour. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  Santander: {
    url: "/models/hs2_844.glb",
    at: [0.300592, 51.619758],
    rotation: 0,
  },
  // EightTea9. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  EightTea9: {
    url: "/models/hs2_856.glb",
    at: [0.300698, 51.620104],
    rotation: 0,
  },
  // HUB Hairdressing. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  "HUB Hairdressing": {
    url: "/models/br_hubhairdressing.glb",
    at: [0.300722, 51.619535],
    rotation: 0,
  },
  // Zizzi. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  Zizzi: {
    url: "/models/hs2_864.glb",
    at: [0.300766, 51.619749],
    rotation: 0,
  },
  // Cancer Research UK, High Street. OSM plot outline; the charity shop with
  // white fascia and glazed frontage in a brick building follows current Google
  // Street View imagery used as reference (not redistributed; no photo credit is
  // registered — see tools/blender/).
  "Cancer Research UK": {
    url: "/models/cancerresearchuk.glb",
    at: [0.300784, 51.620124],
    rotation: 0,
  },
  // Greggs, west branch. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  Greggs: {
    url: "/models/hs2_852.glb",
    at: [0.300844, 51.619814],
    rotation: 0,
  },
  // Beresfords. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  "Beresfords Letting Agents": {
    url: "/models/hs2_853.glb",
    at: [0.301097, 51.620212],
    rotation: 0,
  },
  // Sue Ryder. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  "Sue Ryder": {
    url: "/models/hs2_758.glb",
    at: [0.301433, 51.619869],
    rotation: 0,
  },
  // Stellisons. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  "Stellisons Euronics": {
    url: "/models/hs2_759.glb",
    at: [0.301561, 51.619897],
    rotation: 0,
  },
  // Imperial Peking. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  "Imperial Peking": {
    url: "/models/br_imperialpeking.glb",
    at: [0.301673, 51.620726],
    rotation: 0,
  },
  // NatWest. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  NatWest: {
    url: "/models/hs2_1028.glb",
    at: [0.301797, 51.620066],
    rotation: 0,
  },
  // Clintons, High Street. OSM plot outline; the card shop with red fascia and
  // glazed corner shopfront in a brick building follows current Google Street
  // View imagery used as reference (not redistributed; no photo credit is
  // registered — see tools/blender/).
  Clintons: {
    url: "/models/clintons.glb",
    at: [0.303, 51.620795],
    rotation: 0,
  },
  // Two shops, formerly Percy Ingle and British Heart Foundation. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  "Percy Ingle": {
    url: "/models/hs2_867.glb",
    at: [0.303101, 51.620329],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.geograph.org.uk/photo/5527863">High Street, Brentwood</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Specsavers. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  Specsavers: {
    url: "/models/hs2_1031.glb",
    at: [0.304235, 51.620671],
    rotation: 0,
  },
  // Vodafone. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  Vodafone: {
    url: "/models/hs2_1030.glb",
    at: [0.304309, 51.62069],
    rotation: 0,
  },
  // Halifax. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  Halifax: {
    url: "/models/hs2_631.glb",
    at: [0.30479, 51.620791],
    rotation: 0,
  },
  // KFC. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  KFC: {
    url: "/models/hs2_632.glb",
    at: [0.305013, 51.620854],
    rotation: 0,
  },
  // Caffe Nero. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  "Caffè Nero": {
    url: "/models/hs2_1029.glb",
    at: [0.303891, 51.620578],
    rotation: 0,
  },
  // Nest Crêperie, High Street. OSM plot outline; the two-storey red-brick house
  // at the corner of New Road with its white canted bay, pedimented doorcase and
  // green door, white casement and sash windows, dentil cornice, brick parapet,
  // hipped tiled roof with two dormers and chimney, and west return with blocked
  // openings and a blank enamel street plate follows current Google Street View
  // imagery used as reference (not redistributed; no photo credit is registered
  // — see tools/blender/).
  "Nest Crêperie": {
    url: "/models/nestcreperie.glb",
    at: [0.302007, 51.62014],
    rotation: 0,
  },
  // Taro, High Street. OSM plot outline; the narrow three-storey buff-brick infill
  // unit with two dark-framed windows and black juliet balconies per upper floor,
  // blank cream fascia and pale blue-grey timber shopfront with central glazed
  // door, wall lantern, plaque and downpipe follows current Google Street View
  // imagery used as reference (not redistributed; no photo credit is registered
  // — see tools/blender/).
  Taro: {
    url: "/models/taro.glb",
    at: [0.30382, 51.620967],
    rotation: 0,
  },
  // Royal Mail delivery office, St Thomas Road (OSM way 1144103086, name
  // "Royal Mail"). The tall single-storey red-brick depot behind the High Street
  // sorting office: flat roof behind a brick parapet, east frontage with tall
  // white multi-pane end windows flanking a red door under a concrete band and
  // three top-light windows, and brick service elevations with high windows,
  // roller shutters and blank boards. Follows current Google Street View imagery
  // used as reference (not redistributed; no photo credit is registered - see
  // tools/blender/).
  "Royal Mail": {
    url: "/models/royalmaildelivery.glb",
    at: [0.303907, 51.619884],
    rotation: 0,
  },
  // Sainsbury's superstore, 51 William Hunter Way (OSM way 147247984, name
  // "Sainsbury's"). Long sales hall with pale roof lights, white north-light
  // east range, white-clad first-floor corner block with ribbon glazing and
  // blank orange fascia panels, blue entrance canopy and trolley bay, car-park
  // deck and service wing. The GLB also carries an interior node and clickable
  // entrance/exit portal for walking into the store. Reference photos used as
  // modelling reference only (not redistributed; no photo credit is registered
  // - see tools/blender/).
  "Sainsbury's": {
    url: "/models/sainsburys.glb",
    at: [0.302556, 51.622266],
    rotation: 0,
  },
  // Toby Carvery Brentwood ("The Artichoke"), Ingrave Road / Shenfield Common
  // (OSM way 199417991, plot 597). Long single-storey cream dining wing with a
  // grey hipped slate roof, grey plinth and olive-taupe front bays; taller dark
  // hipped rear range with a pale roof light; white flat-roofed kitchen and
  // plant blocks; two-storey mock-Tudor east block (cream roughcast, timber
  // studs, brown hipped roof, cream chimney) with projecting gabled porch, red
  // box signs, picket-fenced terrace with picnic tables and parasols, corner
  // totem sign, and the fenced rear yard with bin store, wheelie bins and lamp
  // pole. The GLB also carries an interior cutaway node and clickable entrance
  // and exit portals for walking into the restaurant (bar, carvery servery,
  // brick fireplace with stove, dining rooms and entrance lobby). Street View,
  // satellite and interior photographs were used as modelling reference only
  // (not redistributed; no photo credit is registered - see
  // tools/blender/tobycarvery-sources.md).
  "Toby Carvery Brentwood": {
    url: "/models/tobycarvery.glb",
    at: [0.308739, 51.618882],
    rotation: 0,
  },
  // Sainsbury's Customer Parking, the surface car park on plot 386 (OSM way
  // 1107018762, name "Sainsbury's Customer Parking") east and south of the
  // superstore. Bays, hatch bands, aisle arrows, zebra crossings, glass-roofed
  // trolley shelters, the long glazed walkway on the east edge, lamp columns,
  // blank orange/blue totems, railings, hedges, trees and parked cars. Built in
  // the same 30-degree rotated site frame as the store so the rows line up with
  // it; satellite imagery used as modelling reference only (not redistributed;
  // no photo credit is registered - see tools/blender/).
  "Sainsbury's Customer Parking": {
    url: "/models/sainsburyscarpark.glb",
    at: [0.303666, 51.622127],
    rotation: 0,
  },
  // 99 High Street. OSM way 1387851672 outline; Mapillary has no photos of this stretch,
  // so the shopfront, windows, heights and signs are estimated (see tools/blender/).
  "McDonald's": {
    url: "/models/mcdonalds.glb",
    at: [0.29999605, 51.6201073],
    rotation: 0,
  },
  // The last 22 plots on Brentwood High Street (24 Dec 2026), built by
  // tools/blender/build_highstreet.py. Plots 641 and 1305 follow open photos; the others
  // follow current Google Street View imagery used as reference only (not
  // redistributed). Per-plot sources and guesses: tools/blender/highstreet/.
  // Detached villa, London Road / Tower Hill
  "#1415": {
    url: "/models/hs_1415.glb",
    at: [0.2952715, 51.618925],
    rotation: 0,
  },
  // Terrace house 1 of 4 (west end), London Road / Tower Hill
  "#1416": {
    url: "/models/hs_1416.glb",
    at: [0.29541, 51.6189855],
    rotation: 0,
  },
  // Terrace house 2 of 4, London Road / Tower Hill
  "#1417": {
    url: "/models/hs_1417.glb",
    at: [0.295493, 51.6190075],
    rotation: 0,
  },
  // Terrace house 3 of 4, London Road / Tower Hill
  "#1418": {
    url: "/models/hs_1418.glb",
    at: [0.295576, 51.6190305],
    rotation: 0,
  },
  // Terrace house 4 of 4 (east end, ivy-covered), London Road / Tower Hill
  "#1419": {
    url: "/models/hs_1419.glb",
    at: [0.295659, 51.6190525],
    rotation: 0,
  },
  // 17-25 Tower Hill (flats)
  "#197": {
    url: "/models/hs_197.glb",
    at: [0.295952, 51.619077],
    rotation: 0,
  },
  // 82-84 High Street (vacant)
  "#763": {
    url: "/models/hs_763.glb",
    at: [0.299856, 51.619583],
    rotation: 0,
  },
  // High Street / Crown Street corner block (shops with flats above)
  "#761": {
    url: "/models/hs_761.glb",
    at: [0.3001885, 51.619697],
    rotation: 0,
  },
  // 75 High Street (vacant former offices)
  "#857": {
    url: "/models/hs_857.glb",
    at: [0.301278, 51.620345],
    rotation: 0,
  },
  // 73-73A High Street (Burger King and Costa)
  "#1666": {
    url: "/models/hs_1666.glb",
    at: [0.3014885, 51.620384],
    rotation: 0,
  },
  // PetsCorner
  "#1589": {
    url: "/models/hs_1589.glb",
    at: [0.3037135, 51.6209315],
    rotation: 0,
  },
  // Smile HQ (dentist, per OpenStreetMap)
  "#1591": {
    url: "/models/hs_1591.glb",
    at: [0.304475, 51.621207],
    rotation: 0,
  },
  // Giggling Squid, 23 High Street
  "#1592": {
    url: "/models/hs_1592.glb",
    at: [0.3047105, 51.6212295],
    rotation: 0,
  },
  // Saffron Building Society, 21 High Street
  "#861": {
    url: "/models/hs_861.glb",
    at: [0.3048095, 51.621244],
    rotation: 0,
  },
  // Rossi, 17 High Street
  "#862": {
    url: "/models/hs_862.glb",
    at: [0.304954, 51.6212815],
    rotation: 0,
  },
  // Icon Nails & Spa, 15 High Street (listed as The Beauty Bar)
  "#1304": {
    url: "/models/hs_1304.glb",
    at: [0.3050255, 51.6213],
    rotation: 0,
  },
  // Dogs Trust, 13 High Street
  "#863": {
    url: "/models/hs_863.glb",
    at: [0.3050985, 51.6213175],
    rotation: 0,
  },
  // Navateet, 9-11 High Street
  "#1588": {
    url: "/models/hs_1588.glb",
    at: [0.305163, 51.6214235],
    rotation: 0,
  },
  // Brentwood Mini Market, 7 High Street
  "#1306": {
    url: "/models/hs_1306.glb",
    at: [0.3053145, 51.6213775],
    rotation: 0,
  },
  // High Street / Ingrave Road corner block (Bairstow Eves, Cake Box, Nationwide and others)
  "#641": {
    url: "/models/hs_641.glb",
    at: [0.305385, 51.620928],
    rotation: 0,
    credit:
      'Ingrave Road corner block model based on <a href="https://www.mapillary.com/app/?pKey=265525941982318" target="_blank" rel="noreferrer">a Mapillary photo by essexboy</a>, CC BY-SA 4.0',
  },
  // PizzaExpress, 5 High Street
  "#1307": {
    url: "/models/hs_1307.glb",
    at: [0.3053835, 51.621409],
    rotation: 0,
  },
  // Cut 'N' Shave, 1 High Street
  "#1305": {
    url: "/models/hs_1305.glb",
    at: [0.3055125, 51.621455],
    rotation: 0,
    credit:
      'Cut \'N\' Shave model based on <a href="https://www.geograph.org.uk/photo/8109619" target="_blank" rel="noreferrer">a 2025 photo by Roger Cornfoot</a>, CC BY-SA 2.0, and Mapillary photos by essexboy and IpswichEdits, CC BY-SA 4.0',
  },
  // Regent Way, Brentwood: 1-11 (the old hospital block) and the bungalows 12-14, a plot added
  // by hand in tools/osm/extra_plots.json. Street View was the reference; nothing to credit.
  "#29142": { url: "/models/rw_29142.glb", at: [0.2952165, 51.627264], rotation: 0 },
  // Greggs, east branch. Redrawn Dec 2026 from current Street View (reference only, not
  // redistributed); see tools/blender/highstreet2/.
  "#760": {
    url: "/models/hs2_760.glb",
    at: [0.304882, 51.621267],
    rotation: 0,
  },
  // Romford town centre (25 plots, files rf_<plot id>). Plot outlines; fronts follow 2015+
  // Mapillary and Wikimedia Commons photos and current Street View used as reference only
  // (not redistributed); see tools/blender/romford/.
  // High Street terrace (Aurae London)
  "#64002": {
    url: "/models/rf_64002.glb",
    at: [0.178393, 51.577196],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=897181645916502">Photos</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Former pub, High Street
  "#64232": {
    url: "/models/rf_64232.glb",
    at: [0.178312, 51.57755],
    rotation: 0,
  },
  // Former Romford Brewery buildings (Havering Museum)
  "#64255": {
    url: "/models/rf_64255.glb",
    at: [0.179606, 51.577783],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Former_Romford_Brewery_building_-_geograph.org.uk_-_5462424.jpg">Photo</a> by Richard Winch, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Former_Romford_Brewery_buildings,_High_Street,_Romford_-_geograph.org.uk_-_6648356.jpg">Photo</a> by Trevor Harris, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // High Street and South Street corner (Martine UK, Heritage Gold)
  "#67882": {
    url: "/models/rf_67882.glb",
    at: [0.180266, 51.57808],
    rotation: 0,
  },
  // High Street and North Street block with the Golden Lion (Bridal Shop)
  "#64247": {
    url: "/models/rf_64247.glb",
    at: [0.179277, 51.578285],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:The_Golden_Lion_Hotel,_Romford_-_geograph.org.uk_-_7274848.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Lloyds Bank, The Lamb and Market Place (Home Bargains)
  "#67884": {
    url: "/models/rf_67884.glb",
    at: [0.180314, 51.578784],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:The_Lamb,_Romford_-_geograph.org.uk_-_7274850.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Café Chateau
  "#64261": {
    url: "/models/rf_64261.glb",
    at: [0.179699, 51.57886],
    rotation: 0,
  },
  // Angel Way flats
  "#64248": {
    url: "/models/rf_64248.glb",
    at: [0.179278, 51.57921],
    rotation: 0,
  },
  // Cafe Shuttle row
  "#64264": {
    url: "/models/rf_64264.glb",
    at: [0.179751, 51.579272],
    rotation: 0,
  },
  // Orange tower, North Street
  "#64243": {
    url: "/models/rf_64243.glb",
    at: [0.178903, 51.579593],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1912084209390306">Photos</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1467213834690479">Photos</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // North House (Eyelash Bar)
  "#64259": {
    url: "/models/rf_64259.glb",
    at: [0.179642, 51.579943],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1032255665816083">Photos</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=24075572058747862">Photos</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Abacus and Romford Food & Wine
  "#64233": {
    url: "/models/rf_64233.glb",
    at: [0.17833, 51.58075],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1722326785609302">Photos</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1394181645037745">Photos</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Fortune House row
  "#64218": {
    url: "/models/rf_64218.glb",
    at: [0.177372, 51.580853],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1678589299905947">Photos</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Local Chinese Take Away row
  "#64226": {
    url: "/models/rf_64226.glb",
    at: [0.177951, 51.581003],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1099334282778209">Photos</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // White house and shop, North Street
  "#64214": {
    url: "/models/rf_64214.glb",
    at: [0.177216, 51.581125],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=4486471201596251">Photos</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Brown-brick terrace, North Street
  "#64223": {
    url: "/models/rf_64223.glb",
    at: [0.177584, 51.581268],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=872068505496981">Photos</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=139685961506171">Photos</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Romford Bus Garage
  "#64351": {
    url: "/models/rf_64351.glb",
    at: [0.175166, 51.583964],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Entrance_to_Romford_Bus_Garage_-_geograph.org.uk_-_7469658.jpg">Photo</a> by David Hillas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:External_view_of_Romford_Bus_Garage_(1)_(geograph_7469073).jpg">Photo</a> by David Hillas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:External_view_of_Romford_Bus_Garage_(2)_(geograph_7480504).jpg">Photo</a> by David Hillas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Romford_bus_garage_-_North_Street_frontage_(geograph_7462368).jpg">Photo</a> by David Kemp, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Romford_bus_garage_-_Seymer_Road_frontage_(geograph_7462383).jpg">Photo</a> by David Kemp, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1730163374925411">Photos</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=373764980566588">Photos</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Retro Giant, Quadrant Arcade
  "#67904": {
    url: "/models/rf_67904.glb",
    at: [0.181362, 51.577897],
    rotation: 0,
  },
  // Station-side shops, South Street and Atlanta Boulevard
  "#67668": {
    url: "/models/rf_67668.glb",
    at: [0.183191, 51.574281],
    rotation: 0,
  },
  // Bairstow Eves
  "#67671": {
    url: "/models/rf_67671.glb",
    at: [0.183259, 51.574575],
    rotation: 0,
  },
  // Romford Railway Station
  "#67670": {
    url: "/models/rf_67670.glb",
    at: [0.183208, 51.574893],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Railway_bridge_over_South_Street,_Romford_-_geograph.org.uk_-_7274825.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Romford_Railway_Station_-_geograph.org.uk_-_7271286.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Romford_Station_2015-06-06.jpg">Photo</a> by TheJRB, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // South Street row with McDonald's
  "#67669": {
    url: "/models/rf_67669.glb",
    at: [0.183191, 51.57591],
    rotation: 0,
  },
  // Marks & Spencer
  "#67655": {
    url: "/models/rf_67655.glb",
    at: [0.182201, 51.577447],
    rotation: 0,
  },
  // Halifax and Sushi Handroll
  "#67893": {
    url: "/models/rf_67893.glb",
    at: [0.180708, 51.577701],
    rotation: 0,
  },
  // The Liberty
  "#67928": {
    url: "/models/rf_67928.glb",
    at: [0.18287, 51.578107],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Romford_outdoor_market_at_Market_Place_Romford_London_01.jpg">Photo</a> by Acabashi, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Romford_outdoor_market_at_Market_Place_Romford_London_03.jpg">Photo</a> by Acabashi, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Romford_outdoor_market_at_Market_Place_Romford_London_04.jpg">Photo</a> by Acabashi, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:South_Street,_Romford_-_geograph.org.uk_-_6392188.jpg">Photo</a> by Stephen McKay, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Travelodge_London_Romford_The_Quadrant_-_geograph.org.uk_-_7271673.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1881769585989962">Photos</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Hornchurch High Street and North Street (59 buildings, files hc_<OSM way>). OSM
  // outlines; fronts follow 2015+ Wikimedia Commons photos where there are any and current
  // Street View used as reference only (not redistributed); see tools/blender/hornchurch/.
  // Three gabled shops, High Street
  "#91268": {
    url: "/models/hc_1135777176.glb",
    at: [0.220875, 51.562045],
    rotation: 0,
  },
  // Frenchos and neighbours, High Street
  "#91274": {
    url: "/models/hc_1135777177.glb",
    at: [0.221085, 51.561884],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_8177296.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shopping parade, High Street
  "#91285": {
    url: "/models/hc_1135777178.glb",
    at: [0.221552, 51.561745],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_8177296.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_in_the_centre_of_Hornchurch_-_geograph.org.uk_-_6128155.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_on_High_Street,_Hornchurch_-_geograph.org.uk_-_5575608.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:The_centre_of_Hornchurch_-_geograph.org.uk_-_6128156.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // PureGym building, High Street
  "#91297": {
    url: "/models/hc_1135777179.glb",
    at: [0.222045, 51.561673],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_in_the_centre_of_Hornchurch_-_geograph.org.uk_-_6128155.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_on_High_Street,_Hornchurch_-_geograph.org.uk_-_5575608.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // King's Head (Prezzo), High Street
  "#91313": {
    url: "/models/hc_1135779760.glb",
    at: [0.222453, 51.561583],
    rotation: 0,
  },
  // Umberto's and white tiled range, High Street
  "#91335": {
    url: "/models/hc_1135779761.glb",
    at: [0.222833, 51.56162],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Businesses_on_High_Street,_Hornchurch_-_geograph.org.uk_-_6153575.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6153576.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Royal British Legion
  "#94347": {
    url: "/models/hc_1135778173.glb",
    at: [0.223598, 51.561554],
    rotation: 0,
  },
  // Island block with Tea Island and Turkcuisine
  "#91278": {
    url: "/models/hc_791161691.glb",
    at: [0.221138, 51.561431],
    rotation: 0,
  },
  // Station Lane corner and Sutton Arms
  "#91263": {
    url: "/models/hc_791161714.glb",
    at: [0.220483, 51.561289],
    rotation: 0,
  },
  // Subway and Nationwide, High Street
  "#91261": {
    url: "/models/hc_791161713.glb",
    at: [0.220453, 51.561634],
    rotation: 0,
  },
  // Black timbered shops and flats, High Street and Station Lane
  "#91283": {
    url: "/models/hc_793014719.glb",
    at: [0.221495, 51.56107],
    rotation: 0,
  },
  // Cribb & Sons parade, High Street
  "#91293": {
    url: "/models/hc_793014720.glb",
    at: [0.22196, 51.561272],
    rotation: 0,
  },
  // Lodge Court flats, west
  "#94349": {
    url: "/models/hc_794831445.glb",
    at: [0.223613, 51.561059],
    rotation: 0,
  },
  // Lodge Court flats, east
  "#94369": {
    url: "/models/hc_794831446.glb",
    at: [0.224074, 51.561014],
    rotation: 0,
  },
  // 216 High Street
  "#94387": {
    url: "/models/hc_794831447.glb",
    at: [0.224391, 51.561053],
    rotation: 0,
  },
  // 218 High Street
  "#94398": {
    url: "/models/hc_794831448.glb",
    at: [0.22466, 51.561037],
    rotation: 0,
  },
  // Robert Beard Youth Centre
  "#94429": {
    url: "/models/hc_862463960.glb",
    at: [0.225833, 51.56142],
    rotation: 0,
  },
  // St Andrew's Church
  "#94435": {
    url: "/models/hc_56449146.glb",
    at: [0.226063, 51.560361],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6153576.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Queen's Theatre
  "#91477": {
    url: "/models/hc_207895261.glb",
    at: [0.219474, 51.565218],
    rotation: 0,
  },
  // Brookside Theatre, 21a Eastern Road, Romford: a converted brick hall with a lit marquee
  // (drawn by tools/blender/brentwood/brookside.py)
  "#67764": {
    url: "/models/brookside_theatre.glb",
    at: [0.185241, 51.576148],
    rotation: 0,
  },
  // Pepe's, 182-184 High Street
  "#91306": {
    url: "/models/hc_1540885929.glb",
    at: [0.222277, 51.561294],
    rotation: 0,
  },
  // Hornchurch Fine Art end, High Street
  "#87486": {
    url: "/models/hc_1127339479.glb",
    at: [0.21365, 51.563222],
    rotation: 0,
  },
  // Pair of shops, High Street
  "#87496": {
    url: "/models/hc_1127339478.glb",
    at: [0.213807, 51.563229],
    rotation: 0,
  },
  // KFC and neighbours, High Street
  "#87518": {
    url: "/models/hc_1127339477.glb",
    at: [0.214066, 51.563277],
    rotation: 0,
  },
  // Hornchurch Methodist Church
  "#87541": {
    url: "/models/hc_1127339476.glb",
    at: [0.214458, 51.563328],
    rotation: 0,
  },
  // Building behind 23-27 High Street
  "#87585": {
    url: "/models/hc_1127339475.glb",
    at: [0.21489, 51.563419],
    rotation: 0,
  },
  // Harrow Dental Practice, 23-27 High Street
  "#87582": {
    url: "/models/hc_208163232.glb",
    at: [0.214871, 51.563207],
    rotation: 0,
  },
  // Kiosk beside 27 High Street
  "#87591": {
    url: "/models/hc_1127339474.glb",
    at: [0.215021, 51.563208],
    rotation: 0,
  },
  // Lidl, High Street
  "#87613": {
    url: "/models/hc_208163230.glb",
    at: [0.215368, 51.563466],
    rotation: 0,
  },
  // Twin-gabled shops, High Street
  "#90996": {
    url: "/models/hc_208163234.glb",
    at: [0.216024, 51.563244],
    rotation: 0,
  },
  // Oncu Food Centre, High Street
  "#91015": {
    url: "/models/hc_208163231.glb",
    at: [0.216347, 51.563242],
    rotation: 0,
  },
  // High Street and Billet Lane corner
  "#91072": {
    url: "/models/hc_208163229.glb",
    at: [0.21706, 51.563269],
    rotation: 0,
  },
  // Concept showroom, 23 Billet Lane
  "#91098": {
    url: "/models/hc_1126996061.glb",
    at: [0.217535, 51.563596],
    rotation: 0,
  },
  // 25 Billet Lane
  "#91113": {
    url: "/models/hc_1126996062.glb",
    at: [0.217691, 51.56369],
    rotation: 0,
  },
  // Sainsbury's, 101-105 High Street
  "#91152": {
    url: "/models/hc_208161619.glb",
    at: [0.21824, 51.563135],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Sainsbury%27s,_Hornchurch_-_geograph.org.uk_-_6128157.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // The Fatling, 109 High Street
  "#91194": {
    url: "/models/hc_1128940663.glb",
    at: [0.218823, 51.562831],
    rotation: 0,
  },
  // Fumiko, 44 High Street
  "#87653": {
    url: "/models/hc_791161702.glb",
    at: [0.215935, 51.562809],
    rotation: 0,
  },
  // J.J. Moon's to Halifax, 46-94 High Street
  "#91050": {
    url: "/models/hc_791161703.glb",
    at: [0.216879, 51.562683],
    rotation: 0,
  },
  // Shops with Santander, 96-118 High Street
  "#91164": {
    url: "/models/hc_791161704.glb",
    at: [0.218394, 51.562482],
    rotation: 0,
  },
  // Pelham House, High Street
  "#91211": {
    url: "/models/hc_791161709.glb",
    at: [0.219081, 51.562411],
    rotation: 0,
  },
  // 132 High Street
  "#91229": {
    url: "/models/hc_791161710.glb",
    at: [0.219413, 51.562309],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_on_High_Street,_Hornchurch_-_geograph.org.uk_-_6153556.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Nando's to Boots, North Street corner
  "#91235": {
    url: "/models/hc_1128954632.glb",
    at: [0.219665, 51.562676],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_on_High_Street,_Hornchurch_-_geograph.org.uk_-_5575618.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Post_Office_on_High_Street,_Hornchurch_-_geograph.org.uk_-_6153565.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6153562.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:North_Street,_Hornchurch_-_geograph.org.uk_-_8290013.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Barclays corner and parade, High Street
  "#91244": {
    url: "/models/hc_791161712.glb",
    at: [0.220024, 51.562053],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6153562.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6151750.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shops at the south end of North Street, east side
  "#91262": {
    url: "/models/hc_1135777174.glb",
    at: [0.220474, 51.56268],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:North_Street,_Hornchurch_-_geograph.org.uk_-_8290013.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Green-panelled corner and Utopia, High Street
  "#91266": {
    url: "/models/hc_1135777175.glb",
    at: [0.22058, 51.562305],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6151750.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shops on North Street, west side
  "#91241": {
    url: "/models/hc_1128966178.glb",
    at: [0.219938, 51.56307],
    rotation: 0,
  },
  // 11 North Street and neighbours
  "#91264": {
    url: "/models/hc_1135898073.glb",
    at: [0.220504, 51.563028],
    rotation: 0,
  },
  // Shop in the terrace, High Street (2 of 14 from the west)
  "#91310": {
    url: "/models/hc_1540885930.glb",
    at: [0.22239, 51.561284],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6153576.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shop in the terrace, High Street (3 of 14 from the west)
  "#91314": {
    url: "/models/hc_1540885931.glb",
    at: [0.222464, 51.561276],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6153576.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shop in the terrace, High Street (4 of 14 from the west)
  "#91320": {
    url: "/models/hc_1540885932.glb",
    at: [0.222539, 51.561268],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6153576.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shop in the terrace, High Street (5 of 14 from the west)
  "#91327": {
    url: "/models/hc_1540885933.glb",
    at: [0.222615, 51.56126],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6153576.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shop in the terrace, High Street (6 of 14 from the west)
  "#91330": {
    url: "/models/hc_1540885934.glb",
    at: [0.222694, 51.561251],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6153576.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shop in the terrace, High Street (7 of 14 from the west)
  "#91332": {
    url: "/models/hc_1540885935.glb",
    at: [0.222783, 51.561257],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6153576.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shop in the terrace, High Street (8 of 14 from the west)
  "#91336": {
    url: "/models/hc_1540885936.glb",
    at: [0.222865, 51.561246],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6153576.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shop in the terrace, High Street (9 of 14 from the west)
  "#91338": {
    url: "/models/hc_1540885937.glb",
    at: [0.222942, 51.561237],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6153576.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shop in the terrace, High Street (10 of 14 from the west)
  "#91340": {
    url: "/models/hc_1540885938.glb",
    at: [0.223016, 51.561229],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6153576.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shop in the terrace, High Street (11 of 14 from the west)
  "#91344": {
    url: "/models/hc_1540885939.glb",
    at: [0.223089, 51.561221],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6153576.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shop in the terrace, High Street (12 of 14 from the west)
  "#91346": {
    url: "/models/hc_1540885940.glb",
    at: [0.223163, 51.561213],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6153576.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shop in the terrace, High Street (13 of 14 from the west)
  "#94322": {
    url: "/models/hc_1540885941.glb",
    at: [0.223238, 51.561206],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6153576.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shop in the terrace, High Street (14 of 14 from the west)
  "#94327": {
    url: "/models/hc_1540885942.glb",
    at: [0.223315, 51.561198],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Hornchurch_-_geograph.org.uk_-_6153576.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Upminster Station Road and Corbets Tey Road (90 buildings, files up_<OSM way>). OSM
  // outlines; fronts follow 2015+ Wikimedia Commons and Mapillary photos where there are
  // any and current Street View used as reference only (not redistributed); backs and roofs
  // are mostly estimated. See tools/blender/upminster/.
  // Upminster Station, Station Road
  "#102278": {
    url: "/models/up_119760014.glb",
    at: [0.250592, 51.558972],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Greggs,_Upminster,_RM14.jpg">Photo</a> by Ewan-M, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Halo, Station Road
  "#102243": {
    url: "/models/up_315141637.glb",
    at: [0.250048, 51.558732],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_opposite_Upminster_Station_-_geograph.org.uk_-_6400032.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Balgores, Station Road
  "#102240": {
    url: "/models/up_315141622.glb",
    at: [0.249984, 51.55869],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_opposite_Upminster_Station_-_geograph.org.uk_-_6400032.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // White cottages, Station Road
  "#102237": {
    url: "/models/up_315141661.glb",
    at: [0.249944, 51.558632],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_opposite_Upminster_Station_-_geograph.org.uk_-_6400032.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=423638270095532">Photo</a> by dankarran on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Flats over shops, Station Road
  "#102236": {
    url: "/models/up_315141628.glb",
    at: [0.249893, 51.558528],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_on_Station_Road,_Upminster_-_geograph.org.uk_-_7963624.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_opposite_Upminster_Station_-_geograph.org.uk_-_6400032.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=423638270095532">Photo</a> by dankarran on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Corner flats and supermarket, Station Road / Branfill Road
  "#102221": {
    url: "/models/up_315141643.glb",
    at: [0.249621, 51.55838],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_on_Station_Road,_Upminster_-_geograph.org.uk_-_7963624.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Roomes, Station Road
  "#102218": {
    url: "/models/up_315141634.glb",
    at: [0.249515, 51.557982],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Roomes_furniture_shop_on_Station_Road,_Upminster_-_geograph.org.uk_-_7963625.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1838669793222156">Photo</a> by dankarran on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Trinity United Reformed Church, Station Road
  "#102216": {
    url: "/models/up_315141640.glb",
    at: [0.249474, 51.55763],
    rotation: 0,
  },
  // Shop, Station Road
  "#102213": {
    url: "/models/up_315141623.glb",
    at: [0.249356, 51.557306],
    rotation: 0,
  },
  // Alishan, Station Road
  "#102212": {
    url: "/models/up_315141621.glb",
    at: [0.249288, 51.55725],
    rotation: 0,
  },
  // Othello Tavern, Station Road
  "#102210": {
    url: "/models/up_315141633.glb",
    at: [0.249269, 51.557202],
    rotation: 0,
  },
  // Shop, Station Road
  "#102209": {
    url: "/models/up_315141652.glb",
    at: [0.249255, 51.557156],
    rotation: 0,
  },
  // Shop, Station Road
  "#102207": {
    url: "/models/up_315141627.glb",
    at: [0.249227, 51.55711],
    rotation: 0,
  },
  // Ribbed office block and shops, Station Road
  "#102206": {
    url: "/models/up_315141629.glb",
    at: [0.249202, 51.55696],
    rotation: 0,
  },
  // Costa, Station Road
  "#102211": {
    url: "/models/up_315141659.glb",
    at: [0.249272, 51.556782],
    rotation: 0,
  },
  // Aura, Station Road
  "#102205": {
    url: "/models/up_315187890.glb",
    at: [0.249182, 51.556556],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Gadgets_Outlet_%26_Aura,_Havering,_RM14.jpg">Photo</a> by Ewan-M, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Prestige Bedrooms, Station Road
  "#102202": {
    url: "/models/up_315187895.glb",
    at: [0.249068, 51.556532],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Gadgets_Outlet_%26_Aura,_Havering,_RM14.jpg">Photo</a> by Ewan-M, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shop, Station Road
  "#102203": {
    url: "/models/up_315187897.glb",
    at: [0.249086, 51.556479],
    rotation: 0,
  },
  // Joel's Hair Designers, Station Road
  "#102201": {
    url: "/models/up_315187893.glb",
    at: [0.249061, 51.556436],
    rotation: 0,
  },
  // Fleur Gifts & Homeware, Station Road
  "#102199": {
    url: "/models/up_315187892.glb",
    at: [0.249022, 51.556406],
    rotation: 0,
  },
  // PizzaExpress, Station Road
  "#102193": {
    url: "/models/up_315187894.glb",
    at: [0.248925, 51.556366],
    rotation: 0,
  },
  // The Junction, Station Road / Howard Road
  "#102276": {
    url: "/models/up_318064018.glb",
    at: [0.25058, 51.558594],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Junction,_Upminster,_RM14.jpg">Photo</a> by Ewan-M, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Wine Shop Ltd, Station Road
  "#102267": {
    url: "/models/up_318064025.glb",
    at: [0.250446, 51.558506],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1125082051819189">Photo</a> by dankarran on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shop, Station Road
  "#102271": {
    url: "/models/up_318064027.glb",
    at: [0.250477, 51.558365],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=6457894470979494">Photo</a> by dankarran on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Classic Cards, Station Road
  "#102268": {
    url: "/models/up_318064017.glb",
    at: [0.250449, 51.558314],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=6457894470979494">Photo</a> by dankarran on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shop, Station Road
  "#102262": {
    url: "/models/up_318064020.glb",
    at: [0.250351, 51.558244],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=6457894470979494">Photo</a> by dankarran on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // White corner building, Station Road
  "#102261": {
    url: "/models/up_318061182.glb",
    at: [0.250314, 51.558044],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=910369227051996">Photo</a> by dankarran on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Barracuda Seafood & Grill, Station Road
  "#102263": {
    url: "/models/up_318061169.glb",
    at: [0.250354, 51.557965],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=910369227051996">Photo</a> by dankarran on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Wimpy, Station Road
  "#102265": {
    url: "/models/up_318061181.glb",
    at: [0.250384, 51.557902],
    rotation: 0,
  },
  // Victoria Lodge, Station Road
  "#102256": {
    url: "/models/up_318061180.glb",
    at: [0.250234, 51.557876],
    rotation: 0,
  },
  // Clarks, Station Road
  "#102260": {
    url: "/models/up_318061172.glb",
    at: [0.250306, 51.557791],
    rotation: 0,
  },
  // Shop, Station Road
  "#102253": {
    url: "/models/up_318061183.glb",
    at: [0.250202, 51.557738],
    rotation: 0,
  },
  // Smokers Paradise, Station Road
  "#102257": {
    url: "/models/up_318061179.glb",
    at: [0.250284, 51.557674],
    rotation: 0,
  },
  // Kube Kitchen Studio, Station Road
  "#102251": {
    url: "/models/up_318061176.glb",
    at: [0.250121, 51.557646],
    rotation: 0,
  },
  // Poetic Design Interiors, Station Road
  "#102244": {
    url: "/models/up_318061178.glb",
    at: [0.250059, 51.557587],
    rotation: 0,
  },
  // Costa, Station Road
  "#102249": {
    url: "/models/up_318061173.glb",
    at: [0.250096, 51.557515],
    rotation: 0,
  },
  // Gates, Parish & Co., Station Road
  "#102248": {
    url: "/models/up_318061174.glb",
    at: [0.250084, 51.557454],
    rotation: 0,
  },
  // The Tanning Lodge, Station Road
  "#102245": {
    url: "/models/up_315141638.glb",
    at: [0.250062, 51.557402],
    rotation: 0,
  },
  // Costcutter, Station Road
  "#102246": {
    url: "/models/up_318026132.glb",
    at: [0.250081, 51.55721],
    rotation: 0,
  },
  // Caffè Nero, Station Road
  "#102239": {
    url: "/models/up_318026131.glb",
    at: [0.249984, 51.557141],
    rotation: 0,
  },
  // Roomes Furniture & Interiors, Station Road
  "#102258": {
    url: "/models/up_318026137.glb",
    at: [0.250287, 51.556882],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Roomes_furniture_shop_on_Station_Road,_Upminster_-_geograph.org.uk_-_7947869.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // BrewDog, Station Road
  "#102232": {
    url: "/models/up_318026136.glb",
    at: [0.249803, 51.55682],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:BrewDog,_Upminster,_RM14.jpg">Photo</a> by Ewan-M, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Beresfords, Station Road
  "#102230": {
    url: "/models/up_318026129.glb",
    at: [0.249772, 51.55673],
    rotation: 0,
  },
  // Bloomingdoyles, Station Road
  "#102229": {
    url: "/models/up_318026130.glb",
    at: [0.249759, 51.556679],
    rotation: 0,
  },
  // Bairstow Eves, Station Road
  "#102233": {
    url: "/models/up_294299153.glb",
    at: [0.249806, 51.556626],
    rotation: 0,
  },
  // Lilac Cherry, Station Road
  "#102231": {
    url: "/models/up_318026135.glb",
    at: [0.249788, 51.556584],
    rotation: 0,
  },
  // Halifax, Station Road
  "#102228": {
    url: "/models/up_318026134.glb",
    at: [0.249752, 51.556537],
    rotation: 0,
  },
  // Ek Indian, Station Road
  "#102223": {
    url: "/models/up_318026133.glb",
    at: [0.249717, 51.556488],
    rotation: 0,
  },
  // Holland & Barrett, Station Road
  "#102226": {
    url: "/models/up_317010423.glb",
    at: [0.249735, 51.556434],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=377051357850064">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // RSPCA Essex, Havering & Harold Hill Branch, Station Road
  "#102227": {
    url: "/models/up_317010427.glb",
    at: [0.24975, 51.556377],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=377051357850064">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Goodfellas, Station Road
  "#102235": {
    url: "/models/up_317010421.glb",
    at: [0.249829, 51.556378],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=377051357850064">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Two-storey parade, Station Road
  "#102242": {
    url: "/models/up_317010433.glb",
    at: [0.25001, 51.55637],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1232157387587007">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shops below the roof car park, Corbets Tey Road
  "#102215": {
    url: "/models/up_317007131.glb",
    at: [0.249431, 51.555888],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_on_Corbets_Tey_Road,_Upminster_-_geograph.org.uk_-_7947582.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=586966483081346">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Art Deco parade, north block, Corbets Tey Road
  "#102204": {
    url: "/models/up_317007133.glb",
    at: [0.249146, 51.55545],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Art_deco_shops_on_Corbets_Tey_Road,_Upminster_-_geograph.org.uk_-_7947575.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Art_deco_shops_on_Corbets_Tey_Road,_Upminster_-_geograph.org.uk_-_7948838.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_on_Corbets_Tey_Road,_Upminster_-_geograph.org.uk_-_8177294.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=371789388425881">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Art Deco parade, south block, Corbets Tey Road
  "#101902": {
    url: "/models/up_317007132.glb",
    at: [0.2489, 51.554954],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Art_deco_shops_on_Corbets_Tey_Road,_Upminster_-_geograph.org.uk_-_7947575.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Art_deco_shops_on_Corbets_Tey_Road,_Upminster_-_geograph.org.uk_-_7948838.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_on_Corbets_Tey_Road,_Upminster_-_geograph.org.uk_-_8177294.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=112125458148976">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Crumpled Horn, Corbets Tey Road
  "#101889": {
    url: "/models/up_316038850.glb",
    at: [0.248741, 51.554611],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Crumpled_Horn,_Upminster,_RM14.jpg">Photo</a> by Ewan-M, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=445178850596186">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Osteria Due Amici, Corbets Tey Road
  "#101880": {
    url: "/models/up_316038854.glb",
    at: [0.248684, 51.554501],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:ODA_(Osteria_Due_Amici),_Upminster,_RM14.jpg">Photo</a> by Ewan-M, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Uppercut Hair Group, Corbets Tey Road
  "#101874": {
    url: "/models/up_316038851.glb",
    at: [0.248606, 51.554452],
    rotation: 0,
  },
  // Barnardo's, Corbets Tey Road
  "#101871": {
    url: "/models/up_316038841.glb",
    at: [0.248581, 51.554407],
    rotation: 0,
  },
  // Shop, Corbets Tey Road
  "#101867": {
    url: "/models/up_316038852.glb",
    at: [0.24852, 51.554379],
    rotation: 0,
  },
  // Iceland, Corbets Tey Road
  "#101877": {
    url: "/models/up_316038844.glb",
    at: [0.248641, 51.554275],
    rotation: 0,
  },
  // Rainbow Trust, Corbets Tey Road
  "#101862": {
    url: "/models/up_316038847.glb",
    at: [0.248452, 51.554224],
    rotation: 0,
  },
  // Prezzo, Corbets Tey Road
  "#101865": {
    url: "/models/up_316038846.glb",
    at: [0.248483, 51.554155],
    rotation: 0,
  },
  // Richard House, Corbets Tey Road
  "#101863": {
    url: "/models/up_316038848.glb",
    at: [0.248455, 51.554105],
    rotation: 0,
  },
  // Boots, Corbets Tey Road
  "#101866": {
    url: "/models/up_316038842.glb",
    at: [0.248498, 51.554019],
    rotation: 0,
  },
  // Deluxe, Corbets Tey Road
  "#101861": {
    url: "/models/up_316038843.glb",
    at: [0.248347, 51.553975],
    rotation: 0,
  },
  // Papa John's, Corbets Tey Road
  "#101858": {
    url: "/models/up_316038845.glb",
    at: [0.248305, 51.553941],
    rotation: 0,
  },
  // Manhattan Nails & Beauty, Corbets Tey Road
  "#101855": {
    url: "/models/up_316313879.glb",
    at: [0.248275, 51.553869],
    rotation: 0,
  },
  // Domino's, Corbets Tey Road
  "#101857": {
    url: "/models/up_316313871.glb",
    at: [0.248289, 51.553824],
    rotation: 0,
  },
  // Shop, Corbets Tey Road
  "#101852": {
    url: "/models/up_316313878.glb",
    at: [0.248248, 51.553788],
    rotation: 0,
  },
  // Spear Travels, Corbets Tey Road
  "#101845": {
    url: "/models/up_316313881.glb",
    at: [0.248179, 51.553752],
    rotation: 0,
  },
  // S & S Charcoal Grill, Corbets Tey Road
  "#101850": {
    url: "/models/up_316313880.glb",
    at: [0.248215, 51.553707],
    rotation: 0,
  },
  // Stanton & Doran, Corbets Tey Road
  "#101841": {
    url: "/models/up_316313882.glb",
    at: [0.248149, 51.553666],
    rotation: 0,
  },
  // The Original Tour, Corbets Tey Road
  "#101839": {
    url: "/models/up_316313885.glb",
    at: [0.248134, 51.553621],
    rotation: 0,
  },
  // Long curved parade, Corbets Tey Road
  "#101833": {
    url: "/models/up_316313876.glb",
    at: [0.247942, 51.553237],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_on_Corbets_Tey_Road,_Upminster_-_geograph.org.uk_-_8177293.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Bateman News Plus, Corbets Tey Road
  "#101813": {
    url: "/models/up_316450915.glb",
    at: [0.247464, 51.553551],
    rotation: 0,
  },
  // Bar 3 Zero, Corbets Tey Road
  "#101811": {
    url: "/models/up_316450913.glb",
    at: [0.247344, 51.553512],
    rotation: 0,
  },
  // Kalijeera, Corbets Tey Road
  "#101810": {
    url: "/models/up_316450918.glb",
    at: [0.247326, 51.553471],
    rotation: 0,
  },
  // Shop, Corbets Tey Road
  "#101812": {
    url: "/models/up_316450925.glb",
    at: [0.247352, 51.553417],
    rotation: 0,
  },
  // Britannia Pharmacy, Corbets Tey Road
  "#101809": {
    url: "/models/up_316450916.glb",
    at: [0.247322, 51.553374],
    rotation: 0,
  },
  // Shop, Corbets Tey Road
  "#101808": {
    url: "/models/up_316450923.glb",
    at: [0.247268, 51.553316],
    rotation: 0,
  },
  // The Little Pink Co., Corbets Tey Road
  "#101807": {
    url: "/models/up_316444396.glb",
    at: [0.247189, 51.553072],
    rotation: 0,
  },
  // Shop, Corbets Tey Road
  "#101806": {
    url: "/models/up_316444390.glb",
    at: [0.247172, 51.553032],
    rotation: 0,
  },
  // Mandarin Garden, Corbets Tey Road
  "#101803": {
    url: "/models/up_316444393.glb",
    at: [0.247094, 51.552998],
    rotation: 0,
  },
  // New Beijing, Corbets Tey Road
  "#101800": {
    url: "/models/up_316444394.glb",
    at: [0.247078, 51.552949],
    rotation: 0,
  },
  // The Cod Father, Corbets Tey Road
  "#101802": {
    url: "/models/up_316444391.glb",
    at: [0.247085, 51.552906],
    rotation: 0,
  },
  // Tasty Bites, Corbets Tey Road
  "#101799": {
    url: "/models/up_316444392.glb",
    at: [0.24707, 51.552855],
    rotation: 0,
  },
  // Steven Charles, Corbets Tey Road
  "#101804": {
    url: "/models/up_316444395.glb",
    at: [0.2471, 51.552805],
    rotation: 0,
  },
  // St Laurence Church, Corbets Tey Road / St Mary's Lane
  "#102163": {
    url: "/models/up_206649665.glb",
    at: [0.247961, 51.555775],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St_Laurence,_Upminster_2025-01-28.jpg">Photo</a> by Matt Brown, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St_Laurence,_Upminster_from_the_road_2025-01-28.jpg">Photo</a> by Matt Brown, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>',
  },
  // Upminster Windmill, St Mary's Lane
  "#102079": {
    url: "/models/up_856992438.glb",
    at: [0.245132, 51.557919],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Upminster_Windmill_-_2025-01-28.jpg">Photo</a> by Matt Brown, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Upminster_Windmill_2025-01-28.jpg">Photo</a> by Matt Brown, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:London_Borough_of_Havering_-_Upminster_Windmill_-_20220416103250.jpg">Photo</a> by JRennocks, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Upminster_smock_windmill_after_restoration.jpg">Photo</a> by Sludge G, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shenfield, Hutton Road and Shenfield Road (18 buildings, files sh_<OSM way>). OSM
  // outlines; fronts follow 2015+ open photos where there are any and current Street View
  // used as reference only (not redistributed); see tools/blender/shenfield/.
  // Shenfield Station, Hutton Road
  "#34166": {
    url: "/models/sh_121263334.glb",
    at: [0.329744, 51.630787],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Main_entrance,_Shenfield_Railway_Station_-_geograph.org.uk_-_8109567.jpg">Photo</a> by Roger Cornfoot, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Station_-_geograph.org.uk_-_5524142.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Station,_exterior_view_-_geograph.org.uk_-_4815261.jpg">Photo</a> by Dr Neil Clifton, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Pharmacy, white pair and long brick terrace, Hutton Road
  "#34163": {
    url: "/models/sh_135718377.glb",
    at: [0.329654, 51.631169],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_on_Hutton_Road,_Shenfield_-_geograph.org.uk_-_7277729.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Costa corner to Rubl, Hutton Road
  "#34140": {
    url: "/models/sh_135718380.glb",
    at: [0.328568, 51.630832],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Hutton_Road,_Shenfield_-_geograph.org.uk_-_7383941.jpg">Photo</a> by Stephen McKay, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Turret shops, turquoise parade and brick flats, Hutton Road
  "#34115": {
    url: "/models/sh_135718403.glb",
    at: [0.327278, 51.630473],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shopping_parade_on_Hutton_Road_-_geograph.org.uk_-_8109586.jpg">Photo</a> by Roger Cornfoot, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Hutton_Road,_Shenfield_-_geograph.org.uk_-_7383941.jpg">Photo</a> by Stephen McKay, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Springtime_in_Hutton_Road_-_geograph.org.uk_-_4465003.jpg">Photo</a> by Glyn Baker, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Viceroy Parade, Hutton Road
  "#34136": {
    url: "/models/sh_135718378.glb",
    at: [0.328312, 51.63026],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_on_Hutton_Road,_Shenfield_-_geograph.org.uk_-_7663396.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_on_Hutton_Road,_Shenfield_-_geograph.org.uk_-_8429459.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_on_Hutton_Road,_Shenfield_-_geograph.org.uk_-_5526680.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Liquorice,_Shenfield_-_geograph.org.uk_-_7383894.jpg">Photo</a> by Stephen McKay, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Single-storey shops and former bank, Hutton Road
  "#34150": {
    url: "/models/sh_135718379.glb",
    at: [0.329015, 51.630477],
    rotation: 0,
  },
  // Shenfield Library, Friars Avenue
  "#34118": {
    url: "/models/sh_93403953.glb",
    at: [0.32732, 51.629883],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Library_-_geograph.org.uk_-_8109597.jpg">Photo</a> by Roger Cornfoot, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Two-storey shopping parade, Hutton Road
  "#32695": {
    url: "/models/sh_224782550.glb",
    at: [0.323874, 51.629539],
    rotation: 0,
  },
  // No. 66, Hutton Road
  "#32671": {
    url: "/models/sh_224782579.glb",
    at: [0.32324, 51.629364],
    rotation: 0,
  },
  // Nos. 40-62, Hutton Road
  "#32636": {
    url: "/models/sh_226803870.glb",
    at: [0.322421, 51.629433],
    rotation: 0,
  },
  // Terrace with dormers, Hutton Road
  "#32634": {
    url: "/models/sh_224818793.glb",
    at: [0.322325, 51.629057],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_on_Hutton_Road,_Shenfield_-_geograph.org.uk_-_5526222.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_on_Hutton_Road,_Shenfield_-_geograph.org.uk_-_7663388.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shenfield Motors, Hutton Road
  "#32618": {
    url: "/models/sh_224818813.glb",
    at: [0.321985, 51.629221],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:The_Shenfield_Motor_Company_-_geograph.org.uk_-_7663389.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Motors_on_Hutton_Road_-_geograph.org.uk_-_5526221.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Glanthams, Hutton Road
  "#32610": {
    url: "/models/sh_250271730.glb",
    at: [0.321828, 51.62937],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Motors_on_Hutton_Road_-_geograph.org.uk_-_5526221.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shenfield Parish Hall, Hutton Road
  "#32649": {
    url: "/models/sh_182100646.glb",
    at: [0.322723, 51.629417],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Parish_Hall_-_geograph.org.uk_-_8109605.jpg">Photo</a> by Roger Cornfoot, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Friends Meeting House, Hutton Road
  "#34010": {
    url: "/models/sh_182101291.glb",
    at: [0.324516, 51.629143],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Friends_Meeting_House,_Shenfield_-_geograph.org.uk_-_5090686.jpg">Photo</a> by Jim Osley, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shenfield Cycles, Chelmsford Road
  "#32590": {
    url: "/models/sh_227100166.glb",
    at: [0.321475, 51.630486],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1494826405017086">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1286188919726172">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Green Dragon, Shenfield Road
  "#32583": {
    url: "/models/sh_121263594.glb",
    at: [0.321155, 51.630322],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=690959593979599">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1451079602610533">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Choice Homes and Tasty House parade, Shenfield Road
  "#32554": {
    url: "/models/sh_224781726.glb",
    at: [0.320201, 51.630504],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Parade_of_shops_on_Shenfield_Road_-_geograph.org.uk_-_8109608.jpg">Photo</a> by Roger Cornfoot, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Ingatestone High Street (44 buildings, files ig_<OSM way>). OSM outlines; fronts follow
  // 2015+ open photos where there are any and current Street View used as reference only
  // (not redistributed); backs are estimated. See tools/blender/ingatestone/.
  // No. 120, High Street
  "#123890": {
    url: "/models/ig_139781441.glb",
    at: [0.383419, 51.669954],
    rotation: 0,
  },
  // No. 114, High Street
  "#123909": {
    url: "/models/ig_158681161.glb",
    at: [0.383661, 51.670091],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street_(B1002),_Ingatestone_-_geograph.org.uk_-_7277407.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Market Place shelter, Market Place
  "#123975": {
    url: "/models/ig_139794739.glb",
    at: [0.384755, 51.670775],
    rotation: 0,
  },
  // Ingatestone Library, High Street
  "#123823": {
    url: "/models/ig_82134938.glb",
    at: [0.38244, 51.669043],
    rotation: 0,
  },
  // Library House, High Street
  "#123829": {
    url: "/models/ig_139781431.glb",
    at: [0.382508, 51.669157],
    rotation: 0,
  },
  // Ingatestone Post Office, High Street
  "#123837": {
    url: "/models/ig_82134957.glb",
    at: [0.382615, 51.669262],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:George_VI_postbox_on_High_Street_(B1002)_-_geograph.org.uk_-_7277420.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Nicholson's Highland Supplies, High Street
  "#123801": {
    url: "/models/ig_139781478.glb",
    at: [0.38216, 51.66927],
    rotation: 0,
  },
  // United Reformed Church, High Street
  "#123834": {
    url: "/models/ig_139781454.glb",
    at: [0.382576, 51.669707],
    rotation: 0,
  },
  // Meadows Cottages, High Street
  "#123855": {
    url: "/models/ig_139781482.glb",
    at: [0.382886, 51.669443],
    rotation: 0,
  },
  // The Crown, High Street
  "#123875": {
    url: "/models/ig_141008191.glb",
    at: [0.383176, 51.669603],
    rotation: 0,
  },
  // The Manse, High Street
  "#123848": {
    url: "/models/ig_139781464.glb",
    at: [0.38276, 51.669816],
    rotation: 0,
  },
  // Beresfords, High Street
  "#123877": {
    url: "/models/ig_158681159.glb",
    at: [0.383191, 51.669835],
    rotation: 0,
  },
  // Teddys Kitchens and Beresfords annexe, High Street
  "#123882": {
    url: "/models/ig_139781448.glb",
    at: [0.383286, 51.669889],
    rotation: 0,
  },
  // Brick terrace, High Street
  "#123904": {
    url: "/models/ig_139781465.glb",
    at: [0.383593, 51.669861],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street_(B1002),_Ingatestone_-_geograph.org.uk_-_7277407.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Quay Business, High Street
  "#123925": {
    url: "/models/ig_139794751.glb",
    at: [0.383904, 51.669973],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street_(B1002),_Ingatestone_-_geograph.org.uk_-_7277407.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // No. 118, High Street
  "#123898": {
    url: "/models/ig_25886713.glb",
    at: [0.383542, 51.670043],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street_(B1002),_Ingatestone_-_geograph.org.uk_-_7277407.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // No. 116, High Street
  "#123905": {
    url: "/models/ig_158681143.glb",
    at: [0.383616, 51.670067],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street_(B1002),_Ingatestone_-_geograph.org.uk_-_7277407.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // No. 112, High Street
  "#123914": {
    url: "/models/ig_158681160.glb",
    at: [0.383723, 51.670108],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street_(B1002),_Ingatestone_-_geograph.org.uk_-_7277407.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Red-brick building with carriageway, High Street
  "#123917": {
    url: "/models/ig_158681148.glb",
    at: [0.383779, 51.670175],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street_(B1002),_Ingatestone_-_geograph.org.uk_-_7277407.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // White house next to the carriageway, High Street
  "#123921": {
    url: "/models/ig_158681149.glb",
    at: [0.383841, 51.670257],
    rotation: 0,
  },
  // The Bell, High Street
  "#123955": {
    url: "/models/ig_139781455.glb",
    at: [0.384419, 51.670227],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Sign_for_the_Bell,_Ingatestone_-_geograph.org.uk_-_7277406.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Avrohurst, High Street
  "#123964": {
    url: "/models/ig_139781429.glb",
    at: [0.384537, 51.670343],
    rotation: 0,
  },
  // White shops with great tiled roof, High Street
  "#123974": {
    url: "/models/ig_141009803.glb",
    at: [0.384697, 51.670391],
    rotation: 0,
  },
  // Patrick Green, High Street
  "#123994": {
    url: "/models/ig_158681146.glb",
    at: [0.385053, 51.670367],
    rotation: 0,
  },
  // Bridal shop, High Street
  "#123958": {
    url: "/models/ig_158681145.glb",
    at: [0.384459, 51.670566],
    rotation: 0,
  },
  // The Chequers, High Street
  "#123971": {
    url: "/models/ig_139794752.glb",
    at: [0.384666, 51.670866],
    rotation: 0,
  },
  // Pale pink gabled shop, High Street
  "#123989": {
    url: "/models/ig_193342828.glb",
    at: [0.384975, 51.670905],
    rotation: 0,
  },
  // The Warehouse, Market Place
  "#123980": {
    url: "/models/ig_158681152.glb",
    at: [0.384839, 51.671035],
    rotation: 0,
  },
  // Convenience store block, High Street
  "#123995": {
    url: "/models/ig_139781435.glb",
    at: [0.385114, 51.670696],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Convenience_Store_on_High_Street,_Ingatestone_-_geograph.org.uk_-_7674328.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Ingatestone_-_geograph.org.uk_-_7674330.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // The Star, High Street
  "#124002": {
    url: "/models/ig_141009800.glb",
    at: [0.385359, 51.670843],
    rotation: 0,
  },
  // Hair salon by the churchyard, High Street
  "#124010": {
    url: "/models/ig_193342912.glb",
    at: [0.385545, 51.670974],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ingatestone_War_Memorial_and_High_Street_-_geograph.org.uk_-_5400076.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Timbered house, High Street
  "#124007": {
    url: "/models/ig_191925338.glb",
    at: [0.385455, 51.671177],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ingatestone_War_Memorial_and_High_Street_-_geograph.org.uk_-_5400076.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Timbered gable house, High Street
  "#124012": {
    url: "/models/ig_191925380.glb",
    at: [0.385562, 51.671205],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ingatestone_War_Memorial_and_High_Street_-_geograph.org.uk_-_5400076.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Georgian house and shop, High Street
  "#124027": {
    url: "/models/ig_139794748.glb",
    at: [0.386061, 51.671269],
    rotation: 0,
  },
  // Cream Georgian house, High Street
  "#124032": {
    url: "/models/ig_158592235.glb",
    at: [0.38634, 51.671356],
    rotation: 0,
  },
  // Upsticks, High Street
  "#124028": {
    url: "/models/ig_250492592.glb",
    at: [0.386068, 51.671491],
    rotation: 0,
  },
  // White three-storey shop, High Street
  "#124026": {
    url: "/models/ig_250492593.glb",
    at: [0.386049, 51.671574],
    rotation: 0,
  },
  // No. 66, High Street
  "#124030": {
    url: "/models/ig_158592222.glb",
    at: [0.386187, 51.671578],
    rotation: 0,
  },
  // Stocks, High Street
  "#124035": {
    url: "/models/ig_141009802.glb",
    at: [0.386584, 51.67147],
    rotation: 0,
  },
  // Brick shops next to Stocks, High Street
  "#124036": {
    url: "/models/ig_141009801.glb",
    at: [0.386711, 51.671519],
    rotation: 0,
  },
  // The Co-operative Food, Spread Eagle Place, High Street
  "#124040": {
    url: "/models/ig_191901731.glb",
    at: [0.386969, 51.671629],
    rotation: 0,
  },
  // Budgens, High Street
  "#124038": {
    url: "/models/ig_139794753.glb",
    at: [0.386777, 51.671886],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Ingatestone_-_geograph.org.uk_-_8206070.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Ingatestone and Fryerning Community Association, High Street
  "#124060": {
    url: "/models/ig_139794750.glb",
    at: [0.387765, 51.671932],
    rotation: 0,
  },
  // St Edmund and St Mary, High Street
  "#124034": {
    url: "/models/ig_146688147.glb",
    at: [0.38644, 51.670883],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ingatestone,_The_church_of_St_Edmund_and_St._Mary_-_geograph.org.uk_-_4576509.jpg">Photo</a> by Michael Garlick, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ingatestone,_The_church_of_St_Edmund_and_St._Mary_-_geograph.org.uk_-_4576518.jpg">Photo</a> by Michael Garlick, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ingatestone,_The_church_of_St_Edmund_and_St._Mary_-_geograph.org.uk_-_4576529.jpg">Photo</a> by Michael Garlick, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Chipping Ongar High Street (16 buildings, files og_<OSM way>; OSM has few outlines here).
  // Fronts follow 2015+ open photos where there are any and current Street View used as
  // reference only (not redistributed); see tools/blender/ongar/.
  // The Two Brewers, The Borough
  "#100624": {
    url: "/models/og_219294871.glb",
    at: [0.242223, 51.700431],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:The_Two_Brewers,_Ongar_-_geograph.org.uk_-_7276917.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=365387174911877">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Two Brewers outbuildings, The Borough
  "#100629": {
    url: "/models/og_1047442151.glb",
    at: [0.242518, 51.700379],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=365387174911877">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Deli'Mores, High Street
  "#100646": {
    url: "/models/og_1559247684.glb",
    at: [0.24329, 51.701662],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3072829099669533">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Ongar Food and Wine (Londis), High Street
  "#100647": {
    url: "/models/og_1559247683.glb",
    at: [0.243342, 51.701718],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3072829099669533">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // St Martin of Tours, Castle Street
  "#103158": {
    url: "/models/og_144668560.glb",
    at: [0.246422, 51.703809],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St_Martin%27s_Church,_Chipping_Ongar_-_geograph.org.uk_-_4968799.jpg">Photo</a> by Richard Hoare, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // The King's Head, High Street
  "#103123": {
    url: "/models/og_366012305.glb",
    at: [0.245324, 51.704594],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=949326045894774">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=212871360350922">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Former bank opposite the King's Head, High Street
  "#103138": {
    url: "/models/og_366012304.glb",
    at: [0.245791, 51.704751],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=280598813758996">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Sainsbury's, Bansons Lane
  "#100779": {
    url: "/models/og_23390511.glb",
    at: [0.244704, 51.705137],
    rotation: 0,
  },
  // Budworth Hall, High Street
  "#103119": {
    url: "/models/og_990980600.glb",
    at: [0.245166, 51.705361],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Budworth_Hall,_Ongar_-_geograph.org.uk_-_7373732.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Budworth_Hall,_Ongar_-_geograph.org.uk_-_7373756.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1084175502080823">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Chipping Ongar Library, High Street
  "#103136": {
    url: "/models/og_93525290.glb",
    at: [0.245736, 51.705658],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=295341445396072">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Buff-brick office, High Street
  "#103110": {
    url: "/models/og_1584513795.glb",
    at: [0.244862, 51.705955],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1579717772224428">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Retirement apartments at the station corner, High Street
  "#100884": {
    url: "/models/og_1584513791.glb",
    at: [0.24418, 51.708199],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=415118006401957">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Ongar Station, Station Road
  "#100859": {
    url: "/models/og_139733329.glb",
    at: [0.243602, 51.708663],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ongar_Railway_Station_-_geograph.org.uk_-_7276948.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ongar_Railway_Station_-_geograph.org.uk_-_8110034.jpg">Photo</a> by Roger Cornfoot, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Flats north of the station, High Street
  "#103204": {
    url: "/models/og_1584513796.glb",
    at: [0.24497, 51.709488],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2894158170855312">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // White gabled house, High Street
  "#103212": {
    url: "/models/og_1584513799.glb",
    at: [0.245405, 51.710415],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=464172614838830">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Large brick building north of the station, High Street
  "#103223": {
    url: "/models/og_1584513797.glb",
    at: [0.245596, 51.71075],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=464172614838830">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Church of St Edward the Confessor, Market Place
  "#67890": {
    url: "/models/mj_132636515.glb",
    at: [0.180623, 51.579198],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Church_of_St_Edward_the_Confessor,_Romford_-_geograph.org.uk_-_7275261.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St_Edward_the_Confessor_church,_Romford,_Essex,_England.jpg">Photo</a> by Acabashi, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // St Edward the Confessor RC Church, Park End Road
  "#67924": {
    url: "/models/mj_626744874.glb",
    at: [0.182332, 51.581006],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1213040703928300">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // St Andrew's Church, St Andrews Road
  "#63945": {
    url: "/models/mj_546944580.glb",
    at: [0.175557, 51.574314],
    rotation: 0,
  },
  // Havering Town Hall, Main Road
  "#67933": {
    url: "/models/mj_132390491.glb",
    at: [0.183584, 51.581346],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Romford_Town_Hall_-_geograph.org.uk_-_4455142.jpg">Photo</a> by Des Blenkinsopp, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Romford_Town_Hall_-_geograph.org.uk_-_7266248.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Romford_Town_Hall_-_geograph.org.uk_-_7266251.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Havering_Town_Hall_-_geograph.org.uk_-_6392254.jpg">Photo</a> by Stephen McKay, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Romford Central Library, St Edwards Way
  "#67932": {
    url: "/models/mj_93267456.glb",
    at: [0.183532, 51.580761],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Romford_Central_Library_-_geograph.org.uk_-_7266234.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1489265805852943">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2117270328739758">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Queen's Hospital, Rom Valley Way
  "#63735": {
    url: "/models/mj_129582443.glb",
    at: [0.178988, 51.568701],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Queen%27s_Hospital,_Romford_(Geograph_4939896).jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Rear_of_Queen%E2%80%99s_Hospital,_20_January_2021.jpg">Photo</a> by Arem Seven, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Queen%E2%80%99s_Hospital,_20_January_2021.jpg">Photo</a> by Arem Seven, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Brewery shopping centre, Waterloo Road
  "#67635": {
    url: "/models/mj_205819911.glb",
    at: [0.180315, 51.575429],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Romford_Railway_Station_view_of_The_Brewery.jpg">Photo</a> by Acabashi, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=345295800543472">Photo</a> by andymills on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Mercury Mall, Mercury Gardens
  "#67949": {
    url: "/models/mj_132638365.glb",
    at: [0.185965, 51.579132],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:The_Mercury_Mall_6.jpg">Photo</a> by Mx. Granger, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/publicdomain/zero/1.0/">CC0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:The_Mercury_shopping_centre,_Romford_(geograph_5302881).jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Mercury_Gardens_-_Western_Road_Roundabout,_Romford_-_geograph.org.uk_-_5343440.jpg">Photo</a> by Richard Winch, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2149922165452698">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1607942056567791">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Romford Shopping Hall and flats, Market Place
  "#67919": {
    url: "/models/mj_132637872.glb",
    at: [0.182132, 51.579921],
    rotation: 0,
  },
  // Sapphire Ice & Leisure Centre, Western Road
  "#67769": {
    url: "/models/mj_619276431.glb",
    at: [0.185287, 51.577134],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Roundabout_on_Mercury_Gardens_(A1251),_Romford_-_geograph.org.uk_-_7269435.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Romford Magistrates' Court, Main Road
  "#67948": {
    url: "/models/mj_134237108.glb",
    at: [0.185739, 51.581756],
    rotation: 0,
  },
  // Romford Police Station, Main Road
  "#68297": {
    url: "/models/mj_134237109.glb",
    at: [0.186192, 51.58202],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1392556486021540">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Harrow Lodge Leisure Centre, Hornchurch Road
  "#82095": {
    url: "/models/mj_962654977.glb",
    at: [0.206287, 51.562129],
    rotation: 0,
  },
  // Langtons House, Billet Lane
  "#91400": {
    url: "/models/mj_206608389.glb",
    at: [0.217316, 51.565827],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Langtons_House_from_Langtons_Gardens.jpg">Photo</a> by Ben Ryan, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Hornchurch Library, North Street
  "#91533": {
    url: "/models/mj_93267460.glb",
    at: [0.220578, 51.564907],
    rotation: 0,
  },
  // Hornchurch Fire Station, North Street
  "#91531": {
    url: "/models/mj_201092725.glb",
    at: [0.22057, 51.564579],
    rotation: 0,
  },
  // Hornchurch Police Station, Station Lane
  "#90763": {
    url: "/models/mj_790188359.glb",
    at: [0.220026, 51.559142],
    rotation: 0,
  },
  // St George's Health and Wellbeing Hub, Suttons Lane
  "#89406": {
    url: "/models/mj_1197161489.glb",
    at: [0.218806, 51.54875],
    rotation: 0,
  },
  // St Alban RC Church, Langdale Gardens
  "#75003": {
    url: "/models/mj_558026831.glb",
    at: [0.195374, 51.546502],
    rotation: 0,
  },
  // St Mary Mother of God RC Church, Hornchurch Road
  "#77185": {
    url: "/models/mj_688937560.glb",
    at: [0.196953, 51.56479],
    rotation: 0,
  },
  // Holy Cross Church, Hornchurch Road
  "#77119": {
    url: "/models/mj_688932323.glb",
    at: [0.195577, 51.56545],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=781157899554300">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Railway Hotel, Station Lane
  "#89976": {
    url: "/models/mj_559572243.glb",
    at: [0.219153, 51.554714],
    rotation: 0,
  },
  // Harrow Lodge House, Harrow Lodge Park
  "#82116": {
    url: "/models/mj_733558834.glb",
    at: [0.207023, 51.561464],
    rotation: 0,
  },
  // Fairkytes Arts Centre, Billet Lane
  "#91437": {
    url: "/models/mj_1136006003.glb",
    at: [0.218229, 51.565019],
    rotation: 0,
  },
  // Hornchurch Station, Station Lane
  "#89965": {
    url: "/models/mj_679074249.glb",
    at: [0.219038, 51.554073],
    rotation: 0,
  },
  // Upminster Tithe Barn, Hall Lane
  "#105061": {
    url: "/models/mj_206348902.glb",
    at: [0.256968, 51.566826],
    rotation: 0,
  },
  // Waitrose, St Mary's Lane
  "#104370": {
    url: "/models/mj_292740529.glb",
    at: [0.253091, 51.556235],
    rotation: 0,
  },
  // Upminster Methodist Church, Hall Lane
  "#102532": {
    url: "/models/mj_855193688.glb",
    at: [0.251506, 51.559793],
    rotation: 0,
  },
  // Upminster Baptist Church, Springfield Gardens
  "#101908": {
    url: "/models/mj_855186954.glb",
    at: [0.249179, 51.553304],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Upminster_Baptist_Church_-_geograph.org.uk_-_7540815.jpg">Photo</a> by Jim Osley, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Catholic Church of St Joseph, Champion Road
  "#102139": {
    url: "/models/mj_406039505.glb",
    at: [0.247219, 51.556878],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Upminster_,_St_Joseph_Roman_Catholic_Church_-_geograph.org.uk_-_7540725.jpg">Photo</a> by Jim Osley, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Upminster Library, Corbets Tey Road
  "#102168": {
    url: "/models/mj_93267453.glb",
    at: [0.248144, 51.555141],
    rotation: 0,
  },
  // All Saints' Church, Cranham
  "#105751": {
    url: "/models/mj_562549475.glb",
    at: [0.266156, 51.552278],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:All_Saints_Church,_Cranham_-_geograph.org.uk_-_5402669.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Upminster Bridge Station, Upminster Road
  "#96537": {
    url: "/models/mj_679072544.glb",
    at: [0.235784, 51.558827],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Upminster_Bridge_station_building_2021_1.jpg">Photo</a> by TheFrog001, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/publicdomain/zero/1.0/">CC0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Upminster_Bridge_station_building_2021_2.jpg">Photo</a> by TheFrog001, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/publicdomain/zero/1.0/">CC0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Upminster_Bridge_station_building_2021_3.jpg">Photo</a> by TheFrog001, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/publicdomain/zero/1.0/">CC0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Upminster_Bridge_station_building_2021_4.jpg">Photo</a> by TheFrog001, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/publicdomain/zero/1.0/">CC0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Upminster_Bridge_Station_-_geograph.org.uk_-_7349600.jpg">Photo</a> by N Chadwick, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Upminster_Bridge_Station_-_geograph.org.uk_-_7349603.jpg">Photo</a> by N Chadwick, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // New Windmill Hall, St Mary's Lane
  "#102083": {
    url: "/models/mj_321648605.glb",
    at: [0.245332, 51.556254],
    rotation: 0,
  },
  // St Luke's Church, Front Lane, Cranham
  "#108378": {
    url: "/models/mj_321514552.glb",
    at: [0.267688, 51.567474],
    rotation: 0,
  },
  // St Mary the Virgin, Shenfield
  "#32736": {
    url: "/models/mj_147863007.glb",
    at: [0.318568, 51.632065],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St_Mary_the_Virgin_Church,_Shenfield_-_geograph.org.uk_-_5395412.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St_Mary_the_Virgin_Church,_Shenfield_-_geograph.org.uk_-_5396742.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St_Mary%27s_Church,_Shenfield_-_geograph.org.uk_-_7808469.jpg">Photo</a> by Des Blenkinsopp, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St_Mary,_Shenfield,_May_2021_01.jpg">Photo</a> by Poliphilo, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/publicdomain/zero/1.0/">CC0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St_Mary,_Shenfield,_May_2021_02.jpg">Photo</a> by Poliphilo, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/publicdomain/zero/1.0/">CC0</a>',
  },
  // Hutton and Shenfield Union Church, Roundwood Avenue
  "#33947": {
    url: "/models/mj_914443185.glb",
    at: [0.32969, 51.625669],
    rotation: 0,
  },
  // Nuffield Health Brentwood Hospital, Shenfield Road
  "#242": {
    url: "/models/mj_170991726.glb",
    at: [0.312881, 51.623283],
    rotation: 0,
  },
  // Hutton Poplars Hall, Poplar Drive
  "#38027": {
    url: "/models/mj_241223849.glb",
    at: [0.339926, 51.633845],
    rotation: 0,
  },
  // Mount Avenue Banqueting Suite, Mount Avenue
  "#36026": {
    url: "/models/mj_201769495.glb",
    at: [0.332456, 51.631014],
    rotation: 0,
  },
  // The Burrows Building, Rayleigh Road
  "#36019": {
    url: "/models/mj_201769472.glb",
    at: [0.332238, 51.631364],
    rotation: 0,
  },
  // The Hutton Junction, Rayleigh Road
  "#36350": {
    url: "/models/mj_180489665.glb",
    at: [0.333105, 51.631755],
    rotation: 0,
  },
  // Herrington House School, Mount Avenue
  "#36017": {
    url: "/models/mj_201769537.glb",
    at: [0.332185, 51.631119],
    rotation: 0,
  },
  // Booths Court, Hutton
  "#38021": {
    url: "/models/mj_241223844.glb",
    at: [0.339318, 51.633334],
    rotation: 0,
  },
  // Ingatestone Hall, Hall Lane
  "#124833": {
    url: "/models/mj_82135100.glb",
    at: [0.390293, 51.661443],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ingatestone_Hall_(geograph_4577825).jpg">Photo</a> by Michael Garlick, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ingatestone_Hall_(geograph_4577861).jpg">Photo</a> by Michael Garlick, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ingatestone_Hall_-_geograph.org.uk_-_4578042.jpg">Photo</a> by Michael Garlick, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ingatestone_Hall;_south_aspect_(geograph_4578050).jpg">Photo</a> by Michael Garlick, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ingatestone_Hall-_Detail_of_brickwork_and_windows_(geograph_4577844).jpg">Photo</a> by Michael Garlick, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Ingatestone Hall gatehouse and cottages, Hall Lane
  "#124826": {
    url: "/models/mj_82135104.glb",
    at: [0.389223, 51.661573],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:In_the_Outer_Court_at_Ingatestone_Hall_-_geograph.org.uk_-_8174711.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:The_Tudor_gatehouse_at_Ingatestone_Hall_-_geograph.org.uk_-_8174633.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ingatestone_Hall_clock_tower_-_geograph.org.uk_-_4577803.jpg">Photo</a> by Michael Garlick, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ingatestone_Hall_clock_tower_-_geograph.org.uk_-_4577837.jpg">Photo</a> by Michael Garlick, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // St Mary the Virgin, Fryerning
  "#122264": {
    url: "/models/mj_144047266.glb",
    at: [0.368345, 51.675899],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Fryerning,_St._Mary%27s_Church_-_geograph.org.uk_-_6260205.jpg">Photo</a> by Michael Garlick, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Fryerning,_St._Mary%27s_Church,_Brick_tower_1_-_geograph.org.uk_-_6260208.jpg">Photo</a> by Michael Garlick, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Fryerning,_St._Mary%27s_Church,_Brick_tower_2_-_geograph.org.uk_-_6260237.jpg">Photo</a> by Michael Garlick, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Fryerning,_St._Mary%27s_Church,_South_western_aspect_-_geograph.org.uk_-_6260223.jpg">Photo</a> by Michael Garlick, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Essex_-_Church_of_St_Mary_the_Virgin,_Fryerning_-_2025-09-12_16-50-36_001.jpg">Photo</a> by Alfterfoto, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // St Mary, Buttsbury
  "#127680": {
    url: "/models/mj_145466842.glb",
    at: [0.404319, 51.661735],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St_Mary%27s_Church,_Buttsbury_-_geograph.org.uk_-_5393045.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St_Mary%27s_Church,_Buttsbury_-_geograph.org.uk_-_5393048.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St_Mary%27s_Church,_Buttsbury_seen_across_the_River_Wid_-_geograph.org.uk_-_5393064.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St_Mary%27s,_Buttsbury_-_geograph.org.uk_-_4518238.jpg">Photo</a> by Chris Morgan, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Ingatestone Railway Station
  "#123764": {
    url: "/models/mj_139785952.glb",
    at: [0.384175, 51.667056],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:2023_at_Ingatestone_station_-_chimneys.JPG">Photo</a> by Geof Sheppard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:2023_at_Ingatestone_station_-_platform_2.JPG">Photo</a> by Geof Sheppard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Ingatestone Elim Church, High Street
  "#123223": {
    url: "/models/mj_141009299.glb",
    at: [0.381075, 51.668835],
    rotation: 0,
  },
  // Ingatestone Fire Station, High Street
  "#123213": {
    url: "/models/mj_141009301.glb",
    at: [0.380995, 51.668706],
    rotation: 0,
  },
  // St John and St Erconwald, Roman Road
  "#122723": {
    url: "/models/mj_82135020.glb",
    at: [0.374958, 51.664591],
    rotation: 0,
  },
  // Fryerning Hall, Blackmore Road
  "#122292": {
    url: "/models/mj_275310723.glb",
    at: [0.369492, 51.676521],
    rotation: 0,
  },
  // Fryerning Parish Rooms, Mill Green Road
  "#122302": {
    url: "/models/mj_193402162.glb",
    at: [0.371093, 51.677566],
    rotation: 0,
  },
  // Ongar Leisure Centre, Fyfield Road
  "#143196": {
    url: "/models/mj_1053139349.glb",
    at: [0.248319, 51.715866],
    rotation: 0,
  },
  // Ongar Business Centre, The Gables
  "#143183": {
    url: "/models/mj_1053139346.glb",
    at: [0.247726, 51.715566],
    rotation: 0,
  },
  // Ongar War Memorial Medical Centre, Fyfield Road
  "#143119": {
    url: "/models/mj_1090601708.glb",
    at: [0.245714, 51.716302],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ongar_War_Memorial_Medical_Centre_-_geograph.org.uk_-_5505492.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ongar_War_Memorial_Medical_Centre_-_geograph.org.uk_-_7005838.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ongar_War_Memorial_Medical_Centre_-_geograph.org.uk_-_7005839.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ongar_War_memorial_Medical_Centre_-_geograph.org.uk_-_6475390.jpg">Photo</a> by Glyn Baker, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Mulberry House, High Ongar
  "#107296": {
    url: "/models/mj_222580046.glb",
    at: [0.259311, 51.712066],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Mulberry_House_Hotel_-_geograph.org.uk_-_5932597.jpg">Photo</a> by Chris Heaton, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Warley HQ, Eagle Way
  "#27870": {
    url: "/models/mj_166492603.glb",
    at: [0.299997, 51.599184],
    rotation: 0,
  },
  // St Peter's Church, South Weald
  "#22931": {
    url: "/models/mj_147077329.glb",
    at: [0.268445, 51.621705],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St._Peter%27s_Church,_South_Weald_-_geograph.org.uk_-_4677633.jpg">Photo</a> by Geographer, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St._Peter%27s_Church,_South_Weald_-_geograph.org.uk_-_4677681.jpg">Photo</a> by Geographer, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St._Peter%27s_Church,_South_Weald_-_geograph.org.uk_-_4677929.jpg">Photo</a> by Geographer, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:South_Weald_Church_-_geograph.org.uk_-_5539407.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Christ Church, Warley
  "#27963": {
    url: "/models/mj_148522808.glb",
    at: [0.295428, 51.603608],
    rotation: 0,
  },
  // Essex Regiment Chapel, Warley
  "#27864": {
    url: "/models/mj_156974580.glb",
    at: [0.297733, 51.599074],
    rotation: 0,
  },
  // All Saints Church, Hutton
  "#41599": {
    url: "/models/mj_122723622.glb",
    at: [0.360861, 51.624119],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:All_Saints_Church,_Hutton_-_geograph.org.uk_-_4685919.jpg">Photo</a> by Geographer, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:All_Saints_Church,_Hutton_-_geograph.org.uk_-_4685921.jpg">Photo</a> by Geographer, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:All_Saints%27_church,_Hutton_-_geograph.org.uk_-_4518606.jpg">Photo</a> by Chris Morgan, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // St Peter's Church, Hutton
  "#39798": {
    url: "/models/mj_148527915.glb",
    at: [0.350087, 51.633385],
    rotation: 0,
  },
  // Central Park Leisure Centre, Harold Hill
  "#17022": {
    url: "/models/mj_262524154.glb",
    at: [0.22421, 51.607883],
    rotation: 0,
  },
  // Harold Hill Library
  "#14358": {
    url: "/models/mj_1540857502.glb",
    at: [0.219598, 51.606437],
    rotation: 0,
  },
  // Harold Wood Station
  "#18443": {
    url: "/models/mj_132535061.glb",
    at: [0.232854, 51.592833],
    rotation: 0,
  },
  // St Peter's Church, Harold Wood
  "#18279": {
    url: "/models/mj_881280435.glb",
    at: [0.233978, 51.590359],
    rotation: 0,
  },
  // St George's Church, Harold Hill
  "#14362": {
    url: "/models/mj_772430679.glb",
    at: [0.219701, 51.605625],
    rotation: 0,
  },
  // Tesco Extra, Harold Wood
  "#13755": {
    url: "/models/mj_160272330.glb",
    at: [0.218589, 51.593694],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Tesco_Extra_superstore,_Harold_Wood_-_geograph.org.uk_-_5443080.jpg">Photo</a> by David Smith, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Tesco_superstore_car_park,_Harold_Wood_-_geograph.org.uk_-_5443083.jpg">Photo</a> by David Smith, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Shop and white houses by St Helen's, High Street
  "#100695": {
    url: "/models/og2_100695.glb",
    at: [0.244591, 51.702886],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=367461114683846">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // best-one convenience store, High Street
  "#100699": {
    url: "/models/og2_100699.glb",
    at: [0.244673, 51.703266],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=316812406466133">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Cock Tavern and shops, High Street
  "#100700": {
    url: "/models/og2_100700.glb",
    at: [0.244712, 51.703092],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=505631677519244">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Bansons Way flats, Bansons Way
  "#100751": {
    url: "/models/og2_100751.glb",
    at: [0.243436, 51.707516],
    rotation: 0,
  },
  // Brick yard offices, Bansons Yard
  "#100762": {
    url: "/models/og2_100762.glb",
    at: [0.244038, 51.706072],
    rotation: 0,
  },
  // Low building behind the yard wall, Bansons Yard
  "#100767": {
    url: "/models/og2_100767.glb",
    at: [0.244218, 51.706657],
    rotation: 0,
  },
  // Trolley shelter at Sainsbury's, Bansons Lane
  "#100769": {
    url: "/models/og2_100769.glb",
    at: [0.244329, 51.705231],
    rotation: 0,
  },
  // Ongar Telephone Exchange, Bansons Lane
  "#100771": {
    url: "/models/og2_100771.glb",
    at: [0.244372, 51.705717],
    rotation: 0,
  },
  // Low brown-brick yard building, Bansons Yard
  "#100772": {
    url: "/models/og2_100772.glb",
    at: [0.244386, 51.706509],
    rotation: 0,
  },
  // Car-park building, Bansons Way car park
  "#100773": {
    url: "/models/og2_100773.glb",
    at: [0.244408, 51.707115],
    rotation: 0,
  },
  // Timber-clad yard building, Bansons Yard
  "#100775": {
    url: "/models/og2_100775.glb",
    at: [0.244538, 51.706071],
    rotation: 0,
  },
  // White Georgian house and red-brick corner building, High Street
  "#102995": {
    url: "/models/og2_102995.glb",
    at: [0.245489, 51.70323],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:High_Street,_Chipping_Ongar_-_geograph.org.uk_-_5379510.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=468158434255714">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Cream three-storey block with blue doors, High Street
  "#103108": {
    url: "/models/og2_103108.glb",
    at: [0.244804, 51.706503],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1724647514404197">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1690494541159835">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // White building with green cafe front, High Street
  "#103109": {
    url: "/models/og2_103109.glb",
    at: [0.244837, 51.70676],
    rotation: 0,
  },
  // Pair of brown-brick villas, High Street
  "#103111": {
    url: "/models/og2_103111.glb",
    at: [0.24492, 51.706299],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=179467947400319">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Cream building behind the King's Head, High Street
  "#103112": {
    url: "/models/og2_103112.glb",
    at: [0.244949, 51.704769],
    rotation: 0,
  },
  // Old brick hall and yard offices, High Street
  "#103113": {
    url: "/models/og2_103113.glb",
    at: [0.244963, 51.706125],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=957671604974296">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Public toilets, High Street
  "#103116": {
    url: "/models/og2_103116.glb",
    at: [0.245105, 51.705861],
    rotation: 0,
  },
  // Brown-brick gabled building, High Street
  "#103124": {
    url: "/models/og2_103124.glb",
    at: [0.245324, 51.704848],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=131402972315516">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Three timbered gables, High Street
  "#103125": {
    url: "/models/og2_103125.glb",
    at: [0.245341, 51.703986],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ongar_High_Street_-_geograph.org.uk_-_6244151.jpg">Photo</a> by Malc McDonald, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=308264990922317">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Brick and stucco house, white shop and gabled shop, High Street
  "#103128": {
    url: "/models/og2_103128.glb",
    at: [0.245378, 51.704263],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ongar_High_Street_-_geograph.org.uk_-_6244151.jpg">Photo</a> by Malc McDonald, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=496723574797474">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=467086434371044">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Cream timber-framed row, High Street
  "#103129": {
    url: "/models/og2_103129.glb",
    at: [0.245413, 51.705084],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=900600054119319">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=875198856541627">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Well Pharmacy and shops, High Street
  "#103137": {
    url: "/models/og2_103137.glb",
    at: [0.245778, 51.705143],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=900600054119319">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=317347269965104">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Small white building behind the pharmacy, High Street
  "#103145": {
    url: "/models/og2_103145.glb",
    at: [0.245985, 51.705222],
    rotation: 0,
  },
  // Ingrave House, Ingrave Road
  "#281": {
    url: "/models/bc_281.glb",
    at: [0.305743, 51.620485],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=492907558807976">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Culvers Yard flats, William Hunter Way
  "#630": {
    url: "/models/bc_630.glb",
    at: [0.303884, 51.621256],
    rotation: 0,
  },
  // Flat-roofed shops, Ingrave Road
  "#642": {
    url: "/models/bc_642.glb",
    at: [0.305771, 51.620818],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=476214526921879">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Corner flats with The Nails Story, William Hunter Way
  "#1746": {
    url: "/models/bc_1746.glb",
    at: [0.304131, 51.621364],
    rotation: 0,
  },
  // North Ashton house, Alfred Road
  "#1683": {
    url: "/models/bc_1683.glb",
    at: [0.303672, 51.61968],
    rotation: 0,
  },
  // White and grey pair, Alfred Road
  "#284": {
    url: "/models/bc_284.glb",
    at: [0.303708, 51.619633],
    rotation: 0,
  },
  // Brentwood Cathedral Hall, Ingrave Road
  "#211": {
    url: "/models/bc_211.glb",
    at: [0.306133, 51.619946],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Brentwood_Cathedral_Hall_-_geograph.org.uk_-_7827013.jpg">Photo</a> by Des Blenkinsopp, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=958443694907223">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Clergy House, Ingrave Road
  "#213": {
    url: "/models/bc_213.glb",
    at: [0.30603, 51.61972],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Brentwood_Cathedral_Hall_-_geograph.org.uk_-_7827013.jpg">Photo</a> by Des Blenkinsopp, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // West terrace, Alfred Road
  "#198": {
    url: "/models/bc_198.glb",
    at: [0.303518, 51.619355],
    rotation: 0,
  },
  // East terrace, Alfred Road
  "#208": {
    url: "/models/bc_208.glb",
    at: [0.304029, 51.619164],
    rotation: 0,
  },
  // Cathedral House, Ingrave Road
  "#210": {
    url: "/models/bc_210.glb",
    at: [0.30614, 51.619411],
    rotation: 0,
  },
  // 4-6 Alfred Road, Alfred Road
  "#206": {
    url: "/models/bc_206.glb",
    at: [0.303833, 51.61904],
    rotation: 0,
  },
  // Brentwood School chapel, Ingrave Road
  "#245": {
    url: "/models/bc_245.glb",
    at: [0.306865, 51.620177],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1900522843429216">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // 100 William Hunter Way, William Hunter Way
  "#389": {
    url: "/models/bc_389.glb",
    at: [0.302075, 51.620768],
    rotation: 0,
  },
  // Academy House, Ongar Road
  "#583": {
    url: "/models/bc_583.glb",
    at: [0.305475, 51.621918],
    rotation: 0,
  },
  // Roden House, Shenfield Road
  "#241": {
    url: "/models/bc_241.glb",
    at: [0.306647, 51.621381],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ingrave_Road,_Brentwood_-_geograph.org.uk_-_7827026.jpg">Photo</a> by Des Blenkinsopp, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2455470658168162">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // H2O Aquatics, Ongar Road
  "#847": {
    url: "/models/bc_847.glb",
    at: [0.305357, 51.622028],
    rotation: 0,
  },
  // Corner shop, the pink parachute, Ongar Road
  "#849": {
    url: "/models/bc_849.glb",
    at: [0.304631, 51.622129],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ongar_Road_at_the_junction_of_William_Hunter_Way_-_geograph.org.uk_-_6162849.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1282456590223941">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // 98 Queen's Road, Queen's Road
  "#1027": {
    url: "/models/bc_1027.glb",
    at: [0.305862, 51.619079],
    rotation: 0,
  },
  // Ongar Road Dental Surgery, Ongar Road
  "#848": {
    url: "/models/bc_848.glb",
    at: [0.304562, 51.622185],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3931197190466546">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Ashton, Brentwood School
  "#243": {
    url: "/models/bc_243.glb",
    at: [0.307198, 51.620277],
    rotation: 0,
  },
  // Old outbuilding, off Alfred Road
  "#207": {
    url: "/models/bc_207.glb",
    at: [0.303747, 51.618833],
    rotation: 0,
  },
  // Old school building, Queen's Road
  "#214": {
    url: "/models/bc_214.glb",
    at: [0.306327, 51.619137],
    rotation: 0,
  },
  // Terraced house 15 of 15, North Road Avenue
  "#1117": {
    url: "/models/bc_1117.glb",
    at: [0.301908, 51.621293],
    rotation: 0,
  },
  // Mitre House, Shenfield Road
  "#240": {
    url: "/models/bc_240.glb",
    at: [0.307057, 51.621378],
    rotation: 0,
  },
  // The Spread Eagle, Queen Street
  "#617": {
    url: "/models/bc_617.glb",
    at: [0.304602, 51.61868],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Spread_Eagle,_Queen_St,_Brentwood_-_geograph.org.uk_-_5534553.jpg">Photo</a> by Robert Eva, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Wall_art_and_flowers_at_the_Spread_Eagle,_Brentwood_-_geograph.org.uk_-_5534549.jpg">Photo</a> by Robert Eva, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Old shops, 7 Coptfold Road, Coptfold Road
  "#204": {
    url: "/models/bc_204.glb",
    at: [0.303964, 51.618705],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Old_Shops,_Coptfold_Road_-_geograph.org.uk_-_7826962.jpg">Photo</a> by Des Blenkinsopp, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Terraced house 14 of 15, North Road Avenue
  "#1116": {
    url: "/models/bc_1116.glb",
    at: [0.301898, 51.621328],
    rotation: 0,
  },
  // Terraced house 13 of 15, North Road Avenue
  "#1115": {
    url: "/models/bc_1115.glb",
    at: [0.301886, 51.621364],
    rotation: 0,
  },
  // Sixth-form block, Brentwood School
  "#249": {
    url: "/models/bc_249.glb",
    at: [0.30735, 51.621075],
    rotation: 0,
  },
  // Terraced house 12 of 15, North Road Avenue
  "#1114": {
    url: "/models/bc_1114.glb",
    at: [0.301876, 51.621399],
    rotation: 0,
  },
  // Terraced house 11 of 15, North Road Avenue
  "#1113": {
    url: "/models/bc_1113.glb",
    at: [0.301866, 51.621434],
    rotation: 0,
  },
  // Terraced house 10 of 15, North Road Avenue
  "#1112": {
    url: "/models/bc_1112.glb",
    at: [0.301854, 51.62147],
    rotation: 0,
  },
  // Memorial Hall, Brentwood School
  "#785": {
    url: "/models/bc_785.glb",
    at: [0.307502, 51.619997],
    rotation: 0,
  },
  // Terraced house 9 of 15, North Road Avenue
  "#1111": {
    url: "/models/bc_1111.glb",
    at: [0.301844, 51.621505],
    rotation: 0,
  },
  // Terraced house 8 of 15, North Road Avenue
  "#1110": {
    url: "/models/bc_1110.glb",
    at: [0.301833, 51.621541],
    rotation: 0,
  },
  // Courage building, Brentwood School
  "#577": {
    url: "/models/bc_577.glb",
    at: [0.307648, 51.620344],
    rotation: 0,
  },
  // Terraced house 7 of 15, North Road Avenue
  "#1109": {
    url: "/models/bc_1109.glb",
    at: [0.301822, 51.621576],
    rotation: 0,
  },
  // Becket House, New Road
  "#200": {
    url: "/models/bc_200.glb",
    at: [0.302363, 51.618993],
    rotation: 0,
  },
  // Terraced house 1 of 10, Coptfold Road
  "#1119": {
    url: "/models/bc_1119.glb",
    at: [0.303936, 51.618525],
    rotation: 0,
  },
  // Terraced house 6 of 15, North Road Avenue
  "#1108": {
    url: "/models/bc_1108.glb",
    at: [0.301812, 51.621612],
    rotation: 0,
  },
  // Terraced house 2 of 10, Coptfold Road
  "#1120": {
    url: "/models/bc_1120.glb",
    at: [0.303878, 51.618508],
    rotation: 0,
  },
  // Terraced house 5 of 15, North Road Avenue
  "#1107": {
    url: "/models/bc_1107.glb",
    at: [0.301801, 51.621647],
    rotation: 0,
  },
  // Coptfold House, Coptfold Road
  "#1766": {
    url: "/models/bc_1766.glb",
    at: [0.303215, 51.618631],
    rotation: 0,
  },
  // Terraced house 3 of 10, Coptfold Road
  "#1121": {
    url: "/models/bc_1121.glb",
    at: [0.303821, 51.618491],
    rotation: 0,
  },
  // Terraced house 4 of 15, North Road Avenue
  "#1106": {
    url: "/models/bc_1106.glb",
    at: [0.301791, 51.621682],
    rotation: 0,
  },
  // Terraced house 4 of 10, Coptfold Road
  "#1122": {
    url: "/models/bc_1122.glb",
    at: [0.303764, 51.618473],
    rotation: 0,
  },
  // Telephone Exchange, Shenfield Road
  "#272": {
    url: "/models/bc_272.glb",
    at: [0.306115, 51.622324],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Group_of_public_buildings_on_Shenfield_Road_-_geograph.org.uk_-_8109616.jpg">Photo</a> by Roger Cornfoot, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Terraced house 3 of 15, North Road Avenue
  "#1105": {
    url: "/models/bc_1105.glb",
    at: [0.301779, 51.621718],
    rotation: 0,
  },
  // Orange-brick teaching block, Brentwood School
  "#248": {
    url: "/models/bc_248.glb",
    at: [0.307826, 51.620783],
    rotation: 0,
  },
  // Terraced house 5 of 10, Coptfold Road
  "#1123": {
    url: "/models/bc_1123.glb",
    at: [0.303707, 51.618456],
    rotation: 0,
  },
  // Terraced house 2 of 15, North Road Avenue
  "#1104": {
    url: "/models/bc_1104.glb",
    at: [0.301769, 51.621753],
    rotation: 0,
  },
  // Terraced house 6 of 10, Coptfold Road
  "#1124": {
    url: "/models/bc_1124.glb",
    at: [0.30365, 51.618439],
    rotation: 0,
  },
  // The Court House, New Road
  "#209": {
    url: "/models/bc_209.glb",
    at: [0.302593, 51.618727],
    rotation: 0,
  },
  // The New Surgery, Shenfield Road
  "#279": {
    url: "/models/bc_279.glb",
    at: [0.30726, 51.621767],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=741780622008070">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1102757771950295">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Yellow-brick pair, Queen's Road
  "#1118": {
    url: "/models/bc_1118.glb",
    at: [0.304022, 51.618383],
    rotation: 0,
  },
  // Terraced house 1 of 15, North Road Avenue
  "#1103": {
    url: "/models/bc_1103.glb",
    at: [0.301757, 51.621789],
    rotation: 0,
  },
  // Pair of houses behind a hedge, Queen's Road
  "#1026": {
    url: "/models/bc_1026.glb",
    at: [0.30605, 51.618572],
    rotation: 0,
  },
  // Terraced house 7 of 10, Coptfold Road
  "#1125": {
    url: "/models/bc_1125.glb",
    at: [0.303592, 51.618421],
    rotation: 0,
  },
  // Brick and grey pair, Queen's Road
  "#407": {
    url: "/models/bc_407.glb",
    at: [0.303902, 51.618349],
    rotation: 0,
  },
  // Terraced house 8 of 10, Coptfold Road
  "#1126": {
    url: "/models/bc_1126.glb",
    at: [0.303535, 51.618404],
    rotation: 0,
  },
  // Victoria Arms, Ongar Road
  "#613": {
    url: "/models/bc_613.glb",
    at: [0.303897, 51.622654],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=524923490678815">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Main school building, Ingrave Road
  "#251": {
    url: "/models/bc_251.glb",
    at: [0.307793, 51.619712],
    rotation: 0,
  },
  // Cunliffe, Brentwood School
  "#244": {
    url: "/models/bc_244.glb",
    at: [0.308023, 51.620374],
    rotation: 0,
  },
  // Terraced house 9 of 10, Coptfold Road
  "#1127": {
    url: "/models/bc_1127.glb",
    at: [0.303477, 51.618386],
    rotation: 0,
  },
  // Terraced house 10 of 10, Coptfold Road
  "#1128": {
    url: "/models/bc_1128.glb",
    at: [0.303415, 51.618367],
    rotation: 0,
  },
  // Timbered-gable house, Shenfield Road
  "#278": {
    url: "/models/bc_278.glb",
    at: [0.307419, 51.62183],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=777159668206700">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1734520810503368">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Brick and weatherboarded pair, Queen's Road
  "#218": {
    url: "/models/bc_218.glb",
    at: [0.303778, 51.618277],
    rotation: 0,
  },
  // Sports hall, Brentwood School
  "#247": {
    url: "/models/bc_247.glb",
    at: [0.307735, 51.621537],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=735160495823586">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // East terrace, South Street
  "#195": {
    url: "/models/bc_195.glb",
    at: [0.30143, 51.619263],
    rotation: 0,
  },
  // Otway House, Ingrave Road
  "#252": {
    url: "/models/bc_252.glb",
    at: [0.307853, 51.619508],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:New_development_opposite_Brentwood_cathedral_-_geograph.org.uk_-_5534584.jpg">Photo</a> by Robert Eva, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Majenta House, Library Hill
  "#201": {
    url: "/models/bc_201.glb",
    at: [0.302748, 51.618415],
    rotation: 0,
  },
  // White weatherboarded house, Shenfield Road
  "#277": {
    url: "/models/bc_277.glb",
    at: [0.307537, 51.621891],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1734520810503368">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1701131567222420">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // 52-54 Queen's Road, Queen's Road
  "#220": {
    url: "/models/bc_220.glb",
    at: [0.30359, 51.618201],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Queens_Road_terrace,_Brentwood_-_geograph.org.uk_-_5534545.jpg">Photo</a> by Robert Eva, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // 26 Coptfold Road and 48 Queen's Road, Coptfold Road
  "#219": {
    url: "/models/bc_219.glb",
    at: [0.303283, 51.618204],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Queens_Road_terrace,_Brentwood_-_geograph.org.uk_-_5534545.jpg">Photo</a> by Robert Eva, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // The Kitchen Express and Serenity Spa, Ongar Road
  "#1723": {
    url: "/models/bc_1723.glb",
    at: [0.304091, 51.622909],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1159017636281354">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // West terrace, South Street
  "#196": {
    url: "/models/bc_196.glb",
    at: [0.301342, 51.61903],
    rotation: 0,
  },
  // Three-storey block, Eastfield Road
  "#236": {
    url: "/models/bc_236.glb",
    at: [0.305171, 51.618036],
    rotation: 0,
  },
  // Queen's building, Brentwood School
  "#250": {
    url: "/models/bc_250.glb",
    at: [0.308349, 51.619845],
    rotation: 0,
  },
  // Yellow-brick pair, Shenfield Road
  "#274": {
    url: "/models/bc_274.glb",
    at: [0.30772, 51.621996],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=778069361572291">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Salon Box and Peter Alexander Carpets, Ongar Road
  "#846": {
    url: "/models/bc_846.glb",
    at: [0.303965, 51.623023],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=733037146375510">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Yellow-brick pair, Shenfield Road
  "#276": {
    url: "/models/bc_276.glb",
    at: [0.307895, 51.622056],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=778069361572291">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Brentwood Ursuline school, Queen's Road and Eastfield Road
  "#408": {
    url: "/models/bc_408.glb",
    at: [0.304554, 51.617869],
    rotation: 0,
  },
  // Convenience store and estate agent, Ongar Road
  "#845": {
    url: "/models/bc_845.glb",
    at: [0.303841, 51.623107],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1159017636281354">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // 42 Coptfold Road pair, Coptfold Road
  "#223": {
    url: "/models/bc_223.glb",
    at: [0.302512, 51.618153],
    rotation: 0,
  },
  // Homehurst House, Shenfield Road
  "#283": {
    url: "/models/bc_283.glb",
    at: [0.306546, 51.622834],
    rotation: 0,
  },
  // Outbuilding behind the shops, The Mews, Romford
  "#67887": {
    url: "/models/ta_67887.glb",
    at: [0.180477, 51.578979],
    rotation: 0,
  },
  // The Better End building, High Street, Romford
  "#64267": {
    url: "/models/ta_64267.glb",
    at: [0.17998, 51.577911],
    rotation: 0,
  },
  // New flats, Angel Way, Romford
  "#64242": {
    url: "/models/ta_64242.glb",
    at: [0.178862, 51.578828],
    rotation: 0,
  },
  // Angel Way car park, Angel Way, Romford
  "#64234": {
    url: "/models/ta_64234.glb",
    at: [0.178346, 51.578267],
    rotation: 0,
  },
  // Church House, Market Place, Romford
  "#67900": {
    url: "/models/ta_67900.glb",
    at: [0.181164, 51.579262],
    rotation: 0,
  },
  // Red-framed kiosk, Angel Way, Romford
  "#64228": {
    url: "/models/ta_64228.glb",
    at: [0.178186, 51.578633],
    rotation: 0,
  },
  // Wykeham Centre, Market Link, Romford
  "#67897": {
    url: "/models/ta_67897.glb",
    at: [0.180948, 51.579405],
    rotation: 0,
  },
  // Shops and flats, Brewery Walk, Brewery Walk, Romford
  "#67630": {
    url: "/models/ta_67630.glb",
    at: [0.180073, 51.577427],
    rotation: 0,
  },
  // New flats and tower, St Edwards Way, Romford
  "#64231": {
    url: "/models/ta_64231.glb",
    at: [0.178308, 51.579213],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1939525063516242">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Brewery flats, The Brewery, Romford
  "#64006": {
    url: "/models/ta_64006.glb",
    at: [0.179402, 51.577416],
    rotation: 0,
  },
  // B&M and Premier Inn, Market Place, Romford
  "#67902": {
    url: "/models/ta_67902.glb",
    at: [0.181302, 51.579566],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Premier_Inn_London_Romford_Town_Centre_Hotel_-_geograph.org.uk_-_7266233.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Walled brick building, Appleton Way, Hornchurch
  "#91239": {
    url: "/models/ta_91239.glb",
    at: [0.2199, 51.561644],
    rotation: 0,
  },
  // Brick shed, car park off Appleton Way, Hornchurch
  "#91223": {
    url: "/models/ta_91223.glb",
    at: [0.219301, 51.562168],
    rotation: 0,
  },
  // Single-storey clinic, Appleton Way, Hornchurch
  "#91240": {
    url: "/models/ta_91240.glb",
    at: [0.219917, 51.561346],
    rotation: 0,
  },
  // 2 Victor Gardens, Victor Gardens, Hornchurch
  "#91206": {
    url: "/models/ta_91206.glb",
    at: [0.218996, 51.561749],
    rotation: 0,
  },
  // School shelter, Langtons School, Hornchurch
  "#91272": {
    url: "/models/ta_91272.glb",
    at: [0.221013, 51.562881],
    rotation: 0,
  },
  // Low L-shaped building, car park off Appleton Way, Hornchurch
  "#91193": {
    url: "/models/ta_91193.glb",
    at: [0.218817, 51.562265],
    rotation: 0,
  },
  // 4 Victor Gardens, Victor Gardens, Hornchurch
  "#91200": {
    url: "/models/ta_91200.glb",
    at: [0.2189, 51.561754],
    rotation: 0,
  },
  // 10 Woodfield Way, Woodfield Way, Hornchurch
  "#91219": {
    url: "/models/ta_91219.glb",
    at: [0.219266, 51.561403],
    rotation: 0,
  },
  // 6 Victor Gardens, Victor Gardens, Hornchurch
  "#91188": {
    url: "/models/ta_91188.glb",
    at: [0.218735, 51.56177],
    rotation: 0,
  },
  // 8 Victor Gardens, Victor Gardens, Hornchurch
  "#91181": {
    url: "/models/ta_91181.glb",
    at: [0.218639, 51.561774],
    rotation: 0,
  },
  // 4 Woodfield Way, Woodfield Way, Hornchurch
  "#91226": {
    url: "/models/ta_91226.glb",
    at: [0.21935, 51.561185],
    rotation: 0,
  },
  // 11 Woodfield Way, Woodfield Way, Hornchurch
  "#91187": {
    url: "/models/ta_91187.glb",
    at: [0.218726, 51.56152],
    rotation: 0,
  },
  // 2 Woodfield Way, Woodfield Way, Hornchurch
  "#91228": {
    url: "/models/ta_91228.glb",
    at: [0.21937, 51.561109],
    rotation: 0,
  },
  // 10 Victor Gardens, Victor Gardens, Hornchurch
  "#91173": {
    url: "/models/ta_91173.glb",
    at: [0.218481, 51.56178],
    rotation: 0,
  },
  // 9 Woodfield Way, Woodfield Way, Hornchurch
  "#91185": {
    url: "/models/ta_91185.glb",
    at: [0.21872, 51.561443],
    rotation: 0,
  },
  // Garden pavilion, Leather Lane, Hornchurch
  "#91202": {
    url: "/models/ta_91202.glb",
    at: [0.218966, 51.563012],
    rotation: 0,
  },
  // 7 Woodfield Way, Woodfield Way, Hornchurch
  "#91190": {
    url: "/models/ta_91190.glb",
    at: [0.218773, 51.561346],
    rotation: 0,
  },
  // School hall, Langtons School, Hornchurch
  "#91291": {
    url: "/models/ta_91291.glb",
    at: [0.221907, 51.562784],
    rotation: 0,
  },
  // 12 Victor Gardens, Victor Gardens, Hornchurch
  "#91163": {
    url: "/models/ta_91163.glb",
    at: [0.218385, 51.561785],
    rotation: 0,
  },
  // Appleton Way flats, Appleton Way, Hornchurch
  "#91242": {
    url: "/models/ta_91242.glb",
    at: [0.219954, 51.560917],
    rotation: 0,
  },
  // Outbuilding, Victor Gardens, Hornchurch
  "#91176": {
    url: "/models/ta_91176.glb",
    at: [0.218549, 51.561482],
    rotation: 0,
  },
  // 5 Woodfield Way, Woodfield Way, Hornchurch
  "#91189": {
    url: "/models/ta_91189.glb",
    at: [0.218767, 51.561269],
    rotation: 0,
  },
  // 1 Victor Gardens, Victor Gardens, Hornchurch
  "#91169": {
    url: "/models/ta_91169.glb",
    at: [0.218436, 51.561523],
    rotation: 0,
  },
  // 3 Woodfield Way, Woodfield Way, Hornchurch
  "#91197": {
    url: "/models/ta_91197.glb",
    at: [0.218839, 51.561177],
    rotation: 0,
  },
  // North Street Halls, North Street, Hornchurch
  "#91265": {
    url: "/models/ta_91265.glb",
    at: [0.220526, 51.563416],
    rotation: 0,
  },
  // 14 Victor Gardens, Victor Gardens, Hornchurch
  "#91151": {
    url: "/models/ta_91151.glb",
    at: [0.218236, 51.561792],
    rotation: 0,
  },
  // Langtons Schools, Westland Avenue, Hornchurch
  "#91282": {
    url: "/models/ta_91282.glb",
    at: [0.221473, 51.563206],
    rotation: 0,
  },
  // Grey-fronted offices and shops, Station Lane, Hornchurch
  "#91277": {
    url: "/models/ta_91277.glb",
    at: [0.221129, 51.560896],
    rotation: 0,
  },
  // Goldsmere Court, Fentiman Way, Hornchurch
  "#91311": {
    url: "/models/ta_91311.glb",
    at: [0.222406, 51.562334],
    rotation: 0,
  },
  // Canopy and shed, off St Mary's Lane, Upminster
  "#102222": {
    url: "/models/ta_102222.glb",
    at: [0.249639, 51.555669],
    rotation: 0,
  },
  // Aldi, St Mary's Lane, Upminster
  "#102182": {
    url: "/models/ta_102182.glb",
    at: [0.248548, 51.556439],
    rotation: 0,
  },
  // Byron Mansions, behind Corbets Tey Road, Upminster
  "#102217": {
    url: "/models/ta_102217.glb",
    at: [0.249481, 51.555397],
    rotation: 0,
  },
  // Brown-brick hall, Corbets Tey Road, Upminster
  "#102178": {
    url: "/models/ta_102178.glb",
    at: [0.248339, 51.55535],
    rotation: 0,
  },
  // Shop beside Aldi, St Mary's Lane, Upminster
  "#102171": {
    url: "/models/ta_102171.glb",
    at: [0.248178, 51.55648],
    rotation: 0,
  },
  // Taxi office and workshop, Wilson Close, Upminster
  "#102195": {
    url: "/models/ta_102195.glb",
    at: [0.248981, 51.556724],
    rotation: 0,
  },
  // Small hut, off Corbets Tey Road, Upminster
  "#102165": {
    url: "/models/ta_102165.glb",
    at: [0.248053, 51.555456],
    rotation: 0,
  },
  // Upminster Junior School, St Mary's Lane, Upminster
  "#102255": {
    url: "/models/ta_102255.glb",
    at: [0.250214, 51.555684],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1240662326686430">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Old school block, Upminster Junior School
  "#102234": {
    url: "/models/ta_102234.glb",
    at: [0.249809, 51.555263],
    rotation: 0,
  },
  // Rear building, behind St Mary's Lane, Upminster
  "#102250": {
    url: "/models/ta_102250.glb",
    at: [0.25012, 51.556461],
    rotation: 0,
  },
  // Co-op Funeralcare, St Mary's Lane, Upminster
  "#102254": {
    url: "/models/ta_102254.glb",
    at: [0.250223, 51.55637],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=468922381740631">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // 151 St Mary's Lane, jewellery shop, St Mary's Lane, Upminster
  "#102266": {
    url: "/models/ta_102266.glb",
    at: [0.250389, 51.556399],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=468922381740631">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Low school building, Upminster Junior School
  "#102274": {
    url: "/models/ta_102274.glb",
    at: [0.250569, 51.555984],
    rotation: 0,
  },
  // Low hall, east, churchyard, Corbets Tey Road, Upminster
  "#102158": {
    url: "/models/ta_102158.glb",
    at: [0.247741, 51.55535],
    rotation: 0,
  },
  // Yin Court, St Mary's Lane, Upminster
  "#102270": {
    url: "/models/ta_102270.glb",
    at: [0.250464, 51.556431],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1724234941277949">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Garages, Wilson Close car park, Upminster
  "#102169": {
    url: "/models/ta_102169.glb",
    at: [0.248161, 51.556831],
    rotation: 0,
  },
  // Coffee Bloom, St Mary's Lane, Upminster
  "#102272": {
    url: "/models/ta_102272.glb",
    at: [0.250542, 51.556406],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=378441167554076">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Panchem Pharmacy, St Mary's Lane, Upminster
  "#102287": {
    url: "/models/ta_102287.glb",
    at: [0.250735, 51.556029],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=619279496087455">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Flats behind the parade, behind Corbets Tey Road, Upminster
  "#101913": {
    url: "/models/ta_101913.glb",
    at: [0.249223, 51.55489],
    rotation: 0,
  },
  // 157 St Mary's Lane, ColourHut, St Mary's Lane, Upminster
  "#102281": {
    url: "/models/ta_102281.glb",
    at: [0.250619, 51.55642],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=619279496087455">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Low hall, west, churchyard, Corbets Tey Road, Upminster
  "#102151": {
    url: "/models/ta_102151.glb",
    at: [0.247535, 51.555377],
    rotation: 0,
  },
  // St Laurence House, off Corbets Tey Road, Upminster
  "#102142": {
    url: "/models/ta_102142.glb",
    at: [0.247299, 51.555736],
    rotation: 0,
  },
  // White three-storey cafe building, St Mary's Lane, Upminster
  "#102291": {
    url: "/models/ta_102291.glb",
    at: [0.250822, 51.556025],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=619279496087455">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // St Joseph's Catholic Primary School, St Mary's Lane, Upminster
  "#102154": {
    url: "/models/ta_102154.glb",
    at: [0.24761, 51.556657],
    rotation: 0,
  },
  // Masala Grill, St Mary's Lane, Upminster
  "#102283": {
    url: "/models/ta_102283.glb",
    at: [0.250689, 51.556434],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=619279496087455">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Public toilets, Corbets Tey Road, Upminster
  "#101843": {
    url: "/models/ta_101843.glb",
    at: [0.248176, 51.554953],
    rotation: 0,
  },
  // Istanbul Barbers, St Mary's Lane, Upminster
  "#102297": {
    url: "/models/ta_102297.glb",
    at: [0.250893, 51.556035],
    rotation: 0,
  },
  // Suprema Bathroom & Tiles, St Mary's Lane, Upminster
  "#102289": {
    url: "/models/ta_102289.glb",
    at: [0.250768, 51.55645],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=451919999846030">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // House with solar panels, off Corbets Tey Road, Upminster
  "#102140": {
    url: "/models/ta_102140.glb",
    at: [0.247225, 51.555449],
    rotation: 0,
  },
  // St Mary's Dental Care, St Mary's Lane, Upminster
  "#102294": {
    url: "/models/ta_102294.glb",
    at: [0.250849, 51.556444],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=451919999846030">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Hi Hao, St Mary's Lane, Upminster
  "#102301": {
    url: "/models/ta_102301.glb",
    at: [0.251, 51.556076],
    rotation: 0,
  },
  // Rear shed, behind Corbets Tey Road, Upminster
  "#101906": {
    url: "/models/ta_101906.glb",
    at: [0.249061, 51.554719],
    rotation: 0,
  },
  // Garden shed, off Wilson Close, Upminster
  "#102186": {
    url: "/models/ta_102186.glb",
    at: [0.24867, 51.557201],
    rotation: 0,
  },
  // Rear shed, off Wilson Close, Upminster
  "#102196": {
    url: "/models/ta_102196.glb",
    at: [0.248985, 51.557231],
    rotation: 0,
  },
  // Natural Balance, St Mary's Lane, Upminster
  "#102298": {
    url: "/models/ta_102298.glb",
    at: [0.250923, 51.556456],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=451919999846030">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shell shop, St Mary's Lane, Upminster
  "#102312": {
    url: "/models/ta_102312.glb",
    at: [0.251134, 51.555881],
    rotation: 0,
  },
  // 167 St Mary's Lane, A Latte of Fun, St Mary's Lane, Upminster
  "#102302": {
    url: "/models/ta_102302.glb",
    at: [0.251002, 51.556446],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=522031919672145">Photo</a> by rskedgell on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shell shop store, St Mary's Lane, Upminster
  "#102314": {
    url: "/models/ta_102314.glb",
    at: [0.251152, 51.55581],
    rotation: 0,
  },
  // Modern classroom, Upminster Junior School
  "#101984": {
    url: "/models/ta_101984.glb",
    at: [0.250383, 51.554914],
    rotation: 0,
  },
  // Pair of houses, Sunnyside Gardens, Upminster
  "#102313": {
    url: "/models/ta_102313.glb",
    at: [0.25115, 51.555688],
    rotation: 0,
  },
  // Rising Sun pub, Ongar Road
  "#612": {
    url: "/models/bp_612.glb",
    at: [0.300748, 51.625184],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1307339267788000">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=738099332514325">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=723326434020314">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1156581742936497">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1435747981073974">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2767844156750356">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Health Heart and Miracles Café block, High Street
  "#144976": {
    url: "/models/bp_new_1.glb",
    at: [0.304056, 51.621054],
    rotation: 0,
  },
  // Re:loved and Leila brasserie, High Street
  "#144977": {
    url: "/models/bp_new_2.glb",
    at: [0.304328, 51.621165],
    rotation: 0,
  },
  // Home Fix Store, High Street
  "#144978": {
    url: "/models/bp_new_3.glb",
    at: [0.304578, 51.621225],
    rotation: 0,
  },
  // Timpson, former bike shop and Claire's Nails, High Street
  "#144979": {
    url: "/models/bp_new_4.glb",
    at: [0.302206, 51.620472],
    rotation: 0,
  },
  // Heart of Gold and Yorkshire Building Society, High Street
  "#144980": {
    url: "/models/bp_new_5.glb",
    at: [0.302381, 51.620533],
    rotation: 0,
  },
  // Former Edinburgh Woollen Mill, High Street
  "#144981": {
    url: "/models/bp_new_6.glb",
    at: [0.302506, 51.6205],
    rotation: 0,
  },
  // Garden of Eden, Mr Shish and Midpoint Café Bistro, High Street
  "#144982": {
    url: "/models/bp_new_7.glb",
    at: [0.29897, 51.619702],
    rotation: 0,
  },
  // Pair of houses behind the trees, High Street
  "#144983": {
    url: "/models/bp_new_8.glb",
    at: [0.295035, 51.618871],
    rotation: 0,
  },
  // 143-149 High Street
  "#144984": {
    url: "/models/bp_new_9.glb",
    at: [0.297148, 51.619293],
    rotation: 0,
  },
  // Taste of India and Balti House, High Street and Hart Street
  "#144985": {
    url: "/models/bp_new_10.glb",
    at: [0.298252, 51.619277],
    rotation: 0,
  },
  // New Lemongrass and Roosters Piri Piri, High Street
  "#144986": {
    url: "/models/bp_new_11.glb",
    at: [0.298434, 51.619294],
    rotation: 0,
  },
  // Saint Francis Hospice shop, High Street
  "#144987": {
    url: "/models/bp_new_12.glb",
    at: [0.300916, 51.619867],
    rotation: 0,
  },
  // Las Tapas and Gadget Guru, High Street
  "#144988": {
    url: "/models/bp_new_13.glb",
    at: [0.301045, 51.619898],
    rotation: 0,
  },
  // Whittakers and Creatures Great & Small, High Street
  "#144989": {
    url: "/models/bp_new_14.glb",
    at: [0.301208, 51.619924],
    rotation: 0,
  },
  // Playroom building, High Street
  "#144990": {
    url: "/models/bp_new_15.glb",
    at: [0.302564, 51.620179],
    rotation: 0,
  },
  // Holland & Barrett and Bonds, High Street
  "#144991": {
    url: "/models/bp_new_16.glb",
    at: [0.302787, 51.620226],
    rotation: 0,
  },
  // Starbucks, Boots Hearingcare and British Heart Foundation, High Street
  "#144992": {
    url: "/models/bp_new_17.glb",
    at: [0.302931, 51.620247],
    rotation: 0,
  },
  // The Dairyman, High Street
  "#144993": {
    url: "/models/bp_new_18.glb",
    at: [0.304573, 51.620617],
    rotation: 0,
  },
  // Khoya and dental practice, High Street
  "#144994": {
    url: "/models/bp_new_19.glb",
    at: [0.304177, 51.620619],
    rotation: 0,
  },
  // Toni & Guy, Vision Express and The Bowl, High Street and Moores Place
  "#144995": {
    url: "/models/bp_new_20.glb",
    at: [0.304086, 51.620439],
    rotation: 0,
  },
  // Wilsons Corner: The Brentwood Kitchen and clock tower
  "#144996": {
    url: "/models/bp_new_tbk.glb",
    at: [0.306156, 51.621075],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Brentwood_High_Street_at_the_junction_of_Ingrave_Road_-_geograph.org.uk_-_5525526.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Ingrave_Road,_Brentwood_-_geograph.org.uk_-_7827026.jpg">Photo</a> by Des Blenkinsopp, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1887147308522441">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Garages behind Clune Court, Shorter Avenue, Shenfield
  "#34020": {
    url: "/models/tb_34020.glb",
    at: [0.324692, 51.630045],
    rotation: 0,
  },
  // Garages behind Clune Court, Shorter Avenue, Shenfield
  "#34007": {
    url: "/models/tb_34007.glb",
    at: [0.324458, 51.629989],
    rotation: 0,
  },
  // Clune Court, 126 Hutton Road, Hutton Road, Shenfield
  "#34023": {
    url: "/models/tb_34023.glb",
    at: [0.324824, 51.629796],
    rotation: 0,
  },
  // Bungalow, Shorter Avenue, Shenfield
  "#34011": {
    url: "/models/tb_34011.glb",
    at: [0.324519, 51.630156],
    rotation: 0,
  },
  // House, Hutton Road, Shenfield
  "#34035": {
    url: "/models/tb_34035.glb",
    at: [0.325178, 51.629887],
    rotation: 0,
  },
  // House, Shorter Avenue, Shenfield
  "#34006": {
    url: "/models/tb_34006.glb",
    at: [0.324455, 51.63026],
    rotation: 0,
  },
  // Mistleigh Court, Shorter Avenue, Shenfield
  "#33999": {
    url: "/models/tb_33999.glb",
    at: [0.324196, 51.629801],
    rotation: 0,
  },
  // House, Hutton Road, Shenfield
  "#34041": {
    url: "/models/tb_34041.glb",
    at: [0.3254, 51.629936],
    rotation: 0,
  },
  // House, Shorter Avenue, Shenfield
  "#34004": {
    url: "/models/tb_34004.glb",
    at: [0.324348, 51.630353],
    rotation: 0,
  },
  // Pair of houses, Shorter Avenue, Shenfield
  "#33991": {
    url: "/models/tb_33991.glb",
    at: [0.324, 51.629966],
    rotation: 0,
  },
  // House, Hutton Road, Shenfield
  "#34048": {
    url: "/models/tb_34048.glb",
    at: [0.325601, 51.629973],
    rotation: 0,
  },
  // House, Margaret Avenue, Shenfield
  "#34018": {
    url: "/models/tb_34018.glb",
    at: [0.324635, 51.630514],
    rotation: 0,
  },
  // House, Margaret Avenue, Shenfield
  "#34024": {
    url: "/models/tb_34024.glb",
    at: [0.324842, 51.630541],
    rotation: 0,
  },
  // House, Shorter Avenue, Shenfield
  "#34001": {
    url: "/models/tb_34001.glb",
    at: [0.324266, 51.630457],
    rotation: 0,
  },
  // House, Shenfield Green, Shenfield
  "#34030": {
    url: "/models/tb_34030.glb",
    at: [0.325035, 51.629402],
    rotation: 0,
  },
  // 134 Hutton Road, Hutton Road, Shenfield
  "#34056": {
    url: "/models/tb_34056.glb",
    at: [0.325789, 51.630033],
    rotation: 0,
  },
  // Pair of houses, Margaret Avenue, Shenfield
  "#34031": {
    url: "/models/tb_34031.glb",
    at: [0.325101, 51.630605],
    rotation: 0,
  },
  // House, Hutton Road, Shenfield
  "#34064": {
    url: "/models/tb_34064.glb",
    at: [0.325975, 51.630075],
    rotation: 0,
  },
  // House, Shenfield Green, Shenfield
  "#34034": {
    url: "/models/tb_34034.glb",
    at: [0.325169, 51.629253],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green_-_geograph.org.uk_-_5397877.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green,_Brentwood_-_geograph.org.uk_-_8017772.jpg">Photo</a> by Malc McDonald, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Pair of houses, Margaret Avenue, Shenfield
  "#34039": {
    url: "/models/tb_34039.glb",
    at: [0.325368, 51.630654],
    rotation: 0,
  },
  // House, Shorter Avenue, Shenfield
  "#33997": {
    url: "/models/tb_33997.glb",
    at: [0.324141, 51.630705],
    rotation: 0,
  },
  // House, Margaret Avenue, Shenfield
  "#34045": {
    url: "/models/tb_34045.glb",
    at: [0.32553, 51.630672],
    rotation: 0,
  },
  // House, Shenfield Green, Shenfield
  "#34065": {
    url: "/models/tb_34065.glb",
    at: [0.326014, 51.629665],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green_-_geograph.org.uk_-_4465019.jpg">Photo</a> by Glyn Baker, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green,_Brentwood_-_geograph.org.uk_-_8017791.jpg">Photo</a> by Malc McDonald, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // House, Shorter Avenue, Shenfield
  "#33996": {
    url: "/models/tb_33996.glb",
    at: [0.32411, 51.630786],
    rotation: 0,
  },
  // House, Hutton Road, Shenfield
  "#34000": {
    url: "/models/tb_34000.glb",
    at: [0.324261, 51.629137],
    rotation: 0,
  },
  // Pair of houses, Margaret Avenue, Shenfield
  "#34051": {
    url: "/models/tb_34051.glb",
    at: [0.325669, 51.630705],
    rotation: 0,
  },
  // Chalet bungalow, Margaret Avenue, Shenfield
  "#34016": {
    url: "/models/tb_34016.glb",
    at: [0.324618, 51.630904],
    rotation: 0,
  },
  // Rebuilt house, Shenfield Green, Shenfield
  "#34036": {
    url: "/models/tb_34036.glb",
    at: [0.325267, 51.629112],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green,_Brentwood_-_geograph.org.uk_-_8017772.jpg">Photo</a> by Malc McDonald, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Bungalow, Margaret Avenue, Shenfield
  "#34022": {
    url: "/models/tb_34022.glb",
    at: [0.324794, 51.630923],
    rotation: 0,
  },
  // House, Margaret Avenue, Shenfield
  "#34028": {
    url: "/models/tb_34028.glb",
    at: [0.324951, 51.630944],
    rotation: 0,
  },
  // Pair of houses, Shenfield Green, Shenfield
  "#34071": {
    url: "/models/tb_34071.glb",
    at: [0.326122, 51.629523],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green_-_geograph.org.uk_-_4465019.jpg">Photo</a> by Glyn Baker, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green,_Brentwood_-_geograph.org.uk_-_8017791.jpg">Photo</a> by Malc McDonald, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // House, Shorter Avenue, Shenfield
  "#33992": {
    url: "/models/tb_33992.glb",
    at: [0.324027, 51.630861],
    rotation: 0,
  },
  // Bungalow, Hutton Road, Shenfield
  "#33995": {
    url: "/models/tb_33995.glb",
    at: [0.32408, 51.629072],
    rotation: 0,
  },
  // House, Shenfield Green, Shenfield
  "#34042": {
    url: "/models/tb_34042.glb",
    at: [0.325449, 51.629069],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green_-_geograph.org.uk_-_5397877.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green,_Brentwood_-_geograph.org.uk_-_8017772.jpg">Photo</a> by Malc McDonald, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Pair of houses, Margaret Avenue, Shenfield
  "#34060": {
    url: "/models/tb_34060.glb",
    at: [0.325834, 51.630754],
    rotation: 0,
  },
  // Rockleigh Court, Hutton Road, Shenfield
  "#34081": {
    url: "/models/tb_34081.glb",
    at: [0.326367, 51.630332],
    rotation: 0,
  },
  // Outbuilding, Hutton Road, Shenfield
  "#34083": {
    url: "/models/tb_34083.glb",
    at: [0.326452, 51.629736],
    rotation: 0,
  },
  // House, Shenfield Green, Shenfield
  "#34047": {
    url: "/models/tb_34047.glb",
    at: [0.325592, 51.629024],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green_-_geograph.org.uk_-_5397877.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green,_Brentwood_-_geograph.org.uk_-_8017772.jpg">Photo</a> by Malc McDonald, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // House, Shenfield Green, Shenfield
  "#34078": {
    url: "/models/tb_34078.glb",
    at: [0.326242, 51.629376],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green_-_geograph.org.uk_-_4465019.jpg">Photo</a> by Glyn Baker, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green,_Brentwood_-_geograph.org.uk_-_8017791.jpg">Photo</a> by Malc McDonald, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Row of bungalows, Margaret Avenue, Shenfield
  "#34038": {
    url: "/models/tb_34038.glb",
    at: [0.325308, 51.631044],
    rotation: 0,
  },
  // House, Shenfield Green, Shenfield
  "#34075": {
    url: "/models/tb_34075.glb",
    at: [0.326194, 51.629261],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green_-_geograph.org.uk_-_4465019.jpg">Photo</a> by Glyn Baker, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green,_Brentwood_-_geograph.org.uk_-_8017791.jpg">Photo</a> by Malc McDonald, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Pair of houses, Shenfield Green, Shenfield
  "#34061": {
    url: "/models/tb_34061.glb",
    at: [0.325892, 51.62906],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green_-_geograph.org.uk_-_5397877.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green,_Brentwood_-_geograph.org.uk_-_8017772.jpg">Photo</a> by Malc McDonald, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Pair of houses, Margaret Avenue, Shenfield
  "#34067": {
    url: "/models/tb_34067.glb",
    at: [0.326079, 51.630812],
    rotation: 0,
  },
  // House, Shenfield Green, Shenfield
  "#34070": {
    url: "/models/tb_34070.glb",
    at: [0.326102, 51.629167],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green_-_geograph.org.uk_-_5397877.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green,_Brentwood_-_geograph.org.uk_-_8017772.jpg">Photo</a> by Malc McDonald, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // House, Hutton Road, Shenfield
  "#34090": {
    url: "/models/tb_34090.glb",
    at: [0.326622, 51.629754],
    rotation: 0,
  },
  // Garage, Shenfield Green, Shenfield
  "#34055": {
    url: "/models/tb_34055.glb",
    at: [0.325787, 51.628899],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shenfield_Green_-_geograph.org.uk_-_5397877.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Garage, Shenfield Green, Shenfield
  "#34017": {
    url: "/models/tb_34017.glb",
    at: [0.324625, 51.628711],
    rotation: 0,
  },
  // House, Hutton Road, Shenfield
  "#34099": {
    url: "/models/tb_34099.glb",
    at: [0.326822, 51.629805],
    rotation: 0,
  },
  // Pair of houses, Margaret Avenue, Shenfield
  "#34079": {
    url: "/models/tb_34079.glb",
    at: [0.326318, 51.630876],
    rotation: 0,
  },
  // House, Friar's Close, Shenfield Green, Shenfield
  "#34027": {
    url: "/models/tb_34027.glb",
    at: [0.324902, 51.628645],
    rotation: 0,
  },
  // Pair of houses, Shorter Avenue, Shenfield
  "#32696": {
    url: "/models/tb_32696.glb",
    at: [0.323879, 51.630143],
    rotation: 0,
  },
  // Bungalow, Shorter Avenue, Shenfield
  "#32693": {
    url: "/models/tb_32693.glb",
    at: [0.323815, 51.630283],
    rotation: 0,
  },
  // Pair of houses, Shorter Avenue, Shenfield
  "#32688": {
    url: "/models/tb_32688.glb",
    at: [0.323721, 51.63041],
    rotation: 0,
  },
  // Garages, Ardleigh Court, Shenfield
  "#32682": {
    url: "/models/tb_32682.glb",
    at: [0.32352, 51.62982],
    rotation: 0,
  },
  // House, Shorter Avenue, Shenfield
  "#32685": {
    url: "/models/tb_32685.glb",
    at: [0.323634, 51.630573],
    rotation: 0,
  },
  // House, Shorter Avenue, Shenfield
  "#32683": {
    url: "/models/tb_32683.glb",
    at: [0.323544, 51.630647],
    rotation: 0,
  },
  // Garages, Ardleigh Court, Shenfield
  "#32674": {
    url: "/models/tb_32674.glb",
    at: [0.323322, 51.630508],
    rotation: 0,
  },
  // Ardleigh Lodge, Ardleigh Court, Shenfield
  "#32668": {
    url: "/models/tb_32668.glb",
    at: [0.323181, 51.629549],
    rotation: 0,
  },
  // House, Shorter Avenue, Shenfield
  "#32679": {
    url: "/models/tb_32679.glb",
    at: [0.323494, 51.630729],
    rotation: 0,
  },
  // House, Shorter Avenue, Shenfield
  "#32700": {
    url: "/models/tb_32700.glb",
    at: [0.323978, 51.630944],
    rotation: 0,
  },
  // Ardleigh Court flats, Ardleigh Court, Shenfield
  "#32659": {
    url: "/models/tb_32659.glb",
    at: [0.32301, 51.62983],
    rotation: 0,
  },
  // Bungalow, Hutton Road, Shenfield
  "#32697": {
    url: "/models/tb_32697.glb",
    at: [0.323886, 51.62903],
    rotation: 0,
  },
  // House, Shorter Avenue, Shenfield
  "#32699": {
    url: "/models/tb_32699.glb",
    at: [0.323964, 51.631019],
    rotation: 0,
  },
  // House, Shorter Avenue, Shenfield
  "#32677": {
    url: "/models/tb_32677.glb",
    at: [0.323447, 51.630818],
    rotation: 0,
  },
  // House, Hutton Road, Shenfield
  "#32687": {
    url: "/models/tb_32687.glb",
    at: [0.323702, 51.629003],
    rotation: 0,
  },
  // Ardleigh Court flats, Ardleigh Court, Shenfield
  "#32651": {
    url: "/models/tb_32651.glb",
    at: [0.322773, 51.630185],
    rotation: 0,
  },
  // House, Hutton Road, Shenfield
  "#32681": {
    url: "/models/tb_32681.glb",
    at: [0.323512, 51.628963],
    rotation: 0,
  },
  // Ardleigh Court flats, Ardleigh Court, Shenfield
  "#32654": {
    url: "/models/tb_32654.glb",
    at: [0.322811, 51.630459],
    rotation: 0,
  },
  // Two-storey block, Ardleigh Court, Shenfield
  "#32646": {
    url: "/models/tb_32646.glb",
    at: [0.32265, 51.629851],
    rotation: 0,
  },
  // 3 Market Place, Market Place, Ingatestone
  "#123951": {
    url: "/models/tb_123951.glb",
    at: [0.384382, 51.67068],
    rotation: 0,
  },
  // Rear building, High Street, Ingatestone
  "#123967": {
    url: "/models/tb_123967.glb",
    at: [0.384618, 51.670265],
    rotation: 0,
  },
  // Rear building, High Street, Ingatestone
  "#123981": {
    url: "/models/tb_123981.glb",
    at: [0.384841, 51.670211],
    rotation: 0,
  },
  // 7 Market Place, Market Place, Ingatestone
  "#123936": {
    url: "/models/tb_123936.glb",
    at: [0.384116, 51.670721],
    rotation: 0,
  },
  // 17-23 The Limes, The Limes, Ingatestone
  "#124005": {
    url: "/models/tb_124005.glb",
    at: [0.385416, 51.670568],
    rotation: 0,
  },
  // Garages, Market Place, Ingatestone
  "#123966": {
    url: "/models/tb_123966.glb",
    at: [0.38459, 51.67104],
    rotation: 0,
  },
  // Chapel House, 13 Market Place, Market Place, Ingatestone
  "#123920": {
    url: "/models/tb_123920.glb",
    at: [0.383782, 51.67081],
    rotation: 0,
  },
  // Garage, The Limes, Ingatestone
  "#123997": {
    url: "/models/tb_123997.glb",
    at: [0.385165, 51.670034],
    rotation: 0,
  },
  // Flats, The Limes, Ingatestone
  "#124011": {
    url: "/models/tb_124011.glb",
    at: [0.385554, 51.670531],
    rotation: 0,
  },
  // Laburnum Cottage, 16 Market Place, Market Place, Ingatestone
  "#123940": {
    url: "/models/tb_123940.glb",
    at: [0.384188, 51.671095],
    rotation: 0,
  },
  // Rear building, High Street, Ingatestone
  "#123986": {
    url: "/models/tb_123986.glb",
    at: [0.384929, 51.671141],
    rotation: 0,
  },
  // Pair of houses, Chapel Croft, Ingatestone
  "#123897": {
    url: "/models/tb_123897.glb",
    at: [0.383526, 51.670605],
    rotation: 0,
  },
  // Flats, The Limes, Ingatestone
  "#124016": {
    url: "/models/tb_124016.glb",
    at: [0.385694, 51.670497],
    rotation: 0,
  },
  // Summerfields flats, Summerfields, Ingatestone
  "#123993": {
    url: "/models/tb_123993.glb",
    at: [0.385036, 51.669867],
    rotation: 0,
  },
  // 4 The Limes, The Limes, Ingatestone
  "#124008": {
    url: "/models/tb_124008.glb",
    at: [0.385461, 51.670005],
    rotation: 0,
  },
  // House, Chapel Croft, Ingatestone
  "#123895": {
    url: "/models/tb_123895.glb",
    at: [0.383472, 51.670828],
    rotation: 0,
  },
  // Stones bar, 1-3 Bell Mead, Bell Mead, Ingatestone
  "#123928": {
    url: "/models/tb_123928.glb",
    at: [0.38394, 51.669868],
    rotation: 0,
  },
  // 41-47 The Limes, The Limes, Ingatestone
  "#124021": {
    url: "/models/tb_124021.glb",
    at: [0.385835, 51.67046],
    rotation: 0,
  },
  // Bakers House, 33-35 Bakers Lane, Bakers Lane, Ingatestone
  "#123932": {
    url: "/models/tb_123932.glb",
    at: [0.384035, 51.671216],
    rotation: 0,
  },
  // House, Chapel Croft, Ingatestone
  "#123899": {
    url: "/models/tb_123899.glb",
    at: [0.383553, 51.670972],
    rotation: 0,
  },
  // 9 Bakers Mews, Bakers Mews, Ingatestone
  "#123962": {
    url: "/models/tb_123962.glb",
    at: [0.384491, 51.671299],
    rotation: 0,
  },
  // 10 Bakers Mews, Bakers Mews, Ingatestone
  "#123954": {
    url: "/models/tb_123954.glb",
    at: [0.384399, 51.671324],
    rotation: 0,
  },
  // Garages, Bakers Lane, Ingatestone
  "#123990": {
    url: "/models/tb_123990.glb",
    at: [0.385003, 51.671292],
    rotation: 0,
  },
  // Garages, The Limes, Ingatestone
  "#124020": {
    url: "/models/tb_124020.glb",
    at: [0.385832, 51.670244],
    rotation: 0,
  },
  // Outbuilding, Star Lane, Ingatestone
  "#124019": {
    url: "/models/tb_124019.glb",
    at: [0.385793, 51.670879],
    rotation: 0,
  },
  // Choughs, 32 Bakers Lane, Bakers Lane, Ingatestone
  "#123919": {
    url: "/models/tb_123919.glb",
    at: [0.383782, 51.671194],
    rotation: 0,
  },
  // 11 Bakers Mews, Bakers Mews, Ingatestone
  "#123948": {
    url: "/models/tb_123948.glb",
    at: [0.384305, 51.671349],
    rotation: 0,
  },
  // Boarded house, Elston Court, Ingatestone
  "#123879": {
    url: "/models/tb_123879.glb",
    at: [0.383226, 51.670279],
    rotation: 0,
  },
  // Summerfields building, Summerfields, Ingatestone
  "#124014": {
    url: "/models/tb_124014.glb",
    at: [0.385657, 51.669922],
    rotation: 0,
  },
  // 12 Bakers Mews, Bakers Mews, Ingatestone
  "#123943": {
    url: "/models/tb_123943.glb",
    at: [0.384213, 51.671375],
    rotation: 0,
  },
  // The New Folly surgery, Bell Mead, Ingatestone
  "#123976": {
    url: "/models/tb_123976.glb",
    at: [0.384777, 51.669624],
    rotation: 0,
  },
  // St Erconwald's, Star Lane, Ingatestone
  "#124025": {
    url: "/models/tb_124025.glb",
    at: [0.385991, 51.670725],
    rotation: 0,
  },
  // 7 Bakers Mews, Bakers Mews, Ingatestone
  "#123984": {
    url: "/models/tb_123984.glb",
    at: [0.384864, 51.671403],
    rotation: 0,
  },
  // 120 High Street, rear building, Elston Court, Ingatestone
  "#123886": {
    url: "/models/tb_123886.glb",
    at: [0.383356, 51.670005],
    rotation: 0,
  },
  // 8 Bakers Mews, Bakers Mews, Ingatestone
  "#123987": {
    url: "/models/tb_123987.glb",
    at: [0.384945, 51.671398],
    rotation: 0,
  },
  // House, Chapel Croft, Ingatestone
  "#123888": {
    url: "/models/tb_123888.glb",
    at: [0.383383, 51.671051],
    rotation: 0,
  },
  // 6 Bakers Mews, Bakers Mews, Ingatestone
  "#123978": {
    url: "/models/tb_123978.glb",
    at: [0.384803, 51.671429],
    rotation: 0,
  },
  // The Old Folly, off High Street, Ingatestone
  "#124029": {
    url: "/models/tb_124029.glb",
    at: [0.386087, 51.67049],
    rotation: 0,
  },
  // House, Chapel Croft, Ingatestone
  "#123880": {
    url: "/models/tb_123880.glb",
    at: [0.383247, 51.670921],
    rotation: 0,
  },
  // 49-59 The Limes, The Limes, Ingatestone
  "#124024": {
    url: "/models/tb_124024.glb",
    at: [0.385945, 51.670084],
    rotation: 0,
  },
  // Garages and sheds, Elston Court, Ingatestone
  "#123864": {
    url: "/models/tb_123864.glb",
    at: [0.383024, 51.670406],
    rotation: 0,
  },
  // House, Bakers Lane, Ingatestone
  "#123924": {
    url: "/models/tb_123924.glb",
    at: [0.383897, 51.671392],
    rotation: 0,
  },
  // Summerfields flats, Summerfields, Ingatestone
  "#124013": {
    url: "/models/tb_124013.glb",
    at: [0.385566, 51.669744],
    rotation: 0,
  },
  // Outbuilding, Market Place, Ingatestone
  "#123910": {
    url: "/models/tb_123910.glb",
    at: [0.383671, 51.671326],
    rotation: 0,
  },
  // Outbuilding, Norton Road, Ingatestone
  "#123871": {
    url: "/models/tb_123871.glb",
    at: [0.38312, 51.67001],
    rotation: 0,
  },
  // Summerfields, low block, Summerfields, Ingatestone
  "#123999": {
    url: "/models/tb_123999.glb",
    at: [0.385197, 51.669529],
    rotation: 0,
  },
  // Garages, Crown Mews, Ingatestone
  "#123903": {
    url: "/models/tb_123903.glb",
    at: [0.383585, 51.669634],
    rotation: 0,
  },
  // 67 High Street, garages, Crown Mews, Ingatestone
  "#123894": {
    url: "/models/tb_123894.glb",
    at: [0.383445, 51.669696],
    rotation: 0,
  },
  // Bakers Lane flats, Bakers Lane, Ingatestone
  "#123956": {
    url: "/models/tb_123956.glb",
    at: [0.38442, 51.6716],
    rotation: 0,
  },
  // Rear building, High Street, Ingatestone
  "#124004": {
    url: "/models/tb_124004.glb",
    at: [0.385415, 51.671484],
    rotation: 0,
  },
  // Garages, Crown Mews, Ingatestone
  "#123941": {
    url: "/models/tb_123941.glb",
    at: [0.384203, 51.669416],
    rotation: 0,
  },
  // House, Chapel Croft, Ingatestone
  "#123846": {
    url: "/models/tb_123846.glb",
    at: [0.382746, 51.670611],
    rotation: 0,
  },
  // Old Market Place, Chapel Croft, Ingatestone
  "#123866": {
    url: "/models/tb_123866.glb",
    at: [0.383031, 51.671201],
    rotation: 0,
  },
  // Terraced house, Crown Mews, Ingatestone
  "#123911": {
    url: "/models/tb_123911.glb",
    at: [0.383674, 51.669448],
    rotation: 0,
  },
  // New house, Crown Mews, Ingatestone
  "#123959": {
    url: "/models/tb_123959.glb",
    at: [0.384464, 51.669309],
    rotation: 0,
  },
  // New house, Crown Mews, Ingatestone
  "#123927": {
    url: "/models/tb_123927.glb",
    at: [0.383935, 51.669365],
    rotation: 0,
  },
  // Outbuilding, Crown Mews, Ingatestone
  "#123892": {
    url: "/models/tb_123892.glb",
    at: [0.383427, 51.669511],
    rotation: 0,
  },
  // New house, Crown Mews, Ingatestone
  "#123930": {
    url: "/models/tb_123930.glb",
    at: [0.383992, 51.669336],
    rotation: 0,
  },
  // Pair of houses, Bakers Lane, Ingatestone
  "#123933": {
    url: "/models/tb_123933.glb",
    at: [0.384058, 51.671712],
    rotation: 0,
  },
  // Terraced house, Crown Mews, Ingatestone
  "#123906": {
    url: "/models/tb_123906.glb",
    at: [0.383618, 51.66941],
    rotation: 0,
  },
  // New house, Crown Mews, Ingatestone
  "#123935": {
    url: "/models/tb_123935.glb",
    at: [0.384086, 51.669296],
    rotation: 0,
  },
  // Summerfields flats, Summerfields, Ingatestone
  "#124003": {
    url: "/models/tb_124003.glb",
    at: [0.385383, 51.669355],
    rotation: 0,
  },
  // Millers Mews, Fryerning Lane, Ingatestone
  "#124000": {
    url: "/models/tb_124000.glb",
    at: [0.385257, 51.671719],
    rotation: 0,
  },
  // Bell Mead flats, Bell Mead, Ingatestone
  "#123992": {
    url: "/models/tb_123992.glb",
    at: [0.385007, 51.669255],
    rotation: 0,
  },
  // New house, Crown Mews, Ingatestone
  "#123942": {
    url: "/models/tb_123942.glb",
    at: [0.384204, 51.669235],
    rotation: 0,
  },
  // Terraced house, Crown Mews, Ingatestone
  "#123901": {
    url: "/models/tb_123901.glb",
    at: [0.383561, 51.669372],
    rotation: 0,
  },
  // Long outbuilding, Fryerning Lane, Ingatestone
  "#124022": {
    url: "/models/tb_124022.glb",
    at: [0.385855, 51.671556],
    rotation: 0,
  },
  // New house, Crown Mews, Ingatestone
  "#123963": {
    url: "/models/tb_123963.glb",
    at: [0.384504, 51.6692],
    rotation: 0,
  },
  // 16 Fryerning Lane, Fryerning Lane, Ingatestone
  "#123915": {
    url: "/models/tb_123915.glb",
    at: [0.383737, 51.67174],
    rotation: 0,
  },
  // Brick lodge, Banson's Lane, Ongar
  "#103115": {
    url: "/models/tb_103115.glb",
    at: [0.24509, 51.705196],
    rotation: 0,
  },
  // Rear building behind 197 High Street, High Street, Ongar
  "#103142": {
    url: "/models/tb_103142.glb",
    at: [0.245958, 51.705113],
    rotation: 0,
  },
  // 261 High Street, High Street, Ongar
  "#103127": {
    url: "/models/tb_103127.glb",
    at: [0.245353, 51.706496],
    rotation: 0,
  },
  // Building, Carters Yard, Ongar
  "#103117": {
    url: "/models/tb_103117.glb",
    at: [0.245121, 51.704309],
    rotation: 0,
  },
  // M P Architects, Bansons Yard, Ongar
  "#100758": {
    url: "/models/tb_100758.glb",
    at: [0.2439, 51.705808],
    rotation: 0,
  },
  // Small brick building, Bansons Yard, Ongar
  "#100753": {
    url: "/models/tb_100753.glb",
    at: [0.243649, 51.706279],
    rotation: 0,
  },
  // Low brick building, Bansons Yard, Ongar
  "#100765": {
    url: "/models/tb_100765.glb",
    at: [0.244166, 51.706508],
    rotation: 0,
  },
  // Building, Carters Yard, Ongar
  "#100776": {
    url: "/models/tb_100776.glb",
    at: [0.244545, 51.704304],
    rotation: 0,
  },
  // Terrace, Bansons Mews, Bansons Mews, Ongar
  "#100757": {
    url: "/models/tb_100757.glb",
    at: [0.243819, 51.706496],
    rotation: 0,
  },
  // Building, Carters Yard, Ongar
  "#100766": {
    url: "/models/tb_100766.glb",
    at: [0.244212, 51.704216],
    rotation: 0,
  },
  // Sports hall, Brentwood Ursuline High School
  "#410": {
    url: "/models/ur_410.glb",
    at: [0.304301, 51.617462],
    rotation: 0,
  },
  // School hall by the playing field, Brentwood Ursuline High School
  "#30316": {
    url: "/models/ur_30316.glb",
    at: [0.30532, 51.617593],
    rotation: 0,
  },
  // House in the school grounds, Brentwood Ursuline High School
  "#30297": {
    url: "/models/ur_30297.glb",
    at: [0.304615, 51.616213],
    rotation: 0,
  },
  // Garage in the school grounds, Brentwood Ursuline High School
  "#30289": {
    url: "/models/ur_30289.glb",
    at: [0.304349, 51.616232],
    rotation: 0,
  },
  // Queen's Road block, Brentwood Ursuline High School
  "#144997": {
    url: "/models/ur_new_1.glb",
    at: [0.304726, 51.618443],
    rotation: 0,
  },
  // Eastfield Road wing, Brentwood Ursuline High School
  "#144998": {
    url: "/models/ur_new_2.glb",
    at: [0.304982, 51.618253],
    rotation: 0,
  },
  // Sixth Form Centre, Brentwood Ursuline High School
  "#144999": {
    url: "/models/ur_new_3.glb",
    at: [0.303811, 51.617293],
    rotation: 0,
  },
  // Harold Hill, Harold Wood and Gidea Park (255 plots, files hg_<plot id>): parades, station
  // roads, Gallows Corner and six landmarks, on the game's plot outlines with Environment Agency
  // LIDAR heights. Fronts follow 2015+ open photos where credited; the rest were shaped after
  // current Google Street View imagery used as reference only (not redistributed). See
  // tools/blender/harold/STATUS.md.
  // Hare Hall (Royal Liberty School), Gidea Park
  "#11039": {
    url: "/models/hg_11039.glb",
    at: [0.210038, 51.585703],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Hare_Hall_by_W._Bartlett_%26_E._Young.tif">Engraving</a> by W. Bartlett and E. Young, public domain',
  },
  // KFC, Gallows Corner, Romford
  "#11771": {
    url: "/models/hg_11771.glb",
    at: [0.214054, 51.593196],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1015698001105653">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1200467108062230">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2439346313200898">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Next, Halfords and Furniture Village, Gallows Corner, Romford
  "#11807": {
    url: "/models/hg_11807.glb",
    at: [0.215471, 51.592576],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1413057663336122">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=721776010794557">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=989089536038584">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Flooring Superstore and neighbours, Gallows Corner, Romford
  "#11814": {
    url: "/models/hg_11814.glb",
    at: [0.215701, 51.591737],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1014342734192981">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1785133918737702">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2185127155234981">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // St Dominic's Church, Straight Road, Harold Hill
  "#12118": {
    url: "/models/hg_12118.glb",
    at: [0.209015, 51.60417],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1556971718848432">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // McDonald's, Straight Road, Harold Hill
  "#12198": { url: "/models/hg_12198.glb", at: [0.211347, 51.600393], rotation: 0 },
  // Shed, formerly Tile Giant, Gallows Corner, Romford
  "#13522": {
    url: "/models/hg_13522.glb",
    at: [0.217518, 51.590734],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1421241762340326">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=444951492046326">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=594991939899516">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Topps Tiles and Jollyes, Gallows Corner, Romford
  "#13539": {
    url: "/models/hg_13539.glb",
    at: [0.217966, 51.59063],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1237509737759565">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1447396769623307">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1898439737590203">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Access Self Storage, Gallows Corner, Romford
  "#13562": {
    url: "/models/hg_13562.glb",
    at: [0.218726, 51.590326],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2491673247843430">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=699501326382848">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=732250206027314">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Brayley Honda, Gallows Corner, Romford
  "#13577": {
    url: "/models/hg_13577.glb",
    at: [0.219435, 51.589763],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=747178927825071">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=23924201433941075">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=5000402916851733">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // McDonald's, Gallows Corner, Romford
  "#13585": {
    url: "/models/hg_13585.glb",
    at: [0.219931, 51.589427],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1479827656714476">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2921850718007710">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1351709192561882">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Charles Ceramics, Gallows Corner, Romford
  "#13712": { url: "/models/hg_13712.glb", at: [0.216343, 51.591613], rotation: 0 },
  // Renault Romford, Gallows Corner, Romford
  "#13713": {
    url: "/models/hg_13713.glb",
    at: [0.216437, 51.591335],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3061032264061775">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1673306413338834">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=688449504030580">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Pets at Home, Gallows Corner, Romford
  "#13722": {
    url: "/models/hg_13722.glb",
    at: [0.216815, 51.593287],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=356465940884234">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=982114736700420">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1546174562965633">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Steven Eagell Toyota, Gallows Corner, Romford
  "#13730": {
    url: "/models/hg_13730.glb",
    at: [0.217119, 51.591054],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=573032595647122">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=501837399685890">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=712713248179311">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Low school-like building, Gallows Corner, Romford
  "#13751": { url: "/models/hg_13751.glb", at: [0.218283, 51.594954], rotation: 0 },
  // Units off Bryant Avenue, Gallows Corner, Romford
  "#13752": { url: "/models/hg_13752.glb", at: [0.218295, 51.591064], rotation: 0 },
  // B&Q, Gallows Corner, Romford
  "#13948": {
    url: "/models/hg_13948.glb",
    at: [0.219675, 51.59554],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=887631586978922">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=969731229224302">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=902442509071371">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Industrial units, Tonbridge Road, Harold Hill
  "#14104": { url: "/models/hg_14104.glb", at: [0.220869, 51.600113], rotation: 0 },
  // Shops, Camborne Avenue, Harold Hill
  "#14138": { url: "/models/hg_14138.glb", at: [0.222193, 51.600003], rotation: 0 },
  // Shop (red shutters), Hilldene Avenue, Harold Hill
  "#14225": {
    url: "/models/hg_14225.glb",
    at: [0.217113, 51.606553],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1992356168026700">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3955767268056402">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=854122524270678">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Garage, West Dene Drive, Harold Hill
  "#14226": { url: "/models/hg_14226.glb", at: [0.217139, 51.606421], rotation: 0 },
  // Harold Hill Evangelical Church, Bridgwater Road, Harold Hill
  "#14231": {
    url: "/models/hg_14231.glb",
    at: [0.217211, 51.60756],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1295905475641095">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1606577190538081">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1376790851130069">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Dry Cleaners, Hilldene Avenue, Harold Hill
  "#14232": {
    url: "/models/hg_14232.glb",
    at: [0.217216, 51.6066],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=854122524270678">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1471278977378050">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3955767268056402">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // HB Tuition Centre, Hilldene Avenue, Harold Hill
  "#14236": {
    url: "/models/hg_14236.glb",
    at: [0.217287, 51.606622],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3036219386570410">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2180380992788464">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1568299004439940">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Anderson's Bakery, Hilldene Avenue, Harold Hill
  "#14238": {
    url: "/models/hg_14238.glb",
    at: [0.217346, 51.606638],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=918341711132586">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1428316062027218">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1400692308422663">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // TSB, Hilldene Avenue, Harold Hill
  "#14244": {
    url: "/models/hg_14244.glb",
    at: [0.21745, 51.606661],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1101805815156661">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1445791286895460">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3036219386570410">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shop, Hilldene Avenue, Harold Hill
  "#14251": {
    url: "/models/hg_14251.glb",
    at: [0.217559, 51.606688],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1238782431533213">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=756353173627398">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shop, Hilldene Avenue, Harold Hill
  "#14254": {
    url: "/models/hg_14254.glb",
    at: [0.217641, 51.606704],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1930104841116855">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1471403844413091">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=846292718409658">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Card Factory, Hilldene Avenue, Harold Hill
  "#14260": {
    url: "/models/hg_14260.glb",
    at: [0.217723, 51.606744],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2176384152876051">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=732963332438191">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1354950046221875">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shop, Hilldene Avenue, Harold Hill
  "#14264": {
    url: "/models/hg_14264.glb",
    at: [0.217786, 51.606779],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=910360914704981">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1250890106702554">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shop, Hilldene Avenue, Harold Hill
  "#14271": {
    url: "/models/hg_14271.glb",
    at: [0.217861, 51.606774],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1214746657451108">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1043006167966495">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shop, Hilldene Avenue, Harold Hill
  "#14277": {
    url: "/models/hg_14277.glb",
    at: [0.217974, 51.606803],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1932407697550890">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1785223822377932">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2741797649497818">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shop, Hilldene Avenue, Harold Hill
  "#14282": {
    url: "/models/hg_14282.glb",
    at: [0.218082, 51.606841],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1044505021211390">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=772533928484611">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shop, Hilldene Avenue, Harold Hill
  "#14286": {
    url: "/models/hg_14286.glb",
    at: [0.218146, 51.606889],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1625125718061336">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3909962129313804">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Co-op Food, Farnham Road, Harold Hill
  "#14291": { url: "/models/hg_14291.glb", at: [0.218249, 51.606583], rotation: 0 },
  // William Hill, Hilldene Avenue, Harold Hill
  "#14293": {
    url: "/models/hg_14293.glb",
    at: [0.218254, 51.606932],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2165853724217979">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1643249143027802">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1416971436290454">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Greengrocers, Farnham Road, Harold Hill
  "#14296": { url: "/models/hg_14296.glb", at: [0.218308, 51.606851], rotation: 0 },
  // Greggs, Farnham Road, Harold Hill
  "#14299": { url: "/models/hg_14299.glb", at: [0.218361, 51.606783], rotation: 0 },
  // Iceland, Farnham Road, Harold Hill
  "#14300": { url: "/models/hg_14300.glb", at: [0.218362, 51.60647], rotation: 0 },
  // Entrance and shop, Farnham Road, Harold Hill
  "#14301": { url: "/models/hg_14301.glb", at: [0.218401, 51.606732], rotation: 0 },
  // Shops, Farnham Road, Harold Hill
  "#14304": { url: "/models/hg_14304.glb", at: [0.218445, 51.606187], rotation: 0 },
  // Boots Pharmacy, Farnham Road, Harold Hill
  "#14305": { url: "/models/hg_14305.glb", at: [0.218472, 51.606383], rotation: 0 },
  // Superdrug, Farnham Road, Harold Hill
  "#14308": { url: "/models/hg_14308.glb", at: [0.218555, 51.606333], rotation: 0 },
  // Shops, Farnham Road, Harold Hill
  "#14309": { url: "/models/hg_14309.glb", at: [0.218558, 51.606086], rotation: 0 },
  // Shop with stairs to the flats, Farnham Road, Harold Hill
  "#14312": { url: "/models/hg_14312.glb", at: [0.218706, 51.606322], rotation: 0 },
  // GadgetBase, Farnham Road, Harold Hill
  "#14313": { url: "/models/hg_14313.glb", at: [0.218728, 51.606279], rotation: 0 },
  // The Drinks Seller, Farnham Road, Harold Hill
  "#14314": { url: "/models/hg_14314.glb", at: [0.218729, 51.605674], rotation: 0 },
  // Sainsbury's Local, Farnham Road, Harold Hill
  "#14315": { url: "/models/hg_14315.glb", at: [0.218773, 51.605988], rotation: 0 },
  // Omar Halal Meats, Farnham Road, Harold Hill
  "#14316": { url: "/models/hg_14316.glb", at: [0.218809, 51.605695], rotation: 0 },
  // GadgetBase, Farnham Road, Harold Hill
  "#14317": { url: "/models/hg_14317.glb", at: [0.218842, 51.606171], rotation: 0 },
  // Bargain Town, Farnham Road, Harold Hill
  "#14318": { url: "/models/hg_14318.glb", at: [0.218858, 51.606949], rotation: 0 },
  // Robert Parish, Farnham Road, Harold Hill
  "#14319": { url: "/models/hg_14319.glb", at: [0.218859, 51.606122], rotation: 0 },
  // Mac's newsagent, Farnham Road, Harold Hill
  "#14320": { url: "/models/hg_14320.glb", at: [0.218884, 51.605718], rotation: 0 },
  // Shop, Hilldene Avenue, Harold Hill
  "#14321": {
    url: "/models/hg_14321.glb",
    at: [0.218893, 51.607072],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1176431364501840">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1162120605998776">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1783587652540475">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shop, Farnham Road, Harold Hill
  "#14322": { url: "/models/hg_14322.glb", at: [0.218923, 51.605892], rotation: 0 },
  // Entrance to the flats, Farnham Road, Harold Hill
  "#14323": { url: "/models/hg_14323.glb", at: [0.218946, 51.605736], rotation: 0 },
  // Barnardo's, Farnham Road, Harold Hill
  "#14324": { url: "/models/hg_14324.glb", at: [0.218955, 51.606924], rotation: 0 },
  // Rajja's Grill, Farnham Road, Harold Hill
  "#14326": { url: "/models/hg_14326.glb", at: [0.219017, 51.606885], rotation: 0 },
  // Charity shop, Farnham Road, Harold Hill
  "#14328": { url: "/models/hg_14328.glb", at: [0.219029, 51.606829], rotation: 0 },
  // Imperial, Farnham Road, Harold Hill
  "#14330": { url: "/models/hg_14330.glb", at: [0.219048, 51.606773], rotation: 0 },
  // Nikee Health Care Services, Farnham Road, Harold Hill
  "#14331": { url: "/models/hg_14331.glb", at: [0.219083, 51.605766], rotation: 0 },
  // Havering Homes & Housing, Farnham Road, Harold Hill
  "#14332": { url: "/models/hg_14332.glb", at: [0.219085, 51.60585], rotation: 0 },
  // Paul's Deli & Butchery, Farnham Road, Harold Hill
  "#14333": { url: "/models/hg_14333.glb", at: [0.219086, 51.606724], rotation: 0 },
  // Shop, Hilldene Avenue, Harold Hill
  "#14336": {
    url: "/models/hg_14336.glb",
    at: [0.219124, 51.607141],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=4272820102964997">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1570053504044787">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Pizza shop, Farnham Road, Harold Hill
  "#14337": { url: "/models/hg_14337.glb", at: [0.219175, 51.606701], rotation: 0 },
  // Ladbrokes, Farnham Road, Harold Hill
  "#14338": { url: "/models/hg_14338.glb", at: [0.219196, 51.606621], rotation: 0 },
  // Ellden Homewares & Gifts, Hilldene Avenue, Harold Hill
  "#14339": {
    url: "/models/hg_14339.glb",
    at: [0.219201, 51.607165],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1305410564717443">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=951250194602912">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Mahal Gyros Kebab, Farnham Road, Harold Hill
  "#14340": { url: "/models/hg_14340.glb", at: [0.2192, 51.606668], rotation: 0 },
  // Shop, Hilldene Avenue, Harold Hill
  "#14342": {
    url: "/models/hg_14342.glb",
    at: [0.219243, 51.607211],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1445614503854242">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Post Office, Farnham Road, Harold Hill
  "#14343": { url: "/models/hg_14343.glb", at: [0.219259, 51.606562], rotation: 0 },
  // Shop with stairs to the flats, Farnham Road, Harold Hill
  "#14344": { url: "/models/hg_14344.glb", at: [0.219263, 51.606433], rotation: 0 },
  // Shop, Hilldene Avenue, Harold Hill
  "#14346": {
    url: "/models/hg_14346.glb",
    at: [0.219308, 51.607223],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=4386073138344390">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Magic Scissor, Farnham Road, Harold Hill
  "#14348": { url: "/models/hg_14348.glb", at: [0.219373, 51.606312], rotation: 0 },
  // Shop, Hilldene Avenue, Harold Hill
  "#14349": {
    url: "/models/hg_14349.glb",
    at: [0.219399, 51.607224],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1231296975106878">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1022886333452912">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Nails and beauty shop, Farnham Road, Harold Hill
  "#14350": { url: "/models/hg_14350.glb", at: [0.219401, 51.606269], rotation: 0 },
  // Shop, Hilldene Avenue, Harold Hill
  "#14352": {
    url: "/models/hg_14352.glb",
    at: [0.219471, 51.607252],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1438816637626068">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Apex Food Store, Farnham Road, Harold Hill
  "#14353": { url: "/models/hg_14353.glb", at: [0.21951, 51.606235], rotation: 0 },
  // F. Cooke Eel & Pie House, Farnham Road, Harold Hill
  "#14354": { url: "/models/hg_14354.glb", at: [0.219549, 51.606182], rotation: 0 },
  // SunCity Tanning, Farnham Road, Harold Hill
  "#14355": { url: "/models/hg_14355.glb", at: [0.219573, 51.606024], rotation: 0 },
  // Shop, Hilldene Avenue, Harold Hill
  "#14356": {
    url: "/models/hg_14356.glb",
    at: [0.219583, 51.607294],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=26003007575961302">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1687588762138936">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Hilldene Hair & Beauty Products, Farnham Road, Harold Hill
  "#14357": { url: "/models/hg_14357.glb", at: [0.219587, 51.60592], rotation: 0 },
  // Funland, Farnham Road, Harold Hill
  "#14360": { url: "/models/hg_14360.glb", at: [0.219631, 51.606141], rotation: 0 },
  // Paramount Estates, Farnham Road, Harold Hill
  "#14361": { url: "/models/hg_14361.glb", at: [0.219657, 51.605939], rotation: 0 },
  // L'Dees Country Kitchen, Farnham Road, Harold Hill
  "#14363": { url: "/models/hg_14363.glb", at: [0.21973, 51.605966], rotation: 0 },
  // Furniture Shop 4 Sale, Hilldene Avenue, Harold Hill
  "#14364": {
    url: "/models/hg_14364.glb",
    at: [0.21975, 51.607338],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1610093657080676">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1372591224725176">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1410859457194658">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Entrance to the flats, Farnham Road, Harold Hill
  "#14368": { url: "/models/hg_14368.glb", at: [0.219788, 51.605986], rotation: 0 },
  // Furniture Shop 4 Sale, Hilldene Avenue, Harold Hill
  "#14371": {
    url: "/models/hg_14371.glb",
    at: [0.219913, 51.607376],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1370389917380316">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3270908356402454">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Havering housing office, Farnham Road, Harold Hill
  "#14372": { url: "/models/hg_14372.glb", at: [0.219929, 51.606027], rotation: 0 },
  // Saint Francis Hospice shop, Hilldene Avenue, Harold Hill
  "#14374": {
    url: "/models/hg_14374.glb",
    at: [0.219973, 51.607415],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1442596143752073">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=630449923393881">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Deer's Rest, Harold Hill
  "#14965": {
    url: "/models/hg_14965.glb",
    at: [0.218991, 51.616959],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:The_Deers_Rest_-_geograph.org.uk_-_7266306.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:The_Deers_Rest_-_geograph.org.uk_-_7266311.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=746661948041619">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1109603454318660">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=23906896922304698">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Harold Wood Polyclinic, Goldcrest Way, Harold Wood
  "#16210": { url: "/models/hg_16210.glb", at: [0.224394, 51.592227], rotation: 0 },
  // Clinic building, Goldcrest Way, Harold Wood
  "#16262": { url: "/models/hg_16262.glb", at: [0.225773, 51.593216], rotation: 0 },
  // London South Bank University, Havering campus, Goldcrest Way, Harold Wood
  "#16264": { url: "/models/hg_16264.glb", at: [0.225787, 51.592273], rotation: 0 },
  // Harold Hill Fire Station, Spilsby Road, Harold Hill
  "#16431": { url: "/models/hg_16431.glb", at: [0.223541, 51.598375], rotation: 0 },
  // myplace, Harold Hill
  "#17012": {
    url: "/models/hg_17012.glb",
    at: [0.223892, 51.608322],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3989150198012363">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1315030936878589">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1057341033157136">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Lidl, Gooshays Drive, Harold Hill
  "#17025": {
    url: "/models/hg_17025.glb",
    at: [0.22433, 51.605781],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1899870670790569">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1412215180076134">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1344448656654415">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Harold Hill Medical Centre, Gooshays Drive, Harold Hill
  "#17040": {
    url: "/models/hg_17040.glb",
    at: [0.224941, 51.606272],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1632322638066362">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1083679014221489">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2525251301251181">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Grange, Harold Wood
  "#18377": { url: "/models/hg_18377.glb", at: [0.230672, 51.592922], rotation: 0 },
  // Kings Park flats, St Clements Avenue, Harold Wood
  "#18395": { url: "/models/hg_18395.glb", at: [0.231294, 51.593641], rotation: 0 },
  // Harold Wood Methodist Church, The Drive, Harold Wood
  "#18414": { url: "/models/hg_18414.glb", at: [0.23189, 51.594509], rotation: 0 },
  // Nisa Local and corner shops, Station Road, Harold Wood
  "#18452": {
    url: "/models/hg_18452.glb",
    at: [0.232939, 51.593443],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Junction_of_Gubbins_Lane_and_Station_Road,_Harold_Wood_-_geograph.org.uk_-_5343416.jpg">Photo</a> by Richard Winch, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Launderette and shop, Station Road, Harold Wood
  "#18461": { url: "/models/hg_18461.glb", at: [0.233198, 51.59348], rotation: 0 },
  // Co-op Food, Station Road, Harold Wood
  "#18470": {
    url: "/models/hg_18470.glb",
    at: [0.233396, 51.593595],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:The_Co-operative,_Harold_Wood_-_25747329692.jpg">Photo</a> by sludgegulper, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Post Office parade, Station Road, Harold Wood
  "#18490": { url: "/models/hg_18490.glb", at: [0.23383, 51.593687], rotation: 0 },
  // Regency House, off Arundel Road, Harold Wood
  "#18496": { url: "/models/hg_18496.glb", at: [0.233936, 51.594417], rotation: 0 },
  // Williams Bakery parade, Station Road, Harold Wood
  "#18513": { url: "/models/hg_18513.glb", at: [0.234336, 51.593844], rotation: 0 },
  // Nicky News, Station Road, Harold Wood
  "#18533": { url: "/models/hg_18533.glb", at: [0.234665, 51.593924], rotation: 0 },
  // Haart, Station Road, Harold Wood
  "#18541": { url: "/models/hg_18541.glb", at: [0.234781, 51.593985], rotation: 0 },
  // The Harold, Station Road, Harold Wood
  "#18555": { url: "/models/hg_18555.glb", at: [0.235071, 51.594108], rotation: 0 },
  // Harold Wood Library, Arundel Road, Harold Wood
  "#18578": {
    url: "/models/hg_18578.glb",
    at: [0.235491, 51.59452],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Harold_Wood_Public_Library_-_geograph.org.uk_-_6053785.jpg">Photo</a> by Jim Osley, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Harold_Wood_Library_-_geograph.org.uk_-_7623853.jpg">Photo</a> by Richard Vince, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Maisonettes, Ethelburga Road, Harold Wood
  "#18583": { url: "/models/hg_18583.glb", at: [0.235626, 51.592514], rotation: 0 },
  // The Saxon King, Petersfield Avenue, Harold Hill
  "#19232": {
    url: "/models/hg_19232.glb",
    at: [0.237052, 51.603665],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1314744990286092">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=975767968778394">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1003289378952123">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Most Holy Redeemer Catholic Church, Petersfield Avenue, Harold Hill
  "#19316": {
    url: "/models/hg_19316.glb",
    at: [0.234306, 51.606225],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1087476543848846">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1161816919453397">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1020422874273893">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // St Paul's, Petersfield Avenue, Harold Hill
  "#19326": {
    url: "/models/hg_19326.glb",
    at: [0.234629, 51.606016],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=976722745196677">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=883211724141460">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1087476543848846">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Boots Pharmacy and shops, Petersfield Avenue, Harold Hill
  "#19327": {
    url: "/models/hg_19327.glb",
    at: [0.234678, 51.605207],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1726290588515969">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=984016517850399">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2603117120104592">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Petersfield Centre, Petersfield Avenue, Harold Hill
  "#19339": {
    url: "/models/hg_19339.glb",
    at: [0.23508, 51.605825],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1308404514743286">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1008054321593326">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2436824996728969">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Harold Wood Audi, Colchester Road, Harold Wood
  "#20345": {
    url: "/models/hg_20345.glb",
    at: [0.242603, 51.601326],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=458341997140935">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=993928666777627">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=813433557566439">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Harold Court Road shops, Harold Court Road, Harold Wood
  "#21248": {
    url: "/models/hg_21248.glb",
    at: [0.247031, 51.602678],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1021114899411355">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=987380196513830">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1900402690431793">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Flats, Harold Court Road, Harold Wood
  "#21266": {
    url: "/models/hg_21266.glb",
    at: [0.247321, 51.60294],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=490947340089500">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1957478034704920">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1688143915053119">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Pair of houses, Harold Court Road, Harold Wood
  "#21291": { url: "/models/hg_21291.glb", at: [0.247655, 51.602636], rotation: 0 },
  // House, Colchester Road, Harold Wood
  "#21314": {
    url: "/models/hg_21314.glb",
    at: [0.248084, 51.603749],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=919645476586056">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2208422136170171">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3702093386668971">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Domino's and shops, Colchester Road, Harold Wood
  "#21316": {
    url: "/models/hg_21316.glb",
    at: [0.248101, 51.60311],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=441279855377746">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1627061314533577">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3521399548010661">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Mirchi, Colchester Road, Harold Wood
  "#21329": {
    url: "/models/hg_21329.glb",
    at: [0.24831, 51.603269],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=837786047793569">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1545315719674489">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1354106503327372">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Pair of houses, Colchester Road, Harold Wood
  "#21339": {
    url: "/models/hg_21339.glb",
    at: [0.248476, 51.603306],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=863471732310609">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3702593126672956">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=4740949652817228">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Stop N Munch and neighbours, Colchester Road, Harold Wood
  "#21354": {
    url: "/models/hg_21354.glb",
    at: [0.248848, 51.603387],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1681054022596181">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1625734901419375">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1449316726204431">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Bishops Glass and Glazing, Main Road, Gidea Park
  "#78890": {
    url: "/models/hg_78890.glb",
    at: [0.198612, 51.586123],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=27456268507341369">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1376644011067618">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=27787331504287255">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Main Road Tools, Main Road, Gidea Park
  "#78899": {
    url: "/models/hg_78899.glb",
    at: [0.198716, 51.586162],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2262142147526946">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2110195639845298">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1549786893182591">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Kushi, Main Road, Gidea Park
  "#78906": {
    url: "/models/hg_78906.glb",
    at: [0.19884, 51.586234],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1798942271476140">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2110195639845298">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1549786893182591">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Wilsons Barber Shop, Main Road, Gidea Park
  "#78911": {
    url: "/models/hg_78911.glb",
    at: [0.198931, 51.586246],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=873019992508690">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3082228648635789">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1366257945409928">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Burlingtons Fish and Chips, Main Road, Gidea Park
  "#78915": {
    url: "/models/hg_78915.glb",
    at: [0.199014, 51.586258],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=873019992508690">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1366257945409928">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1382102103986825">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shop, closed, Main Road, Gidea Park
  "#78920": {
    url: "/models/hg_78920.glb",
    at: [0.19911, 51.586247],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1382102103986825">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1761946065183357">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1655241569104831">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // 192 Main Road, Main Road, Gidea Park
  "#78931": {
    url: "/models/hg_78931.glb",
    at: [0.199305, 51.586288],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1325968449002603">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1569326751505873">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1542543034095578">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Garages, Main Road, Gidea Park
  "#78936": { url: "/models/hg_78936.glb", at: [0.199379, 51.585728], rotation: 0 },
  // Low building, Main Road, Gidea Park
  "#78940": {
    url: "/models/hg_78940.glb",
    at: [0.199489, 51.58616],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1327779656216066">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1325968449002603">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1542543034095578">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Garage, Main Road, Gidea Park
  "#78949": { url: "/models/hg_78949.glb", at: [0.199612, 51.58576], rotation: 0 },
  // Gidea Park Preparatory School, Main Road, Gidea Park
  "#78951": {
    url: "/models/hg_78951.glb",
    at: [0.199668, 51.58601],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1325968449002603">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1542543034095578">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Wing Hing, Main Road, Gidea Park
  "#78966": {
    url: "/models/hg_78966.glb",
    at: [0.199958, 51.586399],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1306033711688006">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2387855248289847">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1050151580775270">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Low shop behind the corner, Main Road, Gidea Park
  "#78972": { url: "/models/hg_78972.glb", at: [0.200032, 51.586278], rotation: 0 },
  // Main Road Dry Cleaners, Main Road, Gidea Park
  "#78973": {
    url: "/models/hg_78973.glb",
    at: [0.200036, 51.586413],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1363215925712876">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=4646410842255523">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1306033711688006">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Elegance of Gidea Park, Main Road, Gidea Park
  "#78976": {
    url: "/models/hg_78976.glb",
    at: [0.200107, 51.586408],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1002659709023976">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1354541243219958">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1477190634082417">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Pantry, Main Road, Gidea Park
  "#78979": { url: "/models/hg_78979.glb", at: [0.200159, 51.5862], rotation: 0 },
  // Core Club, Main Road, Gidea Park
  "#78981": {
    url: "/models/hg_78981.glb",
    at: [0.200178, 51.586446],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1302515885375136">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=999216576162244">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1977403702753169">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Britcrown Pharmacy, Main Road, Gidea Park
  "#78983": { url: "/models/hg_78983.glb", at: [0.200189, 51.586155], rotation: 0 },
  // Charles Stratton, Main Road, Gidea Park
  "#78986": {
    url: "/models/hg_78986.glb",
    at: [0.200236, 51.586466],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1573151007936846">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3238695512997976">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1306033711688006">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shop, formerly Barclays, Main Road, Gidea Park
  "#78989": { url: "/models/hg_78989.glb", at: [0.200277, 51.586089], rotation: 0 },
  // Garage, Main Road, Gidea Park
  "#78990": { url: "/models/hg_78990.glb", at: [0.200284, 51.586341], rotation: 0 },
  // Richer Sounds, Main Road, Gidea Park
  "#79174": {
    url: "/models/hg_79174.glb",
    at: [0.199371, 51.586707],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1018836640753248">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1012922231346682">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1742487433765748">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Jarvis & Co, Main Road, Gidea Park
  "#79175": {
    url: "/models/hg_79175.glb",
    at: [0.199645, 51.586722],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1596885865165339">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=987209020596095">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1015395648018946">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // William H Brown, Main Road, Gidea Park
  "#79176": {
    url: "/models/hg_79176.glb",
    at: [0.199803, 51.586757],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1927713148186641">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3224032654464842">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1600397281663343">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shop, formerly Ped's Pizza, Main Road, Gidea Park
  "#79177": {
    url: "/models/hg_79177.glb",
    at: [0.199893, 51.586758],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1734280287706253">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1002659709023976">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1927713148186641">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Romford Golf Club, Main Road, Gidea Park
  "#79178": {
    url: "/models/hg_79178.glb",
    at: [0.199897, 51.587438],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Club_house,_Romford_Golf_Club,_Gidea_Park_-_geograph.org.uk_-_5365178.jpg">Photo</a> by Jim Osley, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Kings Barber, Main Road, Gidea Park
  "#79180": {
    url: "/models/hg_79180.glb",
    at: [0.199974, 51.586776],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1637150860681530">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2235322977280986">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2240147780054144">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Costa, Main Road, Gidea Park
  "#79181": {
    url: "/models/hg_79181.glb",
    at: [0.200042, 51.586806],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1288040703409795">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1800370907795874">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1734280287706253">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Beresfords, Main Road, Gidea Park
  "#79182": {
    url: "/models/hg_79182.glb",
    at: [0.200118, 51.586806],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1496181162189296">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1977403702753169">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1637150860681530">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Brick Lane Bagel Co, Main Road, Gidea Park
  "#79183": {
    url: "/models/hg_79183.glb",
    at: [0.200186, 51.586831],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2754057941644912">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1703543914292796">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1288040703409795">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Highwood Opticians, Main Road, Gidea Park
  "#79184": {
    url: "/models/hg_79184.glb",
    at: [0.200261, 51.586833],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1513317427208439">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1525147855930022">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1618179356398042">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Archers, Main Road, Gidea Park
  "#79186": {
    url: "/models/hg_79186.glb",
    at: [0.200472, 51.586535],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:The_Archers,_Romford_-_geograph.org.uk_-_7266264.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=27393275130289047">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1344388504548246">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=28022738477333948">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Harvester Gidea Park, Main Road, Gidea Park
  "#79187": {
    url: "/models/hg_79187.glb",
    at: [0.200514, 51.586934],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Harvester_Gidea_Park,_Romford_-_geograph.org.uk_-_7266268.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2065766860993011">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=991940896776555">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=840069792213989">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Radhuni, Main Road, Gidea Park
  "#79188": {
    url: "/models/hg_79188.glb",
    at: [0.200643, 51.586585],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1037954368716691">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2059512791670693">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1927713148186641">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Elliot Dean Salon, Main Road, Gidea Park
  "#79189": {
    url: "/models/hg_79189.glb",
    at: [0.200705, 51.586576],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1229511545873307">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1569125971595492">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1927713148186641">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Ice Man, Main Road, Gidea Park
  "#79190": {
    url: "/models/hg_79190.glb",
    at: [0.200752, 51.586587],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1575445904166270">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1552218156317565">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1340071177678818">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Garage, Main Road, Gidea Park
  "#79191": { url: "/models/hg_79191.glb", at: [0.200752, 51.587], rotation: 0 },
  // VA Clinic, Main Road, Gidea Park
  "#79193": {
    url: "/models/hg_79193.glb",
    at: [0.200916, 51.586563],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=991940896776555">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1493626845567084">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3486779104830421">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // The Ship, Gidea Park
  "#79194": {
    url: "/models/hg_79194.glb",
    at: [0.200983, 51.586947],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:The_Ship_Inn_-_geograph.org.uk_-_5324650.jpg">Photo</a> by Chris Clarke, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:The_Ship,_Romford_-_geograph.org.uk_-_7266273.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1534597718398156">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1379342570962617">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1744926716866272">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Shop, Main Road, Gidea Park
  "#79195": {
    url: "/models/hg_79195.glb",
    at: [0.200992, 51.586584],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1054105597051542">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1552218156317565">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1340071177678818">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Meteor, Main Road, Gidea Park
  "#79196": {
    url: "/models/hg_79196.glb",
    at: [0.201112, 51.586598],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1013714521271746">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1529973568578913">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1534597718398156">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Co-op Food, Main Road, Gidea Park
  "#79199": {
    url: "/models/hg_79199.glb",
    at: [0.20127, 51.587116],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1534597718398156">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2145033313108654">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1551758983013417">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Long low building, Main Road, Gidea Park
  "#79200": { url: "/models/hg_79200.glb", at: [0.201271, 51.587321], rotation: 0 },
  // MasterCool Air Conditioning, Main Road, Gidea Park
  "#79201": {
    url: "/models/hg_79201.glb",
    at: [0.201282, 51.586694],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1564343525084671">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2059512791670693">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1329802189345194">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Capstick-Dale & Partners, Main Road, Gidea Park
  "#79202": {
    url: "/models/hg_79202.glb",
    at: [0.201482, 51.586714],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Gidea_Park_Motors_on_Main_Road_-_geograph.org.uk_-_5302910.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1482046919801215">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1004648649197738">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1339091524829321">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Majestic, Main Road, Gidea Park
  "#79203": {
    url: "/models/hg_79203.glb",
    at: [0.201492, 51.587221],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3045074052356233">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3754917881340123">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1046568481061247">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // St Michael and All Angels, Gidea Park
  "#79205": {
    url: "/models/hg_79205.glb",
    at: [0.201536, 51.587631],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:St_Michael_%5E_All_Angels_Gidea_Park_-_geograph.org.uk_-_5391185.jpg">Photo</a> by Marathon, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // The Beauty Room, Brentwood Road, Gidea Park
  "#83443": { url: "/models/hg_83443.glb", at: [0.20754, 51.576952], rotation: 0 },
  // Shaftesbury Hire, Brentwood Road, Gidea Park
  "#83446": { url: "/models/hg_83446.glb", at: [0.207559, 51.576993], rotation: 0 },
  // Glitter Angels, Brentwood Road, Gidea Park
  "#83447": { url: "/models/hg_83447.glb", at: [0.20757, 51.577124], rotation: 0 },
  // Kervansaray, Brentwood Road, Gidea Park
  "#83448": { url: "/models/hg_83448.glb", at: [0.207574, 51.577032], rotation: 0 },
  // China Town, Brentwood Road, Gidea Park
  "#83449": { url: "/models/hg_83449.glb", at: [0.207593, 51.577071], rotation: 0 },
  // Select Car and Van Sales, Brentwood Road, Gidea Park
  "#83452": { url: "/models/hg_83452.glb", at: [0.207625, 51.577201], rotation: 0 },
  // Number One, Brentwood Road, Gidea Park
  "#83454": { url: "/models/hg_83454.glb", at: [0.207636, 51.577151], rotation: 0 },
  // Co-op Food, Brentwood Road, Gidea Park
  "#83480": { url: "/models/hg_83480.glb", at: [0.20794, 51.577307], rotation: 0 },
  // Osteopathy practice, Balgores Lane, Gidea Park
  "#83627": { url: "/models/hg_83627.glb", at: [0.203582, 51.581655], rotation: 0 },
  // Goddard Veterinary, Balgores Lane, Gidea Park
  "#83630": { url: "/models/hg_83630.glb", at: [0.203651, 51.581676], rotation: 0 },
  // Nails in the Park, Balgores Lane, Gidea Park
  "#83634": { url: "/models/hg_83634.glb", at: [0.203743, 51.581694], rotation: 0 },
  // Beauty Empire, Balgores Lane, Gidea Park
  "#83645": { url: "/models/hg_83645.glb", at: [0.203792, 51.581635], rotation: 0 },
  // Balgores Lane Convenience Store, Balgores Lane, Gidea Park
  "#83648": { url: "/models/hg_83648.glb", at: [0.203847, 51.581607], rotation: 0 },
  // Vape shop, Balgores Lane, Gidea Park
  "#83652": { url: "/models/hg_83652.glb", at: [0.203916, 51.581583], rotation: 0 },
  // Shop with green front, Balgores Lane, Gidea Park
  "#83655": { url: "/models/hg_83655.glb", at: [0.204043, 51.58159], rotation: 0 },
  // Shop with shutter, Balgores Lane, Gidea Park
  "#83658": { url: "/models/hg_83658.glb", at: [0.204104, 51.581555], rotation: 0 },
  // Balgores Best Kebab, Balgores Lane, Gidea Park
  "#83672": { url: "/models/hg_83672.glb", at: [0.204475, 51.581771], rotation: 0 },
  // Incoo Kebab & Chicken, Balgores Lane, Gidea Park
  "#83675": { url: "/models/hg_83675.glb", at: [0.204504, 51.581725], rotation: 0 },
  // Chillies, Balgores Lane, Gidea Park
  "#83676": { url: "/models/hg_83676.glb", at: [0.204539, 51.581687], rotation: 0 },
  // Shop, changing hands, Balgores Lane, Gidea Park
  "#83684": { url: "/models/hg_83684.glb", at: [0.204824, 51.581101], rotation: 0 },
  // Kervan Kitchen, Balgores Lane, Gidea Park
  "#83686": { url: "/models/hg_83686.glb", at: [0.204875, 51.581025], rotation: 0 },
  // T.A. Newman & Sons, Balgores Lane, Gidea Park
  "#83690": { url: "/models/hg_83690.glb", at: [0.205013, 51.58092], rotation: 0 },
  // One Click Homes, Balgores Lane, Gidea Park
  "#83691": { url: "/models/hg_83691.glb", at: [0.205023, 51.580989], rotation: 0 },
  // Corner shop, Balgores Lane, Gidea Park
  "#83694": { url: "/models/hg_83694.glb", at: [0.205126, 51.5809], rotation: 0 },
  // Gidea Park Newsagents, Balgores Lane, Gidea Park
  "#83706": { url: "/models/hg_83706.glb", at: [0.205536, 51.581186], rotation: 0 },
  // Londis, Balgores Lane, Gidea Park
  "#83710": { url: "/models/hg_83710.glb", at: [0.205583, 51.58111], rotation: 0 },
  // The Injury Clinic, Station Road, Gidea Park
  "#83713": { url: "/models/hg_83713.glb", at: [0.205626, 51.581227], rotation: 0 },
  // Florist and greengrocer, Balgores Lane, Gidea Park
  "#83714": { url: "/models/hg_83714.glb", at: [0.205634, 51.58105], rotation: 0 },
  // Joe & Jam, Balgores Lane, Gidea Park
  "#83715": { url: "/models/hg_83715.glb", at: [0.205658, 51.58101], rotation: 0 },
  // Gradans Hardware, Balgores Lane, Gidea Park
  "#83716": { url: "/models/hg_83716.glb", at: [0.205683, 51.580968], rotation: 0 },
  // Essex Barbers, Station Road, Gidea Park
  "#83717": { url: "/models/hg_83717.glb", at: [0.2057, 51.581244], rotation: 0 },
  // Gidea Park station, Station Road, Gidea Park
  "#83718": {
    url: "/models/hg_83718.glb",
    at: [0.205724, 51.581512],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Gidea_Park_Station_-_geograph.org.uk_-_8020724.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Station_Road,_Gidea_Park_-_geograph.org.uk_-_7828917.jpg">Photo</a> by Des Blenkinsopp, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // C.Do Sushi, Station Road, Gidea Park
  "#83722": { url: "/models/hg_83722.glb", at: [0.205776, 51.581261], rotation: 0 },
  // Gidea Park Library, Balgores Lane, Gidea Park
  "#83729": { url: "/models/hg_83729.glb", at: [0.205898, 51.579989], rotation: 0 },
  // Dixy Chicken, Station Road, Gidea Park
  "#83734": { url: "/models/hg_83734.glb", at: [0.205985, 51.581246], rotation: 0 },
  // Semi-detached houses, Heath Park Road, Gidea Park
  "#83754": { url: "/models/hg_83754.glb", at: [0.206246, 51.577781], rotation: 0 },
  // Heaven and Earth, Heath Park Road, Gidea Park
  "#83787": { url: "/models/hg_83787.glb", at: [0.206651, 51.578169], rotation: 0 },
  // Love Laundry, Heath Park Road, Gidea Park
  "#83798": { url: "/models/hg_83798.glb", at: [0.206738, 51.578189], rotation: 0 },
  // Smokin Griddle, Heath Park Road, Gidea Park
  "#83805": { url: "/models/hg_83805.glb", at: [0.206823, 51.578202], rotation: 0 },
  // Interior Design, Heath Park Road, Gidea Park
  "#83813": { url: "/models/hg_83813.glb", at: [0.206881, 51.578264], rotation: 0 },
  // Lighthouse Fish & Chips, Heath Park Road, Gidea Park
  "#83830": { url: "/models/hg_83830.glb", at: [0.207034, 51.578223], rotation: 0 },
  // Heath Park Dry Cleaners, Heath Park Road, Gidea Park
  "#83838": { url: "/models/hg_83838.glb", at: [0.207114, 51.578239], rotation: 0 },
  // Elysium, Heath Park Road, Gidea Park
  "#83847": { url: "/models/hg_83847.glb", at: [0.207191, 51.578254], rotation: 0 },
  // House, Brentwood Road, Gidea Park
  "#83853": { url: "/models/hg_83853.glb", at: [0.207254, 51.577516], rotation: 0 },
  // The Conservatory II, Heath Park Road, Gidea Park
  "#83856": { url: "/models/hg_83856.glb", at: [0.207274, 51.578266], rotation: 0 },
  // Shops, Brentwood Road, Gidea Park
  "#83857": { url: "/models/hg_83857.glb", at: [0.207275, 51.57763], rotation: 0 },
  // Corner shop, Balgores Lane, Gidea Park
  "#83865": { url: "/models/hg_83865.glb", at: [0.207342, 51.578444], rotation: 0 },
  // Gentle Touch, Heath Park Road, Gidea Park
  "#83871": { url: "/models/hg_83871.glb", at: [0.207377, 51.577974], rotation: 0 },
  // SunShine Co., Heath Park Road, Gidea Park
  "#83873": { url: "/models/hg_83873.glb", at: [0.207418, 51.578318], rotation: 0 },
  // Tesco Express, Brentwood Road, Gidea Park
  "#83874": { url: "/models/hg_83874.glb", at: [0.207428, 51.577805], rotation: 0 },
  // Natural Bean, Heath Park Road, Gidea Park
  "#83876": { url: "/models/hg_83876.glb", at: [0.207449, 51.577983], rotation: 0 },
  // Shop, Brentwood Road, Gidea Park
  "#83877": { url: "/models/hg_83877.glb", at: [0.207453, 51.577695], rotation: 0 },
  // Hawkins & Sons, Heath Park Road, Gidea Park
  "#83884": { url: "/models/hg_83884.glb", at: [0.20753, 51.577997], rotation: 0 },
  // Corner shop, Heath Park Road, Gidea Park
  "#83886": { url: "/models/hg_83886.glb", at: [0.207538, 51.578293], rotation: 0 },
  // Nails, Heath Park Road, Gidea Park
  "#83890": { url: "/models/hg_83890.glb", at: [0.207602, 51.578007], rotation: 0 },
  // Fillers, Heath Park Road, Gidea Park
  "#83895": { url: "/models/hg_83895.glb", at: [0.207677, 51.578021], rotation: 0 },
  // The Drill, Brentwood Road, Gidea Park
  "#83913": {
    url: "/models/hg_83913.glb",
    at: [0.207973, 51.577702],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:The_Drill,_Romford_-_geograph.org.uk_-_7269484.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Station Road Convenience Store, Station Road, Gidea Park
  "#83920": { url: "/models/hg_83920.glb", at: [0.208076, 51.581156], rotation: 0 },
  // Shop, Station Road, Gidea Park
  "#83926": { url: "/models/hg_83926.glb", at: [0.208168, 51.581202], rotation: 0 },
  // House, Slewins Lane, Gidea Park
  "#83931": { url: "/models/hg_83931.glb", at: [0.208222, 51.577636], rotation: 0 },
  // Sushi Park, Station Road, Gidea Park
  "#83933": { url: "/models/hg_83933.glb", at: [0.208261, 51.581194], rotation: 0 },
  // Great Wall, Station Road, Gidea Park
  "#83938": { url: "/models/hg_83938.glb", at: [0.208336, 51.581168], rotation: 0 },
  // Yebaba, Station Road, Gidea Park
  "#83942": { url: "/models/hg_83942.glb", at: [0.208412, 51.581181], rotation: 0 },
  // Corner food shop, Station Road, Gidea Park
  "#83949": { url: "/models/hg_83949.glb", at: [0.208498, 51.581195], rotation: 0 },
  // Gidea Motors, Balgores Square, Gidea Park
  "#84065": {
    url: "/models/hg_84065.glb",
    at: [0.203215, 51.58203],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Gidea_Motors,_Balgores_Road_-_geograph.org.uk_-_7827147.jpg">Photo</a> by Des Blenkinsopp, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Block next to the square, Balgores Square, Gidea Park
  "#84078": { url: "/models/hg_84078.glb", at: [0.203478, 51.582369], rotation: 0 },
  // Small building, Balgores Square, Gidea Park
  "#84079": { url: "/models/hg_84079.glb", at: [0.2035, 51.58202], rotation: 0 },
  // Pin-Ups, Balgores Square, Gidea Park
  "#84088": {
    url: "/models/hg_84088.glb",
    at: [0.20367, 51.58218],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Balgores_Square,_Gidea_Park_-_geograph.org.uk_-_7827133.jpg">Photo</a> by Des Blenkinsopp, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Dogaholic, Balgores Square, Gidea Park
  "#84090": {
    url: "/models/hg_84090.glb",
    at: [0.203695, 51.582136],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Balgores_Square,_Gidea_Park_-_geograph.org.uk_-_7827133.jpg">Photo</a> by Des Blenkinsopp, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Gidea Park Laundry, Balgores Square, Gidea Park
  "#84092": {
    url: "/models/hg_84092.glb",
    at: [0.203716, 51.582098],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Balgores_Square,_Gidea_Park_-_geograph.org.uk_-_7827133.jpg">Photo</a> by Des Blenkinsopp, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Gidea Park Dry Cleaners, Balgores Square, Gidea Park
  "#84095": {
    url: "/models/hg_84095.glb",
    at: [0.203742, 51.582052],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Balgores_Square,_Gidea_Park_-_geograph.org.uk_-_7827133.jpg">Photo</a> by Des Blenkinsopp, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Gidea_Park_Dry_Cleaning_Co_-_geograph.org.uk_-_8024562.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Barnes Solicitors, Balgores Square, Gidea Park
  "#84113": { url: "/models/hg_84113.glb", at: [0.204069, 51.582185], rotation: 0 },
  // Oakleafe Claims, Main Road, Gidea Park
  "#84417": {
    url: "/models/hg_84417.glb",
    at: [0.201763, 51.587224],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1042398991458573">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1558479692458993">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1350856720350321">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Gidea Park Motors, Main Road, Gidea Park
  "#84418": {
    url: "/models/hg_84418.glb",
    at: [0.201822, 51.586729],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Gidea_Park_Motors_on_Main_Road_-_geograph.org.uk_-_5302910.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Gidea_Park_Motors_on_Main_Road_-_geograph.org.uk_-_8024568.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3476706489176451">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3045074052356233">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2148174919297185">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Zaafran, Main Road, Gidea Park
  "#84419": {
    url: "/models/hg_84419.glb",
    at: [0.201998, 51.58683],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2862505547458722">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1325443146389205">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1338300591092054">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Gidea Park MicroPub, Main Road, Gidea Park
  "#84421": {
    url: "/models/hg_84421.glb",
    at: [0.202063, 51.586869],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1044423971241927">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1653208042568590">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1043381645031133">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Nisa Local and Post Office, Main Road, Gidea Park
  "#84424": {
    url: "/models/hg_84424.glb",
    at: [0.202179, 51.586907],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Shops_on_Main_Road,_Gidea_Park_-_geograph.org.uk_-_5302922.jpg">Photo</a> by David Howard, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1699588717853962">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1176967841279408">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1560196459048872">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Picture Frame Gallery, Main Road, Gidea Park
  "#84432": {
    url: "/models/hg_84432.glb",
    at: [0.202453, 51.587061],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1541080584479420">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1609255047873612">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=900996759014971">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // J&Co, Main Road, Gidea Park
  "#84435": {
    url: "/models/hg_84435.glb",
    at: [0.202525, 51.587085],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=4008072029329284">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=904902125949684">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3138122166386877">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Jennings Bet, Main Road, Gidea Park
  "#84437": {
    url: "/models/hg_84437.glb",
    at: [0.202587, 51.587101],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2439880053157897">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1365995858678703">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1562215255289787">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Raza, Main Road, Gidea Park
  "#84440": {
    url: "/models/hg_84440.glb",
    at: [0.202692, 51.587097],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2090470251897239">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1242627804531057">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2230942190807903">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Absolute Alarms, Main Road, Gidea Park
  "#84443": {
    url: "/models/hg_84443.glb",
    at: [0.202797, 51.587166],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1315228493630995">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1337090381254556">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1412715097331892">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Brentwood schools (files sc_<plot id>): St Helen's Catholic Infant, St Thomas of Canterbury
  // C of E Primary, Hogarth Primary and Becket Keys' sixth-form block, on the game's outlines with
  // LIDAR heights. No open photos exist; current Google imagery was viewed for reference only.
  // See tools/blender/schools/STATUS.md.
  // Justin Welby Building, Becket Keys Church of England School, Sawyers Hall Lane, Brentwood
  "#295": { url: "/models/sc_295.glb", at: [0.303368, 51.627262], rotation: 0 },
  // Hogarth Primary School, Riseway, Brentwood
  "#298": { url: "/models/sc_298.glb", at: [0.317175, 51.617205], rotation: 0 },
  // House at the school gate, St Thomas of Canterbury C of E Primary School, Sawyers Hall Lane, Brentwood
  "#299": { url: "/models/sc_299.glb", at: [0.304122, 51.627268], rotation: 0 },
  // New classroom block, Hogarth Primary School, Riseway, Brentwood
  "#580": { url: "/models/sc_580.glb", at: [0.317959, 51.617268], rotation: 0 },
  // Single-storey building beside Hogarth Primary School, Riseway, Brentwood (probably Munchkins Nursery & Preschool)
  "#581": { url: "/models/sc_581.glb", at: [0.316526, 51.617716], rotation: 0 },
  // St Thomas of Canterbury C of E Primary School, Sawyers Hall Lane, Brentwood
  "#1768": { url: "/models/sc_1768.glb", at: [0.304892, 51.626855], rotation: 0 },
  // St Helen's Catholic Infant and Nursery School, Sawyers Hall Lane, Brentwood
  "#30597": { url: "/models/sc_30597.glb", at: [0.303079, 51.629001], rotation: 0 },
  // Small outbuilding, St Helen's Catholic Infant and Nursery School, Sawyers Hall Lane, Brentwood
  "#30598": { url: "/models/sc_30598.glb", at: [0.303313, 51.62884], rotation: 0 },
  // Fabric canopies, St Helen's Catholic Infant and Nursery School, Sawyers Hall Lane, Brentwood
  "#30599": { url: "/models/sc_30599.glb", at: [0.303474, 51.629245], rotation: 0 },
  // Playground canopy, St Helen's Catholic Infant and Nursery School, Sawyers Hall Lane, Brentwood
  "#30600": { url: "/models/sc_30600.glb", at: [0.303731, 51.628938], rotation: 0 },
  // Car dealerships (files dl_<plot id>): showrooms, brand signs, workshop doors and canopies on
  // the game's outlines with LIDAR heights; the cars outside come from forecourts.json. Fronts
  // follow 2015+ Mapillary photos where credited, otherwise current Street View imagery viewed for
  // reference only. See tools/blender/dealers/STATUS.md.
  // Sytner BMW and MINI, Harold Wood
  "#13962": {
    url: "/models/dl_13962.glb",
    at: [0.221816, 51.595825],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2054071448871540">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Group 1 Volkswagen Romford
  "#13968": {
    url: "/models/dl_13968.glb",
    at: [0.222525, 51.595985],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1586020868791571">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // TM UK Trading, The Moorings, Southend Arterial Road
  "#19790": {
    url: "/models/dl_19790.glb",
    at: [0.244366, 51.578727],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2232200487212954">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Inner Drive Motors, Rosalyn, Colchester Road, Harold Wood
  "#21261": { url: "/models/dl_21261.glb", at: [0.247194, 51.603433], rotation: 0 },
  // Toomey Omoda and Jaecoo, Brentwood
  "#22819": { url: "/models/dl_22819.glb", at: [0.270612, 51.61097], rotation: 0 },
  // Grange Brentwood (Jaguar and Land Rover service), London Road
  "#23309": { url: "/models/dl_23309.glb", at: [0.274627, 51.611542], rotation: 0 },
  // Brentwood Kia, 140 London Road
  "#23397": { url: "/models/dl_23397.glb", at: [0.276915, 51.612289], rotation: 0 },
  // Barn Cars, Unit 5 Suffolk House Business Park
  "#24028": { url: "/models/dl_24028.glb", at: [0.279064, 51.644834], rotation: 0 },
  // Drivetime Billericay, Greenleas Farm, London Road
  "#43546": { url: "/models/dl_43546.glb", at: [0.398993, 51.625085], rotation: 0 },
  // Glyn Hopkin Romford (Nissan, MG, Suzuki, Geely)
  "#56313": {
    url: "/models/dl_56313.glb",
    at: [0.160425, 51.574191],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1215502303216947">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1890582598448446">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Car Universe, 168 Mawney Road, Romford
  "#56972": { url: "/models/dl_56972.glb", at: [0.165061, 51.582401], rotation: 0 },
  // Romford Mazda
  "#58005": {
    url: "/models/dl_58005.glb",
    at: [0.163055, 51.598397],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=744305828044109">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Chariots of Romford, London Road
  "#59886": {
    url: "/models/dl_59886.glb",
    at: [0.168706, 51.573938],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3944029092592578">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Advance Vauxhall, 144 London Road, Romford
  "#59925": { url: "/models/dl_59925.glb", at: [0.1698, 51.575029], rotation: 0 },
  // LEPAS Romford, 161 London Road
  "#59932": {
    url: "/models/dl_59932.glb",
    at: [0.170116, 51.574069],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=740114938692515">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // GB Cars, 137-143 London Road, Romford
  "#59948": { url: "/models/dl_59948.glb", at: [0.17094, 51.574293], rotation: 0 },
  // Stellantis &You Romford (Peugeot, Citroen, DS)
  "#59951": {
    url: "/models/dl_59951.glb",
    at: [0.17121, 51.574958],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1216769170116731">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=2059115281278309">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Volvo Cars Romford
  "#60460": { url: "/models/dl_60460.glb", at: [0.170355, 51.585654], rotation: 0 },
  // Allen Ford Romford, Used Car Centre
  "#63994": {
    url: "/models/dl_63994.glb",
    at: [0.176917, 51.575662],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=929312609320208">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // SKV Motors, 1 Davidson Way, Romford
  "#67465": { url: "/models/dl_67465.glb", at: [0.18305, 51.569939], rotation: 0 },
  // House of Motors, 183 South Street, Romford
  "#67715": { url: "/models/dl_67715.glb", at: [0.184392, 51.573512], rotation: 0 },
  // R D Motors, Cardrome, Upper Rainham Road, Hornchurch
  "#70511": { url: "/models/dl_70511.glb", at: [0.187954, 51.556829], rotation: 0 },
  // Clayhall Motors, 172 Hornchurch Road
  "#77435": { url: "/models/dl_77435.glb", at: [0.201098, 51.565065], rotation: 0 },
  // TM UK Trading Ltd, 69-71 Butts Green Road, Hornchurch
  "#91873": { url: "/models/dl_91873.glb", at: [0.218915, 51.571479], rotation: 0 },
  // N-Ten Motors, Marricotts Equestrian Centre, Benskins Lane
  "#95466": { url: "/models/dl_95466.glb", at: [0.225077, 51.629812], rotation: 0 },
  // wlmg MG, 321 Corbets Tey Road, Upminster
  "#101266": { url: "/models/dl_101266.glb", at: [0.250816, 51.543534], rotation: 0 },
  // Upminster Car Company, 312-314 St Marys Lane
  "#104626": { url: "/models/dl_104626.glb", at: [0.25901, 51.557332], rotation: 0 },
  // Cranham Car Sales, Front Lane
  "#107851": { url: "/models/dl_107851.glb", at: [0.266969, 51.562544], rotation: 0 },
  // Chris Willbourne Cars, Front Lane
  "#107852": { url: "/models/dl_107852.glb", at: [0.267007, 51.562474], rotation: 0 },
  // S I Motors, Leys Farm
  "#111376": { url: "/models/dl_111376.glb", at: [0.28068, 51.711571], rotation: 0 },
  // JWV Motors, Unit C1 Place Farm, Doddinghurst
  "#111816": { url: "/models/dl_111816.glb", at: [0.287863, 51.664748], rotation: 0 },
  // ET Motor Group, Unit 7a Paslow Hall Farm
  "#111959": { url: "/models/dl_111959.glb", at: [0.283845, 51.704978], rotation: 0 },
  // LMC Cars, Clay Tye Road
  "#112538": { url: "/models/dl_112538.glb", at: [0.29444, 51.544685], rotation: 0 },
  // Top Value Motors, Unit 8B Cockridden Farm, Brentwood Road
  "#120401": { url: "/models/dl_120401.glb", at: [0.357552, 51.585692], rotation: 0 },
  // Motoroo, Unit 1 Portland Lodge, Brentwood Road
  "#121723": { url: "/models/dl_121723.glb", at: [0.372136, 51.543018], rotation: 0 },
  // SR Cars, Unit 12 Portland Lodge, Brentwood Road
  "#121725": { url: "/models/dl_121725.glb", at: [0.37232, 51.543546], rotation: 0 },
  // Brentwood Motor Company, Portland Lodge, Brentwood Road
  "#121730": { url: "/models/dl_121730.glb", at: [0.372574, 51.543064], rotation: 0 },
  // Integrity Vehicle Sales, Southend Arterial Road
  "#122603": { url: "/models/dl_122603.glb", at: [0.379868, 51.581494], rotation: 0 },
  // Essex Ford, Basildon
  "#124729": { url: "/models/dl_124729.glb", at: [0.393055, 51.580653], rotation: 0 },
  // Toomey Renault and Dacia, Basildon
  "#125943": { url: "/models/dl_125943.glb", at: [0.396012, 51.574695], rotation: 0 },
  // Toomey Hyundai, Basildon
  "#125946": { url: "/models/dl_125946.glb", at: [0.396618, 51.574459], rotation: 0 },
  // Toomey MG, Basildon
  "#125948": { url: "/models/dl_125948.glb", at: [0.397406, 51.57493], rotation: 0 },
  // Toomey Motor Group, Basildon
  "#125951": { url: "/models/dl_125951.glb", at: [0.397685, 51.574416], rotation: 0 },
  // Allen Ford Transit Service Centre, Jutsums Lane, Romford
  "#140419": { url: "/models/dl_140419.glb", at: [0.160469, 51.569931], rotation: 0 },
  // nucar, Southend Arterial Road, Laindon
  "#144702": { url: "/models/dl_144702.glb", at: [0.459193, 51.587701], rotation: 0 },
  // Hunter Motor Group, Laindon
  "#144717": { url: "/models/dl_144717.glb", at: [0.460582, 51.589144], rotation: 0 },
  // Pubs in every town, modelled Dec 2026 (tools/blender/pubs/): outlines, EA LIDAR heights and
  // open photos where there were any.
  // Chestnut Pub & Kitchen
  "#33112": { url: "/models/pb_33112.glb", at: [0.327479, 51.612552], rotation: 0 },
  // The Duchess & Dressmaker
  "#28900": { url: "/models/pb_28900.glb", at: [0.298268, 51.619612], rotation: 0 },
  // The Essex Arms
  "#28477": { url: "/models/pb_28477.glb", at: [0.299266, 51.612934], rotation: 0 },
  // The Brave Nelson
  "#618": { url: "/models/pb_618.glb", at: [0.307573, 51.608968], rotation: 0 },
  // The Brewery Tap
  "#28705": { url: "/models/pb_28705.glb", at: [0.299733, 51.616506], rotation: 0 },
  // The Peasants' Revolt
  "#755": { url: "/models/pb_755.glb", at: [0.299429, 51.615601], rotation: 0 },
  // Zebrano
  "#145006": { url: "/models/pb_145006.glb", at: [0.299408, 51.615057], rotation: 0 },
  // Rumours
  "#757": { url: "/models/pb_757.glb", at: [0.299815, 51.615305], rotation: 0 },
  // Toby Carvery Brentwood
  "#270": { url: "/models/pb_270.glb", at: [0.308739, 51.618882], rotation: 0 },
  // Charlie's Bar
  "#28103": { url: "/models/pb_28103.glb", at: [0.29755, 51.60701], rotation: 0 },
  // Harvester Golden Fleece
  "#23413": {
    url: "/models/pb_23413.glb",
    at: [0.277406, 51.613005],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:The_Golden_Fleece_-_geograph.org.uk_-_7825862.jpg\">Photo</a> by Des Blenkinsopp, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/2.0/\">CC BY-SA 2.0</a>',
  },
  // The Nags Head
  "#22821": {
    url: "/models/pb_22821.glb",
    at: [0.271652, 51.610714],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:The_Nag%27s_Head_Public_House_-_geograph.org.uk_-_4680804.jpg\">Photo</a> by Geographer, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/2.0/\">CC BY-SA 2.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:The_Nag%27s_Head,_Brook_Street_-_geograph.org.uk_-_5523991.jpg\">Photo</a> by David Howard, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/2.0/\">CC BY-SA 2.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:The_Nags_Head,_Brook_Street_-_geograph.org.uk_-_7826500.jpg\">Photo</a> by Des Blenkinsopp, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/2.0/\">CC BY-SA 2.0</a>',
  },
  // The Thatchers Arms
  "#24233": {
    url: "/models/pb_24233.glb",
    at: [0.284217, 51.593061],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:Old_Transport_%5E_Thatchers_Arms_-_geograph.org.uk_-_6096903.jpg\">Photo</a> by Glyn Baker, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/2.0/\">CC BY-SA 2.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:The_Thatchers_Arms,_Great_Warley_-_geograph.org.uk_-_7275338.jpg\">Photo</a> by JThomas, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/2.0/\">CC BY-SA 2.0</a>',
  },
  // The Bull
  "#23303": { url: "/models/pb_23303.glb", at: [0.274304, 51.611931], rotation: 0 },
  // The Black Horse
  "#23898": { url: "/models/pb_23898.glb", at: [0.278235, 51.638175], rotation: 0 },
  // The Rose & Crown
  "#23971": {
    url: "/models/pb_23971.glb",
    at: [0.280211, 51.63704],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=294906268858999\">Photo</a> by essexboy on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=211963557115231\">Photo</a> by essexboy on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The White Horse
  "#22110": {
    url: "/models/pb_22110.glb",
    at: [0.258374, 51.640382],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=2475739626126680\">Photo</a> by IpswichEdits on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=1249869503351658\">Photo</a> by IpswichEdits on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Rose
  "#34607": {
    url: "/models/pb_34607.glb",
    at: [0.327224, 51.637803],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=1457301648620664\">Photo</a> by IpswichEdits on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=671617989188382\">Photo</a> by IpswichEdits on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Chequers
  "#39864": { url: "/models/pb_39864.glb", at: [0.351849, 51.633093], rotation: 0 },
  // Coach & Horses
  "#48794": { url: "/models/pb_48794.glb", at: [0.418154, 51.624675], rotation: 0 },
  // The Inn on the Green
  "#45749": { url: "/models/pb_45749.glb", at: [0.408999, 51.631601], rotation: 0 },
  // The Duke's Head
  "#46311": { url: "/models/pb_46311.glb", at: [0.413739, 51.608526], rotation: 0 },
  // The Duke of York
  "#52783": { url: "/models/pb_52783.glb", at: [0.435036, 51.61244], rotation: 0 },
  // The Forge
  "#48060": { url: "/models/pb_48060.glb", at: [0.414058, 51.637248], rotation: 0 },
  // Billericay Brewing Company
  "#48795": { url: "/models/pb_48795.glb", at: [0.418189, 51.623634], rotation: 0 },
  // The King's Head
  "#52905": {
    url: "/models/pb_52905.glb",
    at: [0.438394, 51.609735],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:The_King%27s_Head,_Billericay_-_geograph.org.uk_-_6151864.jpg\">Photo</a> by JThomas, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/2.0/\">CC BY-SA 2.0</a>',
  },
  // The Cricketers
  "#122361": { url: "/models/pb_122361.glb", at: [0.3695, 51.685438], rotation: 0 },
  // The Viper
  "#122428": {
    url: "/models/pb_122428.glb",
    at: [0.372021, 51.691387],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:The_Viper,_Mill_Green_-_geograph.org.uk_-_6030165.jpg\">Photo</a> by David Howard, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/2.0/\">CC BY-SA 2.0</a>',
  },
  // The Stag
  "#102891": {
    url: "/models/pb_102891.glb",
    at: [0.246706, 51.696513],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=976756703065343\">Photo</a> by essexboy on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Forresters Arms
  "#107384": { url: "/models/pb_107384.glb", at: [0.265545, 51.710811], rotation: 0 },
  // The Goose
  "#67688": { url: "/models/pb_67688.glb", at: [0.18402, 51.574739], rotation: 0 },
  // The Havering Well
  "#63491": {
    url: "/models/pb_63491.glb",
    at: [0.177398, 51.565858],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=2009725349210972\">Photo</a> by rskedgell on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:The_Havering_Well,_Rush_Green,_Romford_-_geograph.org.uk_-_6149914.jpg\">Photo</a> by JThomas, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/2.0/\">CC BY-SA 2.0</a>',
  },
  // The Mawney Arms
  "#60307": { url: "/models/pb_60307.glb", at: [0.171554, 51.578999], rotation: 0 },
  // The Crown
  "#71516": {
    url: "/models/pb_71516.glb",
    at: [0.188587, 51.565561],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=733790492350706\">Photo</a> by southglos on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=1090852469603969\">Photo</a> by southglos on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=593333903803278\">Photo</a> by southglos on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Sun
  "#63980": {
    url: "/models/pb_63980.glb",
    at: [0.176067, 51.57529],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=492678980573447\">Photo</a> by southglos on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=1252973776419180\">Photo</a> by southglos on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Victoria
  "#72694": {
    url: "/models/pb_72694.glb",
    at: [0.188729, 51.575373],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=310654207271034\">Photo</a> by essexboy on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=333648548321057\">Photo</a> by essexboy on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Wheatsheaf
  "#71782": { url: "/models/pb_71782.glb", at: [0.187591, 51.571736], rotation: 0 },
  // Harvester Compasses
  "#86532": { url: "/models/pb_86532.glb", at: [0.209299, 51.557796], rotation: 0 },
  // The Chequers
  "#91479": {
    url: "/models/pb_91479.glb",
    at: [0.219552, 51.568194],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:The_Chequers_-_geograph.org.uk_-_6313281.jpg\">Photo</a> by Oast House Archive, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/2.0/\">CC BY-SA 2.0</a>',
  },
  // The Harrow
  "#82318": { url: "/models/pb_82318.glb", at: [0.204876, 51.564835], rotation: 0 },
  // Hop Inn
  "#91499": { url: "/models/pb_91499.glb", at: [0.220239, 51.56776], rotation: 0 },
  // The Golden Crane
  "#108765": { url: "/models/pb_108765.glb", at: [0.266542, 51.568892], rotation: 0 },
  // The Royal Oak
  "#113640": { url: "/models/pb_113640.glb", at: [0.298216, 51.523474], rotation: 0 },
  // Huntsman & Hounds
  "#103532": {
    url: "/models/pb_103532.glb",
    at: [0.25201, 51.54266],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:Huntsman_and_Hounds,_Upminster,_RM14.jpg\">Photo</a> by Ewan-M, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Jobber's Rest
  "#107807": {
    url: "/models/pb_107807.glb",
    at: [0.272972, 51.557756],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:The_Jobber%27s_Rest_Pub_Brasserie,_Upminster_-_geograph.org.uk_-_6150790.jpg\">Photo</a> by JThomas, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/2.0/\">CC BY-SA 2.0</a>',
  },
  // The Optimist Tavern
  "#95842": {
    url: "/models/pb_95842.glb",
    at: [0.233848, 51.548757],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:The_Optimist_pub,_Upminster_-_geograph.org.uk_-_8023497.jpg\">Photo</a> by David Howard, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/2.0/\">CC BY-SA 2.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:Optimist_Tavern,_Upminster,_RM14.jpg\">Photo</a> by Ewan-M, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Plough
  "#107824": {
    url: "/models/pb_107824.glb",
    at: [0.266471, 51.562159],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:Plough,_Upminster,_RM14.jpg\">Photo</a> by Ewan-M, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:Plough,_Upminster,_RM14_-_2025-10-26.jpg\">Photo</a> by Ewan-M, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Thatched House
  "#109812": { url: "/models/pb_109812.glb", at: [0.27626, 51.55772], rotation: 0 },
  // The Windmill
  "#99077": {
    url: "/models/pb_99077.glb",
    at: [0.239038, 51.558654],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:Upminster_Bridge_,_%22The_Windmill%22_public_house_-_geograph.org.uk_-_6082678.jpg\">Photo</a> by Jim Osley, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/2.0/\">CC BY-SA 2.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:Windmill,_Upminster,_RM14.jpg\">Photo</a> by Ewan-M, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:Windmill,_Upminster,_2025-10-26.jpg\">Photo</a> by Ewan-M, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // Upminster TapRoom
  "#102342": {
    url: "/models/pb_102342.glb",
    at: [0.251625, 51.556012],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=3209777272606497\">Photo</a> by rskedgell on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:Upminster_Taproom,_Upminster,_RM14.jpg\">Photo</a> by Ewan-M, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Ardleigh
  "#13359": { url: "/models/pb_13359.glb", at: [0.220968, 51.584423], rotation: 0 },
  // The New Inn
  "#11111": {
    url: "/models/pb_11111.glb",
    at: [0.211917, 51.582163],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:The_New_Inn,_Squirrels_Heath_Lane_-_geograph.org.uk_-_7828123.jpg\">Photo</a> by Des Blenkinsopp, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/2.0/\">CC BY-SA 2.0</a>',
  },
  // Array
  "#20981": { url: "/models/pb_20981.glb", at: [0.244862, 51.591548], rotation: 0 },
  // The Alderman
  "#14307": { url: "/models/pb_14307.glb", at: [0.218552, 51.60522], rotation: 0 },
  // The Aspen Tree
  "#65825": {
    url: "/models/pb_65825.glb",
    at: [0.177271, 51.60034],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=1442312290127971\">Photo</a> by IpswichEdits on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=1707888693510860\">Photo</a> by IpswichEdits on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Orange Tree
  "#69718": {
    url: "/models/pb_69718.glb",
    at: [0.181035, 51.613699],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=3318558458370602\">Photo</a> by essexboy on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=484328249548929\">Photo</a> by essexboy on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Bell & Gate
  "#58074": {
    url: "/models/pb_58074.glb",
    at: [0.164406, 51.596117],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=1718854942071868\">Photo</a> by southglos on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=24958942407029337\">Photo</a> by southglos on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Colley Rowe Inn
  "#57889": {
    url: "/models/pb_57889.glb",
    at: [0.160913, 51.598931],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=1870774843466740\">Photo</a> by southglos on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=739666071811902\">Photo</a> by southglos on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // Tipples
  "#58007": {
    url: "/models/pb_58007.glb",
    at: [0.163157, 51.599781],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=3196136357245464\">Photo</a> by IpswichEdits on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // Bricklayers Arms
  "#113128": { url: "/models/pb_113128.glb", at: [0.291462, 51.680909], rotation: 0 },
  // The Leather Bottle
  "#117903": {
    url: "/models/pb_117903.glb",
    at: [0.318614, 51.692991],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=1200043094082800\">Photo</a> by rskedgell on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:The_Leather_Bottle_Public_House_%5E_Blackmore_Tea_Rooms_-_geograph.org.uk_-_4831467.jpg\">Photo</a> by Geographer, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/2.0/\">CC BY-SA 2.0</a>',
  },
  // The Green Man
  "#38844": { url: "/models/pb_38844.glb", at: [0.351311, 51.596086], rotation: 0 },
  // The Greyhound
  "#30714": { url: "/models/pb_30714.glb", at: [0.315638, 51.5902], rotation: 0 },
  // The Olde Dog Inn
  "#41926": { url: "/models/pb_41926.glb", at: [0.368405, 51.593633], rotation: 0 },
  // The Boar's Head
  "#40415": {
    url: "/models/pb_40415.glb",
    at: [0.35394, 51.594777],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:The_Boars_Head,_Herongate_-_geograph.org.uk_-_8124147.jpg\">Photo</a> by Chris Morgan, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/2.0/\">CC BY-SA 2.0</a>',
  },
  // The Eagle
  "#109409": { url: "/models/pb_109409.glb", at: [0.271349, 51.664166], rotation: 0 },
  // The Shepherd Inn
  "#110869": { url: "/models/pb_110869.glb", at: [0.276119, 51.66301], rotation: 0 },
  // The George & Dragon
  "#119966": {
    url: "/models/pb_119966.glb",
    at: [0.352044, 51.653281],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=444297127168076\">Photo</a> by laye on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=3197385057197071\">Photo</a> by laye on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Plough
  "#120609": {
    url: "/models/pb_120609.glb",
    at: [0.358438, 51.655955],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=553738043163856\">Photo</a> by laye on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Prince of Wales
  "#120582": {
    url: "/models/pb_120582.glb",
    at: [0.357191, 51.65542],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=725317298683443\">Photo</a> by laye on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=407574891307753\">Photo</a> by laye on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Alma Arms
  "#98094": { url: "/models/pb_98094.glb", at: [0.231036, 51.642445], rotation: 0 },
  // The Rabbits
  "#62780": { url: "/models/pb_62780.glb", at: [0.168861, 51.648343], rotation: 0 },
  // The Woodman
  "#89061": {
    url: "/models/pb_89061.glb",
    at: [0.213094, 51.676053],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://commons.wikimedia.org/wiki/File:The_Woodman_sign_-_geograph.org.uk_-_5298833.jpg\">Photo</a> by Oast House Archive, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/2.0/\">CC BY-SA 2.0</a>',
  },
  // Top Oak
  "#69968": { url: "/models/pb_69968.glb", at: [0.182681, 51.628323], rotation: 0 },
  // The Royal Oak
  "#69751": {
    url: "/models/pb_69751.glb",
    at: [0.182663, 51.617848],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=498841247933211\">Photo</a> by essexboy on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=768165790504989\">Photo</a> by essexboy on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Good Intent
  "#142460": { url: "/models/pb_142460.glb", at: [0.202901, 51.540606], rotation: 0 },
  // The Hoop
  "#138807": { url: "/models/pb_138807.glb", at: [0.445627, 51.664464], rotation: 0 },
  // The Bear Inn
  "#138749": { url: "/models/pb_138749.glb", at: [0.442957, 51.663366], rotation: 0 },
  // The Harvard Inn
  "#138716": { url: "/models/pb_138716.glb", at: [0.442013, 51.663649], rotation: 0 },
  // The Old Kings Head
  "#137081": { url: "/models/pb_137081.glb", at: [0.4367, 51.65136], rotation: 0 },
  // The Red Lion
  "#127748": { url: "/models/pb_127748.glb", at: [0.40782, 51.687243], rotation: 0 },
  // Railway Hotel
  "#118944": { url: "/models/pb_118944.glb", at: [0.340683, 51.568523], rotation: 0 },
  // Dog & Partridge
  "#121680": {
    url: "/models/pb_121680.glb",
    at: [0.374183, 51.536249],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=372328160782566\">Photo</a> by 111015804463313 on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Halfway House
  "#120358": {
    url: "/models/pb_120358.glb",
    at: [0.355505, 51.580007],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=1531507983858791\">Photo</a> by adam2 on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // Ye Olde Plough House
  "#121170": { url: "/models/pb_121170.glb", at: [0.36688, 51.553204], rotation: 0 },
  // The Four Seasons
  "#128739": { url: "/models/pb_128739.glb", at: [0.410892, 51.575503], rotation: 0 },
  // The Noak Bridge
  "#136057": { url: "/models/pb_136057.glb", at: [0.438657, 51.588436], rotation: 0 },
  // Plough & Tractor
  "#144233": { url: "/models/pb_144233.glb", at: [0.442032, 51.572635], rotation: 0 },
  // The Gardeners Arms
  "#614": { url: "/models/pb_614.glb", at: [0.299203, 51.619171], rotation: 0 },
  // Teriss Bar
  "#1656": { url: "/models/pb_1656.glb", at: [0.300073, 51.619399], rotation: 0 },
  // Monty's Bar
  "#91471": { url: "/models/pb_91471.glb", at: [0.219173, 51.568457], rotation: 0 },
  // Frankies Wine Bar
  "#91273": { url: "/models/pb_91273.glb", at: [0.221023, 51.560626], rotation: 0 },
  // The Prince Albert
  "#117872": {
    url: "/models/pb_117872.glb",
    at: [0.318074, 51.692615],
    rotation: 0,
    credit:
      '<a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=2220251868123498\">Photo</a> by rskedgell on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; <a target=\"_blank\" rel=\"noreferrer\" href=\"https://www.mapillary.com/app/?pKey=1928540677356596\">Photo</a> by rskedgell on Mapillary, <a target=\"_blank\" rel=\"noreferrer\" href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>',
  },
  // The Cock Tavern
  "#145007": { url: "/models/pb_145007.glb", at: [0.245678, 51.705536], rotation: 0 },
  // Brentwood Brewing Tap Room
  "#145008": { url: "/models/pb_145008.glb", at: [0.285521, 51.628145], rotation: 0 },
  // Car repair garages, modelled Dec 2026 (tools/blender/garages/): outlines, EA LIDAR heights and
  // open photos where there were any.
  // Formula One Autocentres
  "#586": { url: "/models/gr_586.glb", at: [0.289938, 51.614922], rotation: 0 },
  // The Garage
  "#889": { url: "/models/gr_889.glb", at: [0.297984, 51.614091], rotation: 0 },
  // Kwik Fit
  "#23420": { url: "/models/gr_23420.glb", at: [0.277612, 51.612483], rotation: 0 },
  // Triggs Garage
  "#36371": { url: "/models/gr_36371.glb", at: [0.333634, 51.632184], rotation: 0 },
  // Wainwright Engineering
  "#37988": { url: "/models/gr_37988.glb", at: [0.345571, 51.629775], rotation: 0 },
  // Going Spare
  "#41482": { url: "/models/gr_41482.glb", at: [0.357421, 51.638143], rotation: 0 },
  // County Repair Centre
  "#41486": { url: "/models/gr_41486.glb", at: [0.357705, 51.637221], rotation: 0 },
  // Mercury Car Centre
  "#41448": { url: "/models/gr_41448.glb", at: [0.355531, 51.637476], rotation: 0 },
  // Brentwood MOT Centre
  "#41433": { url: "/models/gr_41433.glb", at: [0.354694, 51.637072], rotation: 0 },
  // JSW Autoworks
  "#41423": { url: "/models/gr_41423.glb", at: [0.353959, 51.638287], rotation: 0 },
  // Elite MOT
  "#116648": { url: "/models/gr_116648.glb", at: [0.31634, 51.572395], rotation: 0 },
  // Adis Vehicle Repairs
  "#116642": { url: "/models/gr_116642.glb", at: [0.31597, 51.57193], rotation: 0 },
  // BEST4U Motors
  "#117653": { url: "/models/gr_117653.glb", at: [0.320551, 51.581678], rotation: 0 },
  // Brentwood Service & Repair Centre
  "#117693": { url: "/models/gr_117693.glb", at: [0.320554, 51.582293], rotation: 0 },
  // Weald Park Garage
  "#26829": { url: "/models/gr_26829.glb", at: [0.28904, 51.632188], rotation: 0 },
  // SGH Autoservices
  "#23862": {
    url: "/models/gr_23862.glb",
    at: [0.276571, 51.639316],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1993257774539442">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // NKC Motors & Son
  "#24988": { url: "/models/gr_24988.glb", at: [0.28102, 51.6374], rotation: 0 },
  // Nicks Tyres
  "#106887": { url: "/models/gr_106887.glb", at: [0.265227, 51.650828], rotation: 0 },
  // DB Bodyworks
  "#30676": { url: "/models/gr_30676.glb", at: [0.30838, 51.645248], rotation: 0 },
  // W Hart Cars
  "#118231": { url: "/models/gr_118231.glb", at: [0.328466, 51.664251], rotation: 0 },
  // Clapgate Autos
  "#109564": { url: "/models/gr_109564.glb", at: [0.27255, 51.679105], rotation: 0 },
  // Hi Ho Workshop
  "#116006": { url: "/models/gr_116006.glb", at: [0.306566, 51.670755], rotation: 0 },
  // Blackmore Workshops
  "#118410": { url: "/models/gr_118410.glb", at: [0.330238, 51.693297], rotation: 0 },
  // AK Auto
  "#145009": { url: "/models/gr_145009.glb", at: [0.247549, 51.633711], rotation: 0 },
  // Steer Brentwood
  "#41446": { url: "/models/gr_41446.glb", at: [0.355485, 51.637113], rotation: 0 },
  // Highwood MOT Centre
  "#122489": { url: "/models/gr_122489.glb", at: [0.371023, 51.705883], rotation: 0 },
  // Speedwell Service Station
  "#127760": {
    url: "/models/gr_127760.glb",
    at: [0.409296, 51.687825],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Speedwell_Service_Station,_Margaretting_-_geograph.org.uk_-_7277342.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // D & A Dennis
  "#125129": { url: "/models/gr_125129.glb", at: [0.389082, 51.694897], rotation: 0 },
  // T.J. Atkinson
  "#124886": { url: "/models/gr_124886.glb", at: [0.39141, 51.670334], rotation: 0 },
  // Disios Motor Services
  "#139436": { url: "/models/gr_139436.glb", at: [0.450618, 51.64529], rotation: 0 },
  // D & A Autos
  "#145011": { url: "/models/gr_145011.glb", at: [0.370747, 51.705601], rotation: 0 },
  // Colbalt Mechanics
  "#143388": { url: "/models/gr_143388.glb", at: [0.370835, 51.709352], rotation: 0 },
  // Ongar Bridge
  "#100660": {
    url: "/models/gr_100660.glb",
    at: [0.243747, 51.701297],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=450107656084244">Photo</a> by Mapillary user 111015804463313 on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=888068425089488">Photo</a> by Mapillary user 111015804463313 on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Station Garage
  "#103206": { url: "/models/gr_103206.glb", at: [0.245191, 51.708895], rotation: 0 },
  // Crownlands Garage
  "#112006": { url: "/models/gr_112006.glb", at: [0.282525, 51.710123], rotation: 0 },
  // Roding Garage
  "#92906": {
    url: "/models/gr_92906.glb",
    at: [0.219726, 51.678041],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=3896716157113456">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Epping Motor Company
  "#84997": { url: "/models/gr_84997.glb", at: [0.207071, 51.675477], rotation: 0 },
  // GS Car Care
  "#111961": { url: "/models/gr_111961.glb", at: [0.284624, 51.705621], rotation: 0 },
  // Ongar Prestige & 4x4
  "#111962": { url: "/models/gr_111962.glb", at: [0.284719, 51.705338], rotation: 0 },
  // The Garage Ongar
  "#107154": { url: "/models/gr_107154.glb", at: [0.259896, 51.693678], rotation: 0 },
  // PL automotive
  "#140801": { url: "/models/gr_140801.glb", at: [0.1707, 51.67779], rotation: 0 },
  // Kwik Fit Plus
  "#49167": { url: "/models/gr_49167.glb", at: [0.417723, 51.629926], rotation: 0 },
  // Philip J Bird Autoservices
  "#47714": { url: "/models/gr_47714.glb", at: [0.413377, 51.631519], rotation: 0 },
  // Brewster Motors
  "#47453": { url: "/models/gr_47453.glb", at: [0.416111, 51.630608], rotation: 0 },
  // Queens Park Tyres
  "#48040": { url: "/models/gr_48040.glb", at: [0.413703, 51.636356], rotation: 0 },
  // Billericay MOT Centre
  "#48825": { url: "/models/gr_48825.glb", at: [0.418829, 51.62446], rotation: 0 },
  // Bumps Away
  "#46757": { url: "/models/gr_46757.glb", at: [0.416744, 51.622225], rotation: 0 },
  // Billericay Tyres
  "#43181": { url: "/models/gr_43181.glb", at: [0.394676, 51.626501], rotation: 0 },
  // PG Wilkins Engineering
  "#43178": {
    url: "/models/gr_43178.glb",
    at: [0.394335, 51.626739],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Garage_on_London_Road,_Shipmans_-_geograph.org.uk_-_7275499.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // P A Autos & Tyres
  "#53931": { url: "/models/gr_53931.glb", at: [0.444024, 51.611557], rotation: 0 },
  // B M Vehicle Maintenance
  "#53848": { url: "/models/gr_53848.glb", at: [0.441375, 51.606799], rotation: 0 },
  // KSW Auto Services
  "#125975": { url: "/models/gr_125975.glb", at: [0.401553, 51.575947], rotation: 0 },
  // Halfords Autocentre
  "#137741": { url: "/models/gr_137741.glb", at: [0.446357, 51.581785], rotation: 0 },
  // National Tyres and Autocare
  "#137841": { url: "/models/gr_137841.glb", at: [0.445836, 51.582151], rotation: 0 },
  // Upminster Panelcraft
  "#144703": { url: "/models/gr_144703.glb", at: [0.45921, 51.587887], rotation: 0 },
  // DGT Wheels & Tyres
  "#133662": {
    url: "/models/gr_133662.glb",
    at: [0.431171, 51.588081],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://commons.wikimedia.org/wiki/File:Garage_on_Wash_Road,_Basildon_-_geograph.org.uk_-_6151719.jpg">Photo</a> by JThomas, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>',
  },
  // Larkin's Tyres & MOT
  "#135511": { url: "/models/gr_135511.glb", at: [0.438009, 51.58107], rotation: 0 },
  // Total Vehicle Services
  "#131752": { url: "/models/gr_131752.glb", at: [0.423156, 51.58361], rotation: 0 },
  // L V Repairs
  "#131697": { url: "/models/gr_131697.glb", at: [0.421208, 51.58249], rotation: 0 },
  // Power Developments
  "#131648": { url: "/models/gr_131648.glb", at: [0.419815, 51.582774], rotation: 0 },
  // Advanced Service Centre
  "#131766": { url: "/models/gr_131766.glb", at: [0.423624, 51.582926], rotation: 0 },
  // Falcon MOT & Service Centre
  "#130894": { url: "/models/gr_130894.glb", at: [0.421432, 51.569463], rotation: 0 },
  // Franklin Bodywork Specialist
  "#130898": { url: "/models/gr_130898.glb", at: [0.421796, 51.569668], rotation: 0 },
  // Laindon Tyre Centre
  "#130875": { url: "/models/gr_130875.glb", at: [0.420088, 51.569589], rotation: 0 },
  // Laindon Motoring Centre
  "#130877": { url: "/models/gr_130877.glb", at: [0.420201, 51.568664], rotation: 0 },
  // Car Doctor
  "#130754": { url: "/models/gr_130754.glb", at: [0.417809, 51.56926], rotation: 0 },
  // Autocraft Engineering
  "#145010": { url: "/models/gr_145010.glb", at: [0.424821, 51.567902], rotation: 0 },
  // Startrite Motors
  "#145013": { url: "/models/gr_145013.glb", at: [0.419126, 51.569675], rotation: 0 },
  // Brentwood Road Vehicle Repairs
  "#121704": { url: "/models/gr_121704.glb", at: [0.370003, 51.542927], rotation: 0 },
  // Cranham Garage
  "#107856": { url: "/models/gr_107856.glb", at: [0.267124, 51.56237], rotation: 0 },
  // Ricks Car Care
  "#103519": { url: "/models/gr_103519.glb", at: [0.256446, 51.538932], rotation: 0 },
  // Motech Body Repairs
  "#109734": { url: "/models/gr_109734.glb", at: [0.276235, 51.534065], rotation: 0 },
  // Garry Lee Panelcraft
  "#95766": { url: "/models/gr_95766.glb", at: [0.235636, 51.532701], rotation: 0 },
  // Bulphan Service Station
  "#121852": { url: "/models/gr_121852.glb", at: [0.369894, 51.552456], rotation: 0 },
  // SAR body repair
  "#125201": { url: "/models/gr_125201.glb", at: [0.399987, 51.549079], rotation: 0 },
  // AP Automotive Essex
  "#121721": { url: "/models/gr_121721.glb", at: [0.372013, 51.54272], rotation: 0 },
  // Brook Street Body & Paint
  "#121706": { url: "/models/gr_121706.glb", at: [0.370193, 51.542577], rotation: 0 },
  // 123 MOT Essex Ltd
  "#86541": { url: "/models/gr_86541.glb", at: [0.209398, 51.558191], rotation: 0 },
  // Ray Moss Auto Services
  "#89971": { url: "/models/gr_89971.glb", at: [0.219085, 51.552052], rotation: 0 },
  // Ernrick Motors
  "#76018": { url: "/models/gr_76018.glb", at: [0.197946, 51.551033], rotation: 0 },
  // J & J Tyres
  "#96489": { url: "/models/gr_96489.glb", at: [0.23507, 51.558923], rotation: 0 },
  // Combined Motor Services
  "#77263": { url: "/models/gr_77263.glb", at: [0.198329, 51.564824], rotation: 0 },
  // Havering Auto Care
  "#102584": { url: "/models/gr_102584.glb", at: [0.2457, 51.57693], rotation: 0 },
  // MPK Autos
  "#102585": { url: "/models/gr_102585.glb", at: [0.245942, 51.576898], rotation: 0 },
  // Dennis Bros
  "#72271": { url: "/models/gr_72271.glb", at: [0.191881, 51.570025], rotation: 0 },
  // Colwood Motors
  "#91060": { url: "/models/gr_91060.glb", at: [0.216989, 51.563605], rotation: 0 },
  // Tommys Bodyshop
  "#91036": { url: "/models/gr_91036.glb", at: [0.216695, 51.563655], rotation: 0 },
  // Kwik Fit
  "#15815": {
    url: "/models/gr_15815.glb",
    at: [0.223347, 51.586984],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1213569813426507">Photo</a> by Mapillary user 100593888855993 on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // M & D Autos
  "#17734": { url: "/models/gr_17734.glb", at: [0.235292, 51.578048], rotation: 0 },
  // AJ Servicing and Repairs
  "#19787": { url: "/models/gr_19787.glb", at: [0.24395, 51.578535], rotation: 0 },
  // H B Motors
  "#19743": { url: "/models/gr_19743.glb", at: [0.240469, 51.58031], rotation: 0 },
  // Arrow Tyres
  "#145012": { url: "/models/gr_145012.glb", at: [0.188236, 51.55696], rotation: 0 },
  // Richmond Road Garage
  "#71861": { url: "/models/gr_71861.glb", at: [0.188497, 51.572354], rotation: 0 },
  // Romford Auto Services
  "#71854": { url: "/models/gr_71854.glb", at: [0.188397, 51.572008], rotation: 0 },
  // T & S Autos
  "#140601": { url: "/models/gr_140601.glb", at: [0.165308, 51.56945], rotation: 0 },
  // Romford Motors
  "#59774": {
    url: "/models/gr_59774.glb",
    at: [0.166147, 51.574449],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=701755425944197">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Halfords Autocentre
  "#67536": { url: "/models/gr_67536.glb", at: [0.185412, 51.571458], rotation: 0 },
  // RM1 Tyres
  "#72026": { url: "/models/gr_72026.glb", at: [0.190177, 51.57182], rotation: 0 },
  // Douglas Autos
  "#72041": { url: "/models/gr_72041.glb", at: [0.190313, 51.571762], rotation: 0 },
  // B E Autos
  "#72048": { url: "/models/gr_72048.glb", at: [0.19037, 51.571662], rotation: 0 },
  // Victoria Garage
  "#72859": {
    url: "/models/gr_72859.glb",
    at: [0.191682, 51.576644],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=190218966282340">Photo</a> by essexboy on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // UK Gearbox
  "#72725": { url: "/models/gr_72725.glb", at: [0.189155, 51.576206], rotation: 0 },
  // Crow Lane Autos
  "#140415": { url: "/models/gr_140415.glb", at: [0.160276, 51.568839], rotation: 0 },
  // London Turbos
  "#140397": { url: "/models/gr_140397.glb", at: [0.159756, 51.568681], rotation: 0 },
  // S J Garage Services
  "#140575": { url: "/models/gr_140575.glb", at: [0.164703, 51.570012], rotation: 0 },
  // Car Colour Services
  "#60166": { url: "/models/gr_60166.glb", at: [0.168451, 51.579901], rotation: 0 },
  // Kwik Fit
  "#63775": {
    url: "/models/gr_63775.glb",
    at: [0.17294, 51.574281],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1225946722063611">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Grays Autocentres
  "#63991": {
    url: "/models/gr_63991.glb",
    at: [0.176423, 51.576327],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=736692202138855">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // London Road Tyres
  "#56331": {
    url: "/models/gr_56331.glb",
    at: [0.161118, 51.574373],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1026751582939062">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; <a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1022659690039450">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Sungate MOT
  "#140244": { url: "/models/gr_140244.glb", at: [0.146393, 51.595098], rotation: 0 },
  // AM Tyres & Motor Repair
  "#55586": {
    url: "/models/gr_55586.glb",
    at: [0.157136, 51.598369],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1217029136883037">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // B & D Tyres & Servicing
  "#55591": {
    url: "/models/gr_55591.glb",
    at: [0.157212, 51.597866],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=576212352222758">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Wizard Car Repairs
  "#55445": {
    url: "/models/gr_55445.glb",
    at: [0.152635, 51.598074],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=991641423573578">Photo</a> by IpswichEdits on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // RSK Tyres
  "#60949": {
    url: "/models/gr_60949.glb",
    at: [0.16659, 51.591942],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=1776359866612027">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // Romford MOT Centre
  "#140194": { url: "/models/gr_140194.glb", at: [0.144506, 51.593429], rotation: 0 },
  // Romford Car Body Repairs
  "#62412": { url: "/models/gr_62412.glb", at: [0.165606, 51.611318], rotation: 0 },
  // BS Autos
  "#13719": { url: "/models/gr_13719.glb", at: [0.216678, 51.591821], rotation: 0 },
  // Vauxcentre
  "#14099": { url: "/models/gr_14099.glb", at: [0.220542, 51.600288], rotation: 0 },
  // J & J Tyres
  "#14109": { url: "/models/gr_14109.glb", at: [0.221223, 51.600315], rotation: 0 },
  // Mastertec
  "#14021": { url: "/models/gr_14021.glb", at: [0.217487, 51.60006], rotation: 0 },
  // Motorsporttechnik
  "#11324": { url: "/models/gr_11324.glb", at: [0.21105, 51.590694], rotation: 0 },
  // Gallows Corner Services
  "#11791": {
    url: "/models/gr_11791.glb",
    at: [0.21494, 51.591843],
    rotation: 0,
    credit:
      '<a target="_blank" rel="noreferrer" href="https://www.mapillary.com/app/?pKey=682556754780999">Photo</a> by southglos on Mapillary, <a target="_blank" rel="noreferrer" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>',
  },
  // In Front Autos
  "#13709": { url: "/models/gr_13709.glb", at: [0.216206, 51.592128], rotation: 0 },
  // Williams Mercedes Specialist
  "#13715": { url: "/models/gr_13715.glb", at: [0.216598, 51.592278], rotation: 0 },
  // HSR Bodyworks
  "#13726": { url: "/models/gr_13726.glb", at: [0.216911, 51.591974], rotation: 0 },
  // Range Rover Engine Works
  "#20111": { url: "/models/gr_20111.glb", at: [0.243606, 51.598297], rotation: 0 },
  // Hilldene Vehicle Services
  "#10951": { url: "/models/gr_10951.glb", at: [0.20304, 51.614577], rotation: 0 },
  // RMD Garage & MOT
  "#13950": { url: "/models/gr_13950.glb", at: [0.219835, 51.59817], rotation: 0 },
  // Steer Faringdon
  "#13951": { url: "/models/gr_13951.glb", at: [0.220169, 51.598387], rotation: 0 },
  // Gallows Corner Motors
  "#13705": { url: "/models/gr_13705.glb", at: [0.216008, 51.591388], rotation: 0 },
  // GC Auto Tech
  "#11803": { url: "/models/gr_11803.glb", at: [0.215396, 51.592075], rotation: 0 },
  // Steer Harold Wood
  "#19913": { url: "/models/gr_19913.glb", at: [0.239008, 51.59547], rotation: 0 },
  // Harold Wood Audi Service Centre
  "#19908": { url: "/models/gr_19908.glb", at: [0.238448, 51.595246], rotation: 0 },
  // Essex Porsche Specialist
  "#21090": { url: "/models/gr_21090.glb", at: [0.247846, 51.599596], rotation: 0 },
  // Wymans Auto Services
  "#11786": { url: "/models/gr_11786.glb", at: [0.214744, 51.591968], rotation: 0 },
  "#144975": { url: "/models/rw_144975.glb", at: [0.295565, 51.626935], rotation: 0 },
  // Regent Way and Ongar Road, second pass (81 plots, files rw2_<plot id>). Plot outlines;
  // houses, shops, the Hawthorn nursing home, the surgeries and St George's follow essexboy's
  // 2015+ Mapillary photos, David Howard's Geograph photo and current Google Street View
  // imagery used as reference only (not redistributed; see tools/blender/regentway2/).
  // Brentwood Resource Centre, Greenwich Avenue
  "#411": { url: "/models/rw2_411.glb", at: [0.294357, 51.626843], rotation: 0 },
  // 191 Ongar Road
  "#1593": { url: "/models/rw2_1593.glb", at: [0.29831, 51.627028], rotation: 0 },
  // 199 Ongar Road
  "#1594": { url: "/models/rw2_1594.glb", at: [0.298062, 51.627151], rotation: 0 },
  // Ongar Road, about 203-205
  "#1595": { url: "/models/rw2_1595.glb", at: [0.297844, 51.627218], rotation: 0 },
  // Ongar Road, about 207-209
  "#1596": { url: "/models/rw2_1596.glb", at: [0.297701, 51.627281], rotation: 0 },
  // Ongar Road, about 207-209
  "#1597": { url: "/models/rw2_1597.glb", at: [0.297765, 51.627255], rotation: 0 },
  // Ongar Road, about 203-205
  "#1598": { url: "/models/rw2_1598.glb", at: [0.297909, 51.627192], rotation: 0 },
  // 294 Ongar Road area, left half
  "#1602": {
    url: "/models/rw2_1602.glb",
    at: [0.294467, 51.628036],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // Ongar Road, about 278
  "#1604": {
    url: "/models/rw2_1604.glb",
    at: [0.295033, 51.62791],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // 282 Ongar Road
  "#1605": {
    url: "/models/rw2_1605.glb",
    at: [0.294885, 51.627953],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // 280 Ongar Road
  "#1606": {
    url: "/models/rw2_1606.glb",
    at: [0.294958, 51.627935],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // Ongar Road, red terrace (about 284-290)
  "#1611": {
    url: "/models/rw2_1611.glb",
    at: [0.294793, 51.627969],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // Ongar Road, red terrace (about 284-290)
  "#1612": {
    url: "/models/rw2_1612.glb",
    at: [0.294737, 51.627982],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // Ongar Road, red terrace (about 284-290)
  "#1613": {
    url: "/models/rw2_1613.glb",
    at: [0.294683, 51.627998],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // Ongar Road, red terrace (about 284-290)
  "#1614": {
    url: "/models/rw2_1614.glb",
    at: [0.294629, 51.62802],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // Ongar Road, red Victorian pair (about 217-221)
  "#1624": { url: "/models/rw2_1624.glb", at: [0.297254, 51.62746], rotation: 0 },
  // Ongar Road, about 217
  "#1625": { url: "/models/rw2_1625.glb", at: [0.297396, 51.627391], rotation: 0 },
  // Ongar Road, about 211-213
  "#1626": { url: "/models/rw2_1626.glb", at: [0.297549, 51.627344], rotation: 0 },
  // Ongar Road, red Victorian pair (about 217-221)
  "#1627": { url: "/models/rw2_1627.glb", at: [0.297319, 51.627437], rotation: 0 },
  // 215 Ongar Road
  "#1628": { url: "/models/rw2_1628.glb", at: [0.29746, 51.627363], rotation: 0 },
  // Ongar Road, about 211-213
  "#1629": { url: "/models/rw2_1629.glb", at: [0.297616, 51.627314], rotation: 0 },
  // 195 Ongar Road
  "#1630": { url: "/models/rw2_1630.glb", at: [0.298173, 51.627092], rotation: 0 },
  // Ongar Road, about 206-208
  "#1631": { url: "/models/rw2_1631.glb", at: [0.297761, 51.626945], rotation: 0 },
  // Ongar Road, about 206-208
  "#1632": { url: "/models/rw2_1632.glb", at: [0.297826, 51.626914], rotation: 0 },
  // Ongar Road, about 222
  "#1645": { url: "/models/rw2_1645.glb", at: [0.297224, 51.627141], rotation: 0 },
  // Ongar Road, about 220
  "#1646": { url: "/models/rw2_1646.glb", at: [0.297287, 51.627112], rotation: 0 },
  // Ongar Road, about 216
  "#1647": { url: "/models/rw2_1647.glb", at: [0.297351, 51.627087], rotation: 0 },
  // Flats, about 210 Ongar Road
  "#1648": { url: "/models/rw2_1648.glb", at: [0.297559, 51.626985], rotation: 0 },
  // 214 Ongar Road
  "#1649": { url: "/models/rw2_1649.glb", at: [0.297414, 51.627066], rotation: 0 },
  // Terrace by the green, off Greenwich Avenue (includes number 4)
  "#28955": { url: "/models/rw2_28955.glb", at: [0.295258, 51.626538], rotation: 0 },
  // 16-26 Regent Way
  "#28975": { url: "/models/rw2_28975.glb", at: [0.296002, 51.626695], rotation: 0 },
  // Former hospital pavilions, Kensington Way and Burntwood Square
  "#28989": { url: "/models/rw2_28989.glb", at: [0.296419, 51.62603], rotation: 0 },
  // 28 Regent Way and neighbours
  "#28994": { url: "/models/rw2_28994.glb", at: [0.296585, 51.626896], rotation: 0 },
  // Converted hospital block with tower, Regent Way and Richmond Avenue
  "#29000": { url: "/models/rw2_29000.glb", at: [0.296834, 51.626519], rotation: 0 },
  // 26-32 Chelsea Way
  "#29006": { url: "/models/rw2_29006.glb", at: [0.297038, 51.626762], rotation: 0 },
  // 204 Ongar Road
  "#29028": { url: "/models/rw2_29028.glb", at: [0.297894, 51.626814], rotation: 0 },
  // 200 Ongar Road
  "#29035": { url: "/models/rw2_29035.glb", at: [0.298043, 51.626755], rotation: 0 },
  // 196 Ongar Road
  "#29039": { url: "/models/rw2_29039.glb", at: [0.298205, 51.626695], rotation: 0 },
  // 194 Ongar Road
  "#29045": { url: "/models/rw2_29045.glb", at: [0.298386, 51.626618], rotation: 0 },
  // 187 Ongar Road
  "#29048": { url: "/models/rw2_29048.glb", at: [0.298505, 51.62698], rotation: 0 },
  // Ongar Road, about 190-192
  "#29052": { url: "/models/rw2_29052.glb", at: [0.298563, 51.626531], rotation: 0 },
  // Ongar Road, about 183
  "#29053": { url: "/models/rw2_29053.glb", at: [0.298653, 51.626905], rotation: 0 },
  // 181 Ongar Road
  "#29054": { url: "/models/rw2_29054.glb", at: [0.298761, 51.626816], rotation: 0 },
  // 179 Ongar Road
  "#29056": { url: "/models/rw2_29056.glb", at: [0.298901, 51.626749], rotation: 0 },
  // Flats at Geary Court, by Ongar Road
  "#29060": { url: "/models/rw2_29060.glb", at: [0.299007, 51.626136], rotation: 0 },
  // Ongar Road, about 177
  "#29061": { url: "/models/rw2_29061.glb", at: [0.299042, 51.626677], rotation: 0 },
  // Pair of houses, Regent Way (north end)
  "#29150": { url: "/models/rw2_29150.glb", at: [0.295467, 51.627404], rotation: 0 },
  // Sandwich bakery and Wong's, Ongar Road
  "#29165": {
    url: "/models/rw2_29165.glb",
    at: [0.295791, 51.628124],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // Morrisons Daily, Post Office and Ongar Kebab, 255-261 Ongar Road
  "#29174": {
    url: "/models/rw2_29174.glb",
    at: [0.29602, 51.628003],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // Outbuilding behind the Ongar Road shops
  "#29181": { url: "/models/rw2_29181.glb", at: [0.296142, 51.628188], rotation: 0 },
  // Ongar Road Pharmacy (Medicspot Clinic) and neighbours, 243-249 Ongar Road
  "#29190": {
    url: "/models/rw2_29190.glb",
    at: [0.296328, 51.627884],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // Store behind the pharmacy, Ongar Road
  "#29193": { url: "/models/rw2_29193.glb", at: [0.296403, 51.628041], rotation: 0 },
  // St George's Church, Ongar Road
  "#26627": {
    url: "/models/rw2_26627.glb",
    at: [0.292559, 51.628412],
    rotation: 0,
    credit: ST_GEORGES_CREDIT,
  },
  // Ongar Road, row north of the mini-roundabout (about 287-303)
  "#26653": {
    url: "/models/rw2_26653.glb",
    at: [0.293078, 51.628874],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // Ongar Road, row north of the mini-roundabout (about 287-303)
  "#26654": {
    url: "/models/rw2_26654.glb",
    at: [0.293114, 51.628836],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // Ongar Road, row north of the mini-roundabout (about 287-303)
  "#26659": {
    url: "/models/rw2_26659.glb",
    at: [0.293177, 51.628785],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // Ongar Road, row north of the mini-roundabout (about 287-303)
  "#26662": {
    url: "/models/rw2_26662.glb",
    at: [0.293214, 51.628745],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // Ongar Road, row north of the mini-roundabout (about 287-303)
  "#26665": {
    url: "/models/rw2_26665.glb",
    at: [0.293272, 51.62869],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // Ongar Road, row north of the mini-roundabout (about 287-303)
  "#26666": {
    url: "/models/rw2_26666.glb",
    at: [0.293308, 51.62865],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // Ongar Road, row north of the mini-roundabout (about 287-303)
  "#26672": {
    url: "/models/rw2_26672.glb",
    at: [0.293378, 51.628591],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // Ongar Road, row north of the mini-roundabout (about 287-303)
  "#26673": {
    url: "/models/rw2_26673.glb",
    at: [0.293408, 51.628557],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // 283-285 Ongar Road
  "#26677": { url: "/models/rw2_26677.glb", at: [0.29354, 51.628471], rotation: 0 },
  // 298 Ongar Road
  "#26696": {
    url: "/models/rw2_26696.glb",
    at: [0.293978, 51.628097],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // 296 Ongar Road
  "#26699": {
    url: "/models/rw2_26699.glb",
    at: [0.294074, 51.628088],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // Flats at The Courtyard, Ongar Road
  "#26705": {
    url: "/models/rw2_26705.glb",
    at: [0.294269, 51.628358],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // 294 Ongar Road area, right half
  "#26708": {
    url: "/models/rw2_26708.glb",
    at: [0.294318, 51.628057],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // The Robin (Robin Hood), Ongar Road
  "#26728": {
    url: "/models/rw2_26728.glb",
    at: [0.294787, 51.628314],
    rotation: 0,
    credit: ONGAR_ROAD_CREDIT,
  },
  // 59-63 Little Highwood Way
  "#26730": { url: "/models/rw2_26730.glb", at: [0.294838, 51.627596], rotation: 0 },
  // 65 Little Highwood Way and carport
  "#26737": { url: "/models/rw2_26737.glb", at: [0.295115, 51.627488], rotation: 0 },
  // Hawthorn nursing home, main block, Regent Way
  "#877": { url: "/models/rw2_877.glb", at: [0.295827, 51.627117], rotation: 0 },
  // Hawthorn nursing home, 38 Regent Way
  "#876": { url: "/models/rw2_876.glb", at: [0.29617, 51.62708], rotation: 0 },
  // Hawthorn nursing home, east block, Regent Way
  "#875": { url: "/models/rw2_875.glb", at: [0.296303, 51.626948], rotation: 0 },
  // 225 Ongar Road
  "#1599": { url: "/models/rw2_1599.glb", at: [0.297109, 51.627528], rotation: 0 },
  // 223 Ongar Road
  "#1600": { url: "/models/rw2_1600.glb", at: [0.297167, 51.62751], rotation: 0 },
  // 229-231 Ongar Road
  "#1601": { url: "/models/rw2_1601.glb", at: [0.296981, 51.627587], rotation: 0 },
  // 241 Ongar Road
  "#1620": { url: "/models/rw2_1620.glb", at: [0.296475, 51.627797], rotation: 0 },
  // 239 Ongar Road
  "#1621": { url: "/models/rw2_1621.glb", at: [0.296581, 51.627767], rotation: 0 },
  // 235-237 Ongar Road
  "#1622": { url: "/models/rw2_1622.glb", at: [0.296744, 51.627709], rotation: 0 },
  // 233 Ongar Road
  "#1623": { url: "/models/rw2_1623.glb", at: [0.296865, 51.627629], rotation: 0 },
  // Highwood Surgery, Greenwich Avenue
  "#285": { url: "/models/rw2_285.glb", at: [0.29496, 51.6267], rotation: 0 },
  // The Brambles Surgery, Greenwich Avenue
  "#434": { url: "/models/rw2_434.glb", at: [0.29486, 51.62658], rotation: 0 },
  // Billericay High Street (tiles 29_9, 29_10, 30_10, 30_11): 59 plots, files bhs_<plot id>.
  // Plot outlines from OpenStreetMap; fronts follow Google Street View of High Street and satellite
  // view, used as reference only (not redistributed; see tools/blender/billericayhs/).
  // Billericay Police Station
  "#46714": { url: "/models/bhs_46714.glb", at: [0.415524, 51.622373], rotation: 0 },
  // Creatures Great And Small
  "#46724": { url: "/models/bhs_46724.glb", at: [0.416395, 51.622361], rotation: 0 },
  // Billericay Antiques
  "#46725": { url: "/models/bhs_46725.glb", at: [0.416411, 51.622184], rotation: 0 },
  // Billericay Library
  "#47137": { url: "/models/bhs_47137.glb", at: [0.415682, 51.622902], rotation: 0 },
  // Poundland
  "#47141": { url: "/models/bhs_47141.glb", at: [0.415875, 51.624322], rotation: 0 },
  // Schools Ministry Billericay
  "#47144": { url: "/models/bhs_47144.glb", at: [0.415917, 51.622666], rotation: 0 },
  // Bairstow Eves, Lloyds Pharmacy and Greggs
  "#47146": { url: "/models/bhs_47146.glb", at: [0.41593, 51.624068], rotation: 0 },
  // Property Specialists
  "#47147": { url: "/models/bhs_47147.glb", at: [0.415944, 51.623633], rotation: 0 },
  // Abbotts Countrywide
  "#47148": { url: "/models/bhs_47148.glb", at: [0.415944, 51.62369], rotation: 0 },
  // Georgian red-brick house, High Street
  "#47151": { url: "/models/bhs_47151.glb", at: [0.416011, 51.623154], rotation: 0 },
  // MM Clinic
  "#47152": { url: "/models/bhs_47152.glb", at: [0.416014, 51.623328], rotation: 0 },
  // The Red Lion
  "#47164": { url: "/models/bhs_47164.glb", at: [0.416247, 51.624424], rotation: 0 },
  // A&T Nail Lounge
  "#47167": { url: "/models/bhs_47167.glb", at: [0.41638, 51.622505], rotation: 0 },
  // The Tooth Club and Sayers
  "#47168": { url: "/models/bhs_47168.glb", at: [0.416382, 51.624641], rotation: 0 },
  // Bairstow Eves
  "#47169": { url: "/models/bhs_47169.glb", at: [0.416385, 51.623839], rotation: 0 },
  // O'Connells
  "#47171": { url: "/models/bhs_47171.glb", at: [0.416407, 51.62378], rotation: 0 },
  // Esquires Barbers
  "#47173": { url: "/models/bhs_47173.glb", at: [0.41643, 51.624839], rotation: 0 },
  // Fantasy Weddings
  "#47174": { url: "/models/bhs_47174.glb", at: [0.416436, 51.622629], rotation: 0 },
  // Iceland
  "#47178": { url: "/models/bhs_47178.glb", at: [0.416484, 51.624953], rotation: 0 },
  // Gimme Shooz
  "#47180": { url: "/models/bhs_47180.glb", at: [0.416533, 51.623986], rotation: 0 },
  // The Billericay, clothes shop and KFC
  "#47182": { url: "/models/bhs_47182.glb", at: [0.416547, 51.623143], rotation: 0 },
  // Billericay Delivery Office
  "#47186": { url: "/models/bhs_47186.glb", at: [0.416649, 51.622859], rotation: 0 },
  // O'Connells
  "#47192": { url: "/models/bhs_47192.glb", at: [0.416754, 51.624138], rotation: 0 },
  // New Look
  "#47195": { url: "/models/bhs_47195.glb", at: [0.416772, 51.624964], rotation: 0 },
  // Waitrose
  "#47196": { url: "/models/bhs_47196.glb", at: [0.416844, 51.623628], rotation: 0 },
  // Hattons, Quirks and The Beauty Retreat
  "#47197": { url: "/models/bhs_47197.glb", at: [0.416884, 51.62434], rotation: 0 },
  // One Stop
  "#47198": { url: "/models/bhs_47198.glb", at: [0.416888, 51.625134], rotation: 0 },
  // ASK Italian
  "#47201": { url: "/models/bhs_47201.glb", at: [0.417012, 51.625244], rotation: 0 },
  // Colchester Travel, Windows & Doors, Jenningsbet and The Bay Tree
  "#47204": { url: "/models/bhs_47204.glb", at: [0.417118, 51.624665], rotation: 0 },
  // Santander, Post Office and Caffè Nero
  "#47207": { url: "/models/bhs_47207.glb", at: [0.417268, 51.625534], rotation: 0 },
  // The Fragrance Shop
  "#47211": { url: "/models/bhs_47211.glb", at: [0.417454, 51.624918], rotation: 0 },
  // Superdrug
  "#47213": { url: "/models/bhs_47213.glb", at: [0.417465, 51.624825], rotation: 0 },
  // Lewis Yates
  "#47214": { url: "/models/bhs_47214.glb", at: [0.417475, 51.625001], rotation: 0 },
  // Costa Coffee
  "#47215": { url: "/models/bhs_47215.glb", at: [0.417518, 51.625083], rotation: 0 },
  // N Shelley, Kodak Express and Toni&Guy
  "#47216": { url: "/models/bhs_47216.glb", at: [0.417535, 51.625778], rotation: 0 },
  // The Cater Museum
  cater: { url: "/models/bhs_47217.glb", at: [0.417541, 51.625175], rotation: 0 },
  // Gallery
  "#48779": { url: "/models/bhs_48779.glb", at: [0.417693, 51.62522], rotation: 0 },
  // WHSmith, Cafe Roma and Specsavers
  "#48784": { url: "/models/bhs_48784.glb", at: [0.417857, 51.625377], rotation: 0 },
  // NU ROSE, Anthony Formal Wear, The Bridal Room, Amico Italian, Holly & Co, The Boutique
  "#48788": { url: "/models/bhs_48788.glb", at: [0.41802, 51.626347], rotation: 0 },
  // Maggio Lounge, M&Co and Bellac Nails
  "#48790": { url: "/models/bhs_48790.glb", at: [0.418113, 51.625656], rotation: 0 },
  // St Mary Magdalen, Billericay
  billericaychurch: { url: "/models/bhs_48797.glb", at: [0.41822, 51.625933], rotation: 0 },
  // The Blue Boar
  "#48803": { url: "/models/bhs_48803.glb", at: [0.418372, 51.626987], rotation: 0 },
  // The Chequers Inn
  "#48805": { url: "/models/bhs_48805.glb", at: [0.418488, 51.62623], rotation: 0 },
  // R G & P R Goodspeed
  "#48806": { url: "/models/bhs_48806.glb", at: [0.418564, 51.626051], rotation: 0 },
  // Harry's Bar
  "#48815": { url: "/models/bhs_48815.glb", at: [0.418721, 51.626354], rotation: 0 },
  // Hackers
  "#48822": { url: "/models/bhs_48822.glb", at: [0.418807, 51.626479], rotation: 0 },
  // Aaron Domestics
  "#48828": { url: "/models/bhs_48828.glb", at: [0.418901, 51.626586], rotation: 0 },
  // Go Vape, The Barber Shop and The Gift Room
  "#48830": { url: "/models/bhs_48830.glb", at: [0.419008, 51.626806], rotation: 0 },
  // Flamingo
  "#49205": { url: "/models/bhs_49205.glb", at: [0.418485, 51.627166], rotation: 0 },
  // Caffè Deli, F.E. Farrer and Cloud 9
  "#49216": { url: "/models/bhs_49216.glb", at: [0.41885, 51.627344], rotation: 0 },
  // JEM Studios
  "#49217": { url: "/models/bhs_49217.glb", at: [0.418852, 51.627805], rotation: 0 },
  // The Railway
  "#49228": { url: "/models/bhs_49228.glb", at: [0.419181, 51.62813], rotation: 0 },
  // Natures Table, Bellfontaines, Bellac Nails, dental practice and The Olde Pantry
  "#49232": { url: "/models/bhs_49232.glb", at: [0.419299, 51.627068], rotation: 0 },
  // Billericay News
  "#49235": { url: "/models/bhs_49235.glb", at: [0.419454, 51.627994], rotation: 0 },
  // House with bay, High Street
  "#49238": { url: "/models/bhs_49238.glb", at: [0.419538, 51.627747], rotation: 0 },
  // The Crown
  "#49242": { url: "/models/bhs_49242.glb", at: [0.41959, 51.62807], rotation: 0 },
  // Olive & Co
  "#49243": { url: "/models/bhs_49243.glb", at: [0.419622, 51.62744], rotation: 0 },
  // House, High Street
  "#49251": { url: "/models/bhs_49251.glb", at: [0.419785, 51.627793], rotation: 0 },
  // House, High Street (set back)
  "#49253": { url: "/models/bhs_49253.glb", at: [0.419829, 51.627653], rotation: 0 },
  // Billericay outlying sites (tiles 28_9 to 32_12): 35 plots, files btp_<plot id>.
  // Plot outlines from OpenStreetMap; buildings and grounds follow Google Street View
  // and satellite view, used as reference only (not redistributed; see
  // tools/blender/billericay-places/).
  // ALDI
  "#48077": { url: "/models/btp_48077.glb", at: [0.414424, 51.637587], rotation: 0 },
  // Sainsbury's Local
  "#45351": { url: "/models/btp_45351.glb", at: [0.409924, 51.631065], rotation: 0 },
  // Tesco Express
  "#51549": { url: "/models/btp_51549.glb", at: [0.428371, 51.626476], rotation: 0 },
  // Co-op Food
  "#134239": { url: "/models/btp_134239.glb", at: [0.428036, 51.638307], rotation: 0 },
  // Premier Queens Park Store
  "#48071": { url: "/models/btp_48071.glb", at: [0.41427, 51.636228], rotation: 0 },
  // Premier (Greens Farm Lane)
  "#51691": { url: "/models/btp_51691.glb", at: [0.430182, 51.625798], rotation: 0 },
  // One Stop Convenience Stores
  "#50758": { url: "/models/btp_50758.glb", at: [0.430575, 51.613235], rotation: 0 },
  // Cafe in the Park
  "#47829": { url: "/models/btp_47829.glb", at: [0.417308, 51.632797], rotation: 0 },
  // Billericay Swimming Pool
  "#47788": { url: "/models/btp_47788.glb", at: [0.415654, 51.632588], rotation: 0 },
  // The Billericay School
  "#48728": { url: "/models/btp_48728.glb", at: [0.419099, 51.618317], rotation: 0 },
  // Mayflower High School
  "#134405": { url: "/models/btp_134405.glb", at: [0.43116, 51.638559], rotation: 0 },
  // Billericay Town Football Club
  "#44465": { url: "/models/btp_44465.glb", at: [0.404055, 51.621951], rotation: 0 },
  // Billericay Cricket Club
  "#43480": { url: "/models/btp_43480.glb", at: [0.400712, 51.622492], rotation: 0 },
  // Billericay Lawn Tennis Club
  "#43563": { url: "/models/btp_43563.glb", at: [0.402211, 51.623632], rotation: 0 },
  // Hannakins Farm Community Centre
  "#127538": { url: "/models/btp_127538.glb", at: [0.40605, 51.640882], rotation: 0 },
  // Kindred Mayflower Nursery And Pre-School
  "#134358": { url: "/models/btp_134358.glb", at: [0.429993, 51.639042], rotation: 0 },
  // Mayflower Service Station
  "#47498": { url: "/models/btp_47498.glb", at: [0.417296, 51.629955], rotation: 0 },
  // Players Lounge
  "#47460": { url: "/models/btp_47460.glb", at: [0.416285, 51.630023], rotation: 0 },
  // The Chantry Centre
  "#48855": { url: "/models/btp_48855.glb", at: [0.419353, 51.626279], rotation: 0 },
  // Lake Meadows
  "#47509": { url: "/models/btp_47509.glb", at: [0.415668, 51.633482], rotation: 0 },
  // Lake Meadows
  "#49493": { url: "/models/btp_49493.glb", at: [0.419982, 51.634121], rotation: 0 },
  // Festival Gardens
  "#49160": { url: "/models/btp_49160.glb", at: [0.420788, 51.627707], rotation: 0 },
  // Garden of Peace Old Burial Ground
  "#48775": { url: "/models/btp_48775.glb", at: [0.418216, 51.623875], rotation: 0 },
  // Queen Elizabeth II Field
  "#46468": { url: "/models/btp_46468.glb", at: [0.41297, 51.621406], rotation: 0 },
  // Norsey Meadow
  "#51845": { url: "/models/btp_51845.glb", at: [0.428405, 51.629111], rotation: 0 },
  // Black Cat Meadow
  "#51853": { url: "/models/btp_51853.glb", at: [0.431884, 51.627887], rotation: 0 },
  // Norsey Wood
  "#51843": { url: "/models/btp_51843.glb", at: [0.429329, 51.629752], rotation: 0 },
  // Norsey Wood
  "#52082": { url: "/models/btp_52082.glb", at: [0.430048, 51.632529], rotation: 0 },
  // Norsey Wood
  "#53586": { url: "/models/btp_53586.glb", at: [0.435084, 51.630135], rotation: 0 },
  // Norsey Wood
  "#53768": { url: "/models/btp_53768.glb", at: [0.435882, 51.633515], rotation: 0 },
  // Mill Meadows Nature Reserve
  "#48657": { url: "/models/btp_48657.glb", at: [0.422264, 51.6207], rotation: 0 },
  // Mill Meadows Nature Reserve
  "#51232": { url: "/models/btp_51232.glb", at: [0.427686, 51.620106], rotation: 0 },
  // Mill Meadows Nature Reserve
  "#48771": { url: "/models/btp_48771.glb", at: [0.42244, 51.622827], rotation: 0 },
  // Mill Meadows Nature Reserve
  "#50863": { url: "/models/btp_50863.glb", at: [0.426932, 51.617412], rotation: 0 },
  // Mill Meadows Nature Reserve
  "#51322": { url: "/models/btp_51322.glb", at: [0.425821, 51.622824], rotation: 0 },
  // Petrol stations, built by tools/blender/petrol/ from their outlines on the map.
  // Esso Collier Row
  "#55522": { url: "/models/pt_55522.glb", at: [0.15538, 51.598092], rotation: 0 },
  // Esso Coopers Arms
  "#63468": { url: "/models/pt_63468.glb", at: [0.176778, 51.565816], rotation: 0 },
  // Sainsbury's Petrol Station
  "#64000": { url: "/models/pt_64000.glb", at: [0.178101, 51.576168], rotation: 0 },
  // Texaco Eastern Avenue East
  "#64640": { url: "/models/pt_64640.glb", at: [0.175464, 51.588709], rotation: 0 },
  // Shell Rise Park
  "#65269": { url: "/models/pt_65269.glb", at: [0.179102, 51.591305], rotation: 0 },
  // Esso Upper Rainham Road
  "#70530": { url: "/models/pt_70530.glb", at: [0.188508, 51.556959], rotation: 0 },
  // Esso Main Road Romford
  "#68340": { url: "/models/pt_68340.glb", at: [0.186903, 51.582004], rotation: 0 },
  // BP Harrow Service Station
  "#82249": { url: "/models/pt_82249.glb", at: [0.203648, 51.565022], rotation: 0 },
  // Esso Brentwood Road Romford
  "#78016": { url: "/models/pt_78016.glb", at: [0.19608, 51.573799], rotation: 0 },
  // Texaco Billet Lane
  "#91476": { url: "/models/pt_91476.glb", at: [0.219307, 51.567725], rotation: 0 },
  // BP A127 Hornchurch westbound
  "#17786": { url: "/models/pt_17786.glb", at: [0.236057, 51.580809], rotation: 0 },
  // BP A127 Hornchurch eastbound
  "#145001": { url: "/models/pt_145001.glb", at: [0.240029, 51.579915], rotation: 0 },
  // Shell Corbets Tey Road
  "#101805": { url: "/models/pt_101805.glb", at: [0.247104, 51.552637], rotation: 0 },
  // Shell St Mary's Lane
  "#102317": { url: "/models/pt_102317.glb", at: [0.251178, 51.555989], rotation: 0 },
  // BP Four Wantz
  "#143099": { url: "/models/pt_143099.glb", at: [0.245204, 51.71301], rotation: 0 },
  // Shell Brook Street
  "#22439": { url: "/models/pt_22439.glb", at: [0.264966, 51.609023], rotation: 0 },
  // BP Ongar Road
  "#26791": { url: "/models/pt_26791.glb", at: [0.288544, 51.632126], rotation: 0 },
  // Esso South Ockendon
  "#113787": { url: "/models/pt_113787.glb", at: [0.297708, 51.5245], rotation: 0 },
  // Esso A127 Little Warley eastbound
  "#116689": { url: "/models/pt_116689.glb", at: [0.313216, 51.574686], rotation: 0 },
  // Esso A127 Little Warley westbound
  "#116684": { url: "/models/pt_116684.glb", at: [0.312912, 51.575197], rotation: 0 },
  // BP Hutton Mount
  "#36002": { url: "/models/pt_36002.glb", at: [0.331634, 51.631198], rotation: 0 },
  // BP Shenfield
  "#38627": { url: "/models/pt_38627.glb", at: [0.344754, 51.645356], rotation: 0 },
  // BP Ingrave
  "#38728": { url: "/models/pt_38728.glb", at: [0.347226, 51.599087], rotation: 0 },
  // Toomey Filling Station
  "#125957": { url: "/models/pt_125957.glb", at: [0.398538, 51.574717], rotation: 0 },
  // BP Billericay
  "#49197": { url: "/models/pt_49197.glb", at: [0.418293, 51.629326], rotation: 0 },
  // Esso A127 Laindon
  "#131681": { url: "/models/pt_131681.glb", at: [0.420863, 51.584219], rotation: 0 },
  // BP A127 Laindon
  "#131787": { url: "/models/pt_131787.glb", at: [0.424177, 51.583674], rotation: 0 },
  // Gulf Billericay
  "#52946": { url: "/models/pt_52946.glb", at: [0.43235, 51.613879], rotation: 0 },
  // Tesco Petrol Gallows Corner
  "#13771": { url: "/models/pt_13771.glb", at: [0.220283, 51.592331], rotation: 0 },
  // Tesco Petrol Roneo Corner
  "#71661": { url: "/models/pt_71661.glb", at: [0.191669, 51.566726], rotation: 0 },
  // Tesco Petrol Langdon Hills
  "#125570": { url: "/models/pt_125570.glb", at: [0.400141, 51.568414], rotation: 0 },
  // EG On the Move Norton Heath
  "#117397": { url: "/models/pt_117397.glb", at: [0.31095, 51.710519], rotation: 0 },
  // Esso London Road
  "#145004": { url: "/models/pt_145004.glb", at: [0.291077, 51.616935], rotation: 0 },
  // Esso Ongar
  "#145002": { url: "/models/pt_145002.glb", at: [0.244559, 51.70691], rotation: 0 },
  // Esso Faringdon Avenue
  "#145000": { url: "/models/pt_145000.glb", at: [0.216927, 51.597254], rotation: 0 },
  // Esso Harold Park
  "#145003": { url: "/models/pt_145003.glb", at: [0.248442, 51.603859], rotation: 0 },
  // Shell Warley Hill
  "#145005": { url: "/models/pt_145005.glb", at: [0.297689, 51.607261], rotation: 0 },
  // Outlying settlements: Ingatestone, Ingrave, Herongate, Basildon and Chipping
  // Ongar (tiles 16_8 to 33_-1): 36 plots, files igp_/inp_/hrp_/bsp_/ogp_<plot id>.
  // Four pub plots (33112, 38844, 40415, 41926) already have pub models from
  // tools/blender/pubs/ (pb_*), so they are not repeated here.
  // Plot outlines from OpenStreetMap; buildings and grounds follow Google satellite
  // view, used as reference only (not redistributed; see tools/blender/*-places/).
  // Three Arch Bridge Community Hall
  "#31808": { url: "/models/inp_31808.glb", at: [0.320744, 51.614597], rotation: 0 },
  // St Stephen's Church
  "#32998": { url: "/models/inp_32998.glb", at: [0.325526, 51.612167], rotation: 0 },
  // A&S Supermarket
  "#33111": { url: "/models/inp_33111.glb", at: [0.327454, 51.612024], rotation: 0 },
  // Birches Wood
  "#34793": { url: "/models/inp_34793.glb", at: [0.335132, 51.61226], rotation: 0 },
  // Ingrave Johnstone C of E School
  "#36864": { url: "/models/inp_36864.glb", at: [0.344788, 51.600131], rotation: 0 },
  // St Andrew's Methodist Church
  "#38680": { url: "/models/hrp_38680.glb", at: [0.352327, 51.594977], rotation: 0 },
  // Ingrave Common
  "#38687": { url: "/models/inp_38687.glb", at: [0.347938, 51.598456], rotation: 0 },
  // Herongate Store
  "#38775": { url: "/models/hrp_38775.glb", at: [0.348842, 51.596976], rotation: 0 },
  // Herongate Cycles
  "#38837": { url: "/models/hrp_38837.glb", at: [0.350847, 51.596485], rotation: 0 },
  // Football grounds of Brentwood's clubs, built by tools/blender/stadiums/build_grounds.py.
  // Brentwood Town (The Arena), Hornchurch FC, Harold Hill FC, Shenfield Association FC,
  // Emerson & Upminster FC (Upminster Hall Playing Fields), Ongar Town FC, Romford FC,
  // Harold Wood Athletic FC and Forest Glade FC. Outlines from the park plots; stands and pitches
  // follow maps and aerial references (docs/build/stadiums.md).
  "#29439": { url: "/models/bwfc_29439.glb", at: [0.300607, 51.634019], rotation: 0 },
  "#99044": { url: "/models/bwfc_99044.glb", at: [0.238359, 51.556552], rotation: 0 },
  "#20436": { url: "/models/bwfc_20436.glb", at: [0.243477, 51.606718], rotation: 0 },
  "#38935": { url: "/models/bwfc_38935.glb", at: [0.346456, 51.621711], rotation: 0 },
  "#104943": { url: "/models/bwfc_104943.glb", at: [0.257807, 51.56776], rotation: 0 },
  "#103193": { url: "/models/bwfc_103193.glb", at: [0.245858, 51.708616], rotation: 0 },
  "#56979": { url: "/models/bwfc_56979.glb", at: [0.164448, 51.587274], rotation: 0 },
  "#19857": { url: "/models/bwfc_19857.glb", at: [0.239552, 51.587133], rotation: 0 },
  "#138056": { url: "/models/bwfc_138056.glb", at: [0.445573, 51.597216], rotation: 0 },
  // Herongate Athletic FC Playing Fields
  "#40382": { url: "/models/hrp_40382.glb", at: [0.359029, 51.593554], rotation: 0 },
  // The Green
  "#40384": { url: "/models/hrp_40384.glb", at: [0.354183, 51.592625], rotation: 0 },
  // Herongate Athletic FC
  "#41510": { url: "/models/hrp_41510.glb", at: [0.360385, 51.593467], rotation: 0 },
  // Meadow
  "#100707": { url: "/models/ogp_100707.glb", at: [0.243137, 51.705811], rotation: 0 },
  // Ongar Wood
  "#100786": { url: "/models/ogp_100786.glb", at: [0.238829, 51.709205], rotation: 0 },
  // Allotments
  "#102964": { url: "/models/ogp_102964.glb", at: [0.247309, 51.702412], rotation: 0 },
  // Love Lane Park
  "#103098": { url: "/models/ogp_103098.glb", at: [0.248785, 51.707432], rotation: 0 },
  // Playground
  "#103107": { url: "/models/ogp_103107.glb", at: [0.250373, 51.707213], rotation: 0 },
  // Great Stony Park
  "#103192": { url: "/models/ogp_103192.glb", at: [0.247356, 51.711642], rotation: 0 },
  // Herongate Wood
  "#122638": { url: "/models/hrp_122638.glb", at: [0.378629, 51.594889], rotation: 0 },
  // Ingatestone Junior School
  "#122975": { url: "/models/igp_122975.glb", at: [0.37662, 51.670585], rotation: 0 },
  // Christie Hall
  "#123060": { url: "/models/igp_123060.glb", at: [0.378351, 51.670571], rotation: 0 },
  // Ingatestone Infants School
  "#123287": { url: "/models/igp_123287.glb", at: [0.378547, 51.674094], rotation: 0 },
  // Fair Field
  "#123769": { url: "/models/igp_123769.glb", at: [0.386778, 51.669441], rotation: 0 },
  // The Lounge Cafe
  "#124229": { url: "/models/igp_124229.glb", at: [0.38732, 51.672169], rotation: 0 },
  // Stock Lane Allotments
  "#124839": { url: "/models/igp_124839.glb", at: [0.390338, 51.669355], rotation: 0 },
  // Ingatestone Bowling Club
  "#124840": { url: "/models/igp_124840.glb", at: [0.389611, 51.671479], rotation: 0 },
  // BMX Track
  "#124940": { url: "/models/igp_124940.glb", at: [0.392835, 51.67584], rotation: 0 },
  // Gloucester Park
  "#137350": { url: "/models/bsp_137350.glb", at: [0.445757, 51.576684], rotation: 0 },
  // Jermayns Park
  "#137352": { url: "/models/bsp_137352.glb", at: [0.439875, 51.574081], rotation: 0 },
  // Playground
  "#137353": { url: "/models/bsp_137353.glb", at: [0.444704, 51.574791], rotation: 0 },
  // Small Green
  "#137354": { url: "/models/bsp_137354.glb", at: [0.445441, 51.577398], rotation: 0 },
  // Dhesi Supermarkets
  "#137467": { url: "/models/bsp_137467.glb", at: [0.441876, 51.573428], rotation: 0 },
  // Boots Pharmacy
  "#137469": { url: "/models/bsp_137469.glb", at: [0.441955, 51.57306], rotation: 0 },
  // St Paul's Methodist Church
  "#137472": { url: "/models/bsp_137472.glb", at: [0.441982, 51.573663], rotation: 0 },
  // Perfect Choice
  "#142835": { url: "/models/ogp_142835.glb", at: [0.241017, 51.71519], rotation: 0 },
  // Londis Four Wantz
  "#143116": { url: "/models/ogp_143116.glb", at: [0.245648, 51.713759], rotation: 0 },
  // Drive-thrus, built by tools/blender/food/ from their outlines on the map.
  // Burger King Eastern Avenue
  "#60403": { url: "/models/ft_60403.glb", at: [0.167573, 51.583008], rotation: 0 },
  // Burger King Roneo Corner
  "#71718": { url: "/models/ft_71718.glb", at: [0.193465, 51.565346], rotation: 0 },
  // McDonald's Laindon
  "#131779": { url: "/models/ft_131779.glb", at: [0.424084, 51.584236], rotation: 0 },
  // KFC Laindon
  "#130886": { url: "/models/ft_130886.glb", at: [0.421031, 51.570304], rotation: 0 },
  // Burger King Pipps Hill
  "#137825": { url: "/models/ft_137825.glb", at: [0.444325, 51.582025], rotation: 0 },
  // Hospitals and health centres of the UK towns, drawn by tools/blender/uk_hospitals.py.
  // Hartswood, St Francis Hospice, Queen's annex, Orsett and the remaining health centres.
  // HARTSWOOD HOSPITAL
  "#25805": { url: "/models/ukmed_25805.glb", at: [0.293112, 51.600398], rotation: 0 },
  // QUEENS HOSPITAL
  "#67421": { url: "/models/ukmed_67421.glb", at: [0.180246, 51.569051], rotation: 0 },
  // ST FRANCIS HOSPICE
  "#69773": { url: "/models/ukmed_69773.glb", at: [0.1846, 51.616604], rotation: 0 },
  // ROMFORD HEALTH CLINIC
  "#73067": { url: "/models/ukmed_73067.glb", at: [0.187643, 51.581741], rotation: 0 },
  // ROSEWOOD MEDICAL CENTRE
  "#79674": { url: "/models/ukmed_79674.glb", at: [0.201695, 51.542706], rotation: 0 },
  // ELM PARK CLINIC
  "#81458": { url: "/models/ukmed_81458.glb", at: [0.207241, 51.554722], rotation: 0 },
  // WESTLAND MEDICAL CENTRE
  "#91316": { url: "/models/ukmed_91316.glb", at: [0.222482, 51.563237], rotation: 0 },
  // CRANHAM HEALTH CENTRE
  "#106325": { url: "/models/ukmed_106325.glb", at: [0.265843, 51.568427], rotation: 0 },
  // DEAL TREE HEALTH CENTRE
  "#112982": { url: "/models/ukmed_112982.glb", at: [0.290776, 51.67264], rotation: 0 },
  // ORSETT HOSPITAL
  "#121171": { url: "/models/ukmed_121171.glb", at: [0.366957, 51.554851], rotation: 0 },
  // Hospital building
  "#121172": { url: "/models/ukmed_121172.glb", at: [0.367179, 51.554455], rotation: 0 },
  // LANGDON HILLS MEDICAL CENTRE
  "#126869": { url: "/models/ukmed_126869.glb", at: [0.407552, 51.56429], rotation: 0 },
  // NOAKBRIDGE MEDICAL CENTRE
  "#138960": { url: "/models/ukmed_138960.glb", at: [0.447606, 51.588142], rotation: 0 },
  // WOOD LANE MEDICAL CENTRE
  "#142003": { url: "/models/ukmed_142003.glb", at: [0.196232, 51.544582], rotation: 0 },
  // Big stores and retail warehouses of the UK towns, drawn by tools/blender/uk_stores.py.
  // Tesco, Asda, Lidl, Aldi, B&Q, Homebase, Currys, Dunelm, SCS, DFS and the rest.
  // HOWDENS
  "#13605": { url: "/models/ukshop_13605.glb", at: [0.220727, 51.587238], rotation: 0 },
  // SCREWFIX
  "#13937": { url: "/models/ukshop_13937.glb", at: [0.218033, 51.597222], rotation: 0 },
  // BESTWAY
  "#16494": { url: "/models/ukshop_16494.glb", at: [0.226568, 51.598671], rotation: 0 },
  // FURNITURE BAY
  "#20026": { url: "/models/ukshop_20026.glb", at: [0.240197, 51.5963], rotation: 0 },
  // GARDEN CENTRE
  "#21865": { url: "/models/ukshop_21865.glb", at: [0.254658, 51.594784], rotation: 0 },
  // HOWDENS
  "#41429": { url: "/models/ukshop_41429.glb", at: [0.354475, 51.638903], rotation: 0 },
  // ALDI
  "#55622": { url: "/models/ukshop_55622.glb", at: [0.157858, 51.59762], rotation: 0 },
  // ICELAND
  "#56460": { url: "/models/ukshop_56460.glb", at: [0.164046, 51.574823], rotation: 0 },
  // ALDI
  "#56516": { url: "/models/ukshop_56516.glb", at: [0.163332, 51.581645], rotation: 0 },
  // CARD FACTORY
  "#57981": { url: "/models/ukshop_57981.glb", at: [0.162464, 51.599373], rotation: 0 },
  // TESCO SUPERSTORE
  "#58055": { url: "/models/ukshop_58055.glb", at: [0.163976, 51.598949], rotation: 0 },
  // HOME BARGAINS
  "#60394": { url: "/models/ukshop_60394.glb", at: [0.16632, 51.582055], rotation: 0 },
  // SELCO
  "#60395": { url: "/models/ukshop_60395.glb", at: [0.166958, 51.586369], rotation: 0 },
  // WREN
  "#60396": { url: "/models/ukshop_60396.glb", at: [0.166985, 51.582258], rotation: 0 },
  // HOWDENS
  "#60424": { url: "/models/ukshop_60424.glb", at: [0.168922, 51.585182], rotation: 0 },
  // CURRYS
  "#60429": { url: "/models/ukshop_60429.glb", at: [0.16921, 51.583807], rotation: 0 },
  // DUNELM
  "#60476": { url: "/models/ukshop_60476.glb", at: [0.170889, 51.584782], rotation: 0 },
  // EVANS
  "#63421": { url: "/models/ukshop_63421.glb", at: [0.17567, 51.565051], rotation: 0 },
  // MATALAN
  "#64160": { url: "/models/ukshop_64160.glb", at: [0.175665, 51.58139], rotation: 0 },
  // HOMEBASE
  "#67462": { url: "/models/ukshop_67462.glb", at: [0.182564, 51.570969], rotation: 0 },
  // PETS AT HOME
  "#67469": { url: "/models/ukshop_67469.glb", at: [0.183683, 51.569638], rotation: 0 },
  // CARPETRIGHT
  "#67509": { url: "/models/ukshop_67509.glb", at: [0.184903, 51.569208], rotation: 0 },
  // ALDI
  "#67531": { url: "/models/ukshop_67531.glb", at: [0.185344, 51.568994], rotation: 0 },
  // LIDL
  "#67666": { url: "/models/ukshop_67666.glb", at: [0.183084, 51.573762], rotation: 0 },
  // ASDA
  "#67946": { url: "/models/ukshop_67946.glb", at: [0.185281, 51.580173], rotation: 0 },
  // TESCO EXTRA
  "#71666": { url: "/models/ukshop_71666.glb", at: [0.191806, 51.565843], rotation: 0 },
  // TESCO
  "#80080": { url: "/models/ukshop_80080.glb", at: [0.208285, 51.543803], rotation: 0 },
  // SAINSBURYS LOCAL
  "#89922": { url: "/models/ukshop_89922.glb", at: [0.218297, 51.552383], rotation: 0 },
  // HOWDENS
  "#114019": { url: "/models/ukshop_114019.glb", at: [0.302379, 51.56705], rotation: 0 },
  // TESCO
  "#125512": { url: "/models/ukshop_125512.glb", at: [0.399169, 51.56774], rotation: 0 },
  // SCS
  "#127359": { url: "/models/ukshop_127359.glb", at: [0.40658, 51.575857], rotation: 0 },
  // LIDL
  "#131110": { url: "/models/ukshop_131110.glb", at: [0.420871, 51.575477], rotation: 0 },
  // TK MAXX
  "#137732": { url: "/models/ukshop_137732.glb", at: [0.443468, 51.581188], rotation: 0 },
  // TAPI
  "#137733": { url: "/models/ukshop_137733.glb", at: [0.443683, 51.580332], rotation: 0 },
  // B&Q
  "#137737": { url: "/models/ukshop_137737.glb", at: [0.444542, 51.579991], rotation: 0 },
  // LIDL
  "#137740": { url: "/models/ukshop_137740.glb", at: [0.446352, 51.581259], rotation: 0 },
  // ASDA
  "#137810": { url: "/models/ukshop_137810.glb", at: [0.443025, 51.583242], rotation: 0 },
  // DFS
  "#137811": { url: "/models/ukshop_137811.glb", at: [0.443136, 51.58266], rotation: 0 },
  // HALFORDS
  "#137812": { url: "/models/ukshop_137812.glb", at: [0.44316, 51.582158], rotation: 0 },
  // ASDA
  "#137836": { url: "/models/ukshop_137836.glb", at: [0.445133, 51.583017], rotation: 0 },
  // HOWDENS
  "#138863": { url: "/models/ukshop_138863.glb", at: [0.448314, 51.582931], rotation: 0 },
  // MAGNET
  "#144375": { url: "/models/ukshop_144375.glb", at: [0.446832, 51.580285], rotation: 0 },
  // SELCO
  "#144388": { url: "/models/ukshop_144388.glb", at: [0.450385, 51.581133], rotation: 0 },
  // Remaining UK government buildings, drawn by tools/blender/uk_government.py.
  // Laindon Traffic Police HQ, Romford County Court, Romford Fire Station, the other fire station and Crown Buildings.
  // Laindon Traffic Police Hq
  "#137869": { url: "/models/ukgov_137869.glb", at: [0.439537, 51.586706], rotation: 0 },
  // Romford County Court
  "#73470": { url: "/models/ukgov_73470.glb", at: [0.187584, 51.582607], rotation: 0 },
  // Romford Fire Station
  "#68796": { url: "/models/ukgov_68796.glb", at: [0.181129, 51.593699], rotation: 0 },
  // Fire Station
  "#127495": { url: "/models/ukgov_127495.glb", at: [0.408402, 51.582195], rotation: 0 },
  // Crown Buildings
  "#67951": { url: "/models/ukgov_67951.glb", at: [0.186363, 51.58103], rotation: 0 },
  // ---- Brentwood-area parks, drawn from Street View and the mapped park features (tools/blender/brentwood/parks.py) ----
  // Dagnam Park
  "#20778": { url: "/models/park_20778.glb", at: [0.240919, 51.615456], rotation: 0 },
  // Pages Wood
  "#20903": { url: "/models/park_20903.glb", at: [0.251598, 51.588511], rotation: 0 },
  // Harold Court Woods
  "#21046": { url: "/models/park_21046.glb", at: [0.249459, 51.597354], rotation: 0 },
  // Tyler's Common
  "#21839": { url: "/models/park_21839.glb", at: [0.257072, 51.592635], rotation: 0 },
  // South Weald Cricket Club
  "#23796": { url: "/models/park_23796.glb", at: [0.280062, 51.628733], rotation: 0 },
  // park
  "#23801": { url: "/models/park_23801.glb", at: [0.279582, 51.629910], rotation: 0 },
  // Little Warley Common
  "#27800": { url: "/models/park_27800.glb", at: [0.301243, 51.590549], rotation: 0 },
  // Little Warley Common
  "#27822": { url: "/models/park_27822.glb", at: [0.300586, 51.592482], rotation: 0 },
  // Warley Gap
  "#27827": { url: "/models/park_27827.glb", at: [0.300326, 51.595077], rotation: 0 },
  // Warley Gap
  "#27846": { url: "/models/park_27846.glb", at: [0.299920, 51.596876], rotation: 0 },
  // Warley Playing Fields
  "#27931": { url: "/models/park_27931.glb", at: [0.299928, 51.603621], rotation: 0 },
  // North Thorndon Country Park
  "#27932": { url: "/models/park_27932.glb", at: [0.300336, 51.602190], rotation: 0 },
  // Warley Playing Fields
  "#28070": { url: "/models/park_28070.glb", at: [0.301918, 51.605083], rotation: 0 },
  // Little Warley Common
  "#29698": { url: "/models/park_29698.glb", at: [0.302717, 51.590209], rotation: 0 },
  // North Thorndon Country Park
  "#29749": { url: "/models/park_29749.glb", at: [0.306716, 51.598579], rotation: 0 },
  // Brentwood Acres Park
  "#29755": { url: "/models/park_29755.glb", at: [0.302693, 51.598904], rotation: 0 },
  // North Thorndon Country Park
  "#29759": { url: "/models/park_29759.glb", at: [0.306332, 51.602310], rotation: 0 },
  // Barrack Wood
  "#29760": { url: "/models/park_29760.glb", at: [0.306563, 51.602009], rotation: 0 },
  // Warley Playing Fields
  "#29762": { url: "/models/park_29762.glb", at: [0.302689, 51.603715], rotation: 0 },
  // North Thorndon Country Park
  "#29768": { url: "/models/park_29768.glb", at: [0.306577, 51.605733], rotation: 0 },
  // North Thorndon Country Park
  "#30718": { url: "/models/park_30718.glb", at: [0.314178, 51.594824], rotation: 0 },
  // North Thorndon Country Park
  "#30721": { url: "/models/park_30721.glb", at: [0.316269, 51.594318], rotation: 0 },
  // North Thorndon Country Park
  "#30735": { url: "/models/park_30735.glb", at: [0.313730, 51.597677], rotation: 0 },
  // North Thorndon Country Park
  "#30737": { url: "/models/park_30737.glb", at: [0.310730, 51.598163], rotation: 0 },
  // North Thorndon Country Park
  "#30739": { url: "/models/park_30739.glb", at: [0.316259, 51.597689], rotation: 0 },
  // North Thorndon Country Park
  "#30749": { url: "/models/park_30749.glb", at: [0.310233, 51.602198], rotation: 0 },
  // North Thorndon Country Park
  "#31303": { url: "/models/park_31303.glb", at: [0.321261, 51.593810], rotation: 0 },
  // North Thorndon Country Park
  "#31307": { url: "/models/park_31307.glb", at: [0.317420, 51.594011], rotation: 0 },
  // North Thorndon Country Park
  "#31321": { url: "/models/park_31321.glb", at: [0.321173, 51.597744], rotation: 0 },
  // North Thorndon Country Park
  "#31324": { url: "/models/park_31324.glb", at: [0.317398, 51.597750], rotation: 0 },
  // North Thorndon Country Park
  "#31336": { url: "/models/park_31336.glb", at: [0.321557, 51.601947], rotation: 0 },
  // North Thorndon Country Park
  "#31355": { url: "/models/park_31355.glb", at: [0.323316, 51.605755], rotation: 0 },
  // North Thorndon Country Park
  "#32819": { url: "/models/park_32819.glb", at: [0.326625, 51.589880], rotation: 0 },
  // North Thorndon Country Park
  "#32841": { url: "/models/park_32841.glb", at: [0.325857, 51.593360], rotation: 0 },
  // North Thorndon Country Park
  "#32857": { url: "/models/park_32857.glb", at: [0.325933, 51.597588], rotation: 0 },
  // North Thorndon Country Park
  "#32858": { url: "/models/park_32858.glb", at: [0.329743, 51.597543], rotation: 0 },
  // North Thorndon Country Park
  "#32872": { url: "/models/park_32872.glb", at: [0.325993, 51.602379], rotation: 0 },
  // North Thorndon Country Park
  "#32874": { url: "/models/park_32874.glb", at: [0.329704, 51.601692], rotation: 0 },
  // North Thorndon Country Park
  "#32891": { url: "/models/park_32891.glb", at: [0.325529, 51.605838], rotation: 0 },
  // North Thorndon Country Park
  "#34732": { url: "/models/park_34732.glb", at: [0.331726, 51.597716], rotation: 0 },
  // North Thorndon Country Park
  "#34746": { url: "/models/park_34746.glb", at: [0.332236, 51.601070], rotation: 0 },
  // Hutton Country Park
  "#41862": { url: "/models/park_41862.glb", at: [0.363647, 51.638290], rotation: 0 },
  // King George's Playing Fields
  "#56978": { url: "/models/park_56978.glb", at: [0.163738, 51.586952], rotation: 0 },
  // King George's Playing Fields
  "#60373": { url: "/models/park_60373.glb", at: [0.166697, 51.584409], rotation: 0 },
  // Havering Country Park
  "#62466": { url: "/models/park_62466.glb", at: [0.169414, 51.615534], rotation: 0 },
  // Bedfords Park
  "#74342": { url: "/models/park_74342.glb", at: [0.191215, 51.606492], rotation: 0 },
  // Harrow Lodge Park
  "#76392": { url: "/models/park_76392.glb", at: [0.198179, 51.556151], rotation: 0 },
  // Hornchurch Country Park
  "#85066": { url: "/models/park_85066.glb", at: [0.212353, 51.539252], rotation: 0 },
  // Warley Hall Wood
  "#115472": { url: "/models/park_115472.glb", at: [0.308887, 51.576583], rotation: 0 },
  // Warley Hall Wood
  "#115487": { url: "/models/park_115487.glb", at: [0.307390, 51.577658], rotation: 0 },
  // Warley Hall Wood
  "#116654": { url: "/models/park_116654.glb", at: [0.310215, 51.575786], rotation: 0 },
  // Warley Hall Wood
  "#116656": { url: "/models/park_116656.glb", at: [0.310783, 51.574164], rotation: 0 },
  // Hainault Forest
  "#140038": { url: "/models/park_140038.glb", at: [0.140342, 51.625391], rotation: 0 },
  // Cely Woods
  "#143046": { url: "/models/park_143046.glb", at: [0.248602, 51.525452], rotation: 0 },
  // Little Belhus Country Park
  "#143256": { url: "/models/park_143256.glb", at: [0.277280, 51.521195], rotation: 0 },
  // ---- end Brentwood-area parks
  // Grove Farm recycling centre and scrapyard, Brook Street. Built from the January 2027
  // Street View and satellite views (reference only) in tools/blender/waste/grovefarm.py.
  "#22005": { url: "/models/wa_22005.glb", at: [0.258403, 51.609027], rotation: 0 },
  // Remaining buildings along Ongar Road, east section (17 plots), drawn from current Street View
  // and satellite references (January 2027, reference only) by tools/blender/ongar3/build_ongar3.py.
  // 1726 Ongar Road - 1930s buff-brick semi (bay, arched porch); Street View reference Jan 2027 (tools/blender/ongar3).
  "#1726": { url: "/models/og3_1726.glb", at: [0.300068, 51.626183], rotation: 0 },
  // 1727 Ongar Road - 1930s buff-brick semi (bay, arched porch); Street View reference Jan 2027 (tools/blender/ongar3).
  "#1727": { url: "/models/og3_1727.glb", at: [0.300229, 51.626073], rotation: 0 },
  // 1728 Ongar Road - 1930s buff-brick semi (bay, arched porch); Street View reference Jan 2027 (tools/blender/ongar3).
  "#1728": { url: "/models/og3_1728.glb", at: [0.300361, 51.625968], rotation: 0 },
  // 1729 Ongar Road - 1930s buff-brick semi (bay, arched porch); Street View reference Jan 2027 (tools/blender/ongar3).
  "#1729": { url: "/models/og3_1729.glb", at: [0.300472, 51.625845], rotation: 0 },
  // Brentwood Lock & Safe Co ltd, Ongar Road; Street View reference Jan 2027 (tools/blender/ongar3).
  "#1693": { url: "/models/og3_1693.glb", at: [0.301200, 51.625223], rotation: 0 },
  // Ongar Road cottage (about 1694); Street View reference Jan 2027 (tools/blender/ongar3).
  "#1694": { url: "/models/og3_1694.glb", at: [0.301545, 51.624585], rotation: 0 },
  // Ongar Road cottage (about 1695); Street View reference Jan 2027 (tools/blender/ongar3).
  "#1695": { url: "/models/og3_1695.glb", at: [0.301716, 51.624494], rotation: 0 },
  // Ongar Road cottage (about 1696); Street View reference Jan 2027 (tools/blender/ongar3).
  "#1696": { url: "/models/og3_1696.glb", at: [0.301892, 51.624365], rotation: 0 },
  // Ongar Road cottage (about 1697); Street View reference Jan 2027 (tools/blender/ongar3).
  "#1697": { url: "/models/og3_1697.glb", at: [0.301859, 51.624388], rotation: 0 },
  // Ongar Road cottage (about 1698); Street View reference Jan 2027 (tools/blender/ongar3).
  "#1698": { url: "/models/og3_1698.glb", at: [0.301826, 51.624423], rotation: 0 },
  // Ongar Road cottage (about 1699); Street View reference Jan 2027 (tools/blender/ongar3).
  "#1699": { url: "/models/og3_1699.glb", at: [0.301794, 51.624448], rotation: 0 },
  // Ongar Road cottage (about 1700); Street View reference Jan 2027 (tools/blender/ongar3).
  "#1700": { url: "/models/og3_1700.glb", at: [0.301970, 51.624325], rotation: 0 },
  // Ongar Road cottage (about 1701); Street View reference Jan 2027 (tools/blender/ongar3).
  "#1701": { url: "/models/og3_1701.glb", at: [0.302004, 51.624298], rotation: 0 },
  // Endways Court, Ongar Road; Street View reference Jan 2027 (tools/blender/ongar3).
  "#574": { url: "/models/og3_574.glb", at: [0.302546, 51.624307], rotation: 0 },
  // Pinney Talfourd Solicitors, 78 Ongar Road; Street View reference Jan 2027 (tools/blender/ongar3).
  "#770": { url: "/models/og3_770.glb", at: [0.302900, 51.623370], rotation: 0 },
  // Ongar Road long flat-roofed commercial building; Street View reference Jan 2027 (tools/blender/ongar3).
  "#771": { url: "/models/og3_771.glb", at: [0.303043, 51.623960], rotation: 0 },
  // Ongar Road Fish and Chips (193 Ongar Road); Street View reference Jan 2027 (tools/blender/ongar3).
  "#769": { url: "/models/og3_769.glb", at: [0.303715, 51.623192], rotation: 0 },
};
export const GLB_MODELS = ofCity({ brentwood: BRENTWOOD, bratislava: BRATISLAVA_MODELS, london: LONDON_MODELS });

/** Plots that are drawn as part of another plot's GLB model, so they must not get an ordinary
 * building or their own GLB slot (8-10 Moorgate is one building over plots 2158518 and 2158520). */
export const GLB_PLOT_ALIASES: Record<number, number> = {
  17341: 20778,
  19417: 20778,
  19536: 20778,
  19551: 20778,
  19796: 20903,
  19804: 20903,
  19807: 20903,
  19841: 20903,
  19849: 20903,
  19853: 20903,
  19858: 20903,
  20734: 20778,
  20794: 20778,
  20882: 20903,
  20884: 20903,
  20885: 20903,
  20888: 20903,
  20890: 20903,
  20891: 20903,
  20892: 20903,
  20893: 20903,
  20895: 20903,
  20904: 20903,
  20908: 20903,
  20912: 20903,
  20915: 20903,
  20977: 21046,
  20979: 21046,
  21049: 21046,
  21642: 20778,
  21649: 20778,
  21753: 20903,
  21778: 21839,
  21782: 20903,
  21847: 21046,
  21853: 21046,
  21873: 21046,
  22222: 21839,
  22267: 21839,
  30738: 29760,
  30750: 29760,
  40927: 41862,
  41384: 41862,
  41713: 41862,
  41724: 41862,
  41895: 41862,
  41902: 41862,
  41903: 41862,
  42078: 41862,
  42088: 41862,
  42102: 41862,
  54885: 140038,
  54891: 140038,
  54900: 140038,
  58992: 62466,
  59093: 62466,
  62408: 62466,
  62409: 62466,
  62411: 62466,
  62472: 62466,
  62474: 62466,
  66204: 62466,
  66259: 62466,
  66291: 62466,
  69346: 74342,
  69646: 74342,
  70230: 76392,
  70479: 76392,
  74251: 74342,
  74359: 74342,
  75625: 76392,
  79298: 74342,
  79304: 74342,
  79312: 74342,
  79663: 85066,
  81536: 76392,
  81776: 76392,
  85087: 85066,
  86498: 76392,
  87220: 76392,
  89183: 85066,
  89185: 85066,
  89186: 85066,
  89240: 85066,
  93062: 85066,
  100909: 143046,
  102599: 20903,
  102602: 20903,
  102604: 20903,
  102605: 20903,
  102607: 20903,
  102608: 20903,
  103437: 143046,
  105344: 20903,
  109681: 143256,
  140046: 140038,
  142419: 85066,
  142421: 85066,
  142665: 143046,
  143237: 143256,
  143273: 143256,
  2053994: 2062831,
  2053995: 2062831,
  2054362: 2062831,
  2062176: 2062831,
  2062855: 2062831,
  2067503: 2082394,
  2067508: 2082394,
  2069838: 2062831,
  2069841: 2078105,
  2070061: 2062831,
  2070062: 2078105,
  2070121: 2062831,
  2070126: 2078105,
  2074120: 2082394,
  2074121: 2082394,
  2074122: 2082394,
  2077261: 2078105,
  2078121: 2062831,
  2078142: 2078105,
  2078143: 2062831,
  2078197: 2078105,
  2079981: 2088618,
  2079988: 2088618,
  2080112: 2088618,
  2080116: 2088618,
  2081977: 2082394,
  2086873: 2078105,
  2086919: 2078105,
  2087005: 2078105,
  2088268: 2088618,
  2088272: 2088618,
  2088274: 2088618,
  2088623: 2088618,
  2088655: 2088618,
  2088677: 2088618,
  2088680: 2088618,
  2088682: 2088618,
  2088686: 2088618,
  2090177: 2082394,
  2090576: 2082394,
  2094102: 2078105,
  2094302: 2078105,
  2096193: 2088618,
  2096194: 2088618,
  2096196: 2088618,
  2096197: 2088618,
  2096208: 2088618,
  2096212: 2088618,
  2096444: 2088618,
  2096445: 2088618,
  2096448: 2088618,
  2096449: 2088618,
  2096450: 2088618,
  2096505: 2088618,
  2096508: 2088618,
  2096510: 2088618,
  2096514: 2088618,
  2098419: 2082394,
  2098888: 2082394,
  2103113: 2088618,
  2103406: 2088618,
  2103543: 2088618,
  2158520: 2158518,
  2189966: 2214049,
  2197766: 2214049,
  2206745: 2214049,
  2206746: 2214049,
  2206872: 2214049,
  2207061: 2214049,
  2213769: 2214049,
  2214158: 2214049,
  2217514: 2214049,
  2217516: 2214049,
};

/** Heights of the central Brentwood models (bc_*) were measured from Environment Agency LIDAR. */
export const EA_LIDAR_CREDIT =
  'Building heights: contains Environment Agency information &copy; Environment Agency and database right, <a target="_blank" rel="noreferrer" href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/">Open Government Licence v3.0</a>';

/** The last plot id in brentwood.json. The models are of buildings in that file. */
export const LAST_TOWN_ID = 1772;

/**
 * Landmark ids and "#<plot id>" keys work anywhere on the map. Names only match in the old
 * town, and only for the plot the model stands on: two shops of the same chain (there are two
 * Greggs) would otherwise both show the one model, drawn at the other shop.
 */
export function glbModelFor(p: {
  id?: number;
  lm?: string;
  n?: string;
  c?: [number, number];
}): GlbModel | undefined {
  const inTown = p.id === undefined || p.id <= LAST_TOWN_ID;
  const named = inTown && p.n ? GLB_MODELS[p.n] : undefined;
  return (
    (p.lm && GLB_MODELS[p.lm]) ||
    (p.id !== undefined && GLB_MODELS[`#${p.id}`]) ||
    (named && (!p.c || metresApart(p.c, named.at) < 40) ? named : undefined)
  );
}

function metresApart(a: [number, number], b: [number, number]): number {
  const dx = (a[0] - b[0]) * 111320 * Math.cos((a[1] * Math.PI) / 180);
  return Math.hypot(dx, (a[1] - b[1]) * 110540);
}
