// Entry program for news-image-20261205.
// Copies the bundled infographic to the output directory and checks
// that it is a whole 1024x1024 PNG under the 1 MiB cap, so the two
// graded runs write identical bytes. Node 22 standard library only.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1048576;
const SIDE = 1024;

function fail(message: string): never {
  throw new Error(`entry.png rejected: ${message}`);
}

const here = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(here, "entry.png");
if (!existsSync(sourcePath)) fail("bundled entry.png is missing");

const image = readFileSync(sourcePath);
if (image.length > MAX_BYTES) fail(`${image.length} bytes exceeds ${MAX_BYTES}`);
if (image.length < 33 || !image.subarray(0, 8).equals(PNG_MAGIC)) {
  fail("not a PNG file");
}
if (image.toString("ascii", 12, 16) !== "IHDR") fail("missing IHDR chunk");
const width = image.readUInt32BE(16);
const height = image.readUInt32BE(20);
if (width !== SIDE || height !== SIDE) {
  fail(`expected ${SIDE}x${SIDE}, got ${width}x${height}`);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
const outPath = join(outDir, "entry.png");
writeFileSync(outPath, image);
console.log(`wrote ${outPath} (${image.length} bytes, ${width}x${height})`);
