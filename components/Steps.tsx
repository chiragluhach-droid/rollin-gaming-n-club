import Photo from "@/components/Photo";

const steps = [
  ["Send a date", "Tell us where and how many people. A photo of the space helps us check it fits."],
  ["We roll in", "We bring the room, screen, games, lights and sound, and put it all together."],
  ["You play", "Your host keeps things going. When it is over, we pack everything away."],
];

/** For laptops only. Phones get one line above the prices instead, to keep the page short. */
export default function Steps() {
  return (
    <section aria-labelledby="steps-title" className="wrap py-32 max-lg:hidden">
      <h2 id="steps-title" className="h2 max-w-[18ch]">
        We do the work. You turn up.
      </h2>
      <div className="mt-8 grid gap-10 lg:mt-14 lg:grid-cols-[7fr_5fr] lg:items-center lg:gap-16">
        <div className="relative aspect-[4/5] overflow-hidden rounded-[2rem] max-sm:-mx-5 max-sm:rounded-none sm:aspect-[5/4]">
          <Photo src="/photos/day-end.jpg" alt="The room set up on a lawn, with a friend clapping after a good shot" sizes="(max-width: 1023px) 100vw, 740px" className="object-[50%_42%] sm:object-[50%_47%]" />
        </div>
        <ol className="space-y-8 lg:space-y-10">
          {steps.map(([name, text], i) => (
            <li key={name} className="flex gap-5">
              <span aria-hidden className="grid h-11 w-11 shrink-0 place-items-center rounded-full bg-ink font-display text-lg font-extrabold text-page">
                {i + 1}
              </span>
              <div>
                <h3 className="pt-1.5 font-display text-2xl font-bold leading-tight tracking-[-0.03em]">{name}</h3>
                <p className="mt-2 text-pretty leading-relaxed text-quiet lg:text-lg lg:leading-relaxed">{text}</p>
              </div>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}
