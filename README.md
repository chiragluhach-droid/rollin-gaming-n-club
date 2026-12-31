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
- `public/share-2.jpg` (1200 by 630, under 300 KB) is the preview in WhatsApp and other apps. Give a new one a new name in
  `app/layout.tsx`, because WhatsApp remembers the old one. `public/brand/rollin-logo.svg` is the full logo.

After adding or changing a picture: `npm run images`.

## The 3D room

"Look inside" shows a 3D model of the room (`scripts/room/room.py`, Blender 5). `scripts/room/render.sh` makes all its pictures
again into `public/room`: single pictures for dragging, and films in which it turns by itself (`show` changes from games to club, the other two stay as they are), with the places of the dots in `lib/room.json`. The outside size, an example for now, is `W, D, H` at
the top of `room.py`. The same file can also show the room among white model places (`fit`), which the site does not use.

## Fonts

`app/fonts` holds Archivo (one weight, basic letters, for the hero line and the phone menu) and Unbounded (700 to 800, for headings),
cut down so they load fast. Both are under the SIL Open Font License. A letter outside English and French needs a new cut.

## Hero film

One film, tall, named in `film` in `lib/site.ts`, with six files in `public/video`: three formats for phones (`-phone`, 810 by
1440) and three for wider screens (`-laptop`, 1440 by 2560, enlarged and a little sharpened, because laptops show it much bigger:
do not compress these harder, it looks blurry). It is the golf clip and the party clip joined, fading back to the start so it goes
round without a jump. The page and the first picture load before it, and it never shows a play or pause button. For a new one, from
the best copy you have:

    X="-an -pix_fmt yuv420p -g 96 -movflags +faststart"
    ffmpeg -i in.mp4 -vf scale=810:1440 -c:v libsvtav1 -preset 4 -crf 53 $X hero-3-phone-av1.mp4
    ffmpeg -i in.mp4 -vf scale=810:1440 -c:v libx265 -preset slow -crf 33 -tag:v hvc1 $X hero-3-phone-hevc.mp4
    ffmpeg -i in.mp4 -vf scale=810:1440 -c:v libx264 -preset slow -crf 30 $X hero-3-phone.mp4
    V="scale=1440:2560:flags=lanczos,unsharp=5:5:0.7:5:5:0"
    ffmpeg -i in.mp4 -vf $V -c:v libsvtav1 -preset 7 -crf 45 $X hero-3-laptop-av1.mp4
    ffmpeg -i in.mp4 -vf $V -c:v libx265 -preset fast -crf 28.5 -tag:v hvc1 $X hero-3-laptop-hevc.mp4
    ffmpeg -i in.mp4 -vf $V -c:v libx264 -preset medium -crf 27 $X hero-3-laptop.mp4
    ffmpeg -i in.mp4 -frames:v 1 -q:v 2 ../photos/hero.jpg

Give a changed film a new name, because browsers keep the old one for a day.
