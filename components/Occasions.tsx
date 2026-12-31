"use client";

import { useRef } from "react";
import Photo from "@/components/Photo";
import { pickOccasion } from "@/lib/pick";
import { between, useScroll } from "@/lib/scroll";
import { parties } from "@/lib/site";

/** How far each card tips once it is in the pile, in degrees. All different, so it does not look too neat. */
const TILT = [-2.3, 1.7, -1.3, 2];

/** Big cards that stack on top of each other as you scroll. A card's button opens the booking form with that occasion chosen. */
export default function Occasions() {
  const list = useRef<HTMLUListElement>(null);

  // a card leans back and tips a little while the next one slides over it, so the pile looks put down by hand
  useScroll(list, (el) => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const cards = [...el.children] as HTMLElement[];
    const much = window.innerWidth < 640 ? 1 : 0.62; // wide cards need less to show it
    cards.forEach((card, i) => {
      const next = cards[i + 1];
      const face = card.firstElementChild as HTMLElement;
      if (!next) return;
      const a = card.getBoundingClientRect();
      const covered = between(1 - (next.getBoundingClientRect().top - a.top) / a.height, 0, 1);
      face.style.transform = covered ? `scale(${1 - covered * 0.045}) rotate(${covered * TILT[i % TILT.length] * much}deg)` : "";
      face.style.filter = covered ? `brightness(${1 - covered * 0.45})` : "";
    });
  });

  return (
    <section id="occasions" aria-labelledby="occasions-title" className="wrap py-16 sm:py-24 lg:py-32">
      <h2 id="occasions-title" className="h2">
        What’s the occasion?
      </h2>
      <p className="body mt-4 max-w-[34rem]">Pick yours and we will plan the games and the music around it.</p>
      <ul ref={list} className="mt-8 max-sm:-mx-2 lg:mt-14">
        {parties.map((p, i) => (
          <li key={p.occasion} style={{ "--i": i } as React.CSSProperties} className="sticky top-[calc(4.25rem+var(--i)*0.625rem)] mb-5 last:mb-0 lg:top-[calc(6rem+var(--i)*0.875rem)]">
            <div className="on-dark relative isolate flex h-[min(76svh,38rem)] min-h-[30rem] origin-top flex-col justify-end overflow-hidden rounded-xl bg-black sm:h-[min(74svh,42rem)] sm:justify-center">
              <div className="absolute inset-0 -z-10 sm:left-[44%]">
                <Photo src={`/photos/${p.photo}.jpg`} alt={p.alt} sizes="(max-width: 639px) 70vw, 760px" className="object-[50%_14%]" />
                <div aria-hidden className="absolute inset-0 bg-[linear-gradient(180deg,transparent_40%,rgba(0,0,0,.78)_72%,rgba(0,0,0,.94))] sm:bg-[linear-gradient(90deg,#000,transparent_24%)]" />
              </div>
              <div className="p-6 sm:w-[50%] sm:p-10 lg:p-16">
                <h3 className="text-balance font-display text-[2.125rem] font-extrabold leading-[1.05] tracking-[-0.04em] sm:text-[2.5rem] lg:text-[3.75rem]">{p.name}</h3>
                <p className="mt-3 max-w-[26rem] text-pretty text-[1.0625rem] leading-relaxed text-white/85 lg:mt-6 lg:text-xl lg:leading-relaxed">{p.line}</p>
                <a href="#book" onClick={() => pickOccasion(p.occasion)} className="btn mt-5 lg:mt-9">
                  {p.button}
                </a>
              </div>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
