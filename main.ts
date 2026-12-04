// news-image-daily entrypoint (Node 22, standard library only).
//
// What this program does:
//   - Reads the single source image `entry.png` that lives next to this file.
//   - Validates it against the submission gate's limits (see reference/gate.json):
//       * exactly 1024 x 1024 pixels,
//       * at most 1 MiB (1,048,576 bytes) on disk.
//     If the image breaks either rule, the program exits with a plain-English
//     error instead of copying a file the gate would bounce anyway.
//   - Copies the image byte-for-byte to the output directory as `entry.png`.
//     The judge grades exactly the bytes that land there, so no re-encoding,
//     no resizing, no network access — the run is fully deterministic.
//
// Inside the grader's container the output directory is /output. Everywhere
// else, point MAKEFUN_OUTPUT_DIR at any folder:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { closeSync, copyFileSync, fstatSync, openSync, readSync } from 'node:fs';
import { join } from 'node:path';

// --- constants ------------------------------------------------------------

/** The one and only image this entry submits. Must sit beside main.ts. */
const SOURCE_IMAGE = new URL('./entry.png', import.meta.url);

/** Where the graded copy goes: /output in the grader, MAKEFUN_OUTPUT_DIR locally. */
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

/** Gate limits (reference/gate.json): exact square, size cap. */
const REQUIRED_WIDTH = 1024;
const REQUIRED_HEIGHT = 1024;
const MAX_BYTES = 1024 * 1024; // 1 MiB

// --- validation ------------------------------------------------------------

const image = inspectImage(SOURCE_IMAGE);

if (image === null) {
  console.error(`main.ts: ${SOURCE_IMAGE.pathname} is not a readable PNG (check its first bytes, whatever its name says).`);
  process.exit(1);
}
if (image.width !== REQUIRED_WIDTH || image.height !== REQUIRED_HEIGHT) {
  console.error(
    `main.ts: ${SOURCE_IMAGE.pathname} is ${image.width}x${image.height} pixels, ` +
      `but the gate requires exactly ${REQUIRED_WIDTH}x${REQUIRED_HEIGHT}. Resize the image and try again.`,
  );
  process.exit(1);
}
if (image.bytes > MAX_BYTES) {
  console.error(
    `main.ts: ${SOURCE_IMAGE.pathname} is ${image.bytes.toLocaleString('en-US')} bytes, ` +
      `but the gate allows at most ${MAX_BYTES.toLocaleString('en-US')} bytes (1 MiB). Shrink the file and try again.`,
  );
  process.exit(1);
}

// --- hand-in ---------------------------------------------------------------

const destination = join(OUTPUT_DIR, 'entry.png');
copyFileSync(SOURCE_IMAGE, destination);
console.log(`main.ts: copied ${SOURCE_IMAGE.pathname} -> ${destination} (${image.bytes.toLocaleString('en-US')} bytes, ${image.width}x${image.height}).`);

// --- helpers ---------------------------------------------------------------

type ImageInfo = { bytes: number; width: number; height: number };

/**
 * Reads a PNG's file size and dimensions from its header bytes, or returns
 * null when the file does not start like a PNG. Only the first bytes are
 * read; the gate re-checks the whole file on submission.
 */
function inspectImage(file: URL): ImageInfo | null {
  const fd = openSync(file, 'r');
  let bytes: number;
  let head: Buffer;
  try {
    bytes = fstatSync(fd).size;
    head = Buffer.alloc(Math.min(bytes, 1024));
    head = head.subarray(0, readSync(fd, head, 0, head.length, 0));
  } finally {
    closeSync(fd);
  }

  // PNG signature (8 bytes) followed by an IHDR chunk holding the dimensions.
  const signature = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  const isPng = head.length >= 24 && signature.every((v, i) => head[i] === v) && String.fromCharCode(...head.subarray(12, 16)) === 'IHDR';
  if (!isPng) return null;

  const width = ((head[16]! << 24) | (head[17]! << 16) | (head[18]! << 8) | head[19]!) >>> 0;
  const height = ((head[20]! << 24) | (head[21]! << 16) | (head[22]! << 8) | head[23]!) >>> 0;
  return { bytes, width, height };
}
