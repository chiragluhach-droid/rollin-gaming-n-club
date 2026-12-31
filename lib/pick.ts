import { useSyncExternalStore } from "react";

/** A small value that different parts of the page share. */
function shared() {
  let value = "";
  const heard = new Set<() => void>();
  const set = (next: string) => {
    value = next;
    heard.forEach((f) => f());
  };
  const listen = (f: () => void) => {
    heard.add(f);
    return () => void heard.delete(f);
  };
  return { set, use: () => useSyncExternalStore(listen, () => value, () => "") };
}

const pack = shared();
const occasion = shared();

/** The package and the occasion someone chose on the page. The booking form starts with them filled in. */
export const pick = pack.set;
export const usePick = pack.use;
export const pickOccasion = occasion.set;
export const useOccasion = occasion.use;
