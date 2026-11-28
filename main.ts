// Entry program for make.fun "Sum up 27 November's world news in one image".
//
// The judge sees only the bytes of entry.png, so this program simply copies the
// repository's own original image to the output directory. Node built-ins only:
// no network, no dependencies, deterministic (identical bytes on every run).
//
// Output directory: $MAKEFUN_OUTPUT_DIR, or /output when unset (the grader).
// A relative override is resolved against the current working directory.

import { readFileSync, writeFileSync, mkdirSync, existsSync, unlinkSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");

const outDir = resolve(process.env.MAKEFUN_OUTPUT_DIR ?? "/output");
mkdirSync(outDir, { recursive: true });

const target = join(outDir, "entry.png");
// Replace any leftover (possibly read-only) file so the write always succeeds.
if (existsSync(target)) unlinkSync(target);

const bytes = readFileSync(source);
writeFileSync(target, bytes);