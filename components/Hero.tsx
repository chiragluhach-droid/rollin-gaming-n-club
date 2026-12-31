import Film from "@/components/Film";
import Photo from "@/components/Photo";
import { film } from "@/lib/site";

/**
 * One film from the first swing to the last dance, filling the screen behind the header.
 * The film is tall, so on laptops it fills the right side at full height and melts into the black under the words.
 */
export default function Hero() {
  const place = "object-bottom lg:object-[50%_47%]"; // keeps the sign and the people clear of the words

  return (
    <section
      aria-labelledby="hero-title"
      className="on-dark relative isolate flex h-[calc(100svh-2.375rem)] max-h-[54rem] min-h-[30rem] flex-col justify-end overflow-hidden bg-black sm:max-h-none lg:min-h-[36rem]"
    >
      <div className="absolute inset-x-0 bottom-[8%] top-0 -z-20 lg:bottom-0 lg:left-auto lg:w-[64%]">
        <Photo src="/photos/hero.jpg" alt="Friends playing golf on a big screen in a black pop-up room with a glowing Rollin sign" sizes="(max-width: 639px) 70vw, (max-width: 1023px) 100vw, 64vw" first className={place} />
        <Film name={film} className={place} />
        <div aria-hidden className="absolute inset-y-0 -left-px right-0 hidden bg-[linear-gradient(90deg,#000_2px,rgba(0,0,0,.72)_14%,rgba(0,0,0,.2)_34%,transparent_48%)] lg:block" />
      </div>
      {/* dark where the header and words sit, with a low violet and amber glow, the club's own lights, along the bottom */}
      <div aria-hidden className="absolute inset-0 -z-10 bg-[linear-gradient(180deg,rgba(0,0,0,.62),transparent_22%,transparent_42%,rgba(0,0,0,.52)_58%,rgba(0,0,0,.8)_72%,#000_92%)] lg:bg-[linear-gradient(180deg,rgba(0,0,0,.6),transparent_20%,transparent_70%,rgba(0,0,0,.6))]" />
      <div aria-hidden className="glow -z-10" />

      <div className="wrap pb-[calc(1.75rem+env(safe-area-inset-bottom,0px))] lg:pb-14">
        <h1 id="hero-title">
          <span className="block text-[1.0625rem] font-medium lg:text-2xl">Games by day. Club by night.</span>{" "}
          <span className="shout mt-1.5 block text-[5.5rem] lg:mt-3 lg:text-[clamp(8rem,13vw,14rem)]">
            Let’s
            <br />
            roll.
          </span>
        </h1>
        <div className="mt-7 grid grid-cols-2 gap-3 text-[0.9375rem] font-bold sm:max-w-[25rem] lg:mt-10 lg:max-w-[28rem] lg:text-base">
          <a href="#book" className="grid h-[3.125rem] place-items-center bg-white text-black transition-[background-color,transform] hover:bg-white/85 active:scale-[0.98] lg:h-14">
            Check a date
          </a>
          <a href="#games" className="grid h-[3.125rem] place-items-center border border-white/80 transition-[background-color,transform] hover:bg-white/15 active:scale-[0.98] lg:h-14">
            See the games
          </a>
        </div>
      </div>
    </section>
  );
}
