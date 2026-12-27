// Landmark photos for Bratislava, from Wikimedia Commons, scaled down. Keyed by landmark id.
import castle from "@/assets/places/bratislava/castle.jpg";
import bluechurch from "@/assets/places/bratislava/bluechurch.jpg";
import townhall from "@/assets/places/bratislava/townhall.jpg";
import fountain from "@/assets/places/bratislava/fountain.jpg";
import trinity from "@/assets/places/bratislava/trinity.jpg";
import carlton from "@/assets/places/bratislava/carlton.jpg";
import michael from "@/assets/places/bratislava/michael.jpg";
import theatre from "@/assets/places/bratislava/theatre.jpg";
import type { Photo } from "../media";

export const BRATISLAVA_PHOTOS: Record<string, Photo> = {
  castle: {
    url: castle,
    credit: "Jakub Hałun, CC BY-SA 4.0",
    page: "https://commons.wikimedia.org/wiki/File:Bratislava_Castle,_20210727_1006_0260.jpg",
  },
  bluechurch: {
    url: bluechurch,
    credit: "Ank Kumar, CC BY-SA 4.0",
    page: "https://commons.wikimedia.org/wiki/File:Blue_Church_(Church_of_St._Elizabeth),_Bratislava_(Ank_Kumar,_Infosys_Limited)_01.jpg",
  },
  townhall: {
    url: townhall,
    credit: "Pudelek (Marcin Szala), CC BY-SA 3.0",
    page: "https://commons.wikimedia.org/wiki/File:Bratislava_-_Hlavn%C3%A9_n%C3%A1mestie_(radnica).jpg",
  },
  fountain: {
    url: fountain,
    credit: "Jorge Láscar, CC BY 2.0",
    page: "https://commons.wikimedia.org/wiki/File:Hlavn%C3%A9_n%C3%A1mestie_with_the_Old_Town_Hall_and_Roland_Fountain_(10267625666).jpg",
  },
  trinity: {
    url: trinity,
    credit: "Jorge Láscar, CC BY 2.0",
    page: "https://commons.wikimedia.org/wiki/File:Trinitarian_Church_of_Bratislava_(10267484535).jpg",
  },
  carlton: {
    url: carlton,
    credit: "Matti Blume, CC BY-SA 4.0",
    page: "https://commons.wikimedia.org/wiki/File:Carlton_Hotel,_Bratislava_(20160110-IMG_3607).jpg",
  },
  michael: {
    url: michael,
    credit: "Hiroki Ogawa, CC BY 3.0",
    page: "https://commons.wikimedia.org/wiki/File:Michalsk%C3%A1_Br%C3%A1na_Michalsk%C3%A1_Ulica_Bratislava_Slovakia_-_panoramio.jpg",
  },
  theatre: {
    url: theatre,
    credit: "Jorge Láscar, CC BY 2.0",
    page: "https://commons.wikimedia.org/wiki/File:Hviezdoslavovo_n%C3%A1mestie_(10266936594).jpg",
  },
};
