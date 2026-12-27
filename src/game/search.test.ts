import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { HIDDEN_HOUSES } from "./hidden";
import { LANDMARKS } from "./landmarks";
import { packIndex, search, unpackIndex, wordsOf, zoomFor, type PackedIndex } from "./search";
import { placesFrom, streetsFrom, type NamedPlace } from "./searchPlanner";
import { KX, KY, type LL } from "./traffic";

const file = JSON.parse(readFileSync("public/data/search.json", "utf8")) as PackedIndex;
const index = unpackIndex(file);
const HIGH_STREET: LL = [0.3032, 51.6201];
const find = (typed: string) => search(index, typed, HIGH_STREET);
const first = (typed: string) => {
  const f = find(typed)[0];
  return f && `${f.name}, ${f.area}`;
};
const at = (x: number, y: number): LL => [0.3 + x / KX, 51.62 + y / KY];

describe("search", () => {
  it("finds a street, the nearest first, or the one in the town that was typed", () => {
    expect(first("high street")).toBe("High Street, Brentwood");
    expect(first("High Street, Billericay")).toBe("High Street, Billericay");
    expect(first("ongar rd")).toBe("Ongar Road, Brentwood");
  });
  it("finds towns, stations, shops and pubs", () => {
    expect(first("shenfield")).toBe("Shenfield, Shenfield");
    expect(first("romford station")).toBe("Romford Station, Romford");
    expect(first("starbucks")).toBe("Starbucks, Brentwood");
    expect(find("pubs warley").every((f) => f.kind === "pub")).toBe(true);
    expect(find("pubs warley").length).toBeGreaterThan(1);
  });
  it("finds car dealerships by name, or all those in a town", () => {
    expect(find("toomey")[0]?.kind).toBe("dealer");
    for (const typed of ["car dealers romford", "dealerships romford"]) {
      expect(find(typed).length).toBeGreaterThan(1);
      expect(find(typed).every((f) => f.kind === "dealer")).toBe(true);
    }
  });

  it("finds car repair garages by name, or all those in a town", () => {
    expect(first("triggs garage")).toMatch(/^Triggs Garage/);
    for (const typed of ["garages billericay", "car repairs billericay"]) {
      expect(find(typed).length).toBeGreaterThan(3);
      expect(find(typed).every((f) => f.kind === "garage")).toBe(true);
    }
    expect(find("car park")[0]?.kind).not.toBe("garage");
  });
  it("finds petrol stations by name, or all those in a town", () => {
    expect(first("shell brook street")).toBe("Shell Brook Street, Brook Street");
    for (const typed of ["petrol stations romford", "petrol romford", "filling station romford"]) {
      expect(find(typed).length).toBeGreaterThan(2);
      expect(find(typed).every((f) => f.kind === "fuel")).toBe(true);
    }
    expect(find("stations").some((f) => f.kind === "fuel")).toBe(false);
  });
  it("finds drive-thrus by name, or all those in a town", () => {
    expect(first("kfc laindon")).toMatch(/^KFC Laindon/);
    for (const typed of ["drive-thru", "drive thrus", "fast food", "drive through romford"]) {
      expect(find(typed).length).toBeGreaterThan(0);
      expect(find(typed).every((f) => f.kind === "drive")).toBe(true);
    }
  });
  it("does not mind accents, apostrophes, house numbers or one wrong letter", () => {
    expect(wordsOf("St. Mary's & Caffè")).toEqual(["st", "marys", "and", "caffe"]);
    expect(first("mcdonalds")).toBe("McDonald's, Brentwood");
    expect(first("shenfeild")).toBe("Shenfield, Shenfield");
    expect(find("999 hutton road")[0]?.name).toBe("Hutton Road");
  });
  it("finds nothing for nonsense or for nothing", () => {
    expect(find("qqqq")).toEqual([]);
    expect(find("  ")).toEqual([]);
  });
  it("looks closer at a short street than at a long one", () => {
    const street = { name: "", area: "", kind: "street", c: HIGH_STREET } as const;
    expect(zoomFor({ ...street, reach: 60 })).toBeGreaterThan(zoomFor({ ...street, reach: 600 }));
  });
});

describe("the list of names", () => {
  it("holds every landmark (if not: bun tools/osm/search.ts)", () => {
    const listed = new Set(index.filter((e) => e.kind === "landmark").map((e) => e.name));
    expect(LANDMARKS.filter((l) => !listed.has(l.name)).map((l) => l.name)).toEqual([]);
  });
  it("does not give the hidden houses away", () => {
    const names = new Set(HIDDEN_HOUSES.map((h) => h.name));
    expect(index.filter((e) => names.has(e.name) && e.kind !== "street")).toEqual([]);
  });
  it("comes back from its file as it went in", () => {
    const all = [
      { name: "A Road", area: "B", kind: "street" as const, c: [0.3, 51.6] as LL, reach: 90 },
      { name: "The C", area: "D", kind: "pub" as const, c: [-0.1, 51.5] as LL, reach: 0 },
    ];
    expect(unpackIndex(packIndex(all))).toMatchObject(all);
  });
  it("has a street once, but two far apart twice, and a long road in each town", () => {
    const road = (name: string, area: string, x0: number, x1: number) => ({
      name,
      area,
      line: [at(x0, 0), at((x0 + x1) / 2, 0), at(x1, 0)],
    });
    const list = streetsFrom([
      road("Mill Lane", "A", 0, 300),
      road("Mill Lane", "B", 300, 400),
      road("Mill Lane", "B", 5000, 5200),
      road("Long Road", "A", 0, 2100),
      road("Long Road", "B", 2100, 4000),
      road("Long Road", "C", 4000, 4100),
    ]);
    expect(list.map((f) => `${f.name} ${f.area}`)).toEqual([
      "Mill Lane A",
      "Mill Lane B",
      "Long Road A",
      "Long Road B",
    ]);
  });
  it("has a park once, by its largest part, and each branch of a shop", () => {
    const place = (name: string, kind: NamedPlace["kind"], x: number, size: number) => ({
      name,
      kind,
      area: "A",
      c: at(x, 0),
      size,
    });
    const list = placesFrom([
      place("The Common", "park", 0, 10),
      place("The Common", "park", 600, 90),
      place("Greggs", "shop", 0, 10),
      place("Greggs", "shop", 300, 10),
    ]);
    expect(list.map((f) => f.name)).toEqual(["The Common", "Greggs", "Greggs"]);
    expect(list[0]?.c).toEqual(at(600, 0));
  });
});
