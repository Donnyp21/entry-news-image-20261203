// news-image-20261203 — "The World in One Picture", 3 December 2026.
//
// The entry image ships in this repository as entry.png: a newspaper
// front page summing up the day's world news (the Buffett obituary,
// China's space-weapon test, the Mauritania migrant-boat tragedy,
// plus the Epstein files bill and the yen breaking 160). The harness
// runs with no network, so this program simply copies the shipped
// image to the output path. No dependencies beyond Node itself.

import { copyFileSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const repoDir = dirname(fileURLToPath(import.meta.url));
const source = join(repoDir, "entry.png");
const target = process.env.OUTPUT_PATH ?? "/output/entry.png";

mkdirSync(dirname(target), { recursive: true });
copyFileSync(source, target);

const bytes = statSync(target).size;
console.log(`entry.png copied to ${target} (${bytes} bytes)`);
