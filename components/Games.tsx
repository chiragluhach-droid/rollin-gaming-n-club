"use client";

import { useState } from "react";
import Shot from "@/components/Shot";
import { games } from "@/lib/site";

/** Phones: a row to swipe. Wider screens: the names are the controls, and the room's screen changes with them. */
export default function Games() {
  const [on, setOn] = useState(0);
  return (
    <section id="games" aria-labelledby="games-title" className="py-16 sm:py-24 lg:py-32">
      <div className="wrap">
        <h2 id="games-title" className="h2">
          Five ways to play
        </h2>
        <p className="body mt-4 max-w-[34rem]">One room, one big screen. Switch games whenever you like.</p>
      </div>

      <ul className="mt-8 flex snap-x snap-mandatory scroll-px-5 gap-3 overflow-x-auto px-5 [scrollbar-width:none] sm:hidden [&::-webkit-scrollbar]:hidden">
        {games.map((g) => (
          <li key={g.slug} className="w-[84%] shrink-0 snap-start">
            <div className="relative aspect-[4/5] overflow-hidden rounded-[1.75rem]">
              <Shot name={`play-${g.slug}`} alt={g.alt} sizes="84vw" />
              <div aria-hidden className="absolute inset-x-0 bottom-0 h-1/3 bg-gradient-to-t from-black/90 to-transparent" />
              <h3 className="absolute bottom-5 left-5 font-display text-[2.5rem] font-extrabold leading-none tracking-[-0.04em] text-white">{g.name}</h3>
            </div>
            <p className="mt-4 text-pretty pr-3 leading-relaxed text-quiet">{g.line}</p>
          </li>
        ))}
      </ul>

      <div className="wrap mt-14 hidden grid-cols-[4fr_7fr] items-center gap-10 sm:grid lg:mt-16 lg:gap-16">
        <ul>
          {games.map((g, i) => (
            <li key={g.slug}>
              <button type="button" aria-pressed={i === on} onClick={() => setOn(i)} onPointerEnter={(e) => e.pointerType === "mouse" && setOn(i)} onFocus={() => setOn(i)} className="block w-full py-2 text-left lg:py-2.5">
                <span className={`block font-display text-4xl font-extrabold leading-none tracking-[-0.04em] transition-opacity duration-300 lg:text-[4rem] ${i === on ? "" : "opacity-30"}`}>{g.name}</span>
              </button>
            </li>
          ))}
        </ul>
        <div>
          <div className="relative aspect-[4/3] overflow-hidden rounded-[2rem]">
            {games.map((g, i) => (
              <div key={g.slug} aria-hidden={i !== on} className={`absolute inset-0 transition-opacity duration-500 ${i === on ? "" : "opacity-0"}`}>
                <Shot name={`play-${g.slug}`} alt={g.alt} sizes="(max-width: 1440px) 57vw, 800px" />
              </div>
            ))}
          </div>
          <p aria-live="polite" className="mt-6 min-h-[3.5rem] max-w-[36rem] text-pretty text-lg leading-relaxed text-ink/85 lg:text-xl lg:leading-relaxed">
            {games[on].line}
          </p>
        </div>
      </div>
    </section>
  );
}
