// What the player sees on the way from one city to another: a travel sheet drawn as an animated
// transit map. The motion and look follow the Transit Map style in 99animationskills
// (github.com/andrejmlynarcik/99animationskills, style text CC BY 4.0): warm paper, one flat
// river band, octilinear route lines, white stops and ink-outlined capsules, a pen tip drawing
// the route, and a moving vehicle capsule. Brentwood <-> London is a train sheet; every other
// trip is a flight sheet. The sheet plays in three acts: the passenger walks onto the platform
// and boards (board), the vehicle rides the route while the next map is fetched in the
// background (journey), and the passenger steps off at the other end (offboard). It fills its
// parent, works in both directions and calls onEnd when the last act is over (or a short grace
// after it, if the next city's map is still coming in). Route geometry is schematic.
import { useEffect, useRef, useState } from "react";
import type { City } from "@/game/city";
import type { WarmProgress } from "@/game/warmCity";

export type TravelPhase = "board" | "journey" | "offboard" | "arrived";

export interface TravelSceneProps {
  from: City;
  to: City;
  /** Lands: opens the other city. */
  onEnd: () => void;
  /** How many files of the next city's map are warm so far (null when the browser cannot warm). */
  warm?: WarmProgress | null;
  /** True once the warming is done (or was never possible). */
  warmReady?: boolean;
}

export const BOARD_MS = 1900; // walking to the platform and getting on
export const JOURNEY_MS = 4800; // the ride itself, while the next map is fetched
export const OFFBOARD_MS = 2000; // walking off at the other end
export const HOLD_MS = 1500; // longest wait past the sheet for map files still arriving
export const SHEET_MS = BOARD_MS + JOURNEY_MS + OFFBOARD_MS;

/** The trips, always read left to right: the departure is the first stop of the sheet. */
interface Stop {
  x: number;
  y: number;
  label: string;
  sub: string;
  /** How far along the route the stop is, for the timing of its pop-up. */
  frac: number;
}

const TRAIN_OUT: { route: string; stops: Stop[] } = {
  route: "M 170 575 H 360 L 500 435 H 720 L 830 325 H 1030",
  stops: [
    { x: 170, y: 575, label: "BRENTWOOD", sub: "Essex", frac: 0 },
    { x: 500, y: 435, label: "STRATFORD", sub: "East London", frac: 0.37 },
    { x: 830, y: 325, label: "LIVERPOOL ST", sub: "The City", frac: 0.69 },
    { x: 1030, y: 325, label: "LONDON", sub: "Terminus", frac: 1 },
  ],
};

// London -> Brentwood: the same line mirrored along the x axis, so that London starts on the left.
const TRAIN_BACK: { route: string; stops: Stop[] } = {
  route: "M 170 325 H 370 L 480 435 H 700 L 840 575 H 1030",
  stops: [
    { x: 170, y: 325, label: "LONDON", sub: "Terminus", frac: 0 },
    { x: 370, y: 325, label: "LIVERPOOL ST", sub: "The City", frac: 0.31 },
    { x: 700, y: 435, label: "STRATFORD", sub: "East London", frac: 0.66 },
    { x: 1030, y: 575, label: "BRENTWOOD", sub: "Essex", frac: 1 },
  ],
};

const FLIGHT_ROUTE = "M 190 470 C 400 120 800 120 1010 380";

export const isTrainTrip = (from: City, to: City) =>
  (from.id === "brentwood" && to.id === "london") ||
  (from.id === "london" && to.id === "brentwood");

/** A little walking passenger with a suitcase, feet at (0, 0), facing right. */
function Passenger({ coat }: { coat: string }) {
  return (
    <g>
      <g transform="translate(15 -27)">
        <rect
          x="0"
          y="4"
          width="15"
          height="19"
          rx="2.5"
          fill="#ffd300"
          stroke="#1b1c1e"
          strokeWidth="2.5"
        />
        <path d="M 4 4 V 0 H 11 V 4" fill="none" stroke="#1b1c1e" strokeWidth="2.5" />
        <circle cx="3.5" cy="24.5" r="1.8" fill="#1b1c1e" />
        <circle cx="11.5" cy="24.5" r="1.8" fill="#1b1c1e" />
      </g>
      <g className="leg-l">
        <path
          d="M -3 -17 L -5 -1"
          fill="none"
          stroke="#1b1c1e"
          strokeWidth="3.6"
          strokeLinecap="round"
        />
      </g>
      <g className="leg-r">
        <path
          d="M 3 -17 L 5 -1"
          fill="none"
          stroke="#1b1c1e"
          strokeWidth="3.6"
          strokeLinecap="round"
        />
      </g>
      <g className="pax-bob">
        <path
          d="M -8 -39 Q 0 -43 8 -39 L 10 -15 L -10 -15 Z"
          fill={coat}
          stroke="#1b1c1e"
          strokeWidth="2.5"
          strokeLinejoin="round"
        />
        <path
          d="M 7 -35 Q 15 -30 15 -24"
          fill="none"
          stroke="#1b1c1e"
          strokeWidth="3.2"
          strokeLinecap="round"
        />
        <path d="M -6 -37 H 6" stroke="#f2eee5" strokeWidth="2.4" />
        <circle cx="0" cy="-49" r="7.5" fill="#f2eee5" stroke="#1b1c1e" strokeWidth="2.5" />
        <path d="M -7.5 -51 A 7.5 7.5 0 0 1 5 -56.2 L 6 -53 L -4 -52 Z" fill="#1b1c1e" />
      </g>
    </g>
  );
}

export default function TravelScene({
  from,
  to,
  onEnd,
  warm = null,
  warmReady = true,
}: TravelSceneProps) {
  const train = isTrainTrip(from, to);
  const [phase, setPhase] = useState<TravelPhase>("board");
  const ready = useRef(warmReady);
  const waiting = useRef<(() => void) | null>(null);

  useEffect(() => {
    ready.current = warmReady;
    if (warmReady && waiting.current) {
      const go = waiting.current;
      waiting.current = null;
      go();
    }
  }, [warmReady]);

  // The three acts, then landing. If the next map is still warming when the last act ends, the
  // sheet waits for it (at most HOLD_MS) before opening the other city.
  useEffect(() => {
    setPhase("board");
    let ended = false;
    const timers: ReturnType<typeof setTimeout>[] = [];
    const at = (ms: number, fn: () => void) => timers.push(setTimeout(fn, ms));
    const finish = () => {
      if (ended) return;
      ended = true;
      onEnd();
    };
    at(BOARD_MS, () => setPhase("journey"));
    at(BOARD_MS + JOURNEY_MS, () => setPhase("offboard"));
    at(SHEET_MS, () => {
      setPhase("arrived");
      if (ready.current) finish();
      else {
        waiting.current = finish;
        timers.push(
          setTimeout(() => {
            waiting.current = null;
            finish();
          }, HOLD_MS),
        );
      }
    });
    return () => {
      ended = true;
      waiting.current = null;
      timers.forEach(clearTimeout);
    };
  }, [onEnd, from.id, to.id]);

  const code = (c: City) => (train ? "RAIL" : c.airport.code);
  const name = (c: City) => (train ? c.station : c.airport.name);
  const trip = train ? (from.id === "brentwood" ? TRAIN_OUT : TRAIN_BACK) : null;
  const route = trip ? trip.route : FLIGHT_ROUTE;
  const stops: Stop[] = trip
    ? trip.stops
    : [
        { x: 190, y: 470, label: code(from), sub: from.country, frac: 0 },
        { x: 1010, y: 380, label: code(to), sub: to.country, frac: 1 },
      ];
  const dep = stops[0]!;
  const arr = stops[stops.length - 1]!;
  const coat = train ? "#7d55c7" : "#c8102e";

  const status =
    phase === "board"
      ? `boarding at ${name(from)}`
      : phase === "journey"
        ? train
          ? "on the way"
          : "in the air"
        : phase === "offboard"
          ? `arriving at ${name(to)}`
          : `welcome to ${to.name}`;

  const pct = warm ? Math.round((warm.done / Math.max(1, warm.total)) * 100) : 0;

  return (
    <div className="travel-sheet relative grid h-full place-items-center overflow-hidden p-3 sm:p-6">
      <style>{`
        .travel-sheet { background: #1b1918; color: #1b1c1e; }
        .travel-paper { background-color: #f2eee5; background-image: radial-gradient(#00000008 0.6px, transparent 0.7px), linear-gradient(135deg, #ffffff30, transparent 45%, #0000000a); background-size: 5px 5px, 100% 100%; box-shadow: 0 18px 45px #0009; }
        .travel-route, .travel-route-ink { stroke-dasharray: 1100; stroke-dashoffset: 1100; animation: travel-draw ${SHEET_MS}ms linear both; }
        .travel-stop { opacity: 0; animation: travel-pop .32s cubic-bezier(.2,1.5,.4,1) forwards; }
        .travel-label { opacity: 0; animation: travel-fade .35s ease-out forwards; }
        .travel-ring { transform-box: fill-box; transform-origin: center; animation: travel-ring .8s ease-out forwards; opacity: 0; }
        .travel-vehicle { offset-rotate: 0deg; offset-distance: 0%; opacity: 1; animation: travel-ride ${SHEET_MS}ms linear both; }
        .veh-bob { animation: travel-bob ${SHEET_MS}ms ease-in-out both; }
        .veh-door-panel { animation: travel-door ${SHEET_MS}ms linear both; }
        .travel-tip { offset-distance: 0%; opacity: 0; animation: travel-pen ${SHEET_MS}ms linear both; }
        .travel-cloud { opacity: 0; animation: travel-cloud ${SHEET_MS}ms linear both; }
        .pax { transform-box: fill-box; transform-origin: 50% 100%; }
        .pax .leg-l, .pax .leg-r { transform-box: fill-box; transform-origin: 50% 0%; }
        .pax-board { opacity: 0; animation: pax-board 1550ms cubic-bezier(.3,.1,.35,1) 150ms forwards; }
        .pax-board .leg-l { animation: leg-l 280ms ease-in-out 5 alternate; animation-delay: 150ms; }
        .pax-board .leg-r { animation: leg-r 280ms ease-in-out 5 alternate; animation-delay: 150ms; }
        .pax-board .pax-bob { animation: pax-bob 280ms ease-in-out 5 alternate; animation-delay: 150ms; }
        .pax-leave { opacity: 0; animation: pax-leave 1350ms cubic-bezier(.25,.6,.35,1) ${BOARD_MS + JOURNEY_MS + 350}ms both; }
        .pax-leave .leg-l { animation: leg-l 270ms ease-in-out 5 alternate; animation-delay: ${BOARD_MS + JOURNEY_MS + 390}ms; }
        .pax-leave .leg-r { animation: leg-r 270ms ease-in-out 5 alternate; animation-delay: ${BOARD_MS + JOURNEY_MS + 390}ms; }
        .pax-leave .pax-bob { animation: pax-bob 270ms ease-in-out 5 alternate; animation-delay: ${BOARD_MS + JOURNEY_MS + 390}ms; }
        @keyframes travel-draw {
          0% { stroke-dashoffset: 1100; }
          21.8% { stroke-dashoffset: 1100; animation-timing-function: cubic-bezier(.3,.05,.25,1); }
          77% { stroke-dashoffset: 0; }
          100% { stroke-dashoffset: 0; }
        }
        @keyframes travel-pop { 0% { opacity: 0; transform: scale(.4); } 75% { opacity: 1; transform: scale(1.25); } 100% { opacity: 1; transform: scale(1); } }
        @keyframes travel-fade { to { opacity: 1; } }
        @keyframes travel-ring { 0% { opacity: .7; transform: scale(.3); } 100% { opacity: 0; transform: scale(2.4); } }
        @keyframes travel-ride {
          0% { offset-distance: 0%; }
          21.8% { offset-distance: 0%; animation-timing-function: cubic-bezier(.4,0,.6,1); }
          77% { offset-distance: 100%; }
          100% { offset-distance: 100%; }
        }
        @keyframes travel-bob {
          0%, 21.8%, 77%, 100% { transform: translateY(0px); }
          30% { transform: translateY(-2.5px); }
          42% { transform: translateY(2px); }
          56% { transform: translateY(-2px); }
          68% { transform: translateY(1.5px); }
        }
        @keyframes travel-door {
          0%, 3.5% { transform: translateX(0px); }
          5% { transform: translateX(-8px); }
          17% { transform: translateX(-8px); }
          19.5% { transform: translateX(0px); }
          77.5% { transform: translateX(0px); }
          79.5% { transform: translateX(-8px); }
          92% { transform: translateX(-8px); }
          94.5%, 100% { transform: translateX(0px); }
        }
        @keyframes travel-pen {
          0%, 21.6% { offset-distance: 0%; opacity: 0; }
          23% { opacity: 1; offset-distance: 0%; animation-timing-function: cubic-bezier(.3,.05,.25,1); }
          76.5% { opacity: 1; offset-distance: 100%; }
          79%, 100% { opacity: 0; offset-distance: 100%; }
        }
        @keyframes travel-cloud {
          0%, 21.8% { opacity: 0; transform: translateX(0px); }
          27% { opacity: .85; }
          72% { opacity: .85; }
          77%, 100% { opacity: 0; transform: translateX(-60px); }
        }
        @keyframes pax-board {
          0% { opacity: 0; transform: translate(0px, 0px); }
          10% { opacity: 1; transform: translate(0px, 0px); }
          68% { opacity: 1; transform: translate(96px, 0px); }
          84% { opacity: 1; transform: translate(106px, -12px) scale(.9); }
          100% { opacity: 0; transform: translate(110px, -22px) scale(.7); }
        }
        @keyframes pax-leave {
          0% { opacity: 0; transform: translate(0px, 0px); }
          8% { opacity: 1; transform: translate(0px, 0px); }
          90% { opacity: 1; transform: translate(92px, 0px); }
          100% { opacity: 1; transform: translate(96px, 0px); }
        }
        @keyframes leg-l { from { transform: rotate(-16deg); } to { transform: rotate(16deg); } }
        @keyframes leg-r { from { transform: rotate(16deg); } to { transform: rotate(-16deg); } }
        @keyframes pax-bob { from { transform: translateY(0px); } to { transform: translateY(-1.6px); } }
        @media (prefers-reduced-motion: reduce) {
          .travel-route, .travel-route-ink, .travel-stop, .travel-label, .travel-ring, .travel-vehicle, .veh-bob, .veh-door-panel, .travel-tip, .travel-cloud, .pax, .pax-bob, .leg-l, .leg-r { animation-duration: .01s !important; animation-delay: 0s !important; animation-iteration-count: 1 !important; }
          .travel-route, .travel-route-ink { stroke-dashoffset: 0; }
          .travel-stop, .travel-label { opacity: 1; }
          .travel-vehicle, .travel-tip, .pax, .travel-cloud { display: none; }
        }
      `}</style>
      <div className="travel-paper w-full max-w-5xl rounded-[18px] border border-[#b8b1a3] p-3 sm:p-5">
        <div className="flex flex-wrap items-start justify-between gap-2 border-b-2 border-[#1b1c1e] pb-2">
          <div>
            <p className="text-[10px] font-bold uppercase tracking-[0.24em] text-[#4a4740]">
              {train ? "Rail journey" : "Flight"} · travel sheet
            </p>
            <h1 className="font-display text-xl font-semibold leading-tight text-[#1b1c1e] sm:text-2xl">
              {train ? "Train to" : "Flying to"} {to.name}
            </h1>
            <p className="mt-0.5 text-xs text-[#4a4740]" role="status">
              {from.name} → {to.name} · {status}
            </p>
          </div>
          <div className="rounded-md bg-[#1b1c1e] px-3 py-2 text-right text-[#f2eee5] shadow-sm">
            <p className="text-[9px] font-bold uppercase tracking-[0.2em] text-[#c9c2b2]">
              {train ? "Direct rail" : "Direct flight"}
            </p>
            <p className="font-display text-lg font-semibold leading-none tracking-wide">
              {code(from)} <span className="text-[#e3002b]">→</span> {code(to)}
            </p>
          </div>
        </div>

        <svg
          viewBox="0 0 1200 680"
          className="mt-2 h-auto w-full"
          role="img"
          aria-label={`${train ? "Rail route" : "Flight route"} from ${from.name} to ${to.name}`}
        >
          <defs>
            <pattern id="travel-grid" width="46" height="46" patternUnits="userSpaceOnUse">
              <path
                d="M 46 0 L 0 0 0 46"
                fill="none"
                stroke="#1b1c1e"
                strokeOpacity="0.055"
                strokeWidth="1"
              />
            </pattern>
            <filter id="travel-shadow" x="-30%" y="-30%" width="160%" height="160%">
              <feDropShadow
                dx="3"
                dy="5"
                stdDeviation="4"
                floodColor="#1b1918"
                floodOpacity=".22"
              />
            </filter>
          </defs>
          <rect x="0" y="0" width="1200" height="680" rx="10" fill="url(#travel-grid)" />

          {/* flat river / sea bands: ink on the sheet, like the transit-map style */}
          {train ? (
            <>
              <path
                d="M -20 410 C 180 435, 290 475, 440 505 C 650 545, 840 530, 1220 590 L 1220 650 C 840 590, 650 610, 430 565 C 280 535, 160 500, -20 470 Z"
                fill="#bcd6ea"
                stroke="#8fb5d6"
                strokeWidth="2"
              />
              <text
                x="640"
                y="585"
                fill="#5f88ad"
                fontSize="17"
                fontWeight="700"
                letterSpacing="4"
                transform="rotate(7 640 585)"
              >
                RIVER THAMES
              </text>
            </>
          ) : (
            <>
              <path
                d="M 30 540 C 170 500, 260 550, 360 600 L 250 690 L -10 690 Z"
                fill="#bcd6ea"
                stroke="#8fb5d6"
                strokeWidth="2"
              />
              <path
                d="M 820 110 C 930 70, 1080 90, 1210 150 L 1210 285 C 1080 230, 960 205, 840 205 Z"
                fill="#bcd6ea"
                stroke="#8fb5d6"
                strokeWidth="2"
              />
              <path
                d="M 240 230 L 430 160 L 610 250 L 520 370 L 330 380 Z"
                fill="#dfe8d5"
                stroke="#9fb999"
                strokeWidth="2"
                opacity=".85"
              />
              <path
                d="M 690 430 L 860 390 L 960 470 L 820 565 L 650 530 Z"
                fill="#dfe8d5"
                stroke="#9fb999"
                strokeWidth="2"
                opacity=".85"
              />
              <text x="420" y="585" fill="#5f88ad" fontSize="15" fontWeight="700" letterSpacing="4">
                SEA / LAND
              </text>
              {/* clouds drifting by the window while in the air */}
              {[
                { x: 330, y: 330, s: 1 },
                { x: 640, y: 185, s: 0.8 },
                { x: 900, y: 500, s: 1.05 },
              ].map((c, i) => (
                <g key={i} transform={`translate(${c.x} ${c.y}) scale(${c.s})`}>
                  <g className="travel-cloud">
                    <path
                      d="M 0 10 q 8 -16 22 -10 q 8 -14 24 -6 q 16 -2 18 12 q 12 2 10 12 h -76 q -10 -2 2 -8 z"
                      fill="#ffffff"
                      fillOpacity=".8"
                      stroke="#c9c2b2"
                      strokeWidth="1.6"
                    />
                  </g>
                </g>
              ))}
            </>
          )}

          {/* octilinear route: ink casing under the line colour, then the coloured rail */}
          <path
            d={route}
            fill="none"
            stroke="#1b1c1e"
            strokeWidth="15"
            strokeLinecap="round"
            strokeLinejoin="round"
            opacity=".16"
          />
          <path
            d={route}
            fill="none"
            stroke={train ? "#ffd300" : "#e3002b"}
            strokeWidth="9"
            strokeLinecap="round"
            strokeLinejoin="round"
            className="travel-route"
          />
          <path
            d={route}
            fill="none"
            stroke="#f2eee5"
            strokeWidth="2.2"
            strokeDasharray="2 17"
            strokeLinecap="round"
            className="travel-route-ink"
            opacity=".8"
          />

          {/* platforms where the passenger boards and steps off */}
          <rect
            x={dep.x - 170}
            y={dep.y + 24}
            width="270"
            height="11"
            rx="5.5"
            fill="#1b1c1e"
            opacity=".14"
          />
          <rect
            x={arr.x - 140}
            y={arr.y + 24}
            width="300"
            height="11"
            rx="5.5"
            fill="#1b1c1e"
            opacity=".14"
          />
          {[dep, arr].map((p, i) => (
            <g key={i}>
              <line
                x1={p.x - (i === 0 ? 160 : 130)}
                y1={p.y + 24}
                x2={p.x - (i === 0 ? 160 : 130)}
                y2={p.y + 35}
                stroke="#1b1c1e"
                strokeOpacity=".35"
                strokeWidth="2"
              />
              <line
                x1={p.x + (i === 0 ? 90 : 150)}
                y1={p.y + 24}
                x2={p.x + (i === 0 ? 90 : 150)}
                y2={p.y + 35}
                stroke="#1b1c1e"
                strokeOpacity=".35"
                strokeWidth="2"
              />
            </g>
          ))}

          {/* stops and capsules */}
          {stops.map((s, i) => {
            const delay =
              s.frac === 0
                ? 0.15
                : s.frac === 1
                  ? (BOARD_MS + JOURNEY_MS) / 1000 + 0.05
                  : (BOARD_MS + s.frac * JOURNEY_MS) / 1000 - 0.15;
            return (
              <g key={s.label + i}>
                <circle
                  cx={s.x}
                  cy={s.y}
                  r="28"
                  fill="none"
                  stroke={train ? "#c8102e" : "#e3002b"}
                  strokeWidth="4"
                  className="travel-ring"
                  style={{ animationDelay: `${delay}s` }}
                />
                <g
                  className="travel-stop"
                  style={{ animationDelay: `${delay}s`, transformOrigin: `${s.x}px ${s.y}px` }}
                >
                  <rect
                    x={s.x - 25}
                    y={s.y - 19}
                    width="50"
                    height="38"
                    rx="19"
                    fill="#f2eee5"
                    stroke="#1b1c1e"
                    strokeWidth="4.5"
                  />
                  <circle
                    cx={s.x}
                    cy={s.y}
                    r="10"
                    fill="#f2eee5"
                    stroke={train ? (i === stops.length - 1 ? "#c8102e" : "#7d55c7") : "#24346e"}
                    strokeWidth="5"
                  />
                </g>
                <g className="travel-label" style={{ animationDelay: `${delay + 0.22}s` }}>
                  <text
                    x={s.x}
                    y={s.y + (i % 2 === 0 ? 48 : -38)}
                    textAnchor="middle"
                    fill="#f2eee5"
                    stroke="#f2eee5"
                    strokeWidth="7"
                    strokeLinejoin="round"
                    fontSize="21"
                    fontWeight="800"
                    letterSpacing="1.5"
                  >
                    {s.label}
                  </text>
                  <text
                    x={s.x}
                    y={s.y + (i % 2 === 0 ? 48 : -38)}
                    textAnchor="middle"
                    fill="#1b1c1e"
                    fontSize="21"
                    fontWeight="800"
                    letterSpacing="1.5"
                  >
                    {s.label}
                  </text>
                  <text
                    x={s.x}
                    y={s.y + (i % 2 === 0 ? 68 : -58)}
                    textAnchor="middle"
                    fill="#4a4740"
                    fontSize="15"
                    fontWeight="600"
                  >
                    {s.sub}
                  </text>
                </g>
              </g>
            );
          })}

          {/* the passenger: walks to the door and steps in behind the vehicle, then steps out
              at the other end and walks along the arrival platform */}
          <g transform={`translate(${dep.x - 150} ${dep.y + 24})`}>
            <g className="pax pax-board">
              <Passenger coat={coat} />
            </g>
          </g>
          <g transform={`translate(${arr.x - 40} ${arr.y + 24})`}>
            <g className="pax pax-leave">
              <Passenger coat={coat} />
            </g>
          </g>

          {/* moving vehicle capsule: small white stock with three windows, a plug door and a
              door light, or a little jet with a red tail */}
          <g
            style={{ offsetPath: `path("${route}")` }}
            className="travel-vehicle"
            filter="url(#travel-shadow)"
          >
            <g className="veh-bob">
              {train ? (
                <g>
                  <rect
                    x="-49"
                    y="-17"
                    width="98"
                    height="34"
                    rx="10"
                    fill="#fbfaf5"
                    stroke="#1b1c1e"
                    strokeWidth="3"
                  />
                  <rect x="-38" y="-9" width="17" height="18" rx="2" fill="#7d55c7" />
                  <rect x="-15" y="-9" width="17" height="18" rx="2" fill="#7d55c7" />
                  <rect x="8" y="-9" width="17" height="18" rx="2" fill="#7d55c7" />
                  <rect x="30" y="-9" width="10" height="18" rx="2" fill="#ffd300" />
                  {/* plug door at the rear, where the passenger gets on and off */}
                  <rect x="-47.5" y="-11" width="8.5" height="23" rx="1.5" fill="#1b1c1e" />
                  <rect
                    className="veh-door-panel"
                    x="-47.5"
                    y="-11"
                    width="8.5"
                    height="23"
                    rx="1.5"
                    fill="#d8d4c8"
                    stroke="#1b1c1e"
                    strokeWidth="2"
                  />
                  <circle cx="-38" cy="14" r="4" fill="#1b1c1e" />
                  <circle cx="38" cy="14" r="4" fill="#1b1c1e" />
                </g>
              ) : (
                <g>
                  <path
                    d="M -52 0 L -22 -18 L 35 -18 L 55 0 L 35 18 L -22 18 Z"
                    fill="#fbfaf5"
                    stroke="#1b1c1e"
                    strokeWidth="3"
                  />
                  <path d="M -22 -11 L 20 -11 L 34 -2 L -22 -2 Z" fill="#24346e" />
                  <path d="M 0 0 L 46 0 L 30 14 L -20 14 L -28 6 Z" fill="#e3002b" opacity=".88" />
                  <circle cx="-38" cy="10" r="8" fill="#1b1c1e" />
                  <circle cx="32" cy="10" r="8" fill="#1b1c1e" />
                  <path
                    d="M 45 -6 L 64 -18 L 64 6 Z"
                    fill="#fbfaf5"
                    stroke="#1b1c1e"
                    strokeWidth="2.5"
                  />
                  {/* cabin door at the rear */}
                  <rect x="-35" y="-6" width="8.5" height="16" rx="1.5" fill="#1b1c1e" />
                  <rect
                    className="veh-door-panel"
                    x="-35"
                    y="-6"
                    width="8.5"
                    height="16"
                    rx="1.5"
                    fill="#d8d4c8"
                    stroke="#1b1c1e"
                    strokeWidth="2"
                  />
                </g>
              )}
            </g>
          </g>

          {/* pen tip drawing the route */}
          <g style={{ offsetPath: `path("${route}")` }} className="travel-tip">
            <circle cx="0" cy="0" r="26" fill={train ? "#7d55c7" : "#e3002b"} opacity=".22" />
            <circle
              cx="0"
              cy="0"
              r="11"
              fill="#f2eee5"
              stroke={train ? "#7d55c7" : "#e3002b"}
              strokeWidth="5"
            />
            <path d="M 8 -8 L 32 -32 L 26 -38 L 2 -14 Z" fill="#1b1c1e" />
          </g>

          {/* cartouche and sheet badge */}
          <g transform="translate(38 42)">
            <rect
              x="-14"
              y="-24"
              width="300"
              height="92"
              rx="6"
              fill="#f2eee5"
              fillOpacity=".9"
              stroke="#1b1c1e"
              strokeWidth="1.5"
            />
            <rect
              x="-14"
              y="-24"
              width="9"
              height="92"
              rx="3"
              fill={train ? "#7d55c7" : "#e3002b"}
            />
            <text x="8" y="2" fontSize="20" fontWeight="800" letterSpacing="2.5" fill="#1b1c1e">
              {train ? "RAIL ROUTE" : "AIR ROUTE"}
            </text>
            <text x="8" y="28" fontSize="15" fontWeight="600" fill="#4a4740">
              {from.name} → {to.name}
            </text>
            <text x="8" y="50" fontSize="12" fontWeight="600" letterSpacing="1" fill="#5f88ad">
              {train ? "ELIZABETH LINE · SCHEMATIC" : `${code(from)} → ${code(to)} · SCHEMATIC`}
            </text>
          </g>

          <g transform="translate(795 42)">
            <rect x="0" y="-24" width="248" height="64" rx="8" fill="#1b1c1e" />
            <text x="16" y="2" fontSize="11" fontWeight="700" letterSpacing="2" fill="#c9c2b2">
              {train ? "SHEET 03 / RAIL" : "SHEET 02 / AIR"}
            </text>
            <text x="16" y="26" fontSize="18" fontWeight="800" letterSpacing="1.5" fill="#f2eee5">
              {train
                ? from.id === "brentwood"
                  ? "BRENTWOOD → LONDON"
                  : "LONDON → BRENTWOOD"
                : "DIRECT SERVICE"}
            </text>
          </g>
        </svg>

        <div className="mt-2 flex flex-wrap items-center justify-between gap-x-4 gap-y-1 border-t border-[#b8b1a3] pt-2 text-[11px] text-[#4a4740]">
          <p>
            <span className="font-semibold text-[#1b1c1e]">{name(from)}</span>
            <span className="mx-1.5 text-[#c8102e]">→</span>
            <span className="font-semibold text-[#1b1c1e]">{name(to)}</span>
          </p>
          <div className="flex flex-wrap items-center justify-end gap-x-3 gap-y-1">
            {warm &&
              (warmReady ? (
                <span className="rounded-full bg-[#1b1c1e] px-2.5 py-0.5 text-[10px] font-bold uppercase tracking-[0.1em] text-[#f2eee5]">
                  ✓ {to.name} map ready
                </span>
              ) : (
                <span className="flex items-center gap-2 text-[10px] font-bold uppercase tracking-[0.1em] text-[#1b1c1e]">
                  {`${phase === "arrived" ? "Finishing" : "Getting"} ${to.name} ready`}
                  <span className="inline-block h-1.5 w-24 overflow-hidden rounded-full bg-[#1b1c1e]/15">
                    <span
                      className="block h-full rounded-full bg-[#c8102e] transition-[width] duration-300"
                      style={{ width: `${pct}%` }}
                    />
                  </span>
                  {warm.tilesTotal > 0 && (
                    <span>
                      {warm.tilesDone}/{warm.tilesTotal} tiles
                    </span>
                  )}
                </span>
              ))}
            <span className="text-[10px] uppercase tracking-[0.12em]">
              Transit-map motion after 99animationskills
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
