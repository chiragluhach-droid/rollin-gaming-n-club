/*
 * Makes every picture size the site needs, ahead of time, into public/i. Runs before each build and only does work
 * for new or changed pictures.
 *
 *   npm run images     after adding or replacing a picture in public/photos
 */
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import path from "node:path";

const WIDTHS = [384, 640, 828, 1080, 1536]; // the same list is in lib/image-loader.ts
const MAX = 1920;
const pub = path.resolve(import.meta.dirname, "../public");
const list = path.resolve(import.meta.dirname, "../lib/images.json");
const out = path.join(pub, "i");

mkdirSync(out, { recursive: true });
const old = existsSync(list) ? JSON.parse(readFileSync(list, "utf8")) : {};
const images = {};
const keep = new Set();
const jobs = [];
const { default: sharp } = await import("sharp");

for (const file of readdirSync(path.join(pub, "photos")).filter((f) => /\.(jpe?g|png|webp)$/.test(f)).sort()) {
  const src = `/photos/${file}`;
  const from = path.join(pub, src);
  const hash = createHash("sha1").update(readFileSync(from)).digest("hex").slice(0, 8);
  const max = Math.min((await sharp(from).metadata()).width, MAX);
  images[src] = `${hash}:${max}`;
  for (const w of [...WIDTHS.filter((w) => w < max * 0.9), max]) {
    const name = `photos-${file.replace(/\.\w+$/, "")}-${hash}-${w}.webp`;
    keep.add(name);
    if (!existsSync(path.join(out, name))) jobs.push(() => sharp(from).resize(w).webp({ quality: 76, effort: 6 }).toFile(path.join(out, name)));
  }
}

const total = jobs.length;
await Promise.all(Array.from({ length: 6 }, async () => { while (jobs.length) await jobs.shift()(); }));
if (JSON.stringify(images) !== JSON.stringify(old)) writeFileSync(list, JSON.stringify(images, null, 1) + "\n");
for (const f of readdirSync(out)) if (!keep.has(f)) rmSync(path.join(out, f)); // sizes of pictures that are gone
console.log(total ? `Pictures: made ${total} files.` : "Pictures: all ready.");
