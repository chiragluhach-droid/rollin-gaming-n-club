import { getImageProps } from "next/image";

/** A picture in two shapes, tall for phones and wide for the rest. It fills its box. Files: public/photos/name-tall.jpg and name-wide.jpg. */
export default function Shot({ name, alt, sizes = "100vw", first = false, className = "" }: { name: string; alt: string; sizes?: string; first?: boolean; className?: string }) {
  const same = { alt, sizes, fill: true as const, loading: first ? ("eager" as const) : ("lazy" as const), fetchPriority: first ? ("high" as const) : undefined };
  const { props: tall } = getImageProps({ ...same, src: `/photos/${name}-tall.jpg` });
  const { props: wide } = getImageProps({ ...same, src: `/photos/${name}-wide.jpg` });
  return (
    <picture>
      <source media="(max-width: 639.98px)" srcSet={tall.srcSet} sizes={sizes} />
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img {...wide} alt={alt} className={`object-cover ${className}`} />
    </picture>
  );
}
