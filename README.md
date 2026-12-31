# Rollin Gaming & Party

One page: games by day, club by night. Next.js. A light page with black bands; the colour comes from the pictures.

    npm run dev        http://localhost:3600
    npm run build

## Before it goes live (all in `lib/site.ts`)

- `url`, `area`, `bar`: working values, check them. `url` needs the real address.
- `packs`: the prices are suggestions, not real ones.
- `contact`: add a WhatsApp number or an email, and the booking form starts sending. Until then it sends nothing and says so.
- `questions`: the rain, drinks and travel answers are promises to customers. Check each one.
- `live`: set to `true` last. Until then Google is told to stay away.

## Pictures

- `hero.jpg` in `public/photos`: the first picture of the hero film. `day-end.jpg`: the "we do the work" section.
- The games: `name-tall.jpg` for phones, `name-wide.jpg` for everything else. Made in Blender by `scripts/tent/render.sh`
  (it also makes outside views of an older tent, which the site no longer uses).
- `public/share.jpg` is the preview in WhatsApp and other apps. `public/brand/rollin-logo.svg` is the full logo.

After adding or changing a picture: `npm run images`.

## Hero film

One film, tall, 1080 by 1920, named in `film` in `lib/site.ts`, with three files in `public/video`. It is the golf clip and
the party clip joined, fading back to the start so it goes round without a jump. For a new one:

    ffmpeg -i in.mp4 -an -c:v libsvtav1 -preset 6 -crf 38 -pix_fmt yuv420p -g 96 -movflags +faststart hero-2-av1.mp4
    ffmpeg -i in.mp4 -an -c:v libx265 -crf 28 -pix_fmt yuv420p -tag:v hvc1 -movflags +faststart hero-2-hevc.mp4
    ffmpeg -i in.mp4 -an -c:v libx264 -profile:v high -crf 25 -pix_fmt yuv420p -movflags +faststart hero-2.mp4
    ffmpeg -i in.mp4 -frames:v 1 -q:v 2 ../photos/hero.jpg

Give a changed film a new name, because browsers keep the old one for a day.
