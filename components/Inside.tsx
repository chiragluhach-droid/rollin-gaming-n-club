"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { Pause, Play, X } from "lucide-react";
import Sources from "@/components/Sources";
import room from "@/lib/room.json";
import { inside } from "@/lib/site";

type Mode = "games" | "club";
const COUNT = room.frames;
const FRONT = (COUNT - 1) / 2;
const CLOSE = 1.6; // how much closer a tapped thing comes
// The film of the room turning by itself goes to one side and back in TURN seconds. The same numbers are in scripts/room/sway.py.
// It starts LEAD seconds after the turning point, where the light has just finished changing.
const TURN = 11;
const REACH = 15;
const LEAD = 0.4;
const START = FRONT - REACH;
const phase = (time: number) => (time + LEAD) % TURN; // 0 is furthest to one side, half a TURN furthest to the other
const pictureAt = (time: number) => FRONT - REACH * Math.cos((2 * Math.PI * phase(time)) / TURN);
/** "show" turns one way with the games and comes back as the club. The other two stay as they are, for someone who has chosen. */
const reels = ["show", "games", "club"] as const;
type Reel = (typeof reels)[number];
const clamp = (n: number) => Math.min(COUNT - 1, Math.max(0, n));
/** Where each thing is in every picture: across, down, and whether it can be seen. */
const places = room as unknown as Record<Mode, Record<string, [number, number, number][]>>;
const file = (mode: Mode, size: number, i: number) => `/room/${mode}-${size}-${String(i).padStart(2, "0")}.webp`;

/**
 * The room as a 3D model. It turns by itself (a film) until someone drags it or taps a dot. Then the single pictures take over,
 * and a moment after it is left alone the film goes on from the same angle. Films and pictures come from scripts/room.
 */
export default function Inside() {
  const [mode, setMode] = useState<Mode>("games");
  const [pickd, setPickd] = useState<string | null>(null);
  const [ready, setReady] = useState(false);
  const [stopped, setStopped] = useState(false);
  const stage = useRef<HTMLDivElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const range = useRef<HTMLInputElement>(null);
  const store = useRef<Record<string, HTMLImageElement>>({});
  const films = useRef<Record<Reel, HTMLVideoElement | null>>({ show: null, games: null, club: null });
  const now = useRef({
    at: START, // the picture we are at, with parts in between
    to: null as number | null,
    speed: 0,
    way: 1, // which way it turned last
    held: false,
    film: null as Reel | null, // the film that is on
    frozen: -1, // the picture that the film left behind when it stopped
    refused: false, // the phone does not start films by itself
    chosen: false, // someone chose games or club, so it stays that way
    stop: false, // someone pressed pause
    back: false, // go on with the film as soon as the room is still
    seen: false,
    ask: 0,
    shown: "",
    mode: "games" as Mode,
    item: null as string | null,
  });
  const loop = useRef(0);
  const rest = useRef(0);
  const resume = useRef(() => {});

  const get = useCallback((m: Mode, size: number, i: number, then?: () => void) => {
    const key = file(m, size, i);
    let im = store.current[key];
    if (!im) {
      im = store.current[key] = new Image();
      im.decoding = "async";
      im.src = key;
    }
    if (then) {
      if (im.complete && im.naturalWidth) then();
      else for (const e of ["load", "error"]) im.addEventListener(e, then, { once: true });
    }
    return im;
  }, []);

  /** Every fourth picture is enough to begin with. The rest come when someone touches the room. */
  const load = useCallback(
    (m: Mode, all = false) => {
      for (let i = 0; i < COUNT; i += 4) get(m, 720, i);
      if (all) for (let i = 0; i < COUNT; i++) get(m, 720, i);
    },
    [get],
  );

  const paint = useCallback(() => {
    const c = canvas.current;
    const box = stage.current;
    const n = now.current;
    if (!c || !box) return;
    const i = Math.round(n.at);
    const has = (size: number, k: number) => {
      const im = store.current[file(n.mode, size, k)];
      return im?.complete && im.naturalWidth ? im : null;
    };
    // the sharp picture if it is there, or what the film left, or the closest small one
    let im = has(1200, i) ?? has(720, i);
    const wait = n.film || (!im && n.frozen === i);
    for (let d = 1; !im && !wait && d < COUNT; d++) im = has(720, i - d) ?? has(720, i + d);
    if (im && !n.film && n.shown !== im.src) {
      if (c.width !== im.naturalWidth) {
        c.width = im.naturalWidth;
        c.height = im.naturalHeight;
      }
      c.getContext("2d")!.drawImage(im, 0, 0);
      n.shown = im.src;
    }
    const a = Math.floor(n.at);
    const f = n.at - a;
    for (const dot of box.querySelectorAll<HTMLElement>("[data-dot]")) {
      const track = places[n.mode][dot.dataset.dot!];
      if (!track) continue;
      const [x0, y0] = track[a];
      const [x1, y1] = track[Math.min(COUNT - 1, a + 1)];
      dot.style.left = `${(x0 + (x1 - x0) * f) * 100}%`;
      dot.style.top = `${(y0 + (y1 - y0) * f) * 100}%`;
      dot.toggleAttribute("data-hidden", !track[i][2]);
    }
    const lens = c.parentElement!;
    const near = n.item && places[n.mode][n.item];
    if (near) {
      const [x, y] = near[i];
      lens.style.transform = `translate(${(0.5 - x * CLOSE) * 100}%, ${(0.47 - y * CLOSE) * 100}%) scale(${CLOSE})`; // the thing moves to the middle
    } else lens.style.transform = "translate(0%, 0%) scale(1)";
    if (range.current) range.current.value = String(n.at);
  }, []);

  /** Runs until the room has come to rest, then asks for the sharp picture, and a little later for the film. */
  const wake = useCallback(() => {
    if (loop.current) return;
    const tick = () => {
      const n = now.current;
      if (n.film) {
        const film = films.current[n.film]!;
        if (!n.seen) {
          loop.current = 0; // off the screen: the film rests
          return;
        }
        if (film.paused) film.play().catch(() => {}); // phones pause it when you go to another app
        const time = film.currentTime;
        const m = phase(time) < TURN / 2 ? "games" : "club";
        if (n.film === "show" && m !== n.mode) {
          n.mode = m;
          setMode(m);
          load(m);
        }
        n.at = pictureAt(time);
        paint();
        loop.current = requestAnimationFrame(tick);
        return;
      }
      const before = n.at;
      if (n.to !== null) {
        n.at += (n.to - n.at) * 0.085;
        if (Math.abs(n.to - n.at) < 0.04) {
          n.at = n.to;
          n.to = null;
        }
      } else if (!n.held) {
        n.at = clamp(n.at + n.speed);
        n.speed *= 0.93;
        if (Math.abs(n.speed) < 0.01) n.speed = 0;
      }
      if (n.at !== before) n.way = n.at > before ? 1 : -1;
      paint();
      if (n.held || n.to !== null || n.speed) loop.current = requestAnimationFrame(tick);
      else {
        loop.current = 0;
        if (!n.back) get(n.mode, 1200, Math.round(n.at), paint);
        clearTimeout(rest.current);
        rest.current = window.setTimeout(() => resume.current(), n.back ? 0 : 2000);
        n.back = false;
      }
    };
    loop.current = requestAnimationFrame(tick);
  }, [get, load, paint]);

  const turn = useCallback(
    (to: number) => {
      const n = now.current;
      if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
        n.at = clamp(to);
        n.to = null;
      } else n.to = clamp(to);
      n.speed = 0;
      wake();
    },
    [wake],
  );

  /** The single pictures take over from the film. */
  const take = useCallback(() => {
    const n = now.current;
    clearTimeout(rest.current);
    n.ask++;
    n.back = false;
    load(n.mode, true);
    if (n.film) {
      const film = films.current[n.film]!;
      const { currentTime } = film;
      n.at = pictureAt(currentTime);
      n.way = phase(currentTime) < TURN / 2 ? 1 : -1;
      n.film = null;
      n.frozen = Math.round(n.at);
      n.shown = "";
      const c = canvas.current!;
      if (c.width < 720) Object.assign(c, { width: 720, height: 605 });
      c.getContext("2d")!.drawImage(film, 0, 0, c.width, c.height);
      paint();
    }
    for (const film of Object.values(films.current)) {
      film?.pause();
      if (film) film.style.opacity = "0";
    }
  }, [load, paint]);

  /** The film goes on from the angle the room is at. */
  useEffect(() => {
    resume.current = () => {
      const n = now.current;
      const reel = n.chosen ? n.mode : "show";
      const film = films.current[reel];
      if (!film || n.film || n.stop || n.item || n.held || !n.seen) return;
      const at = Math.min(FRONT + REACH, Math.max(FRONT - REACH, n.at));
      if (Math.abs(at - n.at) > 0.05) {
        n.back = true; // turned further than the film goes: first back to where it can join
        turn(at);
        return;
      }
      const there = (Math.acos((FRONT - at) / REACH) / (2 * Math.PI)) * TURN;
      let p = n.way > 0 ? there : TURN - there;
      if (reel === "show") {
        // the games are only on the way out and the club on the way back, clear of the changes of light
        const from = n.mode === "games" ? 0 : TURN / 2;
        p = Math.min(from + TURN / 2 - LEAD, Math.max(from + LEAD, from ? TURN - there : there));
      }
      const time = Math.min(TURN - 0.05, (p - LEAD + TURN) % TURN);
      const ask = ++n.ask;
      const show = () => {
        if (ask !== n.ask) return;
        n.film = reel;
        film.style.opacity = "1";
        wake();
        load(n.mode); // ready for the first touch
      };
      film.muted = true;
      film.play().then(
        () => {
          if (ask !== n.ask) return;
          if (Math.abs(film.currentTime - time) < 0.3) return show();
          film.addEventListener("seeked", show, { once: true });
          film.currentTime = time;
        },
        (e: DOMException) => {
          // a phone that saves power does not start films by itself: the first tap anywhere does, as for the hero film
          if (ask !== n.ask || e.name === "AbortError") return;
          n.refused = true;
          load(n.mode);
        },
      );
    };
  }, [load, turn, wake]);

  useEffect(() => {
    const box = stage.current;
    if (!box) return;
    const n = now.current;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      n.stop = true;
      setStopped(true);
    }
    const near = new IntersectionObserver(
      ([e]) => {
        if (!e.isIntersecting) return;
        near.disconnect();
        get("games", 720, START, () => {
          paint();
          setReady(true);
        });
        if (n.stop) load("games");
        else films.current.show!.preload = "auto";
      },
      { rootMargin: "900px" },
    );
    // it starts a little before it is on the screen, so it is already turning when you get there
    const on = new IntersectionObserver(
      ([e]) => {
        n.seen = e.isIntersecting;
        if (!n.seen) {
          clearTimeout(rest.current);
          if (n.film) films.current[n.film]!.pause();
          else {
            n.ask++; // it may have been about to start
            for (const film of Object.values(films.current)) film?.pause();
          }
        } else if (n.film) wake();
        else resume.current();
      },
      { rootMargin: "250px" },
    );
    near.observe(box);
    on.observe(box);
    const tap = () => {
      if (!n.refused || !n.seen) return;
      n.refused = false;
      resume.current();
    };
    document.addEventListener("touchend", tap, { passive: true });
    document.addEventListener("click", tap);
    return () => {
      document.removeEventListener("touchend", tap);
      document.removeEventListener("click", tap);
      near.disconnect();
      on.disconnect();
      clearTimeout(rest.current);
      cancelAnimationFrame(loop.current);
      loop.current = 0;
    };
  }, [get, load, paint, wake]);

  const choose = (item: string | null) => {
    const n = now.current;
    take();
    n.item = item;
    setPickd(item);
    if (item) turn(inside[n.mode].find((x) => x.slug === item)!.from);
    else wake();
  };
  const swap = (m: Mode) => {
    const n = now.current;
    if (m === n.mode && n.chosen) return;
    take();
    Object.assign(n, { mode: m, chosen: true, item: null, to: null, speed: 0, back: !n.stop });
    setPickd(null);
    setMode(m);
    get(m, 720, Math.round(n.at), paint);
    wake();
  };
  const pause = () => {
    const n = now.current;
    n.stop = !stopped;
    setStopped(n.stop);
    if (n.stop) {
      take();
      wake();
    } else if (n.item) {
      n.item = null;
      setPickd(null);
      n.back = true;
      wake();
    } else resume.current();
  };
  useEffect(paint, [mode, paint]); // the new dots find their places

  const drag = useRef({ x: 0, t: 0, on: false, moved: false });
  const chosen = inside[mode].find((x) => x.slug === pickd);

  return (
    <section id="inside" aria-labelledby="inside-title" className="on-dark overflow-hidden bg-black py-16 sm:py-24 lg:py-28">
      <div className="wrap flex flex-wrap items-end justify-between gap-x-10 gap-y-6">
        <div>
          <h2 id="inside-title" className="h2">
            Look inside
          </h2>
          <p className="body mt-4 max-w-[34rem]">Drag to turn the room. Tap a dot to step closer.</p>
        </div>
        <div role="group" aria-label="Show the room set up for" className="relative grid h-[3.25rem] w-[13rem] shrink-0 grid-cols-2 rounded-full bg-white/15 p-1">
          <span aria-hidden className={`absolute inset-y-1 left-1 w-[calc(50%-0.25rem)] rounded-full bg-white transition-transform duration-300 ease-out ${mode === "club" ? "translate-x-full" : ""}`} />
          {(["games", "club"] as const).map((m) => (
            <button key={m} type="button" aria-pressed={mode === m} onClick={() => swap(m)} className={`relative rounded-full text-[0.9375rem] font-semibold transition-colors duration-300 ${mode === m ? "text-black" : "text-white"}`}>
              {m === "games" ? "Games" : "Club"}
            </button>
          ))}
        </div>
      </div>

      <div
        ref={stage}
        className="relative mx-auto mt-4 aspect-[1/0.84] w-full max-w-[62rem] cursor-grab touch-pan-y select-none overflow-hidden active:cursor-grabbing sm:max-w-[min(62rem,96svh)]"
        onPointerDown={(e) => {
          if ((e.target as HTMLElement).closest("button")) return;
          const n = now.current;
          drag.current = { x: e.clientX, t: e.timeStamp, on: true, moved: false };
          load(n.mode, true);
          if (!n.film && !n.item) Object.assign(n, { to: null, speed: 0 });
          e.currentTarget.setPointerCapture(e.pointerId);
        }}
        onPointerMove={(e) => {
          const n = now.current;
          const d = drag.current;
          if (!d.on || (!d.moved && Math.abs(e.clientX - d.x) < 6)) return;
          if (!d.moved) {
            take();
            Object.assign(n, { held: true, to: null, speed: 0, item: null });
            setPickd(null);
          }
          const step = (-(e.clientX - d.x) / e.currentTarget.offsetWidth) * COUNT * 1.1;
          n.at = clamp(n.at + step);
          n.speed = (step / Math.max(8, e.timeStamp - d.t)) * 16;
          drag.current = { x: e.clientX, t: e.timeStamp, on: true, moved: true };
          wake();
        }}
        onPointerUp={(e) => {
          const n = now.current;
          const d = drag.current;
          d.on = n.held = false;
          if (e.timeStamp - d.t > 90) n.speed = 0;
          if (!d.moved && n.item) choose(null);
        }}
        onPointerCancel={() => {
          drag.current.on = now.current.held = false;
        }}
      >
        <div className="absolute inset-0 origin-top-left transition-transform duration-700 ease-[cubic-bezier(.22,1,.36,1)]">
          <canvas ref={canvas} role="img" aria-label={mode === "games" ? "The Rollin room set up for games: a big screen with a golf course, a turf mat, a golf bag and a scoreboard" : "The Rollin room set up as a club: violet light, a mirror ball, a microphone and speakers"} className="h-full w-full" />
          {reels.map((m) => (
            <video
              key={m}
              ref={(el) => {
                films.current[m] = el;
              }}
              muted
              loop
              playsInline
              preload="none"
              disablePictureInPicture
              disableRemotePlayback
              aria-hidden
              tabIndex={-1}
              style={{ opacity: 0 }}
              className="pointer-events-none absolute inset-0 h-full w-full transition-opacity duration-200"
            >
              <Sources src={`/room/${m}`} />
            </video>
          ))}
        </div>
        {inside[mode].map((x) => (
          <button
            key={mode + x.slug}
            type="button"
            data-dot={x.slug}
            data-hidden
            onClick={() => choose(x.slug)}
            aria-label={x.name}
            tabIndex={-1}
            className={`dot absolute grid h-11 w-11 -translate-x-1/2 -translate-y-1/2 place-items-center transition-opacity duration-300 ${pickd || !ready ? "pointer-events-none opacity-0" : ""}`}
          >
            <span className="h-3.5 w-3.5 rounded-full bg-white shadow-[0_0_0_6px_rgba(255,255,255,.28)]" />
          </button>
        ))}
      </div>

      <div className="wrap max-w-[50rem]">
        <div className="mx-auto flex max-w-[24rem] items-center gap-3">
          {/* only seen by people who use a keyboard */}
          <button type="button" onClick={pause} aria-label={stopped ? "Let the room turn by itself" : "Stop the room turning by itself"} className="sr-only shrink-0 place-items-center rounded-full bg-white/15 focus-visible:not-sr-only focus-visible:grid focus-visible:h-11 focus-visible:w-11">
            {stopped ? <Play size={17} fill="currentColor" aria-hidden /> : <Pause size={17} fill="currentColor" aria-hidden />}
          </button>
          <label className="block flex-1">
            <span className="sr-only">Turn the room</span>
            <input
              ref={range}
              type="range"
              min={0}
              max={COUNT - 1}
              step="any"
              defaultValue={START}
              onInput={(e) => {
                const n = now.current;
                const at = Number(e.currentTarget.value);
                take();
                Object.assign(n, { at, to: null, speed: 0, item: null });
                setPickd(null);
                wake();
              }}
              className="turn"
            />
          </label>
        </div>
        <ul
          className="mt-5 flex flex-wrap justify-center gap-2"
          onFocus={(e) => {
            // with a keyboard the names must not change while you go through them
            if (stopped || !e.target.matches(":focus-visible")) return;
            now.current.stop = true;
            setStopped(true);
            if (!now.current.item) take();
          }}
        >
          {inside[mode].map((x) => (
            <li key={x.slug}>
              <button type="button" aria-pressed={pickd === x.slug} onClick={() => choose(pickd === x.slug ? null : x.slug)} className={`flex min-h-11 items-center gap-1.5 rounded-full px-4 text-[0.9375rem] font-semibold transition-colors duration-200 ${pickd === x.slug ? "bg-white text-black" : "bg-white/15 text-white hover:bg-white/25"}`}>
                {x.name}
                {pickd === x.slug && <X size={16} aria-hidden />}
              </button>
            </li>
          ))}
        </ul>
        <p aria-live="polite" className="mx-auto mt-5 min-h-[3.5rem] max-w-[30rem] text-pretty text-center text-[1.0625rem] leading-relaxed text-white/85 lg:text-lg">
          {chosen?.line}
        </p>
      </div>
    </section>
  );
}
