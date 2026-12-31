import Logo from "@/components/Logo";
import { site } from "@/lib/site";

export default function Footer() {
  return (
    <footer className="on-dark overflow-hidden bg-black pt-12">
      <div className="wrap flex flex-wrap items-baseline justify-between gap-x-10 gap-y-3 text-quiet">
        <p>Games by day, club by night, all over {site.area}.</p>
        <p>© 2026 {site.full}</p>
      </div>
      <Logo className="mx-auto mt-10 block w-[calc(100%-2.5rem)] pb-8 sm:w-[calc(100%-5rem)] lg:mt-14 lg:pb-12" />
    </footer>
  );
}
