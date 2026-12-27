// Checks on flyovers.json of Brentwood. bratislava/flyovers.test.ts runs the same ones there.
import { flyoverChecks } from "../test/flyoverChecks";

flyoverChecks({ lifted: 150, tight: 1, steps: 0 });
