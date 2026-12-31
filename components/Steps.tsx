import Photo from "@/components/Photo";

const steps = [
  ["Send a date", "Tell us where and how many people. A photo of the space helps us check it fits."],
  ["We roll in", "We bring the room, screen, games, lights and sound, and put it all together."],
  ["You play", "Your host keeps things going. When it is over, we pack everything away."],
];

export default function Steps() {
  return (
    <section aria-labelledby="steps-title" className="wrap py-16 sm:py-24 lg:py-32">
      <h2 id="steps-title" className="h2">
        <span className="block">We do the work.</span> <span className="block">You turn up.</span>
      </h2>
      <div className="mt-8 grid gap-10 lg:mt-14 lg:grid-cols-[7fr_5fr] lg:items-center lg:gap-16">
        <div className="relative aspect-[4/5] overflow-hidden max-sm:-mx-5 sm:aspect-[5/4]">
          <Photo src="/photos/day-end.jpg" alt="The room set up on a lawn, with a friend clapping after a good shot" sizes="(max-width: 1023px) 100vw, 740px" className="object-[50%_42%] sm:object-[50%_47%]" />
        </div>
        <ol className="space-y-8 lg:space-y-10">
          {steps.map(([name, text], i) => (
            <li key={name} className="grid grid-cols-[3.25rem_1fr] lg:grid-cols-[4.5rem_1fr]">
              <span aria-hidden className="shout text-[4rem] lg:text-[5.5rem]">
                {i + 1}
              </span>
              <div>
                <h3 className="shout text-[2rem] lg:text-[2.5rem]">{name}</h3>
                <p className="mt-2 text-pretty leading-relaxed text-quiet lg:text-lg lg:leading-relaxed">{text}</p>
              </div>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}
