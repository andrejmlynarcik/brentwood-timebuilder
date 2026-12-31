// What the player sees on the way from one city to another: a travel sheet drawn as an animated
// transit map. The motion and look follow the Transit Map style in 99animationskills
// (github.com/andrejmlynarcik/99animationskills, style text CC BY 4.0): warm paper, one flat
// river band, octilinear route lines, white stops and ink-outlined capsules, a pen tip drawing
// the route, and a moving vehicle capsule. Brentwood <-> London is a train sheet; every other
// trip is a flight sheet. It fills its parent, works in both directions and calls onEnd at the
// end. Route geometry is schematic, not a geographic map.
import { useEffect } from "react";
import type { City } from "@/game/city";

export interface TravelSceneProps {
  from: City;
  to: City;
  /** Lands: opens the other city. */
  onEnd: () => void;
}

const SHEET_MS = 4200;

export const isTrainTrip = (from: City, to: City) =>
  (from.id === "brentwood" && to.id === "london") || (from.id === "london" && to.id === "brentwood");

export default function TravelScene({ from, to, onEnd }: TravelSceneProps) {
  useEffect(() => {
    const t = setTimeout(onEnd, SHEET_MS);
    return () => clearTimeout(t);
  }, [onEnd]);

  const train = isTrainTrip(from, to);
  const code = (c: City) => (train ? "RAIL" : c.airport.code);
  const name = (c: City) => (train ? c.station : c.airport.name);
  const route = train ? "M 170 575 H 360 L 500 435 H 720 L 830 325 H 1030" : "M 190 470 C 400 120 800 120 1010 380";
  const trainStops = [
    { x: 170, y: 575, label: "BRENTWOOD", sub: "Essex" },
    { x: 500, y: 435, label: "STRATFORD", sub: "East London" },
    { x: 830, y: 325, label: "LIVERPOOL ST", sub: "The City" },
    { x: 1030, y: 325, label: "LONDON", sub: "Terminus" },
  ];
  const stops = train
    ? from.id === "brentwood"
      ? trainStops
      : [...trainStops].reverse()
    : [
        { x: 190, y: 470, label: code(from), sub: from.country },
        { x: 1010, y: 380, label: code(to), sub: to.country },
      ];

  return (
    <div className="travel-sheet relative grid h-full place-items-center overflow-hidden p-3 sm:p-6">
      <style>{`
        .travel-sheet { background: #1b1918; color: #1b1c1e; }
        .travel-paper { background-color: #f2eee5; background-image: radial-gradient(#00000008 0.6px, transparent 0.7px), linear-gradient(135deg, #ffffff30, transparent 45%, #0000000a); background-size: 5px 5px, 100% 100%; box-shadow: 0 18px 45px #0009; }
        .travel-route { stroke-dasharray: 1100; stroke-dashoffset: 1100; animation: travel-draw 2.3s cubic-bezier(.3,.05,.25,1) forwards; }
        .travel-route-ink { stroke-dasharray: 1100; stroke-dashoffset: 1100; animation: travel-draw 2.3s cubic-bezier(.3,.05,.25,1) forwards; }
        .travel-stop { opacity: 0; animation: travel-pop .32s cubic-bezier(.2,1.5,.4,1) forwards; }
        .travel-label { opacity: 0; animation: travel-fade .35s ease-out forwards; }
        .travel-ring { transform-box: fill-box; transform-origin: center; animation: travel-ring .8s ease-out forwards; opacity: 0; }
        .travel-vehicle { offset-rotate: 0deg; animation: travel-move 3.4s cubic-bezier(.35,0,.65,1) forwards; }
        .travel-tip { animation: travel-move 2.3s cubic-bezier(.3,.05,.25,1) forwards; }
        @keyframes travel-draw { to { stroke-dashoffset: 0; } }
        @keyframes travel-pop { 0% { opacity: 0; transform: scale(.4); } 75% { opacity: 1; transform: scale(1.25); } 100% { opacity: 1; transform: scale(1); } }
        @keyframes travel-fade { to { opacity: 1; } }
        @keyframes travel-ring { 0% { opacity: .7; transform: scale(.3); } 100% { opacity: 0; transform: scale(2.4); } }
        @keyframes travel-move { 0% { offset-distance: 0%; opacity: 0; } 8% { opacity: 1; } 92% { opacity: 1; } 100% { offset-distance: 100%; opacity: 0; } }
        @media (prefers-reduced-motion: reduce) {
          .travel-route, .travel-route-ink, .travel-stop, .travel-label, .travel-ring, .travel-vehicle, .travel-tip { animation-duration: .01s !important; animation-delay: 0s !important; opacity: 1; }
          .travel-route, .travel-route-ink { stroke-dashoffset: 0; }
          .travel-vehicle, .travel-tip { display: none; }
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
              {from.name} → {to.name}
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
              <path d="M 46 0 L 0 0 0 46" fill="none" stroke="#1b1c1e" strokeOpacity="0.055" strokeWidth="1" />
            </pattern>
            <filter id="travel-shadow" x="-30%" y="-30%" width="160%" height="160%">
              <feDropShadow dx="3" dy="5" stdDeviation="4" floodColor="#1b1918" floodOpacity=".22" />
            </filter>
          </defs>
          <rect x="0" y="0" width="1200" height="680" rx="10" fill="url(#travel-grid)" />

          {/* flat river / sea bands: ink on the sheet, like the transit-map style */}
          {train ? (
            <>
              <path d="M -20 410 C 180 435, 290 475, 440 505 C 650 545, 840 530, 1220 590 L 1220 650 C 840 590, 650 610, 430 565 C 280 535, 160 500, -20 470 Z" fill="#bcd6ea" stroke="#8fb5d6" strokeWidth="2" />
              <text x="640" y="585" fill="#5f88ad" fontSize="17" fontWeight="700" letterSpacing="4" transform="rotate(7 640 585)">RIVER THAMES</text>
            </>
          ) : (
            <>
              <path d="M 30 540 C 170 500, 260 550, 360 600 L 250 690 L -10 690 Z" fill="#bcd6ea" stroke="#8fb5d6" strokeWidth="2" />
              <path d="M 820 110 C 930 70, 1080 90, 1210 150 L 1210 285 C 1080 230, 960 205, 840 205 Z" fill="#bcd6ea" stroke="#8fb5d6" strokeWidth="2" />
              <path d="M 240 230 L 430 160 L 610 250 L 520 370 L 330 380 Z" fill="#dfe8d5" stroke="#9fb999" strokeWidth="2" opacity=".85" />
              <path d="M 690 430 L 860 390 L 960 470 L 820 565 L 650 530 Z" fill="#dfe8d5" stroke="#9fb999" strokeWidth="2" opacity=".85" />
              <text x="420" y="585" fill="#5f88ad" fontSize="15" fontWeight="700" letterSpacing="4">SEA / LAND</text>
            </>
          )}

          {/* octilinear route: ink casing under the line colour, then the coloured rail */}
          <path d={route} fill="none" stroke="#1b1c1e" strokeWidth="15" strokeLinecap="round" strokeLinejoin="round" opacity=".16" />
          <path d={route} fill="none" stroke={train ? "#ffd300" : "#e3002b"} strokeWidth="9" strokeLinecap="round" strokeLinejoin="round" className="travel-route" />
          <path d={route} fill="none" stroke={train ? "#f2eee5" : "#f2eee5"} strokeWidth="2.2" strokeDasharray="2 17" strokeLinecap="round" className="travel-route-ink" opacity=".8" />

          {/* stops and capsules */}
          {stops.map((s, i) => {
            const delay = train ? 0.45 + i * 0.56 : 0.4 + i * 1.7;
            return (
              <g key={s.label + i}>
                <circle cx={s.x} cy={s.y} r="28" fill="none" stroke={train ? "#c8102e" : "#e3002b"} strokeWidth="4" className="travel-ring" style={{ animationDelay: `${delay}s` }} />
                <g className="travel-stop" style={{ animationDelay: `${delay}s`, transformOrigin: `${s.x}px ${s.y}px` }}>
                  <rect x={s.x - 25} y={s.y - 19} width="50" height="38" rx="19" fill="#f2eee5" stroke="#1b1c1e" strokeWidth="4.5" />
                  <circle cx={s.x} cy={s.y} r="10" fill="#f2eee5" stroke={train ? (i === 3 ? "#c8102e" : "#7d55c7") : "#24346e"} strokeWidth="5" />
                </g>
                <g className="travel-label" style={{ animationDelay: `${delay + 0.22}s` }}>
                  <text x={s.x} y={s.y + (i % 2 === 0 ? 48 : -38)} textAnchor="middle" fill="#f2eee5" stroke="#f2eee5" strokeWidth="7" strokeLinejoin="round" fontSize="21" fontWeight="800" letterSpacing="1.5">{s.label}</text>
                  <text x={s.x} y={s.y + (i % 2 === 0 ? 48 : -38)} textAnchor="middle" fill="#1b1c1e" fontSize="21" fontWeight="800" letterSpacing="1.5">{s.label}</text>
                  <text x={s.x} y={s.y + (i % 2 === 0 ? 68 : -58)} textAnchor="middle" fill="#4a4740" fontSize="15" fontWeight="600">{s.sub}</text>
                </g>
              </g>
            );
          })}

          {/* moving vehicle capsule: small white stock with three windows on the line */}
          <g style={{ offsetPath: `path("${route}")` }} className="travel-vehicle" filter="url(#travel-shadow)">
            {train ? (
              <g>
                <rect x="-49" y="-17" width="98" height="34" rx="10" fill="#fbfaf5" stroke="#1b1c1e" strokeWidth="3" />
                <rect x="-38" y="-9" width="17" height="18" rx="2" fill="#7d55c7" />
                <rect x="-15" y="-9" width="17" height="18" rx="2" fill="#7d55c7" />
                <rect x="8" y="-9" width="17" height="18" rx="2" fill="#7d55c7" />
                <rect x="30" y="-9" width="10" height="18" rx="2" fill="#ffd300" />
                <circle cx="-38" cy="14" r="4" fill="#1b1c1e" />
                <circle cx="38" cy="14" r="4" fill="#1b1c1e" />
              </g>
            ) : (
              <g>
                <path d="M -52 0 L -22 -18 L 35 -18 L 55 0 L 35 18 L -22 18 Z" fill="#fbfaf5" stroke="#1b1c1e" strokeWidth="3" />
                <path d="M -22 -11 L 20 -11 L 34 -2 L -22 -2 Z" fill="#24346e" />
                <path d="M 0 0 L 46 0 L 30 14 L -20 14 L -28 6 Z" fill="#e3002b" opacity=".88" />
                <circle cx="-38" cy="10" r="8" fill="#1b1c1e" />
                <circle cx="32" cy="10" r="8" fill="#1b1c1e" />
                <path d="M 45 -6 L 64 -18 L 64 6 Z" fill="#fbfaf5" stroke="#1b1c1e" strokeWidth="2.5" />
              </g>
            )}
          </g>

          {/* pen tip drawing the route */}
          <g style={{ offsetPath: `path("${route}")` }} className="travel-tip">
            <circle cx="0" cy="0" r="26" fill={train ? "#7d55c7" : "#e3002b"} opacity=".22" />
            <circle cx="0" cy="0" r="11" fill="#f2eee5" stroke={train ? "#7d55c7" : "#e3002b"} strokeWidth="5" />
            <path d="M 8 -8 L 32 -32 L 26 -38 L 2 -14 Z" fill="#1b1c1e" />
          </g>

          {/* cartouche and caption */}
          <g transform="translate(38 42)">
            <rect x="-14" y="-24" width="300" height="92" rx="6" fill="#f2eee5" fillOpacity=".9" stroke="#1b1c1e" strokeWidth="1.5" />
            <rect x="-14" y="-24" width="9" height="92" rx="3" fill={train ? "#7d55c7" : "#e3002b"} />
            <text x="8" y="2" fontSize="20" fontWeight="800" letterSpacing="2.5" fill="#1b1c1e">{train ? "RAIL ROUTE" : "AIR ROUTE"}</text>
            <text x="8" y="28" fontSize="15" fontWeight="600" fill="#4a4740">{from.name} → {to.name}</text>
            <text x="8" y="50" fontSize="12" fontWeight="600" letterSpacing="1" fill="#5f88ad">{train ? "ELIZABETH LINE · SCHEMATIC" : `${code(from)} → ${code(to)} · SCHEMATIC`}</text>
          </g>

          <g transform="translate(795 42)">
            <rect x="0" y="-24" width="248" height="64" rx="8" fill="#1b1c1e" />
            <text x="16" y="2" fontSize="11" fontWeight="700" letterSpacing="2" fill="#c9c2b2">{train ? "SHEET 03 / RAIL" : "SHEET 02 / AIR"}</text>
            <text x="16" y="26" fontSize="18" fontWeight="800" letterSpacing="1.5" fill="#f2eee5">{train ? "BRENTWOOD ⇄ LONDON" : "DIRECT SERVICE"}</text>
          </g>
        </svg>

        <div className="mt-2 flex flex-wrap items-center justify-between gap-x-4 gap-y-1 border-t border-[#b8b1a3] pt-2 text-[11px] text-[#4a4740]">
          <p>
            <span className="font-semibold text-[#1b1c1e]">{name(from)}</span>
            <span className="mx-1.5 text-[#c8102e]">→</span>
            <span className="font-semibold text-[#1b1c1e]">{name(to)}</span>
          </p>
          <p className="text-[10px] uppercase tracking-[0.12em]">Transit-map motion after 99animationskills</p>
        </div>
      </div>
    </div>
  );
}
