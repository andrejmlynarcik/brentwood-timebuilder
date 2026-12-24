// What a tile next door holds, and the button that buys it.
import { MapPin } from "lucide-react";
import { linesAt } from "@/game/buses";
import type { TileOffer } from "@/game/economy";
import { tileIdAt } from "@/game/grid";
import { LANDMARKS } from "@/game/landmarks";
import { Line, Sheet, money } from "./parts";

interface Props {
  offer: TileOffer;
  cash: number;
  onBuy: () => void;
  onClose: () => void;
}

export default function TileSheet({ offer, cash, onBuy, onClose }: Props) {
  const { info, price } = offer;
  const short = price - cash;
  const lines = linesAt(info.id);
  const landmarks = LANDMARKS.filter((l) => tileIdAt(l.at) === info.id);
  const other = info.plots - info.homes - info.shops - info.landmarks;
  return (
    <Sheet onClose={onClose}>
      <p className="text-xs font-semibold uppercase tracking-widest text-primary">
        Land for sale · {info.area}
      </p>
      <h2 className="mt-1 font-display text-2xl font-semibold">{info.name}</h2>
      {info.plots === 0 ? (
        <p className="mt-2 text-sm text-muted-foreground">
          Open countryside with nothing to build. Buying it lets you reach the land beyond.
        </p>
      ) : (
        <dl className="mt-2">
          <Line label="Homes" value={info.homes} />
          <Line label="Shops" value={info.shops} />
          <Line label="Other plots" value={other} />
          {landmarks.length > 0 && (
            <Line
              label={landmarks.length === 1 ? "Landmark" : "Landmarks"}
              value={landmarks.map((l) => l.name).join(", ")}
            />
          )}
          {info.stops > 0 && <Line label="Bus stops" value={info.stops} />}
          {lines.length > 0 && <Line label="Bus lines" value={lines.join(", ")} />}
          {info.station && <Line label="Station" value={info.station} />}
          <Line label="Rent once it is all built" value={`${money(info.rentPerDay)}/day`} />
        </dl>
      )}
      <button
        onClick={onBuy}
        disabled={short > 0}
        className="game-btn mt-3 w-full bg-primary text-primary-foreground disabled:opacity-50"
      >
        <MapPin className="size-4" />
        {short > 0
          ? `Costs ${money(price)}, ${money(Math.ceil(short))} to go`
          : `Buy this land for ${money(price)}`}
      </button>
    </Sheet>
  );
}
