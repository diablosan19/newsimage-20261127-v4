// THE WORLD LEDGER - Friday 27 November 2026.
// Copies the front-page image (entry.png, drawn by build_news27_v4.py)
// into MAKEFUN_OUTPUT_DIR and verifies it is a real PNG or JPEG.
// Node standard library only. Deterministic: both runs write identical bytes.
import { copyFileSync, readFileSync, mkdirSync, writeFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR;
if (!outDir) {
  console.error("MAKEFUN_OUTPUT_DIR is not set");
  process.exit(1);
}
const src = join(here, "entry.png");
const buf = readFileSync(src);
const png = buf[0] === 0x89 && buf[1] === 0x50 && buf[2] === 0x4e && buf[3] === 0x47;
const jpg = buf[0] === 0xff && buf[1] === 0xd8 && buf[2] === 0xff;
if (!png && !jpg) {
  console.error("entry.png is not a PNG or JPEG (bad magic bytes)");
  process.exit(1);
}
if (buf.length > 1048576) {
  console.error("entry.png is over 1 MiB");
  process.exit(1);
}
mkdirSync(outDir, { recursive: true });
const dest = join(outDir, "entry.png");
copyFileSync(src, dest);
const check = readFileSync(dest);
if (!check.equals(buf)) {
  console.error("copy mismatch");
  process.exit(1);
}
console.log(`wrote ${dest} (${buf.length} bytes, ${png ? "PNG" : "JPEG"})`);
