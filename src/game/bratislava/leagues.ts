// The Slovak leagues of 2026/27, for the clubs of Bratislava. Pure data: no React, no map imports.
// Checked in December 2026: en.wikipedia.org (top league), teraz.sk (second), sportnet.sme.sk (third
// to sixth). The third league is its western group.
import type { League } from "../leagues";

const list = (s: string) => s.split(",").map((x) => x.trim());

export const BRATISLAVA_LEAGUES: League[] = [
  {
    name: "Niké liga",
    clubs: list(
      "ŠK Slovan Bratislava, DAC Dunajská Streda, Dukla Banská Bystrica, KFC Komárno, FC Košice, FK Železiarne Podbrezová, MFK Ružomberok, MFK Skalica, FC Spartak Trnava, AS Trenčín, MFK Zemplín Michalovce, MŠK Žilina",
    ),
  },
  {
    name: "MONACObet liga",
    clubs: list(
      "FC Petržalka, FK Humenné, FC Tatran Prešov, MŠK Považská Bystrica, FK Inter Bratislava, MFK Bytča, MFK Tatran Liptovský Mikuláš, FC Slovan Galanta, MFK Zvolen, FK Baník Lehota pod Vtáčnikom, FK Pohronie, ŠK Slovan Bratislava B, FC ViOn Zlaté Moravce, MŠK Žilina B, FC ŠTK 1914 Šamorín, OFK Dynamo Malženice",
    ),
  },
  {
    name: "III. liga Západ",
    clubs: list(
      "FC Nitra, MŠK Púchov, OFK Dunajská Lužná, FK Beluša, DAC Dunajská Streda B, FKM Nové Zámky, Spartak Myjava, ŠK 1923 Gabčíkovo, MŠK Senec, OK Častkovce, AS Trenčín B, KFC Komárno B, TJ Družstevník Veľké Ludince, FC Baník Prievidza, FK Rača Bratislava, FK Slovan Duslo Šaľa",
    ),
  },
  {
    name: "IV. liga BFZ",
    clubs: list(
      "FK Slovan Ivanka pri Dunaji, NŠK 1922 Bratislava, FC Žolík Malacky, FC Petržalka B, ŠK Bernolákovo, TJ Záhoran Jakubov, FC Rohožník, TJ Rovinka, MFK Rusovce, ŠK Tomášov, Lokomotíva Devínska Nová Ves, ŠK Nová Dedinka, PŠC Pezinok, FKM Karlova Ves, TJ Malinovo, SFC Kalinkovo",
    ),
  },
  {
    name: "V. liga BFZ",
    clubs: list(
      "ŠK Svätý Jur, ŠK Kaplna, Š.Ú.R., OŠK Slovenský Grob, ŠK Vrakuňa, FC Slovan Modra, TJ Jarovce, ŠK Závod, ŠK Šenkvice, ŠK Lozorno, TJ Záhoran Kostolište, FK Lamač, FK Karpaty Limbach, OŠK Láb, TJ Veľké Leváre, MŠK Kráľová pri Senci",
    ),
  },
  {
    name: "VI. liga Bratislava",
    clubs: list(
      "MŠK Iskra Petržalka, FK Dúbravka, FK RECA, FK Slovan Most pri Bratislave, FK Vajnory, FK Hrubá Borša - Jánovce, Lokomotíva Devínska Nová Ves B, MFK Záhorská Bystrica, NŠK 1922 Bratislava B, OŠK Chorvátsky Grob, TJ Čunovo, ŠK Hamuliakovo, ŠK Igram, ŠKO Miloslavov",
    ),
  },
];
