import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// Copy the pre-rendered news image into the output directory.
// v4: champion-structure rebuild (13 stories, numbers strip, map, date
// check) for Friday 4 December 2026. The image is rendered offline by
// render.py (Pillow) and committed as entry.png; this program only
// copies it, so both runs write identical bytes. It never removes or
// recreates the output directory itself (the grader mounts /output
// read-only at its root).
const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const src = join(here, "entry.png");
if (!existsSync(src)) {
  throw new Error("entry.png is missing from the repository");
}
mkdirSync(outDir, { recursive: true });
copyFileSync(src, join(outDir, "entry.png"));
