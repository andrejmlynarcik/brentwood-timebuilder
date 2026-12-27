// The vehicles of Bratislava's public transport (DPB) and the lines each type works.
// Which type runs where: the daily vehicle records of imhd.sk for Tuesday 15 and Sunday 27 December
// 2026, commonest first; a few odd stand-ins are left out. Sizes: imhd.sk and the makers; where
// a bus bends between its parts is measured off photos.

export interface Stock {
  name: string;
  /** Metres of each part it bends between, or of each car coupled to the next, front first. */
  parts: number[];
}

export const STOCK = {
  t29: { name: "Škoda 29T", parts: [7.4, 5.9, 5.9, 5.9, 7.4] },
  t30: { name: "Škoda 30T", parts: [7.4, 5.9, 5.9, 5.9, 7.4] },
  t6a5: { name: "Tatra T6A5", parts: [15.2, 15.2] },
  t3p: { name: "Tatra T3P", parts: [14.6, 14.6] },
  k2s: { name: "Tatra K2S", parts: [10.2, 10.2] },
  tr27: { name: "Škoda 27Tr Solaris", parts: [10.7, 7.3] },
  tr30: { name: "Škoda 30Tr SOR", parts: [12.2] },
  tr31: { name: "Škoda 31Tr SOR", parts: [11, 7.5] },
  tns12: { name: "SOR TNS 12", parts: [12.1] },
  trollino24: { name: "Škoda-Solaris Trollino 24", parts: [10, 7.2, 7.5] },
  ns12: { name: "SOR NS 12", parts: [12.1] },
  ns18: { name: "SOR NS 18", parts: [11.2, 7.5] },
  nb18: { name: "SOR NB 18 City", parts: [11.2, 7.5] },
  kent18: { name: "Otokar Kent C 18,75", parts: [11.2, 7.55] },
  capacity: { name: "Mercedes-Benz CapaCity", parts: [11.5, 8] },
  urbino18: { name: "Solaris Urbino 18", parts: [10.7, 7.3] },
  urbanway: { name: "Iveco Urbanway 12M", parts: [12] },
  rosero: { name: "Rošero First", parts: [8] },
} satisfies Record<string, Stock>;

export type StockId = keyof typeof STOCK;

/** The types on each line: its first vehicle is of the first type, and so on round the list. */
export const LINE_STOCK: Record<string, StockId[]> = {
  "1": ["t29", "k2s"],
  "3": ["t30", "t30", "t6a5"],
  "4": ["t29", "t3p", "t29", "t6a5"],
  "9": ["t29", "t30", "t6a5"],
  "31": ["ns18"],
  "37": ["kent18", "ns18"],
  "39": ["ns18"],
  "40": ["tr27"],
  "42": ["tr31"],
  "44": ["tns12"],
  "47": ["tr31", "tr30"],
  "50": ["ns18", "nb18"],
  "60": ["tr30"],
  "61": ["tr27"],
  "70": ["ns18", "kent18"],
  "71": ["trollino24", "tr31"],
  "72": ["tr31"],
  "78": ["ns12", "nb18"],
  "80": ["urbanway", "ns12"],
  "83": ["capacity", "ns18"],
  "84": ["ns18", "kent18"],
  "87": ["ns12"],
  "88": ["urbanway", "ns12"],
  "90": ["ns12", "ns18"],
  "91": ["ns18", "nb18"],
  "92": ["ns18", "nb18"],
  "93": ["ns18", "nb18", "kent18", "urbino18"],
  "94": ["urbanway", "ns12"],
  "98": ["ns18", "nb18"],
  "99": ["urbanway", "ns12"],
  "147": ["rosero"],
};
