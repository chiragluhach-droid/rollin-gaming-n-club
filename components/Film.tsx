"use client";

import { useEffect, useRef, useState } from "react";
import Sources from "@/components/Sources";

/**
 * A silent film that goes round over its first picture. The page and that picture load first, then the film. It shows only once it
 * really plays, rests when it is off the screen, and never shows a button. Phones get a small file, <name>-phone, and
 * wider screens a sharper one, <name>-laptop.
 */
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
    <video ref={film} onPlaying={() => setPlaying(true)} loop muted playsInline preload="none" disablePictureInPicture disableRemotePlayback aria-hidden tabIndex={-1} className={`pointer-events-none absolute inset-0 h-full w-full object-cover ${playing ? "" : "opacity-0"} ${className}`}>
      <Sources src={`/video/${name}-phone`} media="(max-width: 639.98px)" />
      <Sources src={`/video/${name}-laptop`} />
    </video>
  );
}
