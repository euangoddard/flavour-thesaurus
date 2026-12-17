import { flavour } from "~/lib/pairings";

/** The page for a cupboard holding these flavours. */
export const hrefFor = (ids: readonly string[]): string =>
  ids.length ? `/?have=${ids.join(",")}` : "/";

export const nameOf = (id: string): string => flavour(id)?.name ?? id;

/** "a", "a and b", "a, b and c" */
export const listOf = (words: string[]): string =>
  words.length < 2
    ? words.join("")
    : `${words.slice(0, -1).join(", ")} and ${words.at(-1)}`;
