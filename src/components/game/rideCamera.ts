// The view from the driver's seat: keeps the map's camera at the front of a moving vehicle, and
// lets a finger turn the head. Which vehicle that is, and where, is streetLayer.ts.
import type { LngLat, Map as MlMap } from "maplibre-gl";
import { KX, KY, type LL } from "@/game/traffic";
import { mix } from "./colour";

/** The front of a vehicle. */
export interface Nose {
  c: LL;
  ux: number;
  uy: number;
  z: number; // metres above the ground, below it in an underpass
  climb: number;
}

export interface RideCamera {
  /** Moves the camera along, seconds after the last time. */
  follow: (nose: Nose, seconds: number) => void;
  /** Turns the head back to the road. */
  lookAhead: () => void;
  /** Whether the vehicle itself would be in view. */
  looksBack: () => boolean;
  setDarkness: (d: number) => void;
  stop: () => void;
}

const EYE_M = 2.4; // above the road
const AHEAD_M = 0.5; // in front of the vehicle, which is drawn for its headlamps
const FOCUS_M = 30; // where the map's middle is put
const TURN_S = 0.35; // how slowly the view follows a bend
const LOOK_AGAIN_M = 60; // how far the ride goes before the streets around it are drawn again
const JUMP_M = 40; // further than this in one step is a new place, not driving
const DOWN = -25; // degrees the head can turn up and down
const UP = 30;
const TURNED = 15; // degrees from which the way back to the road is offered
const WIDE = 45; // degrees from left to right, where the screen is not too narrow for it

// MapLibre takes a plain pair here as well, though its types ask for its own class.
const lngLat = (c: LL) => c as unknown as LngLat;

const RAD = Math.PI / 180;

/** The angle from top to bottom that shows WIDE degrees across, within what still looks natural. */
export const tallAngle = (width: number, height: number) =>
  Math.min(75, Math.max(45, (2 * Math.atan((Math.tan((WIDE / 2) * RAD) * height) / width)) / RAD));

/** Turns one heading towards another, both in radians, the short way round. */
export function easeTurn(from: number, to: number, seconds: number): number {
  const by = Math.atan2(Math.sin(to - from), Math.cos(to - from));
  return from + by * (1 - Math.exp(-seconds / TURN_S));
}

export function startRideCamera(
  map: MlMap,
  /** Draws the streets around the camera again. */
  onLook: () => void,
  onTurned: (turned: boolean) => void,
): RideCamera {
  const before = {
    zoom: map.getZoom(),
    pitch: map.getPitch(),
    bearing: map.getBearing(),
    fov: map.getVerticalFieldOfView(),
    maxPitch: map.getMaxPitch(),
    bounds: map.getMaxBounds(),
  };
  map.stop();
  map.setMaxBounds(null);
  map.setMaxPitch(125);
  map.setCenterClampedToGround(false);

  let yaw = 0; // degrees to the right of the road
  let tilt = 0; // degrees above it
  let turned = false;
  const turn = (y: number, t: number) => {
    yaw = ((y + 540) % 360) - 180;
    tilt = Math.min(UP, Math.max(DOWN, t));
    const now = Math.abs(yaw) > TURNED || Math.abs(tilt) > TURNED;
    if (now !== turned) onTurned((turned = now));
  };

  const box = map.getCanvasContainer();
  const canvas = map.getCanvas();
  const touch = canvas.style.touchAction;
  canvas.style.touchAction = "none"; // or the browser takes the drag for itself
  let finger: { id: number; x: number; y: number } | null = null;
  const down = (e: PointerEvent) => {
    finger ??= { id: e.pointerId, x: e.clientX, y: e.clientY };
  };
  const move = (e: PointerEvent) => {
    if (finger?.id !== e.pointerId) return;
    const perPixel = (2 * map.getVerticalFieldOfView()) / canvas.clientHeight;
    // The city follows the finger, twice as fast, so that one drag looks out of the side.
    turn(yaw - (e.clientX - finger.x) * perPixel, tilt + (e.clientY - finger.y) * perPixel);
    finger = { id: e.pointerId, x: e.clientX, y: e.clientY };
  };
  const up = (e: PointerEvent) => {
    if (finger?.id === e.pointerId) finger = null;
  };
  box.addEventListener("pointerdown", down);
  window.addEventListener("pointermove", move);
  window.addEventListener("pointerup", up);
  window.addEventListener("pointercancel", up);

  let at: LL | null = null;
  let seen: LL | null = null; // where the streets were last drawn for
  let heading = 0;
  let slope = 0;
  const metres = (a: LL, b: LL) => Math.hypot((a[0] - b[0]) * KX, (a[1] - b[1]) * KY);

  return {
    follow({ c, ux, uy, z, climb }, seconds) {
      const way = Math.atan2(ux, uy);
      const fresh = !at || metres(at, c) > JUMP_M;
      heading = fresh ? way : easeTurn(heading, way, seconds);
      slope = fresh ? climb : slope + (climb - slope) * (1 - Math.exp(-seconds / TURN_S));
      at = c;
      const a = heading + yaw * RAD;
      // The road's slope only shows when looking along it.
      const rise = Math.atan(slope) * Math.cos(yaw * RAD) + tilt * RAD;
      const eye: LL = [c[0] + (ux * AHEAD_M) / KX, c[1] + (uy * AHEAD_M) / KY];
      const flat = FOCUS_M * Math.cos(rise);
      const to: LL = [eye[0] + (Math.sin(a) * flat) / KX, eye[1] + (Math.cos(a) * flat) / KY];
      const height = z + EYE_M;
      const fov = tallAngle(canvas.clientWidth, canvas.clientHeight);
      if (Math.abs(fov - map.getVerticalFieldOfView()) > 0.1) map.setVerticalFieldOfView(fov);
      map.jumpTo(
        map.calculateCameraOptionsFromTo(
          lngLat(eye),
          height,
          lngLat(to),
          height + FOCUS_M * Math.sin(rise),
        ),
      );
      if (!seen || metres(seen, c) > LOOK_AGAIN_M) {
        seen = c;
        onLook();
      }
    },
    lookAhead: () => turn(0, 0),
    looksBack: () => Math.abs(yaw) > 50,
    setDarkness(d) {
      map.setSky({
        "sky-color": mix("#86b9e6", "#0a1124", d),
        "horizon-color": mix("#e9f0f3", "#1c2740", d),
        "sky-horizon-blend": 0.7,
        "atmosphere-blend": 0,
      });
    },
    stop() {
      box.removeEventListener("pointerdown", down);
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerup", up);
      window.removeEventListener("pointercancel", up);
      canvas.style.touchAction = touch;
      map.setSky(undefined as never);
      map.setVerticalFieldOfView(before.fov);
      map.setCenterClampedToGround(true);
      map.jumpTo({
        ...(at ? { center: at } : {}),
        elevation: 0,
        zoom: before.zoom,
        pitch: before.pitch,
        bearing: before.bearing,
      });
      map.setMaxPitch(before.maxPitch);
      map.setMaxBounds(before.bounds);
    },
  };
}
