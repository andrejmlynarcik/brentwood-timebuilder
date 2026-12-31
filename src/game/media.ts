// Photos and brand logos for plots. Pure data: no React, no map imports.
import chapel from "@/assets/places/chapel.jpg";
import whitehart from "@/assets/places/whitehart.jpg";
import swan from "@/assets/places/swan.jpg";
import hunter from "@/assets/places/hunter.jpg";
import school from "@/assets/places/school.jpg";
import station from "@/assets/places/station.jpg";
import stthomas from "@/assets/places/stthomas.jpg";
import cathedral from "@/assets/places/cathedral.jpg";
import townhall from "@/assets/places/townhall.jpg";
import theatre from "@/assets/places/theatre.jpg";
import hospital from "@/assets/places/hospital.jpg";
import firestation from "@/assets/places/firestation.jpg";
import urc from "@/assets/places/urc.jpg";
import { BRATISLAVA_PHOTOS } from "./bratislava/photos";
import { LONDON_PHOTOS } from "./london/photos";
import { ofCity } from "./city";
import type { Plot } from "./rules";

export interface Photo {
  url: string;
  credit: string; // photographer and licence, shown wherever the photo is
  page: string; // Wikimedia Commons source page
  focus?: "top"; // what must not be cut off where the photo is shown wide; else the middle
}

// Keyed by landmark id, or by a short key for other named buildings.
const BRENTWOOD_PHOTOS: Record<string, Photo> = {
  chapel: { url: chapel, credit: "John Salmon, CC BY-SA 2.0", page: "https://commons.wikimedia.org/wiki/File:St_Thomas_Chapel,_Brentwood_-_Ruin_-_geograph.org.uk_-_2657554.jpg" },
  whitehart: { url: whitehart, credit: "John Winfield, CC BY-SA 2.0", page: "https://commons.wikimedia.org/wiki/File:The_White_Hart,_Brentwood_High_Street_-_geograph.org.uk_-_54568.jpg" },
  swan: { url: swan, credit: "Martin Addison, CC BY-SA 2.0", page: "https://commons.wikimedia.org/wiki/File:High_Street,_Brentwood_-_geograph.org.uk_-_957099.jpg" },
  hunter: { url: hunter, credit: "John Winfield, CC BY-SA 2.0", page: "https://commons.wikimedia.org/wiki/File:The_William_Hunter_Memorial,_Brentwood,_Essex_-_geograph.org.uk_-_34065.jpg" },
  school: { url: school, credit: "John Winfield, CC BY-SA 2.0", page: "https://commons.wikimedia.org/wiki/File:Brentwood_School_(Essex).jpg" },
  station: { url: station, credit: "Smiley.toerist, CC BY-SA 4.0", page: "https://commons.wikimedia.org/wiki/File:Brentwood_station_2016.jpg" },
  stthomas: { url: stthomas, credit: "Philip Airey, CC BY-SA 2.0", page: "https://commons.wikimedia.org/wiki/File:St_Thomas_of_Canterbury_Church,_Brentwood_-_geograph.org.uk_-_2136157.jpg" },
  cathedral: { url: cathedral, credit: "Rhyddfrydol, CC BY-SA 3.0", page: "https://commons.wikimedia.org/wiki/File:Brentwood_Cathedral-2.jpg" },
  townhall: { url: townhall, credit: "Richard Kelly, CC BY-SA 4.0", page: "https://commons.wikimedia.org/wiki/File:Brentwood_Town_Hall_2023.jpg" },
  theatre: { url: theatre, credit: "John Winfield, CC BY-SA 2.0", page: "https://commons.wikimedia.org/wiki/File:Brentwood_Theatre,_Shenfield_Road,_Brentwood,_Essex_-_geograph.org.uk_-_34064.jpg" },
  hospital: { url: hospital, credit: "John Winfield, CC BY-SA 2.0", page: "https://commons.wikimedia.org/wiki/File:Brentwood_Community_Hospital,_Brentwood,_Essex_-_geograph.org.uk_-_22892.jpg" },
  firestation: { url: firestation, credit: "John Winfield, CC BY-SA 2.0", page: "https://commons.wikimedia.org/wiki/File:Fire_Station,_Brentwood,_Essex_-_geograph.org.uk_-_32618.jpg" },
  urc: { url: urc, credit: "Stephen McKay, CC BY-SA 2.0", page: "https://commons.wikimedia.org/wiki/File:Brentwood_United_Reformed_Church_-_geograph.org.uk_-_7381477.jpg" },
};

// Both cities have a "townhall", a "station" and a "theatre", so each looks only at its own.
export const PHOTOS = ofCity<Record<string, Photo>>({
  brentwood: BRENTWOOD_PHOTOS,
  bratislava: BRATISLAVA_PHOTOS,
  london: LONDON_PHOTOS,
});

const NAMED_PHOTOS: Record<string, string> = {
  "Brentwood Community Hospital": "hospital",
  "Brentwood Fire Station": "firestation",
  "Brentwood United Reformed Church": "urc",
};

// Plot name -> the brand's website, used to look up its logo.
export const BRAND_DOMAINS: Record<string, string> = {
  "Anytime Fitness": "anytimefitness.co.uk",
  Betfred: "betfred.com",
  Boots: "boots.com",
  "Caffè Nero": "caffenero.com",
  "Burger King": "burgerking.co.uk",
  "Cancer Research UK": "cancerresearchuk.org",
  Clintons: "clintonsretail.com",
  Coral: "coral.co.uk",
  "Dogs Trust": "dogstrust.org.uk",
  Greggs: "greggs.co.uk",
  "HSBC UK": "hsbc.co.uk",
  Halifax: "halifax.co.uk",
  Iceland: "iceland.co.uk",
  KFC: "kfc.co.uk",
  "Lloyds Bank": "lloydsbank.com",
  "Marks & Spencer": "marksandspencer.com",
  "McDonald's": "mcdonalds.com",
  "Nando's": "nandos.co.uk",
  NatWest: "natwest.com",
  "Nisa Local": "nisalocally.co.uk",
  "Papa John's": "papajohns.co.uk",
  PizzaExpress: "pizzaexpress.com",
  "Premier Inn, Brentwood": "premierinn.com",
  PureGym: "puregym.com",
  "Robert Dyas": "robertdyas.co.uk",
  "Royal Mail": "royalmail.com",
  "Royal Mail Brentwood HQ": "royalmail.com",
  "Saffron Building Society": "saffronbs.co.uk",
  "Sainsbury's": "sainsburys.co.uk",
  "Sainsbury's Customer Parking": "sainsburys.co.uk",
  Santander: "santander.co.uk",
  Specsavers: "specsavers.co.uk",
  "Sue Ryder": "sueryder.org",
  Superdrug: "superdrug.com",
  "Tesco Express": "tesco.com",
  "Toby Carvery Brentwood": "tobycarvery.co.uk",
  Vodafone: "vodafone.co.uk",
  Waterstones: "waterstones.com",
  Zizzi: "zizzi.co.uk",
  "Giggling Squid": "gigglingsquid.com",
  "Stellisons Euronics": "euronics.co.uk",
  "The Co-operative Funeralcare": "coop.co.uk",
  "LV= General Insurance Brentwood": "lv.com",
  "Nuffield Hospital": "nuffieldhealth.com",
  "Beresfords Letting Agents": "beresfords.co.uk",
  "Willian H Brown": "williamhbrown.co.uk",
  "Pinney Talfourd Solicitors": "pinneytalfourd.co.uk",
};

export function plotPhoto(p: Pick<Plot, "lm" | "n">): Photo | undefined {
  const key = p.lm ?? (p.n ? NAMED_PHOTOS[p.n] : undefined);
  return key ? PHOTOS[key] : undefined;
}

export function plotBrandDomain(p: Pick<Plot, "n" | "drive">): string | undefined {
  if (!p.n) return undefined;
  // Drive-thrus are named by chain and place, as "KFC Laindon".
  const chain = p.drive && Object.keys(BRAND_DOMAINS).find((b) => p.n?.startsWith(b));
  return BRAND_DOMAINS[chain || p.n];
}
