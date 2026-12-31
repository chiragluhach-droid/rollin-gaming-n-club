"use client";

import { pick } from "@/lib/pick";
import { money, packs } from "@/lib/site";

export default function Packs() {
  return (
    <section id="packages" aria-labelledby="packs-title" className="on-dark bg-black py-16 sm:py-24 lg:py-32">
      <div className="wrap">
      <h2 id="packs-title" className="h2">
        Pick your party
      </h2>
      <p className="body mt-4 max-w-[36rem]">Every package includes delivery, set-up and a host. Prices are in Canadian dollars, before tax.</p>
      <ul className="mt-8 divide-y divide-line border-y border-line lg:mt-14">
        {packs.map((p) => (
          <li key={p.slug} className="grid gap-y-5 py-9 sm:grid-cols-[1fr_1fr] sm:gap-x-10 lg:grid-cols-[4fr_4fr_auto] lg:items-center lg:gap-x-14 lg:py-12">
            <div>
              <h3 className="font-display text-[2.5rem] font-extrabold leading-none tracking-[-0.04em] lg:text-[3.5rem]">{p.name}</h3>
              <p className="mt-3 text-lg text-quiet">{p.line}</p>
            </div>
            <ul className="space-y-1.5 text-[1.0625rem] leading-snug lg:text-lg">
              {p.has.map((x) => (
                <li key={x}>{x}</li>
              ))}
            </ul>
            <div className="flex items-center justify-between gap-6 sm:col-span-2 lg:col-span-1 lg:gap-10">
              <p>
                <span className="block font-display text-[2rem] font-bold leading-none tracking-[-0.03em]">{money(p.price)}</span>
                <span className="mt-2 block text-quiet">for {p.hours} hours</span>
              </p>
              <a href="#book" onClick={() => pick(p.slug)} aria-label={`Choose the ${p.name} package`} className="btn">
                Choose {p.name}
              </a>
            </div>
          </li>
        ))}
      </ul>
      </div>
    </section>
  );
}
