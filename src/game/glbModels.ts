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
  // Ruins of the Chapel of St Thomas a Becket, High Street. OSM plot outline; the flint
  // and brick walls, railing, plaque and parking sign follow John Salmon's Geograph
  // photo (see tools/blender/).
  chapel: {
    url: "/models/chapel.glb",
    at: [0.30216, 51.62007],
    rotation: 0,
    credit:
      'Chapel ruin model based on <a href="https://commons.wikimedia.org/wiki/File:St_Thomas_Chapel,_Brentwood_-_Ruin_-_geograph.org.uk_-_2657554.jpg" target="_blank" rel="noreferrer">a photo by John Salmon</a>, CC BY-SA 2.0',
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
};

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
