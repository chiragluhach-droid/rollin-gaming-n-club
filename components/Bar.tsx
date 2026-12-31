import { site } from "@/lib/site";

/** The thin black line above everything. Its text drifts past; the header under it stays when it scrolls away. */
export default function Bar() {
  return (
    <div className="overflow-hidden bg-black text-white">
      <p className="sr-only">{site.bar.join(". ")}.</p>
      {/* One round waits just off the right edge, the earlier ones sit before it, so moving by one round loops without a join. */}
      <div aria-hidden className="relative h-[2.375rem]">
        <div className="still absolute left-full top-0 flex h-full [animation:pass_35s_linear_infinite] hover:[animation-play-state:paused]">
          <div className="absolute right-full top-0 flex h-full">
            {[0, 1, 2, 3, 4].map((k) => (
              <Round key={k} />
            ))}
          </div>
          <Round />
        </div>
      </div>
    </div>
  );
}

function Round() {
  return site.bar.map((m) => (
    <span key={m} className="flex shrink-0 items-center whitespace-nowrap text-[0.8125rem] font-medium uppercase tracking-[0.09em]">
      {m}
      <span className="mx-9 h-2 w-2 shrink-0 rounded-full bg-white" />
    </span>
  ));
}
