"use client";

import { useEffect, useRef, useState } from "react";
import { Menu, X } from "lucide-react";
import Logo from "@/components/Logo";
import { site } from "@/lib/site";

const links = [
  ["#games", "Games"],
  ["#inside", "Inside"],
  ["#occasions", "Occasions"],
  ["#packages", "Packages"],
  ["#questions", "Good to know"],
];

/** Lies over the film in white, then turns into a light bar once the page moves. Phones get the menu as a sheet from the bottom. */
export default function Header() {
  const [down, setDown] = useState(false);
  const menu = useRef<HTMLDialogElement>(null);
  const close = () => menu.current?.close();

  useEffect(() => {
    const look = () => setDown(window.scrollY > 38);
    look();
    window.addEventListener("scroll", look, { passive: true });
    return () => window.removeEventListener("scroll", look);
  }, []);

  return (
    <>
      <header className={`sticky top-0 z-40 -mb-[3.5rem] text-ink transition-colors duration-300 lg:-mb-20 ${down ? "bg-page/90 backdrop-blur-md" : "on-dark"}`}>
        <div className="wrap grid h-[3.5rem] grid-cols-[1fr_auto_1fr] items-center gap-6 md:flex md:justify-between lg:h-20">
          <button type="button" onClick={() => menu.current?.showModal()} aria-label="Open menu" className="-ml-2.5 grid h-11 w-11 place-items-center md:hidden">
            <Menu size={24} strokeWidth={1.7} aria-hidden />
          </button>
          <a href="#main" aria-label={site.full}>
            <Logo className="h-[2.1rem] w-auto lg:h-10" />
          </a>
          <nav aria-label="Main" className="hidden items-center gap-6 text-[0.9375rem] font-medium md:flex lg:gap-9">
            {links.map(([href, name]) => (
              <a key={href} href={href} className="underline decoration-transparent underline-offset-[6px] transition-colors hover:decoration-current">
                {name}
              </a>
            ))}
          </nav>
          <a href="#book" className="flex h-11 items-center justify-self-end text-[1.0625rem] font-medium md:bg-ink md:px-6 md:text-[0.9375rem] md:font-bold md:text-page md:transition-colors md:hover:bg-ink/80">
            Book
          </a>
        </div>
      </header>

      <dialog ref={menu} aria-label="Menu" className="sheet" onClick={(e) => e.target === e.currentTarget && close()}>
        <div className="px-5 pb-[calc(1.75rem+env(safe-area-inset-bottom,0px))] pt-4">
          <div className="flex justify-end">
            <button type="button" onClick={close} aria-label="Close menu" className="-mr-2 grid h-11 w-11 place-items-center">
              <X size={24} strokeWidth={1.7} aria-hidden />
            </button>
          </div>
          <ul>
            {links.map(([href, name]) => (
              <li key={href} className="border-b border-line">
                <a href={href} onClick={close} className="shout block py-4 text-[2rem]">
                  {name}
                </a>
              </li>
            ))}
          </ul>
          <a href="#book" onClick={close} className="mt-6 grid h-[3.125rem] place-items-center bg-ink text-[0.9375rem] font-bold text-page">
            Check a date
          </a>
        </div>
      </dialog>
    </>
  );
}
