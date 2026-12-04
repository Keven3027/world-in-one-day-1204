// Gate-passer for the make.fun news-image-20261204 entry.
//
// One job, three steps:
//   1. look at entry.png sitting next to this script,
//   2. make sure it obeys the gate: exactly 1024x1024 pixels, no more than
//      1,048,576 bytes on disk,
//   3. drop a byte-identical copy into the output folder (MAKEFUN_OUTPUT_DIR,
//      or /output when run inside the grader).
//
// Nothing is re-encoded or resized — the grader judges the exact bytes it
// receives, so the copy is a straight byte-for-byte clone of the source.
// Standard library only, deterministic, zero network.

import { closeSync, copyFileSync, fstatSync, openSync, readSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

// The gate's hard limits, straight from reference/gate.json.
const GATE_LIMITS = {
  width: 1024,
  height: 1024,
  maxBytes: 1_048_576,
} as const;

const SOURCE = fileURLToPath(new URL('./entry.png', import.meta.url));
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

// Bail out with a human-readable reason whenever a limit is violated.
function reject(reason: string): never {
  console.error(`main.ts: ${reason}`);
  process.exit(1);
}

// First few bytes of a file, plus its size on disk.
function readPictureHead(path: string): { size: number; head: Buffer } {
  const fd = openSync(path, 'r');
  try {
    const size = fstatSync(fd).size;
    const buf = Buffer.alloc(Math.min(size, 33));
    const got = readSync(fd, buf, 0, buf.length, 0);
    return { size, head: buf.subarray(0, got) };
  } finally {
    closeSync(fd);
  }
}

// PNG: 8-byte signature, then the IHDR chunk whose payload starts at byte 16
// with width and height as big-endian uint32s.
function pixelSizeFromPng(head: Buffer): { width: number; height: number } | null {
  const pngMagic = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  if (head.length < 24 || !head.subarray(0, 8).equals(pngMagic)) return null;
  if (head.toString('latin1', 12, 16) !== 'IHDR') return null;
  return { width: head.readUInt32BE(16), height: head.readUInt32BE(20) };
}

const { size, head } = readPictureHead(SOURCE);
const dims = pixelSizeFromPng(head);
if (!dims) {
  reject(`${SOURCE} does not start with a valid PNG header — the entry must be a real PNG.`);
}
if (dims.width !== GATE_LIMITS.width || dims.height !== GATE_LIMITS.height) {
  reject(
    `${SOURCE} measures ${dims.width}x${dims.height}, but the gate only accepts ` +
      `${GATE_LIMITS.width}x${GATE_LIMITS.height}. Fix the canvas size and rerun.`,
  );
}
if (size > GATE_LIMITS.maxBytes) {
  reject(
    `${SOURCE} weighs ${size} bytes, over the ${GATE_LIMITS.maxBytes}-byte (1 MiB) cap. ` +
      `Trim the file below the limit and rerun.`,
  );
}

const target = join(OUTPUT_DIR, 'entry.png');
copyFileSync(SOURCE, target);
console.log(
  `main.ts: entry.png passed the gate (${dims.width}x${dims.height}, ${size} bytes) and was copied to ${target}.`,
);
