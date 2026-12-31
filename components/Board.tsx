"use client";

import { useEffect, useRef, useState } from "react";

const start: Record<string, number> = { Priya: 1.8, Josh: 2.6, Dad: 4.1, Mei: 5.3, Aman: 7.9 };
const shots: [string, number][] = [["Aman", 3.2], ["Mei", 2.1], ["Dad", 1.4], ["Josh", 0.9], ["Aman", 0.6]];

const extras = [
  ["A host runs the show", "They explain each game, keep turns moving and settle the arguments."],
  ["Your shot, on your phone", "Scan a code after your turn and take the clip home."],
  ["Your name on the screen", "A birthday message, a team name or your company logo."],
  ["Lights and sound", "They come with the room, so there is nothing else to rent."],
];

/** A scoreboard that plays a short round of closest to the pin, over and over, while it is on the screen. */
export default function Board() {
  const box = useRef<HTMLDivElement>(null);
  const [turn, setTurn] = useState(0); // how many of the shots have been hit

  useEffect(() => {
    if (!box.current || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    let t: ReturnType<typeof setInterval> | undefined;
    const io = new IntersectionObserver(
      ([e]) => {
        clearInterval(t);
        if (e.isIntersecting) t = setInterval(() => !document.hidden && setTurn((n) => (n + 1) % (shots.length + 2)), 2400);
      },
      { threshold: 0.4 },
    );
    io.observe(box.current);
    return () => {
      clearInterval(t);
      io.disconnect();
    };
  }, []);

  const scores = { ...start, ...Object.fromEntries(shots.slice(0, turn)) };
  const order = Object.keys(scores).sort((a, b) => scores[a] - scores[b]);
  const last = turn > 0 && turn <= shots.length ? shots[turn - 1][0] : "";

  return (
    <section aria-labelledby="board-title" className="wrap grid gap-12 py-16 sm:py-24 lg:grid-cols-2 lg:items-center lg:gap-20 lg:py-32">
      <div>
        <h2 id="board-title" className="h2">
          Everyone gets on the board
        </h2>
        <dl className="mt-8 divide-y divide-line border-y border-line lg:mt-10">
          {extras.map(([name, text]) => (
            <div key={name} className="py-5">
              <dt className="text-lg font-semibold">{name}</dt>
              <dd className="mt-1 text-pretty leading-relaxed text-quiet">{text}</dd>
            </div>
          ))}
        </dl>
      </div>
      <div ref={box} role="img" aria-label="An example scoreboard for closest to the pin, with five players in order" className="max-sm:-mx-5">
        <div aria-hidden className="on-dark rounded-[2rem] bg-black p-5 max-sm:rounded-none max-sm:py-9 sm:p-8 lg:p-10">
          <div className="flex items-baseline justify-between gap-4 px-3">
            <p className="text-lg font-semibold">Closest to the pin</p>
            <p className="text-sm text-quiet">Example scores</p>
          </div>
          <ol className="relative mt-4 h-[21.25rem] lg:h-[25rem]">
            {Object.keys(start).map((name) => {
              const place = order.indexOf(name);
              return (
                <li key={name} style={{ transform: `translateY(${place * 100}%)` }} className="absolute inset-x-0 top-0 h-1/5 py-1 transition-transform duration-700 ease-[cubic-bezier(.3,1.2,.4,1)]">
                  <div key={name === last ? turn : "still"} className={`flex h-full items-center gap-4 rounded-2xl px-3 font-display text-[1.375rem] font-bold tracking-[-0.03em] lg:text-[1.875rem] ${name === last ? "fresh" : ""}`}>
                    <span className="w-8 tabular-nums opacity-45">{place + 1}</span>
                    <span className="flex-1">{name}</span>
                    <span className="tabular-nums">{scores[name].toFixed(1)} m</span>
                  </div>
                </li>
              );
            })}
          </ol>
        </div>
      </div>
    </section>
  );
}
