import Shot from "@/components/Shot";

/** The one full-screen picture after the hero: the inside of the room as a club, with the hero's big words and low glow. */
export default function Night() {
  return (
    <section id="night" aria-labelledby="night-title" className="on-dark relative isolate flex min-h-[46rem] items-end overflow-hidden bg-black sm:min-h-[min(100svh,60rem)]">
      <div className="absolute inset-0 -z-20">
        <Shot name="club" alt="" className="max-sm:object-[50%_30%]" />
      </div>
      <div aria-hidden className="absolute inset-0 -z-10 bg-[linear-gradient(180deg,transparent_28%,rgba(0,0,0,.5)_50%,rgba(0,0,0,.85)_76%,#000)]" />
      <div aria-hidden className="glow -z-10" />
      <div className="wrap pb-12 sm:pb-16 lg:pb-20">
        <h2 id="night-title" className="h2 max-w-[9ch] text-[4.5rem] sm:text-[6rem] lg:text-[8rem]">
          Then the lights drop
        </h2>
        <p className="mt-4 max-w-[36rem] text-pretty text-[1.0625rem] leading-relaxed text-white/85 lg:mt-6 lg:text-xl lg:leading-relaxed">
          After the last shot we clear the floor and the room becomes a club. The screen is the show, the speakers are up, and the mic is yours. Bring a playlist, or leave it to your host.
        </p>
      </div>
    </section>
  );
}
