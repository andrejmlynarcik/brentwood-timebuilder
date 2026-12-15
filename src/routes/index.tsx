import { createFileRoute } from "@tanstack/react-router";
import Game from "@/components/game/Game";

const title = "Build Brentwood — rebuild a real Essex town, plot by plot";
const description =
  "A city-building game on the real street map of Brentwood, UK. Build homes, shops and landmarks and unlock the history behind them.";

export const Route = createFileRoute("/")({
  ssr: false,
  head: () => ({
    meta: [
      { title },
      { name: "description", content: description },
      { property: "og:title", content: title },
      { property: "og:description", content: description },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Game,
});
