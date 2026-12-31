"use client";

import { type FormEvent, useEffect, useRef, useState } from "react";
import { pick, usePick } from "@/lib/pick";
import { money, occasions, packs, site } from "@/lib/site";

const open = Boolean(site.contact.whatsapp || site.contact.email);

/** The request form. It opens WhatsApp or an email with everything filled in. Until lib/site.ts has a contact, it sends nothing and says so. */
export default function Book() {
  const pack = usePick();
  const [today, setToday] = useState<string>();
  const [done, setDone] = useState(false);
  const note = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const d = new Date();
    setToday(new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10));
  }, []);
  useEffect(() => {
    if (done) note.current?.focus();
  }, [done]);

  const send = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    const get = (k: string) => String(f.get(k) ?? "").trim();
    const text = [
      `Hi ${site.name}, is this date free?`,
      `Date: ${get("date")}`,
      `Place: ${get("place")}`,
      `Occasion: ${get("occasion")}`,
      `People: ${get("people")}`,
      `Package: ${packs.find((p) => p.slug === get("pack"))?.name ?? "Not sure yet"}`,
      `Name: ${get("name")}`,
      `Contact: ${get("contact")}`,
    ].join("\n");
    if (site.contact.whatsapp) window.open(`https://wa.me/${site.contact.whatsapp}?text=${encodeURIComponent(text)}`, "_blank", "noopener");
    else if (site.contact.email) window.location.href = `mailto:${site.contact.email}?subject=${encodeURIComponent(`Booking for ${get("date")}`)}&body=${encodeURIComponent(text)}`;
    setDone(true);
  };

  const label = "mb-2 block text-[0.9375rem] font-medium";

  return (
    <section id="book" aria-labelledby="book-title" className="wrap grid gap-10 py-16 sm:py-24 lg:grid-cols-[5fr_6fr] lg:gap-20 lg:py-32">
      <div>
        <h2 id="book-title" className="h2 lg:text-[5rem]">
          Is your date free?
        </h2>
        <p className="body mt-4 max-w-[30rem] lg:mt-6">Tell us the basics and we will reply with a yes or no and the full price. Asking costs nothing.</p>
      </div>
      {done ? (
        <div ref={note} tabIndex={-1} role="status" className="self-start rounded-[2rem] p-7 ring-1 ring-inset ring-line focus:outline-none sm:p-10">
          <p className="font-display text-3xl font-bold leading-tight tracking-[-0.03em]">{open ? "Nearly there" : "Booking opens soon"}</p>
          <p className="body mt-3">{open ? `Your message is ready${site.contact.whatsapp ? " in WhatsApp" : " in your email app"}. Press send there and we will get back to you.` : "This is a preview of the site, so nothing was sent."}</p>
          <button type="button" onClick={() => setDone(false)} className="btn btn-line mt-7">
            Back to the form
          </button>
        </div>
      ) : (
        <form onSubmit={send} className="grid grid-cols-2 gap-x-4 gap-y-5">
          <div className="max-sm:col-span-2">
            <label htmlFor="date" className={label}>
              Date
            </label>
            <input id="date" name="date" type="date" min={today} required className="field" />
          </div>
          <div className="max-sm:col-span-2">
            <label htmlFor="place" className={label}>
              City or area
            </label>
            <input id="place" name="place" required autoComplete="address-level2" placeholder="Surrey" className="field" />
          </div>
          <div className="max-sm:col-span-2">
            <label htmlFor="occasion" className={label}>
              Occasion
            </label>
            <select id="occasion" name="occasion" className="field">
              {occasions.map((x) => (
                <option key={x}>{x}</option>
              ))}
            </select>
          </div>
          <div className="max-sm:col-span-2">
            <label htmlFor="people" className={label}>
              How many people
            </label>
            <input id="people" name="people" type="number" inputMode="numeric" min={1} max={2000} required placeholder="30" className="field" />
          </div>
          <div className="col-span-2">
            <label htmlFor="pack" className={label}>
              Package
            </label>
            <select id="pack" name="pack" value={pack} onChange={(e) => pick(e.target.value)} className="field">
              <option value="">Not sure yet</option>
              {packs.map((p) => (
                <option key={p.slug} value={p.slug}>
                  {p.name}, {money(p.price)} for {p.hours} hours
                </option>
              ))}
            </select>
          </div>
          <div className="max-sm:col-span-2">
            <label htmlFor="name" className={label}>
              Your name
            </label>
            <input id="name" name="name" required autoComplete="name" className="field" />
          </div>
          <div className="max-sm:col-span-2">
            <label htmlFor="contact" className={label}>
              Phone or email
            </label>
            <input id="contact" name="contact" required className="field" />
          </div>
          <button type="submit" className="btn col-span-2 mt-2 min-h-[3.75rem] text-lg">
            Check my date
          </button>
        </form>
      )}
    </section>
  );
}
