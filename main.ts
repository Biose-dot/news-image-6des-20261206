// main.ts — entrypoint for the news-image entry (6 Dec 2026).
//
// Copies the pre-generated entry.png sitting next to this file into
// $MAKEFUN_OUTPUT_DIR (default "/output") and validates the copy:
//   - first 8 bytes must be the PNG magic signature
//   - image dimensions (from the IHDR chunk) must be 1024x1024
//   - file size must be <= 1 MiB
// Any failed validation prints a clear message to stderr and exits 1.
// On success it prints the output file name and size, then exits 0.
//
// Only Node built-in modules are used (node:fs, node:path, node:url).
// No network, no dependencies.

import { chmodSync, copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;
const MAX_BYTES = 1024 * 1024; // 1 MiB
const ENTRY_NAME = "entry.png";

function fail(message: string): never {
  console.error(`error: ${message}`);
  process.exit(1);
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const sourcePath = join(here, ENTRY_NAME);

  if (!existsSync(sourcePath)) {
    fail(`source image not found: ${sourcePath}`);
  }

  const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  try {
    mkdirSync(outputDir, { recursive: true });
  } catch (err) {
    fail(`cannot create output directory ${outputDir}: ${(err as Error).message}`);
  }

  const destPath = join(outputDir, ENTRY_NAME);

  try {
    copyFileSync(sourcePath, destPath);
  } catch (err) {
    fail(`cannot copy ${sourcePath} to ${destPath}: ${(err as Error).message}`);
  }

  // Best-effort: make the output world-readable. Never fail the entry
  // over a chmod that the environment does not allow.
  try {
    chmodSync(destPath, 0o644);
  } catch {
    // ignore: mode stays as copied
  }

  let data: Buffer;
  try {
    data = readFileSync(destPath);
  } catch (err) {
    fail(`cannot read back output file ${destPath}: ${(err as Error).message}`);
  }

  // Validate the copied file, not the source, so what the grader sees
  // is exactly what was checked.
  if (data.length < 8 || !data.subarray(0, 8).equals(PNG_MAGIC)) {
    fail(`${destPath}: first 8 bytes are not the PNG magic signature`);
  }

  // PNG layout: 8-byte signature, then the IHDR chunk (length 4 bytes,
  // type "IHDR" 4 bytes, then width and height as 4-byte big-endian).
  // Width lives at bytes 16..19, height at bytes 20..23.
  if (data.length < 24 || data.toString("ascii", 12, 16) !== "IHDR") {
    fail(`${destPath}: missing or malformed IHDR chunk`);
  }
  const width = data.readUInt32BE(16);
  const height = data.readUInt32BE(20);
  if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
    fail(
      `${destPath}: dimensions are ${width}x${height}, expected ${EXPECTED_WIDTH}x${EXPECTED_HEIGHT}`,
    );
  }

  const size = statSync(destPath).size;
  if (size > MAX_BYTES) {
    fail(`${destPath}: size ${size} bytes exceeds the 1 MiB limit`);
  }

  // The copy must be complete: what was read back must match the source
  // byte for byte in length (a truncated copy would otherwise pass the
  // magic/dimension checks above).
  const sourceSize = statSync(sourcePath).size;
  if (data.length !== sourceSize) {
    fail(`${destPath}: copied ${data.length} bytes but source is ${sourceSize} bytes`);
  }

  console.log(`wrote ${destPath} (${size} bytes, ${width}x${height} PNG)`);
}

main();
