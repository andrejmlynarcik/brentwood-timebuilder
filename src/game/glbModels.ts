// Hand-made 3D models (GLB) that replace a landmark's procedural model once it is built.
// Pure data: no React, no map imports.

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
export const GLB_MODELS: Record<string, GlbModel> = {
  cathedral: {
    url: "/models/cathedral.glb",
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
  // St Thomas of Canterbury church. Redrawn Dec 2026 from current photos (Street View as reference only,
  // not redistributed); see tools/blender/brentwood-rest/.
  stthomas: {
    url: "/models/br_stthomas.glb",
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
