import type { LngLatBounds, Map as MlMap } from "maplibre-gl";
import { KX, KY } from "@/game/traffic";

const LOW_PITCH = 80;
const SEEN_M = 600;

/** Whether the camera is down in the street, looking along it. */
export const isLow = (map: MlMap) => map.getPitch() > LOW_PITCH;

/**
 * The land in view. Down in the street the map counts only the ground right before the camera, so
 * all that stands within SEEN_M is added.
 */
export function landInView(map: MlMap): LngLatBounds {
  const view = map.getBounds();
  if (!isLow(map)) return view;
  const { lng, lat } = map.getCenter();
  const [dx, dy] = [SEEN_M / KX, SEEN_M / KY];
  return view.extend([lng - dx, lat - dy]).extend([lng + dx, lat + dy]);
}
