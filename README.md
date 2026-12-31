# Rollin Gaming & Party

One page: games by day, club by night. Next.js. A light page with black bands; the colour comes from the pictures.

    npm run dev        http://localhost:3600
    npm run build

## Before it goes live (all in `lib/site.ts`)

- `url`, `area`, `bar`: working values, check them. `url` needs the real address.
- `packs`: the prices are suggestions, not real ones. `included` says what comes with which package.
- `contact`: add a WhatsApp number or an email, and the booking form starts sending. Until then it sends nothing and says so.
- `questions`: the rain and travel answers are promises to customers. Check each one.
- `live`: set to `true` last. Until then Google is told to stay away.

## Pictures

- `hero.jpg` in `public/photos`: the first picture of the hero film. `day-end.jpg`: the "we do the work" section, which only laptops show.
- The games: `play-golf-tall.jpg` (4 by 5) for phones, `play-golf-wide.jpg` (4 by 3) for everything else, and so on. Their
  order and words are in `games` in `lib/site.ts`.
- `occasion-*.jpg` (2 by 3): the cards of "What's the occasion?". Their order and words are in `parties` in `lib/site.ts`.
- `scripts/tent` made pictures of an older tent. The site no longer uses them; the 3D room only shares its `common.py`.
- `public/share.jpg` is the preview in WhatsApp and other apps. `public/brand/rollin-logo.svg` is the full logo.

After adding or changing a picture: `npm run images`.

## The 3D room

"Look inside" shows a 3D model of the room (`scripts/room/room.py`, Blender 5). `scripts/room/render.sh` makes all its pictures
again into `public/room`: single pictures for dragging, and films in which it turns by itself (`show` changes from games to club, the other two stay as they are), with the places of the dots in `lib/room.json`. The outside size, an example for now, is `W, D, H` at
the top of `room.py`. The same file can also show the room among white model places (`fit`), which the site does not use.

## Hero film

One film, tall, 1080 by 1920, named in `film` in `lib/site.ts`, with three files in `public/video`. It is the golf clip and
the party clip joined, fading back to the start so it goes round without a jump. For a new one:

    ffmpeg -i in.mp4 -an -c:v libsvtav1 -preset 6 -crf 38 -pix_fmt yuv420p -g 96 -movflags +faststart hero-2-av1.mp4
    ffmpeg -i in.mp4 -an -c:v libx265 -crf 28 -pix_fmt yuv420p -tag:v hvc1 -movflags +faststart hero-2-hevc.mp4
    ffmpeg -i in.mp4 -an -c:v libx264 -profile:v high -crf 25 -pix_fmt yuv420p -movflags +faststart hero-2.mp4
    ffmpeg -i in.mp4 -frames:v 1 -q:v 2 ../photos/hero.jpg

Give a changed film a new name, because browsers keep the old one for a day.
