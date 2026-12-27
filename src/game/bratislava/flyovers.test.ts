// The flyovers and underpasses of Bratislava, which is chosen before anything loads.
import { vi } from "vitest";

vi.hoisted(() => {
  process.env["CITY"] = "bratislava";
});
import { flyoverChecks } from "../../test/flyoverChecks";

flyoverChecks({ lifted: 150, tight: 3, steps: 2 });
