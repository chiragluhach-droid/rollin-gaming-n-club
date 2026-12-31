import { type RefObject, useEffect, useRef } from "react";

/** Calls `draw` once per frame while the page scrolls and `box` is near the screen. */
export function useScroll(box: RefObject<HTMLElement | null>, draw: (el: HTMLElement) => void) {
  const latest = useRef(draw);
  useEffect(() => {
    latest.current = draw;
  });
  useEffect(() => {
    const el = box.current;
    if (!el) return;
    let frame = 0;
    let near = false;
    const run = () => {
      frame = 0;
      latest.current(el);
    };
    const ask = () => {
      if (near && !frame) frame = requestAnimationFrame(run);
    };
    const io = new IntersectionObserver(
      ([e]) => {
        near = e.isIntersecting;
        latest.current(el);
      },
      { rootMargin: "25%" },
    );
    io.observe(el);
    window.addEventListener("scroll", ask, { passive: true });
    window.addEventListener("resize", ask);
    return () => {
      io.disconnect();
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", ask);
      window.removeEventListener("resize", ask);
    };
  }, [box]);
}

export const between = (x: number, a: number, b: number) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};
