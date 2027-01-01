// Which car of which pack each kind in carFleet.ts is. `car` is its place in the pack, `turn` is
// false when it already faces forward, `only` picks it out where two stand too close together.
// `paint` says what takes the colour of each copy: a `hex` seen on the panels in the texture, or the
// name of the painted material. `faint` is for paint that is nearly grey. `near` and `lot` are for
// shapes that fall apart at the usual number of triangles. `hide` blacks out a readable number plate:
// left, top, width and height in the texture, from 0 to 1. Heights of plates, and height and half width of lamps, in metres.
const ORCHIDS = { file: "orchids_simulator_traffic_car_pack.glb" };
const GENERIC = { file: "generic_passenger_car_pack.glb" };
const LOWPOLY = { file: "lowpoly_car_pack_free.glb" };

export const SOURCES = {
  golf: { ...ORCHIDS, car: 38, paint: { hex: "#4a7590" }, plates: [0.47, 0.49] },
  clio: { ...ORCHIDS, car: 20, paint: { hex: "#b01020" }, plates: [0.46, 0.44] },
  mazda3: { ...ORCHIDS, car: 19, paint: { hex: "#b01428" }, plates: [0.43, 0.8] },
  mazda2: { ...ORCHIDS, car: 21, paint: { hex: "#8fd890" }, plates: [0.42, 0.44] },
  ceed: { ...ORCHIDS, car: 24, plates: [0.44, 0.45] },
  jazz: { ...ORCHIDS, car: 15, paint: { hex: "#20b020" }, plates: [0.46, 1.0] },
  compact: { ...GENERIC, car: 0, turn: false, paint: { hex: "#00ffff" }, lot: 1400 },
  hatchback: { ...GENERIC, car: 2, paint: { hex: "#ffff00" }, lot: 1400 },
  octavia: { ...ORCHIDS, car: 39, plates: [0.44, 0.81] },
  astra: { file: "2019_opel_astra_opc_tourer.glb", paint: { hex: "#ffffff" }, near: 5000 },
  wagon: {
    ...GENERIC,
    car: 4,
    turn: false,
    only: /_8$|Wheel_7/,
    paint: { hex: "#6fb0b8" },
    lot: 1400,
  },
  bmw4: { ...ORCHIDS, car: 25, plates: [0.42, 0.79] },
  cruze: { ...ORCHIDS, car: 27, paint: { hex: "#902028" }, plates: [0.42, 0.79] },
  sedan: {
    ...GENERIC,
    car: 6,
    turn: false,
    paint: { hex: "#b0a040" },
    lot: 1400,
    plates: [0.42, 0.7],
  },
  sclass: { ...ORCHIDS, car: 16, plates: [0.55, 0.97] },
  taycan: { ...LOWPOLY, car: 0, paint: { mat: "Material.014" } },
  coupe: { ...GENERIC, car: 1, turn: false, paint: { hex: "#0040ff" } },
  gtr: { ...LOWPOLY, car: 3, paint: { mat: "Material.005" } },
  supercar: { ...GENERIC, car: 7, paint: { hex: "#e00000" }, tail: [0.62, 0.6] },
  freelander: { ...ORCHIDS, car: 37, paint: { hex: "#1f5cb0" }, plates: [0.46, 1.0] },
  rangerover: {
    file: "range_rover_ev_-_low_poly_game-ready_free.glb",
    paint: { hex: "#2c4a3c", faint: true },
    hide: [0.39, 0, 0.26, 0.085],
    plates: [0.68, 0.83],
  },
  gclass: { ...LOWPOLY, car: 2, paint: { mat: "Material.002" } },
  offroad: { ...GENERIC, car: 4, turn: false, only: /_3$|Wheel_2/, paint: { hex: "#304808" } },
  suv: { ...GENERIC, car: 8 },
  minivan: { ...GENERIC, car: 3, paint: { hex: "#700000" }, lot: 1400 },
  cybertruck: { ...LOWPOLY, car: 1 },
  amarok: { ...ORCHIDS, car: 43, plates: [0.68, 0.57] },
  pickup: { ...GENERIC, car: 5, paint: { hex: "#006830" } },
  connect: { ...ORCHIDS, car: 35, paint: { hex: "#d03040" } },
  sprinter: { ...ORCHIDS, car: 28 },
  flatbed: { ...ORCHIDS, car: 32 },
  fridge: { ...ORCHIDS, car: 26 },
  boxlorry: { ...ORCHIDS, car: 34 },
};
