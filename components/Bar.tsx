import { site } from "@/lib/site";

/** The thin black line of text above everything. It scrolls away; the header under it stays. */
export default function Bar() {
  return (
    <p className="on-dark bg-black px-4 py-2 text-center text-[0.8125rem] font-medium leading-5">
      {site.bar}{" "}
      <a href="#book" className="whitespace-nowrap underline decoration-white/50 underline-offset-4 transition-colors hover:decoration-white">
        Check your date
      </a>
    </p>
  );
}
