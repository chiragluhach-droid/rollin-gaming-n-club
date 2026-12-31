"use client";

import { useEffect, useRef, useState } from "react";

/** A silent film that goes round over its first picture. It shows only once it really plays, and rests when it is off the screen. */
export default function Film({ name, className = "" }: { name: string; className?: string }) {
  const film = useRef<HTMLVideoElement>(null);
  const [playing, setPlaying] = useState(false);

  useEffect(() => {
    const el = film.current;
    if (!el || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    el.muted = true; // React leaves this off the first HTML, and phones only autoplay muted films
    let seen = false;
    const go = () => {
      if (!seen || document.hidden) el.pause();
      else if (el.paused) el.play().catch(() => {});
    };
    const io = new IntersectionObserver(([e]) => {
      seen = e.isIntersecting;
      go();
    });
    io.observe(el);
    // iPhones in Low Power Mode refuse to start a film alone: the first tap anywhere starts it
    document.addEventListener("touchend", go, { passive: true });
    document.addEventListener("click", go);
    document.addEventListener("visibilitychange", go);
    return () => {
      io.disconnect();
      document.removeEventListener("touchend", go);
      document.removeEventListener("click", go);
      document.removeEventListener("visibilitychange", go);
    };
  }, []);

  return (
    <video ref={film} onPlaying={() => setPlaying(true)} loop muted playsInline preload="auto" aria-hidden tabIndex={-1} className={`absolute inset-0 h-full w-full object-cover ${playing ? "" : "opacity-0"} ${className}`}>
      <source src={`/video/${name}-av1.mp4`} type='video/mp4; codecs="av01.0.08M.08"' />
      <source src={`/video/${name}-hevc.mp4`} type='video/mp4; codecs="hvc1.1.6.L120.B0"' />
      <source src={`/video/${name}.mp4`} type="video/mp4" />
    </video>
  );
}
