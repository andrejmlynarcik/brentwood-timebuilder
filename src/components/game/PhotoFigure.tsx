// A photo of a real place with its credit, which the licences ask for wherever it is shown.
import { useState } from "react";
import type { Photo } from "@/game/media";

export default function PhotoFigure({ photo, alt }: { photo: Photo | undefined; alt: string }) {
  const [failedUrl, setFailedUrl] = useState<string>();
  if (!photo || photo.url === failedUrl) return null;
  return (
    <figure className="mt-3">
      <img
        src={photo.url}
        alt={alt}
        loading="lazy"
        onError={() => setFailedUrl(photo.url)}
        className={`h-44 w-full rounded-lg border-2 border-foreground object-cover sm:h-56 ${
          photo.focus === "top" ? "object-top" : ""
        }`}
      />
      <figcaption className="mt-1 text-[11px] text-muted-foreground">
        Photo:{" "}
        <a href={photo.page} target="_blank" rel="noreferrer" className="underline">
          {photo.credit}
        </a>
        , via Wikimedia Commons
      </figcaption>
    </figure>
  );
}
