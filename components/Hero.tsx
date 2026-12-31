"use client";

import { useEffect, useState } from "react";
import Film from "@/components/Film";
import Photo from "@/components/Photo";
import { films, site } from "@/lib/site";

/**
 * One place, two lives. By day the whole first screen is light, by night it goes dark, along with the film and the headline.
 * It changes when a film ends, until someone uses the switch; then it stays where they put it.
 * Phones: the film runs behind the header and melts into the page under the words. Wider screens: words left, film right.
 */
export default function Hero() {
  const [night, setNight] = useState(false);
  const [mine, setMine] = useState(false);

  // the header above takes the same colours on wide screens
  useEffect(() => {
    document.documentElement.toggleAttribute("data-night", night);
    return () => document.documentElement.removeAttribute("data-night");
  }, [night]);

  const turn = (to: boolean) => {
    setMine(true);
    setNight(to);
  };
  const next = () => setNight((n) => !n);
  const place = "object-[50%_70%] sm:object-[50%_48%]"; // keeps the sign and the people in view

  return (
    <section
      aria-label={site.full}
      className={`${night ? "on-dark" : ""} relative isolate flex h-[calc(100svh-2.25rem)] max-h-[56rem] min-h-[35rem] flex-col justify-end overflow-hidden bg-page transition-colors duration-700 sm:h-auto sm:max-h-none sm:min-h-0 sm:justify-start`}
    >
      <div className="contents sm:mx-auto sm:grid sm:w-full sm:max-w-[90rem] sm:grid-cols-2 sm:items-center sm:gap-10 sm:px-10 sm:pb-10 sm:pt-2 lg:gap-16 lg:px-16 lg:pb-14">
        <div className="absolute inset-x-0 bottom-[13%] top-0 -z-10 overflow-hidden sm:relative sm:inset-auto sm:z-0 sm:order-2 sm:h-[calc(100svh-11.5rem)] sm:max-h-[52rem] sm:min-h-[32rem] sm:rounded-[2rem]">
          <Photo src="/photos/day.jpg" alt="Two friends playing golf on a big screen in a black pop-up room in a sunny garden" sizes="(max-width: 639px) 100vw, 50vw" first className={place} />
          <Film name={films.day} on={!night} loop={mine} onEnd={next} className={place} />
          <div data-on={night} className="night absolute inset-0">
            <Photo src="/photos/night.jpg" alt="The same garden at night: the room is full of friends dancing under a mirror ball" sizes="(max-width: 639px) 100vw, 50vw" now className={place} />
            <Film name={films.night} on={night} loop={mine} onEnd={next} className={place} />
          </div>
          <div aria-hidden className="absolute inset-x-0 top-0 h-28 bg-gradient-to-b from-black/55 to-transparent sm:hidden" />
        </div>
        {/* phones: the picture melts into the page colour, light by day and black by night */}
        {[false, true].map((dark) => (
          <div key={String(dark)} aria-hidden className={`${dark ? "on-dark" : "on-light"} melt absolute inset-0 -z-10 transition-opacity duration-700 sm:hidden ${dark === night ? "" : "opacity-0"}`} />
        ))}

        <div className="px-5 pb-7 sm:order-1 sm:p-0">
          <h1 className="font-display text-[2.45rem] font-extrabold leading-[1.1] tracking-[-0.04em] text-ink transition-colors duration-700 sm:text-[2.75rem] lg:text-[clamp(2.75rem,4.4vw,4.5rem)]">
            <span className={`block transition-opacity duration-500 ${night ? "opacity-40" : ""}`}>Games by day.</span>
            <span className={`block transition-opacity duration-500 ${night ? "" : "opacity-40"}`}>Club by night.</span>
          </h1>
          <p className="mt-3 max-w-[30rem] text-pretty text-[1.0625rem] leading-relaxed text-ink/80 transition-colors duration-700 sm:mt-6 lg:text-xl lg:leading-relaxed">
            A pop-up games room that turns into a party. We set it up at your place, run it and take it away.
          </p>
          <div className="mt-5 flex items-center gap-3 sm:mt-9 sm:flex-wrap">
            <div role="group" aria-label="Show it by" className="relative grid h-[3.25rem] w-[11.5rem] shrink-0 grid-cols-2 rounded-full bg-ink/10 p-1 transition-colors duration-700">
              <span aria-hidden className={`absolute inset-y-1 left-1 w-[calc(50%-0.25rem)] rounded-full bg-ink transition-[transform,background-color] duration-300 ease-out ${night ? "translate-x-full" : ""}`} />
              {[false, true].map((to) => (
                <button key={String(to)} type="button" aria-pressed={night === to} onClick={() => turn(to)} className={`relative rounded-full text-[0.9375rem] font-semibold transition-colors duration-300 ${night === to ? "text-page" : "text-ink"}`}>
                  {to ? "Night" : "Day"}
                </button>
              ))}
            </div>
            <a href="#book" className="btn max-sm:flex-1 max-sm:px-3">
              Check a date
            </a>
          </div>
        </div>
      </div>
    </section>
  );
}
