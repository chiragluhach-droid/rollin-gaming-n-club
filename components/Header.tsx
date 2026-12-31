"use client";

import { useEffect, useState } from "react";
import Logo from "@/components/Logo";
import { site } from "@/lib/site";

const links = [
  ["#games", "Games"],
  ["#night", "Night"],
  ["#packages", "Packages"],
  ["#questions", "Good to know"],
];

export default function Header() {
  const [down, setDown] = useState(false);

  useEffect(() => {
    const look = () => setDown(window.scrollY > 60);
    look();
    window.addEventListener("scroll", look, { passive: true });
    return () => window.removeEventListener("scroll", look);
  }, []);

  return (
    <header className={`sticky top-0 z-40 text-ink transition-colors duration-500 max-sm:-mb-16 ${down ? "bg-page/90 backdrop-blur-md" : "head-top"}`}>
      <div className="wrap flex h-16 items-center justify-between gap-6 lg:h-20">
        <a href="#main" aria-label={site.full}>
          <Logo className="h-[2.1rem] w-auto lg:h-10" />
        </a>
        <nav aria-label="Main" className="hidden items-center gap-9 text-[0.9375rem] font-medium md:flex">
          {links.map(([href, name]) => (
            <a key={href} href={href} className="underline decoration-transparent underline-offset-[6px] transition-colors hover:decoration-current">
              {name}
            </a>
          ))}
        </nav>
        <a href="#book" className="btn min-h-11 px-5 text-[0.9375rem]">
          Book
        </a>
      </div>
    </header>
  );
}
