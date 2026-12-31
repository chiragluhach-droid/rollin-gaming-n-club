"use client";

import { Check, Minus } from "lucide-react";
import { pick, usePick } from "@/lib/pick";
import { included, money, packs } from "@/lib/site";

/** One card for all packages. Choosing a name changes the price, lights up what it includes, and fills in the booking form. */
export default function Packs() {
  const chosen = usePick() || "party";
  const on = packs.findIndex((p) => p.slug === chosen);
  const p = packs[on];

  return (
    <section id="packages" aria-labelledby="packs-title" className="on-dark bg-black py-16 sm:py-24 lg:py-32">
      <div className="wrap lg:grid lg:grid-cols-[6fr_5fr] lg:items-end lg:gap-20">
        <div>
          <h2 id="packs-title" className="h2">
            Pick your party
          </h2>
          <p className="body mt-4 max-w-[34rem]">
            <span className="lg:hidden">We bring it, set it up, host it and take it away.</span>
            <span className="max-lg:hidden">Every package includes delivery, set-up and a host.</span> Prices are in Canadian dollars, before tax.
          </p>
          <div role="group" aria-label="Package" className="relative mt-7 grid h-[3.5rem] max-w-[27rem] grid-cols-3 rounded-full bg-white/15 p-1 lg:mt-12">
            <span aria-hidden style={{ transform: `translateX(${on * 100}%)` }} className="absolute inset-y-1 left-1 w-[calc((100%-0.5rem)/3)] rounded-full bg-white transition-transform duration-300 ease-out" />
            {packs.map((x) => (
              <button key={x.slug} type="button" aria-pressed={x === p} onClick={() => pick(x.slug)} className={`relative rounded-full font-semibold transition-colors duration-300 ${x === p ? "text-black" : "text-white"}`}>
                {x.name}
              </button>
            ))}
          </div>
          <div aria-live="polite" className="mt-8 lg:mt-14">
            <p className="font-display text-[4.25rem] font-extrabold leading-none tracking-[-0.05em] lg:text-[7.5rem]">{money(p.price)}</p>
            <p className="mt-3 text-lg text-quiet lg:mt-5 lg:text-xl">
              for {p.hours} hours. {p.line}.
            </p>
          </div>
        </div>
        <div className="mt-6 lg:mt-0">
          <ul className="divide-y divide-line border-y border-line">
            {included.map((x) => {
              const has = on >= x.from;
              return (
                <li key={x.name} className={`flex items-center gap-3.5 py-[0.6875rem] text-[1.0625rem] leading-snug transition-colors duration-300 lg:py-4 lg:text-xl ${has ? "text-white" : "text-white/45"}`}>
                  {has ? <Check size={19} strokeWidth={2.6} aria-hidden className="shrink-0" /> : <Minus size={19} aria-hidden className="shrink-0" />}
                  <span>
                    {!has && <span className="sr-only">Not included: </span>}
                    {x.name}
                  </span>
                </li>
              );
            })}
          </ul>
          <a href="#book" onClick={() => pick(p.slug)} className="btn mt-7 w-full lg:mt-10 lg:min-h-[3.75rem] lg:text-lg">
            Check a date for {p.name}
          </a>
        </div>
      </div>
    </section>
  );
}
