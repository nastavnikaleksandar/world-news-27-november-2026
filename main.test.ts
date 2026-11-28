// Deterministic tests for the entry program and its image.
// Run with:  node --test
// (Node 22.18+ / 26 run .ts directly via built-in type stripping.)

import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const repo = dirname(fileURLToPath(import.meta.url));
const mainPath = join(repo, "main.ts");
const repoImage = readFileSync(join(repo, "entry.png"));

function runInto(outDir: string) {
  const res = spawnSync(process.execPath, [mainPath], {
    env: { ...process.env, MAKEFUN_OUTPUT_DIR: outDir },
    encoding: "utf8",
  });
  assert.equal(res.status, 0, `main.ts exited ${res.status}: ${res.stderr}`);
}

function ihdr(bytes: Buffer) {
  // PNG signature (8) + IHDR length (4) + "IHDR" (4) + width (4) + height (4)
  const sig = bytes.subarray(0, 8).equals(Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]));
  const type = bytes.subarray(12, 16).toString("ascii");
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  return { sig, type, width, height };
}

test("two runs write byte-identical output equal to repo entry.png", () => {
  const a = mkdtempSync(join(tmpdir(), "mf-a-"));
  const b = mkdtempSync(join(tmpdir(), "mf-b-"));
  try {
    runInto(a);
    runInto(b);
    const ba = readFileSync(join(a, "entry.png"));
    const bb = readFileSync(join(b, "entry.png"));
    assert.ok(ba.equals(bb), "the two runs differ");
    assert.ok(ba.equals(repoImage), "output differs from repository entry.png");
  } finally {
    rmSync(a, { recursive: true, force: true });
    rmSync(b, { recursive: true, force: true });
  }
});

test("output is a valid 1024x1024 PNG under 1 MiB", () => {
  const out = mkdtempSync(join(tmpdir(), "mf-c-"));
  try {
    runInto(out);
    const bytes = readFileSync(join(out, "entry.png"));
    const { sig, type, width, height } = ihdr(bytes);
    assert.ok(sig, "bad PNG signature");
    assert.equal(type, "IHDR");
    assert.equal(width, 1024, "width must be 1024");
    assert.equal(height, 1024, "height must be 1024");
    assert.ok(bytes.length <= 1_048_576, `file is ${bytes.length} bytes (> 1 MiB)`);
    assert.ok(bytes.length > 0, "empty file");
  } finally {
    rmSync(out, { recursive: true, force: true });
  }
});