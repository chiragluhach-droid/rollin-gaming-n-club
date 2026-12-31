import { useSyncExternalStore } from "react";

/** The package someone chose, shared between the list of packages and the booking form. */
let picked = "";
const heard = new Set<() => void>();

export function pick(slug: string) {
  picked = slug;
  heard.forEach((f) => f());
}

export const usePick = () =>
  useSyncExternalStore(
    (f) => {
      heard.add(f);
      return () => void heard.delete(f);
    },
    () => picked,
    () => "",
  );
