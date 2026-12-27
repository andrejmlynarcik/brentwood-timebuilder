// A landmark on land the player does not own yet: what it is, and the way to its land.
import { MapPin } from "lucide-react";
import type { TileOffer } from "@/game/economy";
import { tileIdAt } from "@/game/grid";
import { LANDMARKS, type Landmark } from "@/game/landmarks";
import { PHOTOS } from "@/game/media";
import { Line, Sheet, money } from "./parts";
import PhotoFigure from "./PhotoFigure";

interface Props {
  landmark: Landmark;
  land: string | undefined; // the name of the tile it stands on
  offer: TileOffer | undefined; // left out when that tile cannot be bought yet
  cash: number;
  onBuy: () => void;
  onLand: () => void;
  onClose: () => void;
}

export default function FarLandmarkSheet(props: Props) {
  const { landmark, land, offer, cash, onBuy, onLand, onClose } = props;
  const tile = tileIdAt(landmark.at);
  const others = LANDMARKS.filter((l) => l.id !== landmark.id && tileIdAt(l.at) === tile);
  return (
    <Sheet onClose={onClose}>
      <p className="text-xs font-semibold uppercase tracking-widest text-primary">
        Landmark · {landmark.era}
      </p>
      <h2 className="mt-1 font-display text-2xl font-semibold">{landmark.name}</h2>
      <PhotoFigure photo={PHOTOS[landmark.id]} alt={landmark.name} />
      <p className="mt-2 text-sm text-muted-foreground">
        {offer
          ? "Buy the land it stands on, then build it to unlock its story."
          : "You can only buy land next to your own. Buy your way here, then build it to unlock its story."}
      </p>
      <dl className="mt-2">
        {land && <Line label="Stands on the land" value={land} />}
        {others.length > 0 && (
          <Line
            label="On the same land"
            value={
              <span className="block max-w-44 text-right sm:max-w-80">
                {others.map((l) => l.name).join(", ")}
              </span>
            }
          />
        )}
        {offer && <Line label="Price of the land" value={money(offer.price)} />}
        <Line label="Cost to build" value={money(landmark.cost)} />
      </dl>
      {offer && (
        <div className="mt-3 flex gap-2">
          <button onClick={onLand} className="game-btn flex-1 bg-card text-card-foreground">
            About the land
          </button>
          <button
            onClick={onBuy}
            disabled={cash < offer.price}
            className="game-btn flex-1 bg-primary text-primary-foreground disabled:opacity-50"
          >
            <MapPin className="size-4" />
            {cash < offer.price ? `${money(Math.ceil(offer.price - cash))} to go` : "Buy the land"}
          </button>
        </div>
      )}
    </Sheet>
  );
}
