import { questions } from "@/lib/site";

export default function Questions() {
  return (
    <section id="questions" aria-labelledby="questions-title" className="wrap grid gap-8 py-16 sm:py-24 lg:grid-cols-[4fr_7fr] lg:gap-16 lg:py-32">
      <h2 id="questions-title" className="h2">
        Good to know
      </h2>
      <div className="divide-y divide-line border-y border-line">
        {questions.map((x) => (
          <details key={x.q} className="group">
            <summary className="flex cursor-pointer list-none items-center justify-between gap-6 py-5 text-lg font-semibold lg:py-6 lg:text-xl">
              {x.q}
              <span aria-hidden className="relative h-4 w-4 shrink-0">
                <span className="absolute inset-x-0 top-1/2 h-0.5 -translate-y-1/2 bg-ink" />
                <span className="absolute inset-y-0 left-1/2 w-0.5 -translate-x-1/2 bg-ink transition-transform duration-200 group-open:scale-y-0" />
              </span>
            </summary>
            <p className="body max-w-[40rem] pb-6">{x.a}</p>
          </details>
        ))}
      </div>
    </section>
  );
}
