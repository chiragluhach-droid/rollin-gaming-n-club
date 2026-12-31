import Image from "next/image";

/** One picture for every screen. It fills its box. */
export default function Photo({ src, alt, sizes, now = false, first = false, className = "" }: { src: string; alt: string; sizes: string; now?: boolean; first?: boolean; className?: string }) {
  return <Image src={src} alt={alt} fill sizes={sizes} priority={first} loading={first ? undefined : now ? "eager" : "lazy"} className={`object-cover ${className}`} />;
}
